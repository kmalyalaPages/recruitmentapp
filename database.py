from motor.motor_asyncio import AsyncIOMotorClient
import os

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
client = AsyncIOMotorClient(MONGO_URL)
db = client["recruitment_db"]

def serialize_doc(doc):
    """Convert MongoDB document to JSON serializable format"""
    doc["_id"] = str(doc["_id"])
    return doc
