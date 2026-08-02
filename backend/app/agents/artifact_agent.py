"""Artifact generation skill.

Produces a markdown or HTML artifact and parses out the <artifact type="...">
wrapper so the API can hand the frontend a clean (type, content) pair for the
Artifact Viewer, alongside a short natural-language chat reply.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from app.rag.retriever import format_context, retrieve
from app.services.llm import LLMService

PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "artifact.txt"
ARTIFACT_PROMPT_TEMPLATE = PROMPT_PATH.read_text()

ARTIFACT_RE = re.compile(r'<artifact type="(markdown|html)">(.*?)</artifact>', re.DOTALL)


@dataclass
class ArtifactResult:
    chat_reply: str
    artifact_type: str | None
    artifact_content: str | None


async def generate(request: str, history: list[dict], llm: LLMService) -> ArtifactResult:
    chunks = retrieve(request, top_k=6)
    context = format_context(chunks) if chunks else "(no relevant transcript chunks found)"
    system = ARTIFACT_PROMPT_TEMPLATE.format(context=context)

    messages = [*history, {"role": "user", "content": request}]
    resp = await llm.complete(system=system, messages=messages, max_tokens=2500, temperature=0.5)

    match = ARTIFACT_RE.search(resp.text)
    if not match:
        # Model didn't follow the wrapper format -- fall back to showing it as
        # plain chat text rather than silently failing.
        return ArtifactResult(chat_reply=resp.text, artifact_type=None, artifact_content=None)

    artifact_type, artifact_content = match.group(1), match.group(2).strip()
    return ArtifactResult(
        chat_reply=f"Here's your {artifact_type.upper()} artifact — opened in the viewer alongside this chat.",
        artifact_type=artifact_type,
        artifact_content=artifact_content,
    )
