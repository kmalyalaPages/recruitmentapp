import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import db

async def test_resume_download():
    try:
        print("=== TESTING RESUME DOWNLOAD ===")
        
        # Get all candidates
        candidates = await db.candidates.find({}).to_list(10)
        print(f"Found {len(candidates)} candidates")
        
        for i, candidate in enumerate(candidates):
            print(f"\nCandidate {i+1}:")
            print(f"  ID: {candidate.get('_id')}")
            print(f"  Name: {candidate.get('name')}")
            print(f"  Resume URL: {candidate.get('resume_url')}")
            
            # Check if resume file exists
            resume_path = candidate.get('resume_url')
            if resume_path:
                if os.path.exists(resume_path):
                    print(f"  ✓ Resume file exists: {os.path.basename(resume_path)}")
                else:
                    print(f"  ✗ Resume file missing: {resume_path}")
            else:
                print("  ✗ No resume path found")
        
        print("\n=== TEST COMPLETE ===")
        
    except Exception as e:
        print(f"Error in test: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_resume_download())
