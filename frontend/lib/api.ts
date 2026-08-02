import type { ChatResponse, GlobalConfig, LLMProvider, Message, SessionSummary } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

async function handle<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(body.detail || `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  createSession: (): Promise<SessionSummary> =>
    fetch(`${API_BASE}/sessions`, { method: "POST" }).then((r) => handle(r)),

  listSessions: (): Promise<SessionSummary[]> =>
    fetch(`${API_BASE}/sessions`).then((r) => handle(r)),

  getMessages: (sessionId: string): Promise<Message[]> =>
    fetch(`${API_BASE}/sessions/${sessionId}/messages`).then((r) => handle(r)),

  deleteSession: (sessionId: string): Promise<void> =>
    fetch(`${API_BASE}/sessions/${sessionId}`, { method: "DELETE" }).then((r) => handle(r)),

  sendMessage: (sessionId: string, message: string): Promise<ChatResponse> =>
    fetch(`${API_BASE}/chat/${sessionId}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    }).then((r) => handle(r)),

  getConfig: (): Promise<GlobalConfig> => fetch(`${API_BASE}/config`).then((r) => handle(r)),

  setSessionProvider: (
    sessionId: string,
    provider: LLMProvider,
    model?: string
  ): Promise<{ session_id: string; llm_provider: LLMProvider; llm_model: string }> =>
    fetch(`${API_BASE}/config/sessions/${sessionId}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ llm_provider: provider, llm_model: model }),
    }).then((r) => handle(r)),
};
