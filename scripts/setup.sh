#!/usr/bin/env bash
# One-shot local setup: backend venv + deps, frontend deps.
# Does NOT start servers or run ingest — see README.md for those steps
# (ingest needs a moment and shouldn't silently run on every setup call).
#
# Usage: ./scripts/setup.sh   (run from the repo root)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "== Backend =="
cd "$ROOT/backend"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

echo "== Frontend =="
cd "$ROOT/frontend"
npm install

echo
echo "Setup complete. Next steps:"
echo "  1. cp .env.example backend/.env         (and fill in values)"
echo "  2. cp frontend/.env.example frontend/.env.local"
echo "  3. ./scripts/ingest.sh                  (build the RAG index)"
echo "  4. cd backend && source .venv/bin/activate && uvicorn app.main:app --reload --port 8000"
echo "  5. cd frontend && npm run dev"
