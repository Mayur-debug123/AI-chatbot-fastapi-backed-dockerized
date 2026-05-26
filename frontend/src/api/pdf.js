const API_BASE = import.meta.env.VITE_API_URL || "/api";

export async function uploadPdf(token, threadId, file) {
  const form = new FormData();
  form.append("thread_id", threadId);
  form.append("file", file);

  const res = await fetch(`${API_BASE}/pdf/upload`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
    body: form,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Upload failed");
  }
  return res.json();
}

export async function listDocuments(token, threadId) {
  const res = await fetch(`${API_BASE}/pdf/${threadId}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) throw new Error("Failed to load documents");
  return res.json();
}
