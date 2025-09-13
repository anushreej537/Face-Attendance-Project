# backend/auth.py
from fastapi import APIRouter
import uuid
from datetime import datetime, timedelta

router = APIRouter()

# In-memory storage for short links
# Format: {token: {"user_id": str, "expires_at": datetime}}
short_links = {}

# Token expiry duration (in minutes)
TOKEN_EXPIRY_MINUTES = 5

@router.get("/generate/{user_id}")
def generate_link(user_id: str):
    token = str(uuid.uuid4())[:8]  # short token
    expires_at = datetime.now() + timedelta(minutes=TOKEN_EXPIRY_MINUTES)
    
    short_links[token] = {
        "user_id": user_id,
        "expires_at": expires_at
    }
    
    link = f"http://localhost:8000/frontend/index.html?token={token}"
    return {"link": link}

def validate_token(token: str):
    """Check if token exists and is not expired"""
    data = short_links.get(token)
    if not data:
        return None  # token does not exist

    if datetime.now() > data["expires_at"]:
        # Token expired, remove it
        del short_links[token]
        return None

    return data["user_id"]
