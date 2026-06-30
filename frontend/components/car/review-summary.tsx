"use client";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useReviewSummary } from "@/lib/hooks/useAnalysis";

function Bullets({ title, items }: { title: string; items: string[] }) {
  if (items.length === 0) return null;
  return (
    <div className="space-y-1">
      <p className="text-sm font-medium">{title}</p>
      <ul className="list-inside list-disc text-sm text-muted-foreground">
        {items.map((item, i) => (
          <li key={i}>{item}</li>
        ))}
      </ul>
    </div>
  );
}

export function ReviewSummary({ carId }: { carId: string }) {
  const { data, isLoading, isError, error } = useReviewSummary(carId);

  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <CardTitle className="text-lg">Review summary</CardTitle>
        {data && <Badge variant="secondary">{data.overall_sentiment}</Badge>}
      </CardHeader>
      <CardContent className="space-y-4">
        {isLoading && <Skeleton className="h-24 w-full" />}
        {isError && <p className="text-sm text-destructive">{error.detail}</p>}
        {data && (
          <>
            <Bullets title="What owners like" items={data.positive} />
            <Bullets title="What owners dislike" items={data.negative} />
            <Bullets title="Common complaints" items={data.common_complaints} />
          </>
        )}
      </CardContent>
    </Card>
  );
}
