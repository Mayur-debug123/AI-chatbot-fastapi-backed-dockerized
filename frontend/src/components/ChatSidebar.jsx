export function ChatSidebar({
  conversations,
  activeThreadId,
  onSelect,
  onNew,
  onDelete,
}) {
  return (
    <aside className="sidebar">
      <button type="button" className="btn btn-primary btn-block" onClick={onNew}>
        + New chat
      </button>
      <ul className="conv-list">
        {conversations.map((c) => (
          <li key={c.thread_id}>
            <button
              type="button"
              className={`conv-item ${activeThreadId === c.thread_id ? "active" : ""}`}
              onClick={() => onSelect(c.thread_id)}
            >
              <span className="conv-title">{c.title}</span>
            </button>
            <button
              type="button"
              className="conv-delete"
              title="Delete"
              onClick={(e) => {
                e.stopPropagation();
                onDelete(c.thread_id);
              }}
            >
              ×
            </button>
          </li>
        ))}
      </ul>
    </aside>
  );
}
