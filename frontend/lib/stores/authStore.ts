import { create } from "zustand";
import { persist, createJSONStorage } from "zustand/middleware";

import type { User } from "@/lib/schemas/user";

interface AuthState {
  /** Short-lived (30 min). Kept in memory only — never persisted. */
  accessToken: string | null;
  /** Long-lived (7 days). Persisted so the session survives a reload. */
  refreshToken: string | null;
  user: User | null;
  /** True once the persisted store has rehydrated (avoids first-paint flicker). */
  isHydrated: boolean;

  setTokens: (accessToken: string, refreshToken?: string) => void;
  setUser: (user: User | null) => void;
  markHydrated: () => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      accessToken: null,
      refreshToken: null,
      user: null,
      isHydrated: false,

      setTokens: (accessToken, refreshToken) =>
        set((state) => ({
          accessToken,
          refreshToken: refreshToken ?? state.refreshToken,
        })),

      setUser: (user) => set({ user }),

      markHydrated: () => set({ isHydrated: true }),

      logout: () => set({ accessToken: null, refreshToken: null, user: null }),
    }),
    {
      name: "carcompass-auth",
      storage: createJSONStorage(() => localStorage),
      // Persist only the refresh token; the access token stays in memory and is
      // re-minted via /auth/refresh on boot.
      partialize: (state) => ({ refreshToken: state.refreshToken }),
      onRehydrateStorage: () => (state) => state?.markHydrated(),
    },
  ),
);
