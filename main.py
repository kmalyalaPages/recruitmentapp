from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import users, candidates, analytics

app = FastAPI()

# Allow React frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition", "Content-Length", "Content-Type"]  # Expose headers for file downloads
)

# Register routes
app.include_router(users.router)
app.include_router(candidates.router)
app.include_router(analytics.router)

@app.get("/")
def root():
    return {"message": "Recruitment Tool API running"}
