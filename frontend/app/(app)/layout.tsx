"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { SiteHeader } from "@/components/site-header";
import { useAuthStore } from "@/lib/stores/authStore";

/**
 * Guards all authenticated pages. We treat a persisted refresh token as "maybe
 * authenticated" and let the API interceptor mint an access token on demand;
 * only redirect to /login once the store has hydrated and there is no token at all.
 */
export default function AppLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const isHydrated = useAuthStore((s) => s.isHydrated);
  const accessToken = useAuthStore((s) => s.accessToken);
  const refreshToken = useAuthStore((s) => s.refreshToken);

  const hasSession = Boolean(accessToken || refreshToken);

  useEffect(() => {
    if (isHydrated && !hasSession) {
      router.replace("/login");
    }
  }, [isHydrated, hasSession, router]);

  if (!isHydrated || !hasSession) {
    return (
      <div className="container flex min-h-screen items-center justify-center text-muted-foreground">
        Loading…
      </div>
    );
  }

  return (
    <div className="flex min-h-screen flex-col">
      <SiteHeader />
      <div className="container flex-1 py-8">{children}</div>
    </div>
  );
}
