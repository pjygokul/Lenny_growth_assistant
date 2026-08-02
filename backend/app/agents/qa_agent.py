"""RAG-grounded Q&A skill."""
from __future__ import annotations

from pathlib import Path

from app.rag.retriever import format_context, retrieve
from app.services.llm import LLMResponse, LLMService

PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "qa.txt"
QA_PROMPT_TEMPLATE = PROMPT_PATH.read_text()


async def answer(question: str, history: list[dict], llm: LLMService) -> tuple[LLMResponse, list[dict]]:
    chunks = retrieve(question)
    context = format_context(chunks) if chunks else "(no relevant transcript chunks found)"
    system = QA_PROMPT_TEMPLATE.format(context=context)

    messages = [*history, {"role": "user", "content": question}]
    resp = await llm.complete(system=system, messages=messages, max_tokens=1200, temperature=0.3)
    return resp, chunks
