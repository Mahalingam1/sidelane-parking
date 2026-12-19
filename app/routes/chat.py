"""JSON chat simulator endpoints (/api/chat, /api/landmarks)."""

from __future__ import annotations

from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Landmark
from app.services.bot import handle_incoming_message
from app.services.parking import hash_phone

router = APIRouter(prefix="/api", tags=["chat"])


class ChatRequest(BaseModel):
    session_id: str = Field(default="web-demo-user", max_length=128)
    message: str | None = Field(default=None, max_length=1000)
    lat: float | None = Field(default=None, ge=-90.0, le=90.0)
    lng: float | None = Field(default=None, ge=-180.0, le=180.0)


@router.post("/chat")
def chat_endpoint(payload: ChatRequest, db: Session = Depends(get_db)) -> dict:
    """Process a web simulator message using the exact same logic as WhatsApp."""
    user_hash = hash_phone(f"web:{payload.session_id}")
    input_type = "location" if (payload.lat is not None and payload.lng is not None) else "text"

    result = handle_incoming_message(
        db,
        user_hash=user_hash,
        text=payload.message,
        lat=payload.lat,
        lng=payload.lng,
        input_type=input_type,
    )
    return {
        "reply": result.reply_text,
        "language": result.language,
        "input_type": result.input_type,
        "area": result.area,
        "suggestions": result.suggestions,
        "show_quick_replies": result.show_quick_replies,
        "session_id": payload.session_id,
    }


@router.get("/landmarks")
def list_landmarks(db: Session = Depends(get_db)) -> list[dict]:
    """Return seeded landmarks for the web chat demo location dropdown."""
    rows = db.execute(select(Landmark).order_by(Landmark.area, Landmark.name)).scalars().all()
    return [
        {
            "name": lm.name,
            "area": lm.area,
            "lat": lm.lat,
            "lng": lm.lng,
            "aliases": lm.aliases,
        }
        for lm in rows
    ]
