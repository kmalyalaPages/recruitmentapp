import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import db

async def test_analytics():
    try:
        print("=== TESTING ANALYTICS PIPELINE ===")
        
        # First, check what candidates exist
        all_candidates = await db.candidates.find({}).to_list(100)
        print(f"Total candidates in DB: {len(all_candidates)}")
        
        # Show first few candidates
        for i, candidate in enumerate(all_candidates[:3]):
            print(f"Candidate {i+1}:")
            print(f"  Name: {candidate.get('name')}")
            print(f"  Stage: {candidate.get('stage')}")
            print(f"  Status: {candidate.get('status')}")
            print(f"  Referrer: {candidate.get('referrer')}")
            print()
        
        # Test the aggregation pipeline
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
        print(f"Aggregation results ({len(result)} groups):")
        for i, group in enumerate(result):
            print(f"Group {i+1}:")
            print(f"  Referrer ID: {group.get('_id')}")
            print(f"  Referrer Name: {group.get('referrer_name')}")
            print(f"  Candidate Names: {group.get('candidate_names')}")
            print(f"  Total Referrals: {group.get('total_referrals')}")
            print(f"  Offers Rolled Out: {group.get('offers_rolled_out')}")
            print(f"  Offers Accepted: {group.get('offers_accepted')}")
            print()
        
        print("=== TEST COMPLETE ===")
        
    except Exception as e:
        print(f"Error in test: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_analytics())
