from pydantic import BaseModel
from typing import Optional

class Referrer(BaseModel):
    id: str
    name: str
    email: str

class Candidate(BaseModel):
    name: str
    email: str
    phone: str
    resume_url: str
    stage: str = "sourcing"
    status: str = "pending"
    referrer: Referrer

class User(BaseModel):
    name: str
    role: str  # hr, tech_screener, referrer, etc.
    email: str
    teams_id: Optional[str] = None
