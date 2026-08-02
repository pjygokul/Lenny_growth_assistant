"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import { MessageBubble } from "./MessageBubble";
import { SettingsPanel } from "./SettingsPanel";
import type { LLMProvider, Message, SessionSummary } from "@/lib/types";

export function ChatWindow({
  session,
  messages,
  loading,
  error,
  onSend,
  onChangeProvider,
}: {
  session: SessionSummary | null;
  messages: Message[];
  loading: boolean;
  error: string | null;
  onSend: (text: string) => void;
  onChangeProvider: (p: LLMProvider) => void;
}) {
  const [draft, setDraft] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const submit = (e: FormEvent) => {
    e.preventDefault();
    if (!draft.trim() || !session) return;
    onSend(draft.trim());
    setDraft("");
  };

  return (
    <div className="flex h-full flex-1 flex-col bg-studio">
      <header className="flex items-center justify-between border-b border-line px-6 py-3">
        <h1 className="font-display text-base text-paper">
          {session ? session.title || "New chat" : "Select or start a chat"}
        </h1>
        <SettingsPanel session={session} onChangeProvider={onChangeProvider} />
      </header>

      <div className="flex-1 overflow-y-auto px-6 py-6">
        {!session && (
          <EmptyState />
        )}
        {session && messages.length === 0 && !loading && (
          <p className="font-body text-sm text-muted">
            Ask a product/growth question, request a Ship30for30-style essay, or ask for a generated artifact
            (markdown doc or HTML component).
          </p>
        )}
        <div className="space-y-5">
          {messages.map((m) => (
            <MessageBubble key={m.id} message={m} />
          ))}
          {loading && (
            <p className="font-mono text-xs text-muted">thinking…</p>
          )}
        </div>
        <div ref={bottomRef} />
      </div>

      {error && (
        <div className="mx-6 mb-2 rounded border border-red-800 bg-red-950/40 px-3 py-2 font-mono text-xs text-red-300">
          {error}
        </div>
      )}

      <form onSubmit={submit} className="border-t border-line px-6 py-4">
        <div className="flex items-end gap-2 rounded-lg border border-line bg-panel px-3 py-2">
          <textarea
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                submit(e as unknown as FormEvent);
              }
            }}
            placeholder={session ? "Ask about growth, request an essay, or generate an artifact…" : "Start a new chat to begin"}
            disabled={!session}
            rows={1}
            className="max-h-40 flex-1 resize-none bg-transparent font-body text-sm text-paper outline-none placeholder:text-muted"
          />
          <button
            type="submit"
            disabled={!session || !draft.trim() || loading}
            className="rounded-md bg-accent px-3 py-1.5 font-mono text-xs uppercase tracking-wide text-studio disabled:opacity-30"
          >
            Send
          </button>
        </div>
      </form>
    </div>
  );
}

function EmptyState() {
  return (
    <div className="flex h-full flex-col items-center justify-center text-center">
      <p className="font-display text-2xl text-paper">The Lenny Growth Assistant</p>
      <p className="mt-2 max-w-md font-body text-sm text-muted">
        Grounded strictly in Lenny&apos;s Podcast &amp; Newsletter transcripts. Start a new chat to ask a
        question, generate a Ship30for30-style essay, or produce a rendered artifact.
      </p>
    </div>
  );
}
