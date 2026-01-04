from pymongo import MongoClient
from datetime import datetime
import os
from dotenv import load_dotenv
from bson import ObjectId

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI") 
client = MongoClient(MONGO_URI)
db = client['conference_db']

def init_data():
    # delete existing data
    db.locations.drop()
    db.rooms.drop()
    db.bookings.drop()
    db.users.drop()

    # create locations with fixed ObjectId for easy reference
    locations = [
        { "_id": ObjectId("653000000000000000000001"), "name": "London Tech Hub", "city": "London", "created_at": datetime(2025, 12, 1, 8, 0, 0) },
        { "_id": ObjectId("653000000000000000000002"), "name": "Manchester Northern Quarter", "city": "Manchester", "created_at": datetime(2025, 12, 2, 9, 0, 0) },
        { "_id": ObjectId("653000000000000000000003"), "name": "Birmingham Bullring Office", "city": "Birmingham", "created_at": datetime(2025, 12, 3, 10, 0, 0) },
        { "_id": ObjectId("653000000000000000000004"), "name": "Leeds City Center", "city": "Leeds", "created_at": datetime(2025, 12, 4, 11, 0, 0) },
        { "_id": ObjectId("653000000000000000000005"), "name": "Glasgow Innovation Park", "city": "Glasgow", "created_at": datetime(2025, 12, 5, 8, 30, 0) },
        { "_id": ObjectId("653000000000000000000006"), "name": "Liverpool Dockside", "city": "Liverpool", "created_at": datetime(2025, 12, 6, 9, 15, 0) },
        { "_id": ObjectId("653000000000000000000007"), "name": "Edinburgh Old Town", "city": "Edinburgh", "created_at": datetime(2025, 12, 7, 10, 45, 0) },
        { "_id": ObjectId("653000000000000000000008"), "name": "Bristol Harbourside", "city": "Bristol", "created_at": datetime(2025, 12, 8, 13, 0, 0) },
        { "_id": ObjectId("653000000000000000000009"), "name": "Newcastle Quayside", "city": "Newcastle", "created_at": datetime(2025, 12, 9, 14, 30, 0) },
        { "_id": ObjectId("653000000000000000000010"), "name": "Sheffield Digital Campus", "city": "Sheffield", "created_at": datetime(2025, 12, 10, 15, 0, 0) }
    ]
    db.locations.insert_many(locations)
    print(">>> successfully inserted locations data!")

    # create rooms with reference to locations
    rooms = [
        { "location_id": ObjectId("653000000000000000000001"), "name": "London Meeting A", "capacity": 10, "base_price": 50, "created_at": datetime(2025, 12, 11, 8, 0, 0) },
        { "location_id": ObjectId("653000000000000000000001"), "name": "London Hall B", "capacity": 100, "base_price": 300, "created_at": datetime(2025, 12, 11, 8, 5, 0) },
        { "location_id": ObjectId("653000000000000000000001"), "name": "London Pod C", "capacity": 5, "base_price": 25, "created_at": datetime(2025, 12, 11, 8, 10, 0) },
        { "location_id": ObjectId("653000000000000000000001"), "name": "London Conf D", "capacity": 20, "base_price": 80, "created_at": datetime(2025, 12, 11, 8, 15, 0) },

        { "location_id": ObjectId("653000000000000000000002"), "name": "MCR Studio 1", "capacity": 20, "base_price": 60, "created_at": datetime(2025, 12, 12, 9, 0, 0) },
        { "location_id": ObjectId("653000000000000000000002"), "name": "MCR Studio 2", "capacity": 50, "base_price": 150, "created_at": datetime(2025, 12, 12, 9, 5, 0) },
        { "location_id": ObjectId("653000000000000000000002"), "name": "MCR Phone Booth", "capacity": 5, "base_price": 20, "created_at": datetime(2025, 12, 12, 9, 10, 0) },

        { "location_id": ObjectId("653000000000000000000003"), "name": "Birmingham Suite A", "capacity": 150, "base_price": 400, "created_at": datetime(2025, 12, 13, 10, 0, 0) },
        { "location_id": ObjectId("653000000000000000000003"), "name": "Birmingham Suite B", "capacity": 50, "base_price": 140, "created_at": datetime(2025, 12, 13, 10, 5, 0) },
        { "location_id": ObjectId("653000000000000000000003"), "name": "Birmingham Focus", "capacity": 5, "base_price": 15, "created_at": datetime(2025, 12, 13, 10, 10, 0) },
        { "location_id": ObjectId("653000000000000000000003"), "name": "Birmingham Team", "capacity": 10, "base_price": 40, "created_at": datetime(2025, 12, 13, 10, 15, 0) },
        { "location_id": ObjectId("653000000000000000000003"), "name": "Birmingham Conf", "capacity": 20, "base_price": 70, "created_at": datetime(2025, 12, 13, 10, 20, 0) },

        { "location_id": ObjectId("653000000000000000000004"), "name": "Leeds Room 101", "capacity": 10, "base_price": 45, "created_at": datetime(2025, 12, 14, 11, 0, 0) },
        { "location_id": ObjectId("653000000000000000000004"), "name": "Leeds Room 102", "capacity": 100, "base_price": 250, "created_at": datetime(2025, 12, 14, 11, 5, 0) },
        { "location_id": ObjectId("653000000000000000000004"), "name": "Leeds Room 103", "capacity": 20, "base_price": 65, "created_at": datetime(2025, 12, 14, 11, 10, 0) },

        { "location_id": ObjectId("653000000000000000000005"), "name": "Glasgow Alpha", "capacity": 50, "base_price": 130, "created_at": datetime(2025, 12, 15, 8, 30, 0) },
        { "location_id": ObjectId("653000000000000000000005"), "name": "Glasgow Beta", "capacity": 50, "base_price": 130, "created_at": datetime(2025, 12, 15, 8, 35, 0) },
        { "location_id": ObjectId("653000000000000000000005"), "name": "Glasgow Gamma", "capacity": 150, "base_price": 350, "created_at": datetime(2025, 12, 15, 8, 40, 0) },
        { "location_id": ObjectId("653000000000000000000005"), "name": "Glasgow Delta", "capacity": 5, "base_price": 18, "created_at": datetime(2025, 12, 15, 8, 45, 0) },

        { "location_id": ObjectId("653000000000000000000006"), "name": "Liverpool Training", "capacity": 20, "base_price": 55, "created_at": datetime(2025, 12, 16, 9, 15, 0) },
        { "location_id": ObjectId("653000000000000000000006"), "name": "Liverpool Board", "capacity": 10, "base_price": 50, "created_at": datetime(2025, 12, 16, 9, 20, 0) },
        { "location_id": ObjectId("653000000000000000000006"), "name": "Liverpool Event", "capacity": 100, "base_price": 280, "created_at": datetime(2025, 12, 16, 9, 25, 0) },

        { "location_id": ObjectId("653000000000000000000007"), "name": "Edi Castle View", "capacity": 5, "base_price": 30, "created_at": datetime(2025, 12, 17, 10, 45, 0) },
        { "location_id": ObjectId("653000000000000000000007"), "name": "Edi Highland", "capacity": 20, "base_price": 90, "created_at": datetime(2025, 12, 17, 10, 50, 0) },
        { "location_id": ObjectId("653000000000000000000007"), "name": "Edi Royal", "capacity": 50, "base_price": 180, "created_at": datetime(2025, 12, 17, 10, 55, 0) },
        { "location_id": ObjectId("653000000000000000000007"), "name": "Edi Piper", "capacity": 10, "base_price": 60, "created_at": datetime(2025, 12, 17, 11, 0, 0) },
        { "location_id": ObjectId("653000000000000000000007"), "name": "Edi Thistle", "capacity": 5, "base_price": 30, "created_at": datetime(2025, 12, 17, 11, 5, 0) },

        { "location_id": ObjectId("653000000000000000000008"), "name": "Bristol West", "capacity": 100, "base_price": 260, "created_at": datetime(2025, 12, 18, 13, 0, 0) },
        { "location_id": ObjectId("653000000000000000000008"), "name": "Bristol East", "capacity": 50, "base_price": 120, "created_at": datetime(2025, 12, 18, 13, 5, 0) },
        { "location_id": ObjectId("653000000000000000000008"), "name": "Bristol South", "capacity": 20, "base_price": 50, "created_at": datetime(2025, 12, 18, 13, 10, 0) },
        { "location_id": ObjectId("653000000000000000000008"), "name": "Bristol North", "capacity": 5, "base_price": 20, "created_at": datetime(2025, 12, 18, 13, 15, 0) },

        { "location_id": ObjectId("653000000000000000000009"), "name": "Newcastle Bridge", "capacity": 150, "base_price": 320, "created_at": datetime(2025, 12, 19, 14, 30, 0) },
        { "location_id": ObjectId("653000000000000000000009"), "name": "Newcastle Tyne", "capacity": 10, "base_price": 40, "created_at": datetime(2025, 12, 19, 14, 35, 0) },
        { "location_id": ObjectId("653000000000000000000009"), "name": "Newcastle Gate", "capacity": 20, "base_price": 60, "created_at": datetime(2025, 12, 19, 14, 40, 0) },

        { "location_id": ObjectId("653000000000000000000010"), "name": "Sheffield Steel 1", "capacity": 50, "base_price": 110, "created_at": datetime(2025, 12, 20, 15, 0, 0) },
        { "location_id": ObjectId("653000000000000000000010"), "name": "Sheffield Steel 2", "capacity": 50, "base_price": 110, "created_at": datetime(2025, 12, 20, 15, 5, 0) },
        { "location_id": ObjectId("653000000000000000000010"), "name": "Sheffield Steel 3", "capacity": 20, "base_price": 50, "created_at": datetime(2025, 12, 20, 15, 10, 0) },
        { "location_id": ObjectId("653000000000000000000010"), "name": "Sheffield Private", "capacity": 5, "base_price": 15, "created_at": datetime(2025, 12, 20, 15, 15, 0) }
    ]
    db.rooms.insert_many(rooms)
    print(">>> successfully inserted rooms data!")

if __name__ == "__main__":
    init_data()