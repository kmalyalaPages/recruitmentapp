from fastapi import APIRouter, HTTPException
from database import db

router = APIRouter()

@router.get("/analytics/referrals")
async def referral_analytics():
    try:
        # Get all candidates and run aggregation pipeline
        pipeline = [
            {
                "$group": {
                    "_id": "$referrer.id",
                    "referrer_name": {"$first": "$referrer.name"},
                    "candidate_names": {"$push": "$name"},
                    "candidates": {
                        "$push": {
                            "name": "$name",
                            "stage": "$stage",
                            "status": "$status"
                        }
                    },
                    "total_referrals": {"$sum": 1},
                    "offers_rolled_out": {
                        "$sum": {
                            "$cond": [{"$eq": ["$stage", "offer_rollout"]}, 1, 0]
                        }
                    },
                    "offers_accepted": {
                        "$sum": {
                            "$cond": [{"$eq": ["$status", "offer_accepted"]}, 1, 0]
                        }
                    }
                }
            }
        ]
        
        result = await db.candidates.aggregate(pipeline).to_list(100)
        
        # If no results, return empty array
        if not result:
            result = []
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analytics error: {str(e)}")
