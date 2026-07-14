import { create } from "zustand";

interface UserProfile {
  id: number;
  email: string;
  role: string;
  is_active: boolean;
  created_at: string;
}

interface AuthState {
  token: string | null;
  refreshToken: string | null;
  user: UserProfile | null;
  setAuth: (token: string, refreshToken: string, user: UserProfile) => void;
  clearAuth: () => void;
  setUser: (user: UserProfile) => void;
  loadFromStorage: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  token: null,
  refreshToken: null,
  user: null,
  
  setAuth: (token, refreshToken, user) => {
    if (typeof window !== "undefined") {
      localStorage.setItem("codesage_token", token);
      localStorage.setItem("codesage_refresh", refreshToken);
      localStorage.setItem("codesage_user", JSON.stringify(user));
    }
    set({ token, refreshToken, user });
  },
  
  clearAuth: () => {
    if (typeof window !== "undefined") {
      localStorage.removeItem("codesage_token");
      localStorage.removeItem("codesage_refresh");
      localStorage.removeItem("codesage_user");
    }
    set({ token: null, refreshToken: null, user: null });
  },
  
  setUser: (user) => {
    if (typeof window !== "undefined") {
      localStorage.setItem("codesage_user", JSON.stringify(user));
    }
    set({ user });
  },
  
  loadFromStorage: () => {
    if (typeof window !== "undefined") {
      const token = localStorage.getItem("codesage_token");
      const refreshToken = localStorage.getItem("codesage_refresh");
      const userStr = localStorage.getItem("codesage_user");
      
      if (token && refreshToken && userStr) {
        try {
          const user = JSON.parse(userStr);
          set({ token, refreshToken, user });
        } catch (e) {
          localStorage.removeItem("codesage_token");
          localStorage.removeItem("codesage_refresh");
          localStorage.removeItem("codesage_user");
        }
      }
    }
  }
}));
