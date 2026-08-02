"""Ship30for30-style essay generation skill."""
from __future__ import annotations

from pathlib import Path

from app.rag.retriever import format_context, retrieve
from app.services.llm import LLMResponse, LLMService

PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "writer.txt"
WRITER_PROMPT_TEMPLATE = PROMPT_PATH.read_text()


async def write(topic: str, history: list[dict], llm: LLMService) -> tuple[LLMResponse, list[dict]]:
    chunks = retrieve(topic, top_k=8)
    context = format_context(chunks) if chunks else "(no relevant transcript chunks found)"
    system = WRITER_PROMPT_TEMPLATE.format(context=context)

    messages = [*history, {"role": "user", "content": topic}]
    resp = await llm.complete(system=system, messages=messages, max_tokens=2500, temperature=0.6)
    return resp, chunks
