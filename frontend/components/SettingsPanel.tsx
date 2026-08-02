"use client";

import type { LLMProvider, SessionSummary } from "@/lib/types";

export function SettingsPanel({
  session,
  onChangeProvider,
}: {
  session: SessionSummary | null;
  onChangeProvider: (p: LLMProvider) => void;
}) {
  const provider = session?.llm_provider ?? "local";

  return (
    <div className="flex items-center gap-2 font-mono text-[11px]">
      <span className="text-muted">Engine</span>
      <div className="flex overflow-hidden rounded-full border border-line">
        {(["local", "cloud"] as LLMProvider[]).map((p) => (
          <button
            key={p}
            disabled={!session}
            onClick={() => onChangeProvider(p)}
            className={`px-3 py-1 uppercase tracking-widest transition ${
              provider === p ? "bg-accent text-studio" : "bg-panel text-muted hover:text-paper"
            } disabled:opacity-40`}
          >
            {p === "local" ? "Ollama" : "Claude"}
          </button>
        ))}
      </div>
      {session && <span className="text-muted">{session.llm_model}</span>}
    </div>
  );
}
