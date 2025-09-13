# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend import auth
from backend import face_Recog

app = FastAPI(title="Face Recognition Attendance System")

# Allow frontend JS to call backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Later restrict to your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(face_Recog.router, prefix="/face", tags=["Face Recognition"])

@app.get("/")
def root():
    return {"message": "Face Recognition Attendance System is running 🚀"}
