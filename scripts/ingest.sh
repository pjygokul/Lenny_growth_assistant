#!/usr/bin/env bash
# Convenience wrapper for backend/app/rag/ingest.py — builds/refreshes the
# TF-IDF knowledge base from Lenny's Podcast transcripts.
#
# Usage: ./scripts/ingest.sh   (run from the repo root)
set -euo pipefail
cd "$(dirname "$0")/../backend"
python -m app.rag.ingest
