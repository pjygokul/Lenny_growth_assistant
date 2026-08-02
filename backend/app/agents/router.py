"""Agentic router: decides which skill handles the user's message.

Two-stage decision, cheapest check first:
  1. Fast keyword heuristic (no LLM call, instant, free).
  2. If the heuristic is inconclusive, fall back to an LLM classification
     call using the router prompt.

This mirrors how you'd want this to behave in production: don't burn a model
call when the intent is obvious from the wording.
"""
from __future__ import annotations

from pathlib import Path

from app.services.llm import LLMService

PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "router.txt"
ROUTER_PROMPT = PROMPT_PATH.read_text()

WRITER_KEYWORDS = [
    "ship30", "ship 30", "essay", "blog post", "write a post", "turn this into",
    "make this punchy", "content piece", "newsletter post", "linkedin post",
]
ARTIFACT_KEYWORDS = [
    "generate a doc", "generate an artifact", "create a doc", "html page",
    "landing page", "markdown file", "markdown template", "code snippet",
    "build me a", "render this as", "generate a component",
]

Skill = str  # "qa" | "writer" | "artifact"


def _keyword_route(message: str) -> Skill | None:
    text = message.lower()
    if any(kw in text for kw in ARTIFACT_KEYWORDS):
        return "artifact"
    if any(kw in text for kw in WRITER_KEYWORDS):
        return "writer"
    return None


async def route(message: str, llm: LLMService) -> Skill:
    heuristic = _keyword_route(message)
    if heuristic:
        return heuristic

    try:
        resp = await llm.complete(
            system=ROUTER_PROMPT,
            messages=[{"role": "user", "content": message}],
            max_tokens=10,
            temperature=0.0,
        )
        choice = resp.text.strip().lower()
        if choice in {"qa", "writer", "artifact"}:
            return choice
    except Exception:  # noqa: BLE001 -- routing must never crash the request
        pass

    return "qa"
