from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session as DBSession

from app.config import settings
from app.database.db import get_db
from app.database.models import ChatMessage, ChatSession

router = APIRouter(prefix="/sessions", tags=["sessions"])


class SessionOut(BaseModel):
    id: str
    title: str
    llm_provider: str
    llm_model: str

    class Config:
        from_attributes = True


class MessageOut(BaseModel):
    id: str
    role: str
    content: str
    skill: str | None
    artifact_type: str | None
    artifact_content: str | None

    class Config:
        from_attributes = True


@router.post("", response_model=SessionOut)
def create_session(db: DBSession = Depends(get_db)) -> ChatSession:
    """Equivalent of ChatGPT's 'New Chat' button."""
    session = ChatSession(llm_provider=settings.llm_provider, llm_model=_default_model())
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("", response_model=list[SessionOut])
def list_sessions(db: DBSession = Depends(get_db)) -> list[ChatSession]:
    return db.query(ChatSession).order_by(ChatSession.created_at.desc()).all()


@router.get("/{session_id}/messages", response_model=list[MessageOut])
def get_messages(session_id: str, db: DBSession = Depends(get_db)) -> list[ChatMessage]:
    session = db.get(ChatSession, session_id)
    if not session:
        raise HTTPException(404, "Session not found")
    return session.messages


@router.delete("/{session_id}")
def delete_session(session_id: str, db: DBSession = Depends(get_db)) -> dict:
    session = db.get(ChatSession, session_id)
    if not session:
        raise HTTPException(404, "Session not found")
    db.delete(session)
    db.commit()
    return {"deleted": session_id}


def _default_model() -> str:
    return settings.anthropic_model if settings.llm_provider == "cloud" else settings.ollama_model
