# PRD — The Lenny Growth Assistant

**Status:** Draft → Implemented (v1)
**Owner:** Applicant, Agentic AI Engineer Intern take-home
**Date:** August 2026

## 1. Problem

Lenny's Podcast/Newsletter contains hundreds of hours of concentrated PM and
growth expertise, but it's locked in long-form transcripts. A practitioner
who wants a specific, grounded answer — or wants to turn an insight into a
piece of content — has to scrub through episodes manually. There's no way to
query the corpus directly, and no fast path from "insight" to "publishable
essay" or "shareable artifact."

## 2. Goal

Ship a conversational web app that:
1. Lets a user ask PM/growth questions and get answers **strictly grounded**
   in Lenny's transcripts (no hallucinated advice).
2. Can reformat any answer/topic into a **Ship30for30-style essay** on
   request.
3. Can generate **standalone artifacts** (markdown docs, HTML/CSS snippets)
   and render them live in-app, next to the chat — not just as raw text.
4. Works with a **swappable LLM backend** — cloud (Anthropic) or local
   (Ollama) — chosen per session, so it's runnable entirely offline for
   grading/demo purposes.
5. Behaves like a real product: multiple named sessions ("New Chat"),
   persistent history, sane error handling.

## 3. Non-goals (v1)

- Multi-user auth / accounts — single-user local tool for this assignment.
- Streaming token-by-token responses (kept as a clearly-marked future
  improvement; see architecture.md).
- Fine-tuning or training anything — pure prompting + retrieval.
- Perfect retrieval quality — TF-IDF is a deliberate, explainable v1 choice
  over a downloaded embedding model (see architecture.md §RAG).

## 4. Users & core jobs-to-be-done

| User | Job |
|---|---|
| PM/growth practitioner | "What does Lenny's guest X say about activation metrics?" |
| Content creator / PM building a personal brand | "Turn what I just learned about onboarding into a Ship30for30 post." |
| Same user, prepping a doc | "Generate me a one-pager summarizing this framework as markdown / a styled HTML card." |

## 5. Functional requirements → design decisions

| Requirement (from brief) | Decision |
|---|---|
| FastAPI backend | `backend/app/main.py`, routers under `app/api/` |
| New-chat session handling, like ChatGPT | `POST /sessions` creates a row; frontend "New chat" button calls it; each session has isolated message history |
| Persistent Postgres storage | SQLAlchemy models (`ChatSession`, `ChatMessage`); `DATABASE_URL` env var — defaults to SQLite for zero-setup local runs, swap to a Supabase/Railway Postgres URL with no code change |
| Cloud + local LLM toggle | `app/services/llm.py` — one `LLMService` class, two backends (Anthropic SDK / Ollama HTTP API), selectable globally via `.env` and per-session via `PUT /config/sessions/{id}` |
| Knowledge base from Lenny's transcripts repo | `app/rag/ingest.py` clones the repo, chunks every transcript, builds a local TF-IDF index |
| Grounded Q&A skill | `app/agents/qa_agent.py` — retrieves top-k chunks, injects as context, prompt hard-constrains the model to only use that context |
| Ship30for30 skill | `app/agents/writer_agent.py` — dedicated prompt encoding hook/format/length/voice rules distilled from the Ship30for30 guide |
| Artifact generation + in-app viewer | `app/agents/artifact_agent.py` emits a `<artifact type="markdown\|html">` wrapper the API parses out; frontend `ArtifactViewer.tsx` renders it live (sandboxed iframe for HTML, rendered markdown otherwise), side-by-side with chat |
| Agent decides which skill to use | `app/agents/router.py` — cheap keyword heuristic first, LLM classification fallback, recorded per-message as `skill` in the DB for auditability |

## 6. Success criteria

- A fresh clone + `.env` + `ollama pull llama3.1` + `docker`/local Postgres
  (or SQLite default) gets an evaluator to a working chat in under 10
  minutes, per the README.
- Switching a session from local → cloud (or back) requires no restart.
- Q&A answers cite which transcript file they drew from.
- A "write a ship30 style post about X" request reliably returns bolded,
  bulleted, ~1250-word output with a hook and a closing takeaway.
- An "generate an artifact" request renders visually, not as a code block.

## 7. Risks & mitigations

- **Ollama not installed/running** → `LLMService` raises a clear, actionable
  `LLMError` surfaced to the UI instead of a stack trace.
- **Transcripts repo restructures** → `ingest.py` walks the repo generically
  for `.md/.mdx/.txt` files rather than hardcoding paths.
- **Thin/irrelevant retrieval** → prompts explicitly instruct the model to
  say "the transcripts don't cover this" rather than fill gaps with
  outside knowledge.
