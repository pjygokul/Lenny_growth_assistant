# Design — The Lenny Growth Assistant

## 1. Brief, restated

A working tool for a PM/growth practitioner, not a marketing page. The job
is: ask a grounded question, request an essay, or generate an artifact —
and see the result clearly, fast, without the interface getting in the way.
It should feel like a focused research/writing instrument, not a generic
chatbot skin.

## 2. Direction

Most AI tool UIs converge on one of two looks: warm cream + terracotta
("Claude clone"), or dark mode with a single neon accent used everywhere.
Neither says anything about *this* product. The brief is specifically about
**growth** — a domain whose native visual language is the trend line: charts
going up and to the right, sparklines, deltas. That's the one idea worth
building the identity around, used sparingly rather than plastered
everywhere.

### Token system

**Color**
| Token | Hex | Use |
|---|---|---|
| `studio` | `#12140F` | App background — near-black, warm not blue, like a dim studio/editing room |
| `panel` | `#1B1E16` | Sidebar, message bubbles, composer |
| `paper` | `#F4F2EA` | Primary text |
| `muted` | `#8B9080` | Secondary text, timestamps, placeholders |
| `accent` | `#8FD14F` | Growth green — the trend-line color, used only for the signature mark, the active engine toggle, skill badges, and primary actions |
| `accentDim` | `#4F6B34` | Borders/hover states derived from accent, kept low-contrast |
| `line` | `#2A2E22` | Hairline borders/dividers |

**Type**
- Display: **Fraunces** (serif, used only for the app title and session
  headers) — gives the "editorial notebook" feel without going full
  broadsheet-pastiche.
- Body: **Inter** — neutral, legible at chat-bubble sizes.
- Mono: **IBM Plex Mono** — used deliberately for anything data-like:
  skill badges, the engine toggle, timestamps, source labels. This is the
  detail that reads as "growth tool" rather than "chat demo": data gets a
  different typographic register than prose.

**Layout**
```
┌─ Sidebar (256px) ─┬──────── Chat (flex) ─────────┬─ Artifact (42%, conditional) ─┐
│ ↗ mark + wordmark  │ header: title · engine toggle │ header: type · preview/src   │
│ + New chat         │ message stream                │ rendered iframe / markdown   │
│ session list       │ composer                      │                              │
└────────────────────┴────────────────────────────────┴──────────────────────────────┘
```
Three panes, collapsing to two when there's no artifact. No fourth "settings"
panel — the one setting that matters (which engine is answering) lives right
in the chat header where the answer appears, not buried in a modal.

**Signature element**
A single ascending sparkline (`Sidebar.tsx`'s `TrendGlyph`) next to the
wordmark — a rising line ending in a dot, in accent green. It's the one
place geometry gets decorative; everywhere else is quiet and functional.
This is deliberately *not* a numbered-steps motif (01/02/03) — the app's
content isn't a sequence, so that pattern would be decoration without
meaning, per the anti-template guidance.

## 3. Interaction principles

- **Skill transparency.** Every assistant reply is labeled with which skill
  produced it ("Q&A · grounded in transcripts", "Ship30for30 essay",
  "Artifact generated"), in mono caps, small and out of the way. The user
  should never wonder why they got an essay when they asked a question —
  and if the router got it wrong, that's now visibly debuggable.
- **Artifacts render, they don't dump code.** When a message contains an
  artifact, the artifact pane opens automatically with a **Preview** tab
  rendering the real markdown/HTML, and a **Source** tab for the raw text.
  HTML renders in a sandboxed iframe with scripts disabled — model output
  is treated as untrusted content, not executable code, by default.
- **The engine toggle is a visible, physical control** (a two-state pill:
  Ollama / Claude), not a settings-page checkbox, because switching
  providers mid-task is a first-class use case for this assignment
  (local for offline grading, cloud to compare quality).
- **Errors speak in the interface's voice.** LLM failures (Ollama not
  running, missing API key) surface as a plain-language inline banner
  ("Could not reach Ollama at http://localhost:11434 — is `ollama serve`
  running?") rather than a stack trace or silent failure.
- **Empty states direct, they don't just apologize.** A fresh session shows
  the three things you can do (ask, request an essay, generate an
  artifact) instead of a blank box.

## 4. Copy voice

Plain, second-person, no filler ("Ask about growth, request an essay, or
generate an artifact…" not "How can I assist you today?"). Button labels
name the action, not the mechanism ("New chat", "Send", "Download") —
matching the guidance to name things by what people control, not how the
system is built.

## 5. Accessibility / quality floor

- All interactive elements are real `<button>`/`<textarea>` elements with
  visible focus states from Tailwind defaults — not `<div onClick>`.
- Color contrast: `paper` on `studio`/`panel` and `accent` on `studio` both
  meet WCAG AA for body text.
- Responsive down to a single-column layout is the natural next step once
  there's a mobile target in scope; v1 targets desktop/laptop use, which
  matches how this tool is actually used (research + writing, not on a
  phone).
