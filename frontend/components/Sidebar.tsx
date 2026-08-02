"use client";

import type { SessionSummary } from "@/lib/types";

export function Sidebar({
  sessions,
  activeSessionId,
  onNewChat,
  onOpenSession,
  onDeleteSession,
}: {
  sessions: SessionSummary[];
  activeSessionId: string | null;
  onNewChat: () => void;
  onOpenSession: (id: string) => void;
  onDeleteSession: (id: string) => void;
}) {
  return (
    <aside className="flex h-full w-64 shrink-0 flex-col border-r border-line bg-panel">
      <div className="flex items-center gap-2 px-4 py-5">
        <TrendGlyph />
        <div>
          <p className="font-display text-sm tracking-wide text-paper">Lenny Growth</p>
          <p className="font-mono text-[10px] uppercase tracking-widest text-muted">Assistant</p>
        </div>
      </div>

      <div className="px-3">
        <button
          onClick={onNewChat}
          className="w-full rounded-md border border-accentDim/60 bg-accent/10 px-3 py-2 text-left font-body text-sm text-accent transition hover:bg-accent/20"
        >
          + New chat
        </button>
      </div>

      <nav className="mt-4 flex-1 space-y-1 overflow-y-auto px-3 pb-4">
        {sessions.length === 0 && (
          <p className="px-2 py-4 font-body text-xs text-muted">No conversations yet.</p>
        )}
        {sessions.map((s) => (
          <div
            key={s.id}
            className={`group flex items-center justify-between rounded-md px-2 py-2 text-sm transition ${
              s.id === activeSessionId ? "bg-studio text-paper" : "text-muted hover:bg-studio/60 hover:text-paper"
            }`}
          >
            <button onClick={() => onOpenSession(s.id)} className="flex-1 truncate text-left font-body">
              {s.title || "New chat"}
            </button>
            <button
              onClick={() => onDeleteSession(s.id)}
              className="ml-2 hidden font-mono text-xs text-muted hover:text-accent group-hover:block"
              aria-label="Delete session"
            >
              ✕
            </button>
          </div>
        ))}
      </nav>
    </aside>
  );
}

/** Signature mark: a small ascending sparkline — the one recurring visual motif of the app. */
function TrendGlyph() {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
      <path
        d="M2 18L8 11L13 15L22 4"
        stroke="#8FD14F"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="22" cy="4" r="2" fill="#8FD14F" />
    </svg>
  );
}
