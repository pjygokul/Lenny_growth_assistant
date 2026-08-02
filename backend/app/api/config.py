from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session as DBSession

from app.database.db import get_db
from app.database.models import ChatSession

router = APIRouter(prefix="/config", tags=["config"])


class GlobalConfigOut(BaseModel):
    llm_provider: str
    anthropic_model: str
    ollama_model: str
    ollama_host: str
    has_anthropic_key: bool


class SessionConfigIn(BaseModel):
    llm_provider: str  # "cloud" | "local"
    llm_model: str | None = None


@router.get("", response_model=GlobalConfigOut)
def get_config() -> GlobalConfigOut:
    from app.config import settings

    return GlobalConfigOut(
        llm_provider=settings.llm_provider,
        anthropic_model=settings.anthropic_model,
        ollama_model=settings.ollama_model,
        ollama_host=settings.ollama_host,
        has_anthropic_key=bool(settings.anthropic_api_key),
    )


@router.put("/sessions/{session_id}")
def set_session_provider(
    session_id: str, body: SessionConfigIn, db: DBSession = Depends(get_db)
) -> dict:
    """Per-session LLM toggle -- lets a user flip a single conversation between
    cloud and local without restarting the server or affecting other sessions."""
    if body.llm_provider not in {"cloud", "local"}:
        raise HTTPException(400, "llm_provider must be 'cloud' or 'local'")

    session = db.get(ChatSession, session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    from app.config import settings

    session.llm_provider = body.llm_provider
    session.llm_model = body.llm_model or (
        settings.anthropic_model if body.llm_provider == "cloud" else settings.ollama_model
    )
    db.commit()
    return {"session_id": session_id, "llm_provider": session.llm_provider, "llm_model": session.llm_model}
