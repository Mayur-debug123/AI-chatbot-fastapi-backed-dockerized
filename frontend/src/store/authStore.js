import { create } from "zustand";
import { fetchMe, login as apiLogin, register as apiRegister } from "../api/auth";

const TOKEN_KEY = "mmb_access_token";

export const useAuthStore = create((set, get) => ({
  token: localStorage.getItem(TOKEN_KEY),
  user: null,
  loading: true,

  initAuth: async () => {
    const token = get().token;
    if (!token) {
      set({ loading: false });
      return;
    }
    try {
      const user = await fetchMe(token);
      set({ user, loading: false });
    } catch {
      localStorage.removeItem(TOKEN_KEY);
      set({ token: null, user: null, loading: false });
    }
  },

  login: async (email, password) => {
    const res = await apiLogin(email, password);
    localStorage.setItem(TOKEN_KEY, res.access_token);
    const user = await fetchMe(res.access_token);
    set({ token: res.access_token, user, loading: false });
  },

  register: async (username, email, password) => {
    await apiRegister(username, email, password);
    await get().login(email, password);
  },

  logout: () => {
    localStorage.removeItem(TOKEN_KEY);
    set({ token: null, user: null });
  },
}));
