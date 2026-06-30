"use client";

import Link from "next/link";
import { useMemo } from "react";

import { RecommendationCard } from "@/components/recommendations/recommendation-card";
import { Button, buttonVariants } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useCarDetails } from "@/lib/hooks/useCars";
import { useRecommend } from "@/lib/hooks/useRecommend";

export default function RecommendationsPage() {
  const rec = useRecommend(5);
  const items = rec.data?.recommendations ?? [];

  // Enrich with car names/specs (shares the ["cars", id] cache with detail pages).
  const ids = useMemo(() => items.map((r) => r.car_id), [items]);
  const { byId } = useCarDetails(ids);

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Your shortlist</h1>
          <p className="text-muted-foreground">
            Ranked and explained from your buyer profile.
          </p>
        </div>
        <Button
          variant="outline"
          onClick={() => rec.refetch()}
          disabled={rec.isFetching}
        >
          {rec.isFetching ? "Generating…" : "Regenerate"}
        </Button>
      </div>

      {rec.isLoading && (
        <div className="space-y-4">
          {Array.from({ length: 3 }).map((_, i) => (
            <Skeleton key={i} className="h-64 w-full" />
          ))}
        </div>
      )}

      {rec.isError && (
        <Card>
          <CardContent className="space-y-3 py-6 text-center">
            {rec.error.status === 400 ? (
              <>
                <p className="text-muted-foreground">
                  No buyer profile yet. Chat with the advisor so we know what you need.
                </p>
                <Link href="/chat" className={buttonVariants()}>
                  Start the conversation
                </Link>
              </>
            ) : (
              <p className="text-destructive">{rec.error.detail}</p>
            )}
          </CardContent>
        </Card>
      )}

      {rec.data && items.length === 0 && (
        <Card>
          <CardContent className="py-6 text-center text-muted-foreground">
            No cars matched your profile. Try relaxing your budget or city in the chat.
          </CardContent>
        </Card>
      )}

      {items.length > 0 && (
        <div className="space-y-6">
          {items.map((item, i) => (
            <RecommendationCard
              key={item.car_id}
              rank={i + 1}
              item={item}
              carsById={byId}
            />
          ))}
        </div>
      )}
    </div>
  );
}
