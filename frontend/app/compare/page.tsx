"use client";

import { useMemo, useState } from "react";

import { CarPicker } from "@/components/compare/car-picker";
import { ComparisonTable } from "@/components/compare/comparison-table";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { useCompare } from "@/lib/hooks/useCompare";
import { formatINRShort } from "@/lib/format";
import type { Car } from "@/lib/schemas/car";
import type { CompareRow } from "@/lib/schemas/compare";

export default function ComparePage() {
  const [selected, setSelected] = useState<Car[]>([]);
  const compare = useCompare();

  const selectedIds = useMemo(
    () => new Set(selected.map((c) => c.id)),
    [selected],
  );

  const addCar = (car: Car) => {
    setSelected((prev) => (prev.some((c) => c.id === car.id) ? prev : [...prev, car]));
  };
  const removeCar = (id: string) =>
    setSelected((prev) => prev.filter((c) => c.id !== id));

  const canCompare = selected.length >= 2;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Compare cars</h1>
        <p className="text-muted-foreground">
          Pick at least two cars to see a side-by-side breakdown and a verdict.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Add cars</CardTitle>
          </CardHeader>
          <CardContent>
            <CarPicker selectedIds={selectedIds} onAdd={addCar} />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-lg">
              Selected ({selected.length})
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {selected.length === 0 ? (
              <p className="text-sm text-muted-foreground">No cars selected yet.</p>
            ) : (
              <div className="flex flex-wrap gap-2">
                {selected.map((car) => (
                  <Badge key={car.id} variant="secondary" className="gap-2">
                    {car.brand} {car.model} · {formatINRShort(car.base_price)}
                    <button
                      type="button"
                      aria-label={`Remove ${car.brand} ${car.model}`}
                      className="ml-1 text-muted-foreground hover:text-foreground"
                      onClick={() => removeCar(car.id)}
                    >
                      ✕
                    </button>
                  </Badge>
                ))}
              </div>
            )}
            <Button
              disabled={!canCompare || compare.isPending}
              onClick={() => compare.mutate(selected.map((c) => c.id))}
            >
              {compare.isPending ? "Comparing…" : "Compare"}
            </Button>
            {!canCompare && (
              <p className="text-xs text-muted-foreground">
                Add at least two cars to compare.
              </p>
            )}
            {compare.isError && (
              <p className="text-sm text-destructive">{compare.error.detail}</p>
            )}
          </CardContent>
        </Card>
      </div>

      {compare.data && (
        <div className="space-y-4">
          <ComparisonTable
            dimensions={compare.data.dimensions}
            rows={compare.data.rows as CompareRow[]}
          />
          <Card className="border-primary/40 bg-primary/5">
            <CardHeader>
              <CardTitle className="text-lg">Verdict</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm">{compare.data.verdict}</p>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
