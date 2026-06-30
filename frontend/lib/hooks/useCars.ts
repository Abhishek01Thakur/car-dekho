"use client";

import { keepPreviousData, useQueries, useQuery } from "@tanstack/react-query";

import { getCar, listCars, searchCars } from "@/lib/api/cars";
import type { ApiError } from "@/lib/schemas/common";
import type { CarDetail, CarFilters, CarListResponse } from "@/lib/schemas/car";

/**
 * Catalog list. When `q` is present we hit /cars/search; otherwise /cars.
 * Both return the same paginated shape.
 */
export function useCars(filters: CarFilters, page: number, pageSize = 12) {
  return useQuery<CarListResponse, ApiError>({
    queryKey: ["cars", { filters, page, pageSize }],
    queryFn: () => {
      const q = filters.q?.trim();
      const rest: CarFilters = { ...filters, q: undefined };
      return q ? searchCars(q, rest, page, pageSize) : listCars(rest, page, pageSize);
    },
    placeholderData: keepPreviousData,
  });
}

export function useCar(id: string | undefined) {
  return useQuery<CarDetail, ApiError>({
    queryKey: ["cars", id],
    queryFn: () => getCar(id as string),
    enabled: Boolean(id),
    staleTime: 5 * 60_000,
  });
}

/**
 * Fetch several car details at once (e.g. to enrich recommendations). Shares the
 * ["cars", id] cache with useCar so detail-page visits are warm.
 */
export function useCarDetails(ids: string[]) {
  const queries = useQueries({
    queries: ids.map((id) => ({
      queryKey: ["cars", id],
      queryFn: () => getCar(id),
      staleTime: 5 * 60_000,
    })),
  });

  const byId = new Map<string, CarDetail>();
  queries.forEach((q, i) => {
    if (q.data) byId.set(ids[i], q.data);
  });

  return { byId, isLoading: queries.some((q) => q.isLoading) };
}
