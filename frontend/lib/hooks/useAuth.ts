"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";

import * as authApi from "@/lib/api/auth";
import { getMe } from "@/lib/api/users";
import type { ApiError } from "@/lib/schemas/common";
import type { LoginRequest, RegisterRequest } from "@/lib/schemas/auth";
import { useAuthStore } from "@/lib/stores/authStore";

/**
 * Log in, store tokens, then hydrate the current user.
 * Register does NOT return tokens, so registration is a separate step that
 * callers typically chain into a login.
 */
export function useLogin() {
  const setTokens = useAuthStore((s) => s.setTokens);
  const setUser = useAuthStore((s) => s.setUser);

  return useMutation<void, ApiError, LoginRequest>({
    mutationFn: async (payload) => {
      const tokens = await authApi.login(payload);
      setTokens(tokens.access_token, tokens.refresh_token);
      const user = await getMe();
      setUser(user);
    },
  });
}

export function useRegister() {
  return useMutation<{ email: string }, ApiError, RegisterRequest>({
    mutationFn: async (payload) => {
      const res = await authApi.register(payload);
      return { email: res.email };
    },
  });
}

export function useLogout() {
  const logout = useAuthStore((s) => s.logout);
  const queryClient = useQueryClient();

  return useMutation<void, ApiError, void>({
    mutationFn: async () => {
      try {
        await authApi.logout();
      } finally {
        // Always clear locally even if the server call fails.
        logout();
        queryClient.clear();
      }
    },
  });
}
