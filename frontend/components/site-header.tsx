"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";

import { Button, buttonVariants } from "@/components/ui/button";
import { useLogout } from "@/lib/hooks/useAuth";
import { useAuthStore } from "@/lib/stores/authStore";

/** App-wide header. Adapts its actions to the auth state. */
export function SiteHeader() {
  const router = useRouter();
  const isHydrated = useAuthStore((s) => s.isHydrated);
  const accessToken = useAuthStore((s) => s.accessToken);
  const refreshToken = useAuthStore((s) => s.refreshToken);
  const logout = useLogout();

  const hasSession = Boolean(accessToken || refreshToken);

  return (
    <header className="border-b">
      <nav className="container flex h-14 items-center justify-between">
        <div className="flex items-center gap-6">
          <Link href="/" className="font-semibold">
            CarCompass AI
          </Link>
          <Link href="/cars" className="text-sm text-muted-foreground hover:text-foreground">
            Browse cars
          </Link>
          <Link href="/compare" className="text-sm text-muted-foreground hover:text-foreground">
            Compare
          </Link>
          {hasSession && (
            <>
              <Link
                href="/chat"
                className="text-sm text-muted-foreground hover:text-foreground"
              >
                Advisor
              </Link>
              <Link
                href="/recommendations"
                className="text-sm text-muted-foreground hover:text-foreground"
              >
                Shortlist
              </Link>
              <Link
                href="/report"
                className="text-sm text-muted-foreground hover:text-foreground"
              >
                Report
              </Link>
              <Link
                href="/profile"
                className="text-sm text-muted-foreground hover:text-foreground"
              >
                Profile
              </Link>
            </>
          )}
        </div>

        <div className="flex items-center gap-3">
          {/* Render auth actions only after hydration to avoid a flicker. */}
          {isHydrated && hasSession && (
            <Button
              variant="ghost"
              size="sm"
              onClick={() =>
                logout.mutate(undefined, { onSuccess: () => router.replace("/login") })
              }
            >
              Sign out
            </Button>
          )}
          {isHydrated && !hasSession && (
            <>
              <Link href="/login" className={buttonVariants({ variant: "ghost", size: "sm" })}>
                Sign in
              </Link>
              <Link href="/register" className={buttonVariants({ size: "sm" })}>
                Get started
              </Link>
            </>
          )}
        </div>
      </nav>
    </header>
  );
}
