"use client";

import { useQuery } from "@tanstack/react-query";

import { getVariantAdvice, summarizeReviews } from "@/lib/api/analysis";
import type { ApiError } from "@/lib/schemas/common";
import type { ReviewSummary, VariantAdvice } from "@/lib/schemas/analysis";

/**
 * Review summary is an AI call (POST) but conceptually a read for a given car —
 * modeled as a query keyed by carId so it caches per car.
 */
export function useReviewSummary(carId: string | undefined) {
  return useQuery<ReviewSummary, ApiError>({
    queryKey: ["reviews", "summary", carId],
    queryFn: () => summarizeReviews(carId as string),
    enabled: Boolean(carId),
    staleTime: 10 * 60_000,
  });
}

export function useVariantAdvice(carId: string | undefined) {
  return useQuery<VariantAdvice, ApiError>({
    queryKey: ["variant", carId],
    queryFn: () => getVariantAdvice(carId as string),
    enabled: Boolean(carId),
    staleTime: 10 * 60_000,
  });
}
