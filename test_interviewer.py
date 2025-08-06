import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import db

async def test_interviewer_functionality():
    try:
        print("=== TESTING INTERVIEWER FUNCTIONALITY ===")
        
        # Get a candidate to test with
        candidates = await db.candidates.find({}).to_list(1)
        if not candidates:
            print("No candidates found in database")
            return
            
        candidate = candidates[0]
        candidate_id = str(candidate['_id'])
        print(f"Testing with candidate: {candidate.get('name')} (ID: {candidate_id})")
        
        # Check current candidate structure
        print(f"\nCurrent candidate structure:")
        for key, value in candidate.items():
            if key != '_id':
                print(f"  {key}: {value}")
        
        print("\n=== TEST COMPLETE ===")
        
    except Exception as e:
        print(f"Error in test: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_interviewer_functionality())
