import { useEffect } from "react";
import { useAuthStore } from "../store/authStore";
import { useChatStore } from "../store/chatStore";
import { ChatSidebar } from "../components/ChatSidebar";
import { MessageList } from "../components/MessageList";
import { ChatInput } from "../components/ChatInput";
import { PdfUpload } from "../components/PdfUpload";

export function ChatPage() {
  const user = useAuthStore((s) => s.user);
  const logout = useAuthStore((s) => s.logout);

  const conversations = useChatStore((s) => s.conversations);
  const activeThreadId = useChatStore((s) => s.activeThreadId);
  const messages = useChatStore((s) => s.messages);
  const documents = useChatStore((s) => s.documents);
  const sending = useChatStore((s) => s.sending);
  const error = useChatStore((s) => s.error);

  const loadConversations = useChatStore((s) => s.loadConversations);
  const setActiveThread = useChatStore((s) => s.setActiveThread);
  const loadThread = useChatStore((s) => s.loadThread);
  const newChat = useChatStore((s) => s.newChat);
  const sendChatMessage = useChatStore((s) => s.sendChatMessage);
  const deleteChat = useChatStore((s) => s.deleteChat);
  const uploadDocument = useChatStore((s) => s.uploadDocument);
  const resetChat = useChatStore((s) => s.resetChat);

  useEffect(() => {
    loadConversations().catch((e) => useChatStore.getState().setError(e));
    return () => resetChat();
  }, [loadConversations, resetChat]);

  useEffect(() => {
    if (activeThreadId) {
      loadThread(activeThreadId).catch((e) => useChatStore.getState().setError(e));
    }
  }, [activeThreadId, loadThread]);

  return (
    <div className="app-layout">
      <header className="header">
        <span className="brand">MMB AI</span>
        <span className="user-badge">{user?.username}</span>
        <button type="button" className="btn btn-ghost" onClick={logout}>
          Logout
        </button>
      </header>
      <div className="main">
        <ChatSidebar
          conversations={conversations}
          activeThreadId={activeThreadId}
          onSelect={setActiveThread}
          onNew={newChat}
          onDelete={deleteChat}
        />
        <section className="chat-area">
          {error && <p className="error banner">{error}</p>}
          {!activeThreadId ? (
            <div className="empty-state">
              <p>Select a chat or create a new one.</p>
            </div>
          ) : (
            <>
              <PdfUpload
                documents={documents}
                onUpload={uploadDocument}
                disabled={sending}
              />
              <MessageList messages={messages} pending={sending} />
              <ChatInput onSend={sendChatMessage} disabled={sending} />
            </>
          )}
        </section>
      </div>
    </div>
  );
}
