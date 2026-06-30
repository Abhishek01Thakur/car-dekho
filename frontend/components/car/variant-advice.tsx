"use client";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useVariantAdvice } from "@/lib/hooks/useAnalysis";
import { formatINRShort } from "@/lib/format";
import type { CarVariant } from "@/lib/schemas/car";

interface Pick {
  variant_id: string;
  why?: string;
}

export function VariantAdvice({
  carId,
  variants,
}: {
  carId: string;
  variants: CarVariant[];
}) {
  const { data, isLoading, isError, error } = useVariantAdvice(carId);
  const byId = new Map(variants.map((v) => [v.id, v]));

  const rows: { label: string; pick: Pick | null }[] = [
    { label: "Best value", pick: (data?.best_value as Pick | null) ?? null },
    { label: "Luxury", pick: (data?.luxury as Pick | null) ?? null },
    { label: "Budget", pick: (data?.budget as Pick | null) ?? null },
  ];

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">Variant guidance</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {isLoading && <Skeleton className="h-24 w-full" />}
        {isError && <p className="text-sm text-destructive">{error.detail}</p>}
        {data &&
          rows.map(({ label, pick }) => {
            if (!pick) return null;
            const variant = byId.get(pick.variant_id);
            return (
              <div key={label} className="space-y-1 border-b pb-3 last:border-0 last:pb-0">
                <div className="flex items-center justify-between gap-2">
                  <Badge variant="outline">{label}</Badge>
                  <span className="text-sm font-medium">
                    {variant ? variant.name : "—"}
                    {variant && (
                      <span className="ml-2 text-muted-foreground">
                        {formatINRShort(variant.price)}
                      </span>
                    )}
                  </span>
                </div>
                {pick.why && <p className="text-sm text-muted-foreground">{pick.why}</p>}
              </div>
            );
          })}
      </CardContent>
    </Card>
  );
}
