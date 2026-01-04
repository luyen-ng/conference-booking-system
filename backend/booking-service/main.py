from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from pymongo import MongoClient
from bson import ObjectId
import requests
from datetime import datetime, timezone
from jose import jwt
from fastapi.middleware.cors import CORSMiddleware
import os
from pathlib import Path
from dotenv import load_dotenv

# load environment variables from .env file
env_path = Path(__file__).resolve().parent.parent / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client['conference_db']

WEATHER_URL = os.getenv("WEATHER_SERVICE_URL", "http://127.0.0.1:8001")
ROOM_URL = os.getenv("ROOM_SERVICE_URL", "http://127.0.0.1:8002")
# WEATHER_URL = "http://127.0.0.1:8001"
# ROOM_URL = "http://127.0.0.1:8002"
SECRET_KEY = os.getenv("SECRET_KEY", "default_secret_key") 

class BookingRequest(BaseModel):
    room_id: str
    date: str # YYYY-MM-DD

def get_current_user(token: str):
    try:
        payload = jwt.decode(token.replace("Bearer ", ""), SECRET_KEY, algorithms=["HS256"])
        return payload 
    except:
        raise HTTPException(status_code=401, detail="Invalid Token")

def calculate_booking_price(room_id, date_str):
    # get room details
    room_res = requests.get(f"{ROOM_URL}/rooms/{room_id}")
    if room_res.status_code != 200: return None
    room_data = room_res.json()
    
    base_price = room_data['base_price']
    location_name = room_data['location_name']

    # get weather forecast
    weather_res = requests.post(f"{WEATHER_URL}/forecast", json={
        "location_name": location_name,
        "date": date_str
    })
    temp = weather_res.json()['temperature_celsius']

    # calculate surcharge
    diff = abs(temp - 21)
    surcharge_percent = 0.0
    if 2 <= diff < 5: surcharge_percent = 0.1
    elif 5 <= diff < 10: surcharge_percent = 0.2
    elif 10 <= diff < 20: surcharge_percent = 0.3
    elif diff >= 20: surcharge_percent = 0.5
    
    final_price = round(base_price * (1 + surcharge_percent), 2)
    
    return {
        "base_price": base_price,
        "temp": temp,
        "surcharge_percent": surcharge_percent * 100,
        "final_price": final_price
    }

@app.post("/preview")
def preview_booking(req: BookingRequest):
    # call calculate booking price but do not save to DB
    result = calculate_booking_price(req.room_id, req.date)
    if not result:
        raise HTTPException(404, "Room not found or Weather service error")
    return result

@app.post("/book")
def create_booking(req: BookingRequest, authorization: str = Header(None)):
    if not authorization: raise HTTPException(401, "Missing Token")
    user_info = get_current_user(authorization)
    user_id_obj = ObjectId(user_info["sub"])

    # check if room is already booked for that date
    existing_booking = db.bookings.find_one({
        "room_id": ObjectId(req.room_id),
        "booking_date": req.date,
        "status": "confirmed"
    })
    if existing_booking:
        raise HTTPException(status_code=400, detail="Room is already booked!")

    # recalculate price to prevent client-side manipulation
    calc = calculate_booking_price(req.room_id, req.date)
    if not calc: raise HTTPException(500, "Calculation Error")

    booking_doc = {
        "user_id": user_id_obj,
        "room_id": ObjectId(req.room_id),
        "booking_date": req.date,
        "status": "confirmed",
        "price_details": {
            "base_price": calc["base_price"],
            "forecasted_temp": calc["temp"],
            "additional_charge_percent": calc["surcharge_percent"],
            "final_price": calc["final_price"]
        },
        "created_at": datetime.now(timezone.utc)
    }
    
    db.bookings.insert_one(booking_doc)
    return {"status": "Success", "final_price": calc["final_price"]}

# --- UPDATE: return ID for frontend to use in deletion ---
@app.get("/my-bookings")
def get_my_bookings(authorization: str = Header(None)):
    if not authorization: raise HTTPException(401, "Missing Token")
    user_info = get_current_user(authorization)
    user_id_obj = ObjectId(user_info["sub"])

    my_bookings = []
    cursor = db.bookings.find({"user_id": user_id_obj}).sort("created_at", -1)
    
    for b in cursor:
        room = db.rooms.find_one({"_id": b["room_id"]})
        room_name = room["name"] if room else "Unknown Room"

        my_bookings.append({
            "id": str(b["_id"]),
            "room_name": room_name,
            "date": b["booking_date"],
            "status": b.get("status", "confirmed"), # default to confirmed
            "final_price": b["price_details"]["final_price"],
            "temp": b["price_details"]["forecasted_temp"]
        })
    
    return my_bookings

# --- API DELETE /bookings/{booking_id} ---
@app.delete("/bookings/{booking_id}")
def cancel_booking(booking_id: str, authorization: str = Header(None)):
    if not authorization: raise HTTPException(401, "Missing Token")
    user_info = get_current_user(authorization)
    user_id_obj = ObjectId(user_info["sub"])

    # check booking_id validity
    if not ObjectId.is_valid(booking_id):
        raise HTTPException(400, "Invalid Booking ID")

    # find the booking
    booking = db.bookings.find_one({
        "_id": ObjectId(booking_id),
        "user_id": user_id_obj
    })

    if not booking:
        raise HTTPException(404, "Booking not found or you don't have permission")

    # prevent cancelling past bookings
    today_str = datetime.now().strftime("%Y-%m-%d")
    if booking["booking_date"] < today_str:
        raise HTTPException(400, "Cannot cancel past bookings")

    # update booking status to 'cancelled'
    # update status rather than deleting
    result = db.bookings.update_one(
        {"_id": ObjectId(booking_id)},
        {"$set": {"status": "cancelled"}}
    )

    if result.modified_count == 0:
        # if no modification, it means it was already cancelled
        return {"message": "Booking is already cancelled"}

    return {"message": "Booking cancelled successfully"}