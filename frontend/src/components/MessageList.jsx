export function MessageList({ messages, pending }) {
  return (
    <div className="messages">
      {messages.map((m) => (
        <div key={m.id} className={`message message-${m.role}`}>
          <span className="message-role">{m.role === "user" ? "You" : "AI"}</span>
          <div className="message-content">{m.content}</div>
        </div>
      ))}
      {pending && (
        <div className="message message-assistant">
          <span className="message-role">AI</span>
          <div className="message-content typing">Thinking...</div>
        </div>
      )}
    </div>
  );
}
