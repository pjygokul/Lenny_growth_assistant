from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session as DBSession

from app.agents import artifact_agent, qa_agent, router as router_agent, writer_agent
from app.database.db import get_db
from app.database.models import ChatMessage, ChatSession
from app.services.llm import LLMError, get_llm_service

router = APIRouter(prefix="/chat", tags=["chat"])

HISTORY_WINDOW = 12  # last N messages fed back in as context


class ChatIn(BaseModel):
    message: str


class ChatOut(BaseModel):
    message_id: str
    skill: str
    reply: str
    artifact_type: str | None = None
    artifact_content: str | None = None
    llm_provider: str
    llm_model: str
    sources: list[str] = []


@router.post("/{session_id}", response_model=ChatOut)
async def send_message(session_id: str, body: ChatIn, db: DBSession = Depends(get_db)) -> ChatOut:
    session = db.get(ChatSession, session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    if not body.message.strip():
        raise HTTPException(400, "message cannot be empty")

    # Persist the user turn first.
    user_msg = ChatMessage(session_id=session_id, role="user", content=body.message)
    db.add(user_msg)
    db.commit()

    history = _build_history(session)
    llm = get_llm_service(provider=session.llm_provider, model=session.llm_model)

    try:
        skill = await router_agent.route(body.message, llm)

        if skill == "writer":
            resp, chunks = await writer_agent.write(body.message, history, llm)
            reply, artifact_type, artifact_content = resp.text, None, None
        elif skill == "artifact":
            result = await artifact_agent.generate(body.message, history, llm)
            reply, artifact_type, artifact_content = (
                result.chat_reply,
                result.artifact_type,
                result.artifact_content,
            )
            chunks = []
        else:  # qa
            resp, chunks = await qa_agent.answer(body.message, history, llm)
            reply, artifact_type, artifact_content = resp.text, None, None

    except LLMError as e:
        raise HTTPException(502, str(e)) from e

    assistant_msg = ChatMessage(
        session_id=session_id,
        role="assistant",
        content=reply,
        skill=skill,
        artifact_type=artifact_type,
        artifact_content=artifact_content,
    )
    db.add(assistant_msg)

    # Auto-title new sessions off the first user message.
    if session.title == "New chat":
        session.title = body.message[:60]

    db.commit()
    db.refresh(assistant_msg)

    return ChatOut(
        message_id=assistant_msg.id,
        skill=skill,
        reply=reply,
        artifact_type=artifact_type,
        artifact_content=artifact_content,
        llm_provider=llm.provider,
        llm_model=llm.model,
        sources=sorted({c["source"] for c in chunks}) if chunks else [],
    )


def _build_history(session: ChatSession) -> list[dict]:
    recent = session.messages[-HISTORY_WINDOW:]
    return [{"role": m.role, "content": m.content} for m in recent]
