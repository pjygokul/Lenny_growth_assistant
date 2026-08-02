# The Lenny Growth Assistant

A full-stack, AI-powered conversational app that answers PM/growth
questions grounded strictly in *Lenny's Podcast/Newsletter* transcripts,
can turn any answer into a Ship30for30-style essay, and can generate
markdown/HTML artifacts rendered live in-app.

See also: [`PRD.md`](./PRD.md) (what & why), [`architecture.md`](./architecture.md)
(schema, endpoints, agent routing, LLM toggle in depth), [`design.md`](./design.md)
(UI/UX rationale), [`agent_logs/`](./agent_logs) (coding-agent transcripts).

## Architecture overview

```
frontend (Next.js)  ──REST──▶  backend (FastAPI)  ──▶  agents/router → qa | writer | artifact
                                      │                        │
                                      ▼                        ▼
                              database (Postgres/SQLite)   rag/retriever (TF-IDF over
                              sessions + messages           Lenny's transcripts) +
                                                             services/llm (Anthropic | Ollama)
```

- **FastAPI backend** (`backend/app`) exposes session management, a chat
  endpoint, and an LLM-provider config endpoint.
- **Router agent** picks one of three skills per message: `qa` (grounded
  Q&A), `writer` (Ship30for30 essay), `artifact` (markdown/HTML doc).
- **RAG**: `app/rag/ingest.py` builds a local TF-IDF index over Lenny's
  transcripts; `app/rag/retriever.py` serves top-k chunks to whichever
  agent needs them.
- **LLM toggle**: one `LLMService` interface, two backends — Anthropic
  Claude (cloud) or Ollama (local) — switchable per session from the UI,
  no restart required.
- **Database**: SQLAlchemy models, works with SQLite (zero-setup default)
  or Postgres (Supabase/Railway) via `DATABASE_URL`.
- **Frontend** (`frontend/`, Next.js + Tailwind): ChatGPT-style sidebar +
  chat, plus a side-by-side Artifact Viewer that renders generated
  markdown/HTML live (not as a code block).

Full detail in [`architecture.md`](./architecture.md).

## Prerequisites

- Python 3.11+
- Node.js 18+
- [Ollama](https://ollama.com/) installed locally (required for the local-LLM demo path)
- Git
- Either: nothing else (SQLite default) **or** a Postgres connection string
  (Supabase/Railway free tier both work)

## 1. Clone & configure

```bash
git clone <this-repo-url>
cd lenny-growth-assistant
cp .env.example backend/.env
cp frontend/.env.example frontend/.env.local
```

Edit `backend/.env`:
- Leave `DATABASE_URL` as the default SQLite path to run with zero setup,
  or paste in a Supabase/Railway Postgres URL.
- Leave `LLM_PROVIDER=local` for the mandatory local-Ollama demo path, or
  set it to `cloud` and fill in `ANTHROPIC_API_KEY` to use Claude.
- Leave the rest as-is unless you want different chunk sizes or a
  different Ollama model.

## 2. Backend setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Pull the local model (required for the local-LLM demo path)

```bash
ollama serve                       # in its own terminal, if not already running
ollama pull llama3.1               # or any model that runs comfortably on your laptop —
                                    # update OLLAMA_MODEL in backend/.env to match
```

### Build the knowledge base (one-time, re-run when transcripts update)

```bash
python -m app.rag.ingest
```

This clones `ChatPRD/lennys-podcast-transcripts`, chunks every transcript,
and writes a TF-IDF index to `data/`.

### Run the API

```bash
uvicorn app.main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` for interactive API docs and a quick
sanity check (try `GET /health`).

## 3. Frontend setup

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:3000`.

## 4. Using the app

1. Click **New chat**.
2. Ask a question, e.g. *"What does Lenny's podcast say about activation
   metrics for B2B products?"* → routed to the **qa** skill, answer cites
   transcript sources.
3. Ask for content, e.g. *"Turn that into a Ship30for30 style post."* →
   routed to the **writer** skill, ~1250-word bolded/bulleted essay.
4. Ask for an artifact, e.g. *"Generate a markdown one-pager summarizing
   that framework"* or *"Build me a styled HTML card of the 3 takeaways"*
   → routed to the **artifact** skill, renders live in the right-hand panel.
5. Toggle **Ollama ⇄ Claude** in the chat header at any time — it only
   affects the current session's future messages.

## Environment variables

See [`.env.example`](./.env.example) (backend) and
[`frontend/.env.example`](./frontend/.env.example) (frontend) for the full,
commented list. Nothing is committed with real values — only `.example`
templates are in the repo.

## Dependencies

- **Backend**: see `backend/requirements.txt` (FastAPI, SQLAlchemy,
  Anthropic SDK, httpx, scikit-learn, pydantic-settings).
- **Frontend**: see `frontend/package.json` (Next.js, React, Tailwind,
  react-markdown).

## Troubleshooting

| Symptom | Fix |
|---|---|
| `Could not reach Ollama...` | Run `ollama serve` in a separate terminal and confirm `ollama pull <model>` completed |
| `ANTHROPIC_API_KEY is not set` | Add it to `backend/.env`, or switch the session back to `local` |
| `No RAG index found` | Run `python -m app.rag.ingest` from `backend/` |
| CORS errors in the browser console | Confirm `CORS_ORIGINS` in `backend/.env` includes your frontend's origin |
| Empty/irrelevant Q&A answers | Re-run ingest; check `data/chunks.json` was populated |
