import { apiRequest } from "./client";

export function sendMessage(token, threadId, message) {
  return apiRequest(
    "/chat/",
    {
      method: "POST",
      body: JSON.stringify({ thread_id: threadId, message }),
    },
    token
  );
}
