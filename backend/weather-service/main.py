from fastapi import FastAPI
from pydantic import BaseModel
import random

app = FastAPI()

class WeatherRequest(BaseModel):
    location_name: str 
    date: str

@app.get("/")
def read_root():
    # check service status
    return {"service": "Weather Service", "status": "Active"}

@app.post("/forecast")
def get_forecast(req: WeatherRequest):
    # nomalize city name (title case) for easier comparison
    city_input = req.location_name.strip().title()

    # config base temperatures for major UK cities
    uk_cities_base_temp = {
        "London": 15,
        "Manchester": 13,
        "Birmingham": 14,
        "Edinburgh": 10,
        "Glasgow": 11,
        "Liverpool": 13,
        "Bristol": 14
    }

    # if city_input in uk_cities_base_temp, get base temp, else 12
    base_temp = uk_cities_base_temp.get(city_input, 12)

    # simulate temperature with some random variation
    temp = base_temp + random.randint(-3, 5)

    # randomly choose weather condition
    conditions = ["Rainy", "Cloudy", "Drizzle", "Partly Cloudy", "Sunny", "Windy"]
    weather_desc = random.choice(conditions)

    return {
        "location_name": city_input,
        "date": req.date,
        "temperature_celsius": temp,
        "condition": weather_desc,
        "region": "United Kingdom"
    }