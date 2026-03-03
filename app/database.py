from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.getenv("MONGO_URL")

client = AsyncIOMotorClient(MONGO_URL)
database = client["it_inventory_db"]

users_collection = database["users"]
equipment_collection = database["equipment"]
#await equipment_collection.create_index("serial_number", unique=True)