"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { getMe, updateMe } from "@/lib/api/users";
import type { ApiError } from "@/lib/schemas/common";
import type { User, UserUpdate } from "@/lib/schemas/user";
import { useAuthStore } from "@/lib/stores/authStore";

export const meQueryKey = ["users", "me"] as const;

/** Current user profile. Enabled only when we have a session token. */
export function useMe() {
  const accessToken = useAuthStore((s) => s.accessToken);
  const refreshToken = useAuthStore((s) => s.refreshToken);
  const setUser = useAuthStore((s) => s.setUser);

  return useQuery<User, ApiError>({
    queryKey: meQueryKey,
    queryFn: async () => {
      const user = await getMe();
      setUser(user);
      return user;
    },
    enabled: Boolean(accessToken || refreshToken),
  });
}

export function useUpdateMe() {
  const setUser = useAuthStore((s) => s.setUser);
  const queryClient = useQueryClient();

  return useMutation<User, ApiError, UserUpdate>({
    mutationFn: updateMe,
    onSuccess: (user) => {
      setUser(user);
      queryClient.setQueryData(meQueryKey, user);
    },
  });
}
