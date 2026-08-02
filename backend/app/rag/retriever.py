"""Thin retrieval interface used by agents.

Keeping this separate from `services/embeddings.py` means agents never touch
TF-IDF/pickle details directly -- swap the index implementation without
touching agent code.
"""
from __future__ import annotations

from app.config import settings
from app.services.embeddings import TfidfIndex

_index: TfidfIndex | None = None


def _get_index() -> TfidfIndex:
    global _index
    if _index is None:
        _index = TfidfIndex(settings.data_dir)
    return _index


def retrieve(query: str, top_k: int | None = None) -> list[dict]:
    """Returns [{"text", "source", "score"}, ...] sorted by relevance desc."""
    return _get_index().search(query, top_k=top_k or settings.top_k)


def format_context(chunks: list[dict]) -> str:
    parts = []
    for i, c in enumerate(chunks, start=1):
        parts.append(f"[{i}] (source: {c['source']})\n{c['text']}")
    return "\n\n---\n\n".join(parts)
