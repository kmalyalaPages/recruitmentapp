from fastapi import APIRouter, Form, UploadFile, File, HTTPException, Request
from fastapi.responses import FileResponse
from database import db, serialize_doc
from bson import ObjectId
from datetime import datetime, timezone
import shutil
import os

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Debug endpoint to test what data is being received
@router.post("/candidates/debug")
async def debug_candidate_data(
    name: str = Form(None),
    email: str = Form(None),
    phone: str = Form(None),
    referrer_id: str = Form(None),
    referrer_name: str = Form(None),
    referrer_email: str = Form(None),
    resume: UploadFile = File(None)
):
    return {
        "received_data": {
            "name": name,
            "email": email,
            "phone": phone,
            "referrer_id": referrer_id,
            "referrer_name": referrer_name,
            "referrer_email": referrer_email,
            "resume_filename": resume.filename if resume else None,
            "resume_content_type": resume.content_type if resume else None
        }
    }

# Simple test endpoint to verify multipart form data handling
@router.post("/candidates/test")
async def test_candidate_upload():
    return {"message": "Test endpoint working"}

# Temporary endpoint that only requires the fields your frontend is sending
@router.post("/candidates/minimal")
async def create_candidate_minimal(request: Request):
    try:
        form = await request.form()
        
        # Extract the fields your frontend is actually sending
        name = form.get('name')
        referrer_name = form.get('referrer_name') 
        resume = form.get('resume')
        
        print("=== MINIMAL ENDPOINT ===")
        print(f"Name: {name}")
        print(f"Referrer Name: {referrer_name}")
        print(f"Resume: {resume.filename if resume and hasattr(resume, 'filename') else 'None'}")
        
        # Validate what we have
        if not name:
            raise HTTPException(status_code=422, detail="Name is required")
        if not referrer_name:
            raise HTTPException(status_code=422, detail="Referrer name is required")
        if not resume or not hasattr(resume, 'filename'):
            raise HTTPException(status_code=422, detail="Resume file is required")

        # Save the uploaded file
        file_path = os.path.join(UPLOAD_DIR, resume.filename)
        with open(file_path, "wb") as buffer:
            content = await resume.read()
            buffer.write(content)

        # Create candidate document with placeholder values
        candidate = {
            "name": str(name),
            "email": "placeholder@example.com",  # Placeholder
            "phone": "000-000-0000",             # Placeholder
            "resume_url": file_path,
            "stage": "tech_screening",  # Changed from "sourcing" to "tech_screening"
            "status": "pending",
            "referrer": {
                "id": "temp_id",                 # Placeholder
                "name": str(referrer_name),
                "email": "placeholder@example.com"  # Placeholder
            }
        }

        # Save to MongoDB
        result = await db.candidates.insert_one(candidate)
        print(f"Candidate saved to DB with ID: {result.inserted_id}")
        
        return {
            "id": str(result.inserted_id), 
            "message": "Candidate created successfully (with placeholder data)",
            "note": "Some fields used placeholder values - update your frontend to send all required fields"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in minimal endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
async def create_candidate_working(request: Request):
    try:
        form = await request.form()
        
        # Log ALL form fields to see actual field names
        print("=== ALL FORM FIELDS ===")
        for key, value in form.items():
            if hasattr(value, 'filename'):
                print(f"  {key}: [FILE] {value.filename}")
            else:
                print(f"  {key}: {value}")
        print("=======================")
        
        # Try multiple possible field names
        name = form.get('name') or form.get('candidateName') or form.get('candidate_name')
        email = form.get('email') or form.get('candidateEmail') or form.get('candidate_email')
        phone = form.get('phone') or form.get('candidatePhone') or form.get('candidate_phone')
        referrer_id = form.get('referrer_id') or form.get('referrerId') or form.get('referrer_id')
        referrer_name = form.get('referrer_name') or form.get('referrerName') or form.get('referrer_name')
        referrer_email = form.get('referrer_email') or form.get('referrerEmail') or form.get('referrer_email')
        resume = form.get('resume') or form.get('file') or form.get('resumeFile')
        
        print("=== EXTRACTED VALUES ===")
        print(f"Name: {name}")
        print(f"Email: {email}")
        print(f"Phone: {phone}")
        print(f"Referrer ID: {referrer_id}")
        print(f"Referrer Name: {referrer_name}")
        print(f"Referrer Email: {referrer_email}")
        print(f"Resume filename: {resume.filename if resume and hasattr(resume, 'filename') else 'None'}")
        print("========================")
        
        # Validate required fields
        if not name or not email or not phone:
            raise HTTPException(status_code=422, detail=f"Name ({name}), email ({email}), and phone ({phone}) are required")
        
        if not referrer_id or not referrer_name or not referrer_email:
            raise HTTPException(status_code=422, detail=f"Referrer information is required - ID: {referrer_id}, Name: {referrer_name}, Email: {referrer_email}")
        
        if not resume or not hasattr(resume, 'filename') or not resume.filename:
            raise HTTPException(status_code=422, detail="Resume file is required")

        # Save the uploaded file
        file_path = os.path.join(UPLOAD_DIR, resume.filename)
        with open(file_path, "wb") as buffer:
            content = await resume.read()
            buffer.write(content)

        # Create candidate document
        candidate = {
            "name": str(name),
            "email": str(email),
            "phone": str(phone),
            "resume_url": file_path,
            "stage": "sourcing",
            "status": "pending",
            "referrer": {
                "id": str(referrer_id),
                "name": str(referrer_name),
                "email": str(referrer_email)
            }
        }

        # Save to MongoDB
        result = await db.candidates.insert_one(candidate)
        print(f"Candidate saved to DB with ID: {result.inserted_id}")
        
        return {
            "id": str(result.inserted_id), 
            "message": "Candidate created successfully",
            "candidate": candidate
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in working endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.post("/candidates")
async def create_candidate(request: Request):
    try:
        form = await request.form()
        
        # Extract form data with flexible field names
        name = form.get('name') or form.get('candidateName')
        email = form.get('email') or form.get('candidateEmail')
        phone = form.get('phone') or form.get('candidatePhone')
        referrer_id = form.get('referrer_id') or form.get('referrerId') or form.get('referrer_id')
        referrer_name = form.get('referrer_name') or form.get('referrerName')
        referrer_email = form.get('referrer_email') or form.get('referrerEmail')
        resume = form.get('resume') or form.get('file')
        
        # Use reasonable defaults for missing fields
        if not email:
            email = "update@required.com"
        if not phone:
            phone = "000-000-0000"
        if not referrer_id:
            referrer_id = f"ref_{name}_{referrer_name}".replace(" ", "_")
        if not referrer_email:
            referrer_email = "update@required.com"
            
        # Validate essential fields
        if not name:
            raise HTTPException(status_code=422, detail="Name is required")
        if not referrer_name:
            raise HTTPException(status_code=422, detail="Referrer name is required")
        if not resume or not hasattr(resume, 'filename'):
            raise HTTPException(status_code=422, detail="Resume file is required")

        # Save the uploaded file
        file_path = os.path.join(UPLOAD_DIR, resume.filename)
        with open(file_path, "wb") as buffer:
            content = await resume.read()
            buffer.write(content)

        # Create candidate document
        candidate = {
            "name": str(name),
            "email": str(email),
            "phone": str(phone),
            "resume_url": file_path,
            "stage": "tech_screening",
            "status": "pending",
            "referrer": {
                "id": str(referrer_id),
                "name": str(referrer_name),
                "email": str(referrer_email)
            }
        }

        # Save to MongoDB
        result = await db.candidates.insert_one(candidate)
        
        return {
            "id": str(result.inserted_id), 
            "message": "Candidate created successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.patch("/candidates/{candidate_id}/stage")
async def update_stage(candidate_id: str, stage: str, status: str = "pending"):
    try:
        print(f"=== UPDATING CANDIDATE STAGE ===")
        print(f"Candidate ID: {candidate_id}")
        print(f"New Stage: {stage}")
        print(f"New Status: {status}")
        
        result = await db.candidates.update_one(
            {"_id": ObjectId(candidate_id)},
            {"$set": {"stage": stage, "status": status}}
        )
        
        print(f"Update result - Modified count: {result.modified_count}")
        print("================================")
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Candidate not found or no changes made")
            
        return {"message": "Stage updated successfully"}
    except Exception as e:
        print(f"Error updating candidate stage: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error updating stage: {str(e)}")

@router.patch("/candidates/{candidate_id}/interviewer")
async def update_interviewer(candidate_id: str, request: Request):
    try:
        # Get the request body
        body = await request.json()
        
        # Extract interviewer information
        interviewer_name = body.get('interviewer_name') or body.get('interviewerName')
        interviewer_email = body.get('interviewer_email') or body.get('interviewerEmail')
        interview_date = body.get('interview_date') or body.get('interviewDate')
        interview_time = body.get('interview_time') or body.get('interviewTime')
        interview_type = body.get('interview_type') or body.get('interviewType', 'technical')
        notes = body.get('notes', '')
        
        # Validate required fields
        if not interviewer_name:
            raise HTTPException(status_code=422, detail="Interviewer name is required")
        if not interviewer_email:
            raise HTTPException(status_code=422, detail="Interviewer email is required")
        
        # Create interviewer document
        interviewer_data = {
            "name": str(interviewer_name),
            "email": str(interviewer_email),
            "interview_date": str(interview_date) if interview_date else None,
            "interview_time": str(interview_time) if interview_time else None,
            "interview_type": str(interview_type),
            "notes": str(notes),
            "assigned_at": datetime.now(timezone.utc).isoformat()
        }
        
        # Update the candidate with interviewer information
        result = await db.candidates.update_one(
            {"_id": ObjectId(candidate_id)},
            {"$set": {"interviewer": interviewer_data}}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Candidate not found or no changes made")
        
        return {
            "message": "Interviewer assigned successfully",
            "interviewer": interviewer_data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error assigning interviewer: {str(e)}")

@router.get("/candidates/{candidate_id}/interviewer")
async def get_interviewer(candidate_id: str):
    try:
        # Find the candidate in the database
        candidate = await db.candidates.find_one({"_id": ObjectId(candidate_id)})
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")
        
        # Get interviewer information
        interviewer = candidate.get('interviewer')
        if not interviewer:
            raise HTTPException(status_code=404, detail="No interviewer assigned to this candidate")
        
        return {
            "interviewer": interviewer,
            "candidate_name": candidate.get('name'),
            "candidate_stage": candidate.get('stage')
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting interviewer: {str(e)}")

# Endpoint to move a candidate from sourcing to tech_screening
@router.post("/candidates/{candidate_id}/move-to-tech-screening")
async def move_to_tech_screening(candidate_id: str):
    try:
        result = await db.candidates.update_one(
            {"_id": ObjectId(candidate_id)},
            {"$set": {"stage": "tech_screening", "status": "pending"}}
        )
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Candidate not found")
        return {"message": "Candidate moved to tech screening"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

# Endpoint to get available stages
@router.get("/candidates/stages")
async def get_available_stages():
    return {
        "stages": [
            "sourcing",
            "tech_screening", 
            "hr_interview",
            "final_interview",
            "offer_rollout",
            "hired",
            "rejected"
        ]
    }

@router.get("/candidates")
async def list_candidates(stage: str = None):
    try:
        print(f"=== LISTING CANDIDATES ===")
        print(f"Requested stage: {stage}")
        
        if stage:
            # Filter by specific stage
            query = {"stage": stage}
        else:
            # Return all candidates if no stage specified
            query = {}
            
        candidates = await db.candidates.find(query).to_list(100)
        print(f"Found {len(candidates)} candidates for query: {query}")
        
        # Log first candidate for debugging
        if candidates:
            print(f"First candidate: {candidates[0]}")
        
        serialized_candidates = [serialize_doc(c) for c in candidates]
        print(f"Returning {len(serialized_candidates)} candidates")
        print("==========================")
        
        return serialized_candidates
    except Exception as e:
        print(f"Error listing candidates: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error listing candidates: {str(e)}")

# Debug endpoint to see all candidates regardless of stage
@router.get("/candidates/all")
async def list_all_candidates():
    try:
        candidates = await db.candidates.find({}).to_list(100)
        print(f"=== ALL CANDIDATES DEBUG ===")
        print(f"Total candidates in DB: {len(candidates)}")
        for i, candidate in enumerate(candidates):
            print(f"  {i+1}. {candidate.get('name')} - Stage: {candidate.get('stage')} - Status: {candidate.get('status')}")
        print("============================")
        return [serialize_doc(c) for c in candidates]
    except Exception as e:
        print(f"Error listing all candidates: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

# Endpoint to get candidates by specific stages
@router.get("/candidates/by-stage/{stage}")
async def get_candidates_by_stage(stage: str):
    try:
        print(f"Getting candidates for stage: {stage}")
        candidates = await db.candidates.find({"stage": stage}).to_list(100)
        print(f"Found {len(candidates)} candidates in stage '{stage}'")
        return [serialize_doc(c) for c in candidates]
    except Exception as e:
        print(f"Error getting candidates by stage: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

# Endpoint to download resume
@router.get("/candidates/{candidate_id}/resume")
async def download_resume(candidate_id: str):
    try:
        # Find the candidate in the database
        candidate = await db.candidates.find_one({"_id": ObjectId(candidate_id)})
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")
        
        # Get the resume file path
        resume_url = candidate.get('resume_url')
        if not resume_url or not os.path.exists(resume_url):
            raise HTTPException(status_code=404, detail="Resume file not found")
        
        # Get file info
        filename = os.path.basename(resume_url)
        file_size = os.path.getsize(resume_url)
        
        # Determine the correct media type based on file extension
        file_extension = filename.lower().split('.')[-1]
        media_type_map = {
            'pdf': 'application/pdf',
            'doc': 'application/msword',
            'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'txt': 'text/plain',
            'rtf': 'application/rtf'
        }
        media_type = media_type_map.get(file_extension, 'application/octet-stream')
        
        # Return the file with proper headers
        response = FileResponse(
            path=resume_url,
            filename=filename,
            media_type=media_type,
        )
        
        response.headers["Content-Disposition"] = f"attachment; filename=\"{filename}\""
        response.headers["Content-Type"] = media_type
        response.headers["Content-Length"] = str(file_size)
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error downloading resume: {str(e)}")
