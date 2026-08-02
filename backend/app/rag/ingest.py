"""One-off ingestion job for the knowledge base.

Clones (or updates) the Lenny's Podcast transcripts repo, chunks every
transcript, and builds a local TF-IDF search index under `data/`.

Run it with:
    python -m app.rag.ingest

Re-run any time the transcripts repo updates.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from app.config import settings
from app.rag.splitter import chunk_text
from app.services.embeddings import TfidfIndex

REPO_DIRNAME = "lennys-podcast-transcripts"
TEXT_EXTENSIONS = {".md", ".mdx", ".txt"}


def _clone_or_update_repo(dest: Path) -> Path:
    repo_path = dest / REPO_DIRNAME
    if repo_path.exists():
        print(f"[ingest] repo already present at {repo_path}, pulling latest...")
        subprocess.run(["git", "-C", str(repo_path), "pull", "--ff-only"], check=False)
    else:
        print(f"[ingest] cloning {settings.transcripts_repo_url} -> {repo_path}")
        subprocess.run(
            ["git", "clone", "--depth", "1", settings.transcripts_repo_url, str(repo_path)],
            check=True,
        )
    return repo_path


def _load_transcripts(repo_path: Path) -> list[tuple[str, str]]:
    """Returns list of (source_name, raw_text)."""
    docs = []
    for path in repo_path.rglob("*"):
        if path.is_file() and path.suffix.lower() in TEXT_EXTENSIONS:
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except Exception as e:  # noqa: BLE001
                print(f"[ingest] skipping {path}: {e}")
                continue
            if text.strip():
                docs.append((path.relative_to(repo_path).as_posix(), text))
    return docs


def main() -> None:
    data_dir = Path(settings.data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)

    repo_path = _clone_or_update_repo(data_dir)
    docs = _load_transcripts(repo_path)
    print(f"[ingest] loaded {len(docs)} transcript files")

    all_chunks: list[dict] = []
    for source, text in docs:
        for chunk in chunk_text(text, settings.chunk_size, settings.chunk_overlap):
            all_chunks.append({"text": chunk, "source": source})

    print(f"[ingest] built {len(all_chunks)} chunks, indexing with TF-IDF...")
    index = TfidfIndex(str(data_dir))
    index.build(all_chunks)
    print(f"[ingest] done. Index written to {data_dir}/tfidf_index.pkl")


if __name__ == "__main__":
    sys.exit(main() or 0)
