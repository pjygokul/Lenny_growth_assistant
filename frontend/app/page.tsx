"use client";

import { ArtifactViewer } from "@/components/ArtifactViewer";
import { ChatWindow } from "@/components/ChatWindow";
import { Sidebar } from "@/components/Sidebar";
import { useChat } from "@/hooks/useChat";

export default function Home() {
  const {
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
  } = useChat();

  return (
    <main className="flex h-screen w-screen overflow-hidden bg-studio">
      <Sidebar
        sessions={sessions}
        activeSessionId={activeSessionId}
        onNewChat={newChat}
        onOpenSession={openSession}
        onDeleteSession={removeSession}
      />
      <ChatWindow
        session={activeSession}
        messages={messages}
        loading={loading}
        error={error}
        onSend={send}
        onChangeProvider={setProvider}
      />
      {pendingArtifact && (
        <ArtifactViewer
          type={pendingArtifact.type}
          content={pendingArtifact.content}
          onClose={clearArtifact}
        />
      )}
    </main>
  );
}
