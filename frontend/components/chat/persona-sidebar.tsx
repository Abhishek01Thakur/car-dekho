"use client";

import Link from "next/link";

import { Badge } from "@/components/ui/badge";
import { Button, buttonVariants } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { useBuildPersona } from "@/lib/hooks/usePersona";
import { formatValue, humanizeKey } from "@/lib/persona";
import { useConversationStore } from "@/lib/stores/conversationStore";

export function PersonaSidebar() {
  const persona = useConversationStore((s) => s.persona);
  const buildPersona = useBuildPersona();

  const entries = Object.entries(persona);
  const hasPersona = entries.length > 0;
  const profile = buildPersona.data;

  return (
    <Card className="sticky top-4">
      <CardHeader>
        <CardTitle className="text-lg">Your profile</CardTitle>
        <CardDescription>Built live from your conversation.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {!hasPersona && (
          <p className="text-sm text-muted-foreground">
            As you chat, the advisor learns your budget, usage, and preferences — they
            appear here.
          </p>
        )}

        {hasPersona && (
          <dl className="space-y-2">
            {entries.map(([key, value]) => (
              <div key={key} className="flex justify-between gap-3 text-sm">
                <dt className="text-muted-foreground">{humanizeKey(key)}</dt>
                <dd className="text-right font-medium">{formatValue(value)}</dd>
              </div>
            ))}
          </dl>
        )}

        {profile && (
          <div className="space-y-2 border-t pt-4">
            <p className="text-sm font-medium">Traits</p>
            <div className="flex flex-wrap gap-2">
              {profile.traits.length > 0 ? (
                profile.traits.map((t) => (
                  <Badge key={t} variant="secondary">
                    {t}
                  </Badge>
                ))
              ) : (
                <span className="text-sm text-muted-foreground">
                  No traits derived yet.
                </span>
              )}
            </div>
          </div>
        )}

        <div className="space-y-2 border-t pt-4">
          <Button
            className="w-full"
            variant="outline"
            disabled={!hasPersona || buildPersona.isPending}
            onClick={() => buildPersona.mutate()}
          >
            {buildPersona.isPending ? "Building…" : "Build my profile"}
          </Button>
          {buildPersona.isError && (
            <p className="text-sm text-destructive">{buildPersona.error.detail}</p>
          )}
          <Link
            href="/recommendations"
            className={buttonVariants({ className: "w-full" })}
            aria-disabled={!hasPersona}
            tabIndex={hasPersona ? undefined : -1}
            style={hasPersona ? undefined : { pointerEvents: "none", opacity: 0.5 }}
          >
            Get recommendations
          </Link>
        </div>
      </CardContent>
    </Card>
  );
}
