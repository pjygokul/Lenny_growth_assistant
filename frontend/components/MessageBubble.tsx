"use client";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { Message } from "@/lib/types";

const SKILL_LABEL: Record<string, string> = {
  qa: "Q&A · grounded in transcripts",
  writer: "Ship30for30 essay",
  artifact: "Artifact generated",
};

export function MessageBubble({ message }: { message: Message }) {
  const isUser = message.role === "user";
  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div className={`max-w-[75%] ${isUser ? "order-2" : "order-1"}`}>
        {!isUser && message.skill && (
          <p className="mb-1 font-mono text-[10px] uppercase tracking-widest text-accent">
            {SKILL_LABEL[message.skill] ?? message.skill}
          </p>
        )}
        <div
          className={`rounded-lg px-4 py-3 font-body text-sm leading-relaxed ${
            isUser ? "bg-accent text-studio" : "bg-panel text-paper border border-line"
          }`}
        >
          <div className="prose prose-invert prose-sm max-w-none prose-p:my-2 prose-strong:text-accent">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content}</ReactMarkdown>
          </div>
        </div>
      </div>
    </div>
  );
}
