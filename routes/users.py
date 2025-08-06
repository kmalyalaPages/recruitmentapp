from fastapi import APIRouter
from database import db, serialize_doc
from models import User

router = APIRouter()

@router.post("/users")
async def create_user(user: User):
    result = await db.users.insert_one(user.dict())
    return {"id": str(result.inserted_id)}

@router.get("/users/referrers")
async def get_referrers():
    referrers = await db.users.find({"role": "referrer"}).to_list(100)
    return [serialize_doc(r) for r in referrers]
