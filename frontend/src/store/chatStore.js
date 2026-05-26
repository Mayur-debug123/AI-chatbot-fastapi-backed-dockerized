import { create } from "zustand";
import {
  createConversation,
  listConversations,
  getMessages,
  deleteConversation,
} from "../api/conversations";
import { sendMessage } from "../api/chat";
import { uploadPdf, listDocuments } from "../api/pdf";
import { useAuthStore } from "./authStore";

export const useChatStore = create((set, get) => ({
  conversations: [],
  activeThreadId: null,
  messages: [],
  documents: [],
  sending: false,
  error: "",

  setError: (error) => set({ error: String(error) }),

  loadConversations: async () => {
    const token = useAuthStore.getState().token;
    if (!token) return;

    const list = await listConversations(token);
    const { activeThreadId } = get();

    set({
      conversations: list,
      activeThreadId:
        activeThreadId || (list.length > 0 ? list[0].thread_id : null),
    });
  },

  setActiveThread: (threadId) => set({ activeThreadId: threadId }),

  loadThread: async (threadId) => {
    const token = useAuthStore.getState().token;
    if (!token || !threadId) return;

    const [msgs, docs] = await Promise.all([
      getMessages(token, threadId),
      listDocuments(token, threadId).catch(() => []),
    ]);
    set({ messages: msgs, documents: docs });
  },

  newChat: async () => {
    const token = useAuthStore.getState().token;
    if (!token) return;

    const conv = await createConversation(token);
    await get().loadConversations();
    set({
      activeThreadId: conv.thread_id,
      messages: [],
      documents: [],
      error: "",
    });
  },

  sendChatMessage: async (text) => {
    const token = useAuthStore.getState().token;
    const { activeThreadId } = get();
    if (!token || !activeThreadId) return;

    set({ sending: true, error: "" });

    const optimistic = {
      id: Date.now(),
      thread_id: activeThreadId,
      role: "user",
      content: text,
      created_at: new Date().toISOString(),
    };

    set((state) => ({ messages: [...state.messages, optimistic] }));

    try {
      await sendMessage(token, activeThreadId, text);
      await get().loadThread(activeThreadId);
    } catch (e) {
      set((state) => ({
        error: String(e),
        messages: state.messages.filter((m) => m.id !== optimistic.id),
      }));
    } finally {
      set({ sending: false });
    }
  },

  deleteChat: async (threadId) => {
    const token = useAuthStore.getState().token;
    if (!token) return;

    await deleteConversation(token, threadId);

    const { activeThreadId } = get();
    if (activeThreadId === threadId) {
      set({ activeThreadId: null, messages: [], documents: [] });
    }
    await get().loadConversations();
  },

  uploadDocument: async (file) => {
    const token = useAuthStore.getState().token;
    const { activeThreadId } = get();
    if (!token || !activeThreadId) return;

    await uploadPdf(token, activeThreadId, file);
    const docs = await listDocuments(token, activeThreadId);
    set({ documents: docs });
  },

  resetChat: () =>
    set({
      conversations: [],
      activeThreadId: null,
      messages: [],
      documents: [],
      sending: false,
      error: "",
    }),
}));
