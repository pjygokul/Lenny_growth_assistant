"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export function ArtifactViewer({
  type,
  content,
  onClose,
}: {
  type: string;
  content: string;
  onClose: () => void;
}) {
  const [view, setView] = useState<"rendered" | "source">("rendered");

  const download = () => {
    const ext = type === "html" ? "html" : "md";
    const blob = new Blob([content], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `artifact.${ext}`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="flex h-full w-[42%] min-w-[380px] flex-col border-l border-line bg-studio">
      <div className="flex items-center justify-between border-b border-line px-4 py-3">
        <div className="flex items-center gap-2">
          <span className="font-mono text-[10px] uppercase tracking-widest text-accent">
            Artifact · {type}
          </span>
        </div>
        <div className="flex items-center gap-1 font-mono text-[11px]">
          <button
            onClick={() => setView("rendered")}
            className={`rounded px-2 py-1 ${view === "rendered" ? "bg-panel text-paper" : "text-muted"}`}
          >
            Preview
          </button>
          <button
            onClick={() => setView("source")}
            className={`rounded px-2 py-1 ${view === "source" ? "bg-panel text-paper" : "text-muted"}`}
          >
            Source
          </button>
          <button onClick={download} className="ml-2 rounded px-2 py-1 text-muted hover:text-accent">
            Download
          </button>
          <button onClick={onClose} className="ml-1 rounded px-2 py-1 text-muted hover:text-accent">
            ✕
          </button>
        </div>
      </div>

      <div className="flex-1 overflow-auto">
        {view === "source" ? (
          <pre className="whitespace-pre-wrap p-4 font-mono text-xs text-paper">{content}</pre>
        ) : type === "html" ? (
          <iframe
            title="artifact-preview"
            sandbox=""
            srcDoc={content}
            className="h-full w-full bg-paper"
          />
        ) : (
          <div className="prose prose-invert max-w-none p-5 prose-strong:text-accent">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{content}</ReactMarkdown>
          </div>
        )}
      </div>
    </div>
  );
}
