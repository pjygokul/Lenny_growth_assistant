"""Lightweight retrieval backend for the RAG pipeline.

We use scikit-learn's TF-IDF + cosine similarity instead of a downloaded
embedding model. This keeps the knowledge base fully offline/local (no
Hugging Face pull required) which matters for the "must run locally with
the evaluator's own keys/Ollama" requirement -- one less network dependency
that can fail during grading.

If you want higher-quality retrieval, swap this module for real embeddings
(e.g. `ollama embeddings` with a local embedding model, or OpenAI/Anthropic
embeddings) -- `retriever.py` only depends on the `search()` interface below.
"""
from __future__ import annotations

import json
import pickle
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class TfidfIndex:
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.chunks_path = self.data_dir / "chunks.json"
        self.index_path = self.data_dir / "tfidf_index.pkl"
        self._vectorizer: TfidfVectorizer | None = None
        self._matrix = None
        self._chunks: list[dict] | None = None

    def build(self, chunks: list[dict]) -> None:
        """chunks: list of {"text": str, "source": str} dicts."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        texts = [c["text"] for c in chunks]

        vectorizer = TfidfVectorizer(max_features=50_000, stop_words="english", ngram_range=(1, 2))
        matrix = vectorizer.fit_transform(texts)

        with open(self.chunks_path, "w") as f:
            json.dump(chunks, f)
        with open(self.index_path, "wb") as f:
            pickle.dump({"vectorizer": vectorizer, "matrix": matrix}, f)

        self._vectorizer, self._matrix, self._chunks = vectorizer, matrix, chunks

    def _ensure_loaded(self) -> None:
        if self._vectorizer is not None:
            return
        if not self.index_path.exists() or not self.chunks_path.exists():
            raise FileNotFoundError(
                "No RAG index found. Run `python -m app.rag.ingest` first to build "
                "the knowledge base from Lenny's Podcast transcripts."
            )
        with open(self.index_path, "rb") as f:
            payload = pickle.load(f)
        self._vectorizer, self._matrix = payload["vectorizer"], payload["matrix"]
        with open(self.chunks_path) as f:
            self._chunks = json.load(f)

    def search(self, query: str, top_k: int = 6) -> list[dict]:
        self._ensure_loaded()
        query_vec = self._vectorizer.transform([query])
        sims = cosine_similarity(query_vec, self._matrix)[0]
        top_idx = sims.argsort()[::-1][:top_k]
        results = []
        for i in top_idx:
            if sims[i] <= 0:
                continue
            chunk = dict(self._chunks[i])
            chunk["score"] = float(sims[i])
            results.append(chunk)
        return results
