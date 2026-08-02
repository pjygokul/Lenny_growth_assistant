"use client";

import { useCallback, useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { LLMProvider, Message, SessionSummary } from "@/lib/types";

export function useChat() {
  const [sessions, setSessions] = useState<SessionSummary[]>([]);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [pendingArtifact, setPendingArtifact] = useState<{ type: string; content: string } | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const activeSession = sessions.find((s) => s.id === activeSessionId) || null;

  const refreshSessions = useCallback(async () => {
    const list = await api.listSessions();
    setSessions(list);
    return list;
  }, []);

  const newChat = useCallback(async () => {
    const session = await api.createSession();
    setSessions((prev) => [session, ...prev]);
    setActiveSessionId(session.id);
    setMessages([]);
    setPendingArtifact(null);
  }, []);

  const openSession = useCallback(async (id: string) => {
    setActiveSessionId(id);
    setPendingArtifact(null);
    const msgs = await api.getMessages(id);
    setMessages(msgs);
    const lastArtifact = [...msgs].reverse().find((m) => m.artifact_content);
    if (lastArtifact) {
      setPendingArtifact({ type: lastArtifact.artifact_type!, content: lastArtifact.artifact_content! });
    }
  }, []);

  const removeSession = useCallback(
    async (id: string) => {
      await api.deleteSession(id);
      setSessions((prev) => prev.filter((s) => s.id !== id));
      if (activeSessionId === id) {
        setActiveSessionId(null);
        setMessages([]);
        setPendingArtifact(null);
      }
    },
    [activeSessionId]
  );

  const send = useCallback(
    async (text: string) => {
      if (!activeSessionId) return;
      setError(null);
      const optimisticUser: Message = {
        id: `tmp-${Date.now()}`,
        role: "user",
        content: text,
        skill: null,
        artifact_type: null,
        artifact_content: null,
      };
      setMessages((prev) => [...prev, optimisticUser]);
      setLoading(true);
      try {
        const res = await api.sendMessage(activeSessionId, text);
        setMessages((prev) => [
          ...prev,
          {
            id: res.message_id,
            role: "assistant",
            content: res.reply,
            skill: res.skill,
            artifact_type: res.artifact_type,
            artifact_content: res.artifact_content,
          },
        ]);
        if (res.artifact_content) {
          setPendingArtifact({ type: res.artifact_type as string, content: res.artifact_content });
        }
        setSessions((prev) =>
          prev.map((s) => (s.id === activeSessionId ? { ...s, llm_provider: res.llm_provider } : s))
        );
      } catch (e) {
        setError(e instanceof Error ? e.message : "Something went wrong");
      } finally {
        setLoading(false);
      }
    },
    [activeSessionId]
  );

  const setProvider = useCallback(
    async (provider: LLMProvider) => {
      if (!activeSessionId) return;
      const res = await api.setSessionProvider(activeSessionId, provider);
      setSessions((prev) =>
        prev.map((s) => (s.id === activeSessionId ? { ...s, llm_provider: res.llm_provider, llm_model: res.llm_model } : s))
      );
    },
    [activeSessionId]
  );

  useEffect(() => {
    refreshSessions();
  }, [refreshSessions]);

  const clearArtifact = useCallback(() => setPendingArtifact(null), []);

  return {
    sessions,
    activeSession,
    activeSessionId,
    messages,
    pendingArtifact,
    loading,
    error,
    newChat,
    openSession,
    removeSession,
    send,
    setProvider,
    clearArtifact,
  };
}
