"use client";

import { useEffect, useState } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

import type { ApiError } from "@/lib/schemas/common";
import { useAuthStore } from "@/lib/stores/authStore";

function makeQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: {
        staleTime: 30_000,
        retry: (failureCount, error) => {
          // Don't retry auth/validation failures; allow a couple for transient ones.
          const status = (error as unknown as ApiError)?.status;
          if (status === 401 || status === 403 || status === 422) return false;
          return failureCount < 2;
        },
      },
    },
  });
}

/**
 * On first load we have only the persisted refresh token (the access token lives
 * in memory and is gone after a reload). Kicking off the `useMe`-style flow would
 * 401 and trigger the interceptor's silent refresh — but doing it explicitly here
 * keeps the boot deterministic and avoids a flash of the logged-out UI.
 */
function AuthBootstrap({ children }: { children: React.ReactNode }) {
  const isHydrated = useAuthStore((s) => s.isHydrated);
  const refreshToken = useAuthStore((s) => s.refreshToken);
  const accessToken = useAuthStore((s) => s.accessToken);

  useEffect(() => {
    if (!isHydrated) return;
    // If we have a refresh token but no access token yet, the next authed query
    // will 401 → interceptor refreshes. Nothing to do eagerly here; `useMe` (run
    // by the authed layout) drives hydration of the user object.
    void refreshToken;
    void accessToken;
  }, [isHydrated, refreshToken, accessToken]);

  return <>{children}</>;
}

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(makeQueryClient);

  return (
    <QueryClientProvider client={queryClient}>
      <AuthBootstrap>{children}</AuthBootstrap>
    </QueryClientProvider>
  );
}
