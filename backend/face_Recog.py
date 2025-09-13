# backend/face_Recog.py
from fastapi import APIRouter, UploadFile, File
import os
import cv2
import numpy as np
from datetime import date
from insightface.app import FaceAnalysis
from dotenv import load_dotenv

from backend.auth import validate_token
from backend.models import Attendance, SessionLocal

# Load environment variables
load_dotenv()

# -----------------------------
# Initialize Pinecone (new SDK)
# -----------------------------
from pinecone import Pinecone, ServerlessSpec

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_ENV = os.getenv("PINECONE_ENV")  # optional
INDEX_NAME = "facerecog"
print(PINECONE_API_KEY,11111111)
# Create Pinecone client
pc = Pinecone(api_key=PINECONE_API_KEY, environment=PINECONE_ENV)

# Create index if it doesn't exist
if INDEX_NAME not in pc.list_indexes().names():
    pc.create_index(
        name=INDEX_NAME,
        dimension=512,  # replace with your embedding dimension
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-west-2")  # adjust region if needed
    )

# Connect to the index
index = pc.Index(INDEX_NAME)

# -----------------------------
# Initialize InsightFace
# -----------------------------
face_app = FaceAnalysis()
face_app.prepare(ctx_id=-1)  # CPU

# -----------------------------
# FastAPI router
# -----------------------------
router = APIRouter()


def get_embedding_from_file(file: UploadFile) -> np.ndarray:
    """Load image file and return face embedding"""
    file.file.seek(0)
    image_bytes = file.file.read()
    np_arr = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    faces = face_app.get(image)
    if not faces:
        return None
    return faces[0].embedding


@router.post("/register/{user_id}")
async def register_user(user_id: str, file: UploadFile = File(...)):
    embedding = get_embedding_from_file(file)
    if embedding is None:
        return {"status": "error", "message": "No face detected."}

    metadata = {"user_id": user_id}
    index.upsert(vectors=[(user_id, embedding.tolist(), metadata)])
    return {"status": "success", "message": f"User {user_id} registered."}


@router.post("/verify/{token}")
async def verify_face(token: str, file: UploadFile = File(...)):
    # Validate token
    user_id = validate_token(token)
    if not user_id:
        return {"status": "error", "message": "Invalid or expired link."}

    embedding = get_embedding_from_file(file)
    if embedding is None:
        return {"status": "error", "message": "No face detected."}

    # Query Pinecone
    result = index.query(vector=embedding.tolist(), top_k=1, include_metadata=True)
    if result['matches']:
        top_match = result['matches'][0]
        if top_match['id'] == user_id and top_match['score'] > 0.8:  # similarity threshold
            # Mark attendance safely in SQLite
            db = SessionLocal()
            try:
                today = date.today()
                exists = db.query(Attendance).filter(
                    Attendance.user_id == user_id,
                    Attendance.attendance_date == today
                ).first()
                if exists:
                    return {"status": "success", "message": "Attendance already marked today ✅"}

                new_attendance = Attendance(user_id=user_id)
                db.add(new_attendance)
                db.commit()
                return {"status": "success", "message": "Attendance marked ✅"}
            finally:
                db.close()

    return {"status": "error", "message": "Face does not match."}
