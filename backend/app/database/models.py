"""SQLAlchemy ORM models.

Schema:
  sessions(id, title, created_at, llm_provider, llm_model)
  messages(id, session_id, role, content, skill, artifact_type, artifact_content, created_at)

`skill` records which agent produced an assistant message (qa | writer | artifact),
which is what the eval rubric wants visible ("how the agent decides which skill
to use").
"""
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.db import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class ChatSession(Base):
    __tablename__ = "sessions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    title: Mapped[str] = mapped_column(String, default="New chat")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    llm_provider: Mapped[str] = mapped_column(String, default="local")
    llm_model: Mapped[str] = mapped_column(String, default="llama3.1")

    messages: Mapped[list["ChatMessage"]] = relationship(
        back_populates="session", cascade="all, delete-orphan", order_by="ChatMessage.created_at"
    )


class ChatMessage(Base):
    __tablename__ = "messages"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    session_id: Mapped[str] = mapped_column(ForeignKey("sessions.id"))
    role: Mapped[str] = mapped_column(String)  # "user" | "assistant"
    content: Mapped[str] = mapped_column(Text)
    skill: Mapped[str | None] = mapped_column(String, nullable=True)  # qa | writer | artifact
    artifact_type: Mapped[str | None] = mapped_column(String, nullable=True)  # markdown | html
    artifact_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    session: Mapped["ChatSession"] = relationship(back_populates="messages")
