import { apiRequest } from "./client";

export function createConversation(token, title = "New Chat") {
  return apiRequest(
    "/conversations/",
    { method: "POST", body: JSON.stringify({ title }) },
    token
  );
}

export function listConversations(token) {
  return apiRequest("/conversations/", {}, token);
}

export function getMessages(token, threadId) {
  return apiRequest(`/conversations/${threadId}/messages`, {}, token);
}

export function updateConversationTitle(token, threadId, title) {
  return apiRequest(
    `/conversations/${threadId}`,
    { method: "PATCH", body: JSON.stringify({ title }) },
    token
  );
}

export function deleteConversation(token, threadId) {
  return apiRequest(`/conversations/${threadId}`, { method: "DELETE" }, token);
}
