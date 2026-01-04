from fastapi import FastAPI
from pymongo import MongoClient
from bson import ObjectId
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

@app.get("/rooms")
def get_rooms():
    rooms = []
    # join rooms with locations to include location_name and city
    for room in db.rooms.find():
        loc = db.locations.find_one({"_id": room["location_id"]})
        
        rooms.append({
            "id": str(room["_id"]),
            "name": room["name"],
            "capacity": room["capacity"],
            "base_price": room["base_price"],
            "location_name": loc["name"] if loc else "Unknown",
            "city": loc["city"] if loc else "Unknown"
        })
    return rooms

@app.get("/rooms/{room_id}")
def get_room_detail(room_id: str):
    room = db.rooms.find_one({"_id": ObjectId(room_id)})
    if room:
        loc = db.locations.find_one({"_id": room["location_id"]})
        return {
            "id": str(room["_id"]),
            "name": room["name"],
            "base_price": room["base_price"],
            "location_name": loc["name"] if loc else "Unknown" # return location name to weather service use
        }
    return {}