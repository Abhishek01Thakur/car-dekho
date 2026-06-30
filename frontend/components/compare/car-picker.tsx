"use client";

import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useCars } from "@/lib/hooks/useCars";
import { useDebounce } from "@/lib/hooks/useDebounce";
import { formatINRShort } from "@/lib/format";
import type { Car } from "@/lib/schemas/car";

interface Props {
  selectedIds: Set<string>;
  onAdd: (car: Car) => void;
}

/** Search the catalog and add cars to the comparison set. */
export function CarPicker({ selectedIds, onAdd }: Props) {
  const [q, setQ] = useState("");
  const debouncedQ = useDebounce(q, 400);
  const { data, isLoading } = useCars({ q: debouncedQ || undefined }, 1, 8);

  return (
    <div className="space-y-3">
      <Input
        placeholder="Search cars to add (brand or model)…"
        value={q}
        onChange={(e) => setQ(e.target.value)}
      />
      <div className="max-h-72 space-y-2 overflow-y-auto rounded-md border p-2">
        {isLoading && <p className="p-2 text-sm text-muted-foreground">Loading…</p>}
        {data?.items.map((car) => {
          const added = selectedIds.has(car.id);
          return (
            <div
              key={car.id}
              className="flex items-center justify-between gap-2 rounded-md px-2 py-1.5 hover:bg-accent"
            >
              <div className="text-sm">
                <span className="font-medium">
                  {car.brand} {car.model}
                </span>
                <span className="ml-2 text-muted-foreground">
                  {formatINRShort(car.base_price)}
                </span>
              </div>
              <Button
                size="sm"
                variant={added ? "ghost" : "outline"}
                disabled={added}
                onClick={() => onAdd(car)}
              >
                {added ? "Added" : "Add"}
              </Button>
            </div>
          );
        })}
        {data && data.items.length === 0 && (
          <p className="p-2 text-sm text-muted-foreground">No cars found.</p>
        )}
      </div>
    </div>
  );
}
