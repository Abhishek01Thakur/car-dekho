"use client";

import { useMemo, useState } from "react";

import { CarCard } from "@/components/car/car-card";
import { CarFilters } from "@/components/car/car-filters";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { useCars } from "@/lib/hooks/useCars";
import { useDebounce } from "@/lib/hooks/useDebounce";
import type { CarFilters as CarFiltersType } from "@/lib/schemas/car";

const PAGE_SIZE = 12;

export default function CarsPage() {
  const [filters, setFilters] = useState<CarFiltersType>({});
  const [page, setPage] = useState(1);

  // The text search is debounced; selects/price apply immediately.
  const debouncedQ = useDebounce(filters.q ?? "", 400);
  const effectiveFilters = useMemo<CarFiltersType>(
    () => ({ ...filters, q: debouncedQ || undefined }),
    [filters, debouncedQ],
  );

  const { data, isLoading, isError, error, isPlaceholderData } = useCars(
    effectiveFilters,
    page,
    PAGE_SIZE,
  );

  const onChange = (patch: Partial<CarFiltersType>) => {
    setFilters((prev) => ({ ...prev, ...patch }));
    setPage(1);
  };
  const onReset = () => {
    setFilters({});
    setPage(1);
  };

  const total = data?.total ?? 0;
  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Browse cars</h1>
        <p className="text-muted-foreground">
          Filter the catalog, or let the AI advisor shortlist for you.
        </p>
      </div>

      <CarFilters filters={filters} onChange={onChange} onReset={onReset} />

      {isError && (
        <p className="text-destructive">{error.detail}</p>
      )}

      {isLoading ? (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <Skeleton key={i} className="h-44 w-full" />
          ))}
        </div>
      ) : data && data.items.length > 0 ? (
        <>
          <div
            className={`grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 ${
              isPlaceholderData ? "opacity-60" : ""
            }`}
          >
            {data.items.map((car) => (
              <CarCard key={car.id} car={car} />
            ))}
          </div>

          <div className="flex items-center justify-between">
            <p className="text-sm text-muted-foreground">
              {total} car{total === 1 ? "" : "s"} · page {page} of {totalPages}
            </p>
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="sm"
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
              >
                Previous
              </Button>
              <Button
                variant="outline"
                size="sm"
                disabled={page >= totalPages}
                onClick={() => setPage((p) => p + 1)}
              >
                Next
              </Button>
            </div>
          </div>
        </>
      ) : (
        <p className="text-muted-foreground">No cars match these filters.</p>
      )}
    </div>
  );
}
