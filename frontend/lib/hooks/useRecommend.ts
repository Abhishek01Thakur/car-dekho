"use client";

import { useQuery } from "@tanstack/react-query";

import { getRecommendations } from "@/lib/api/recommend";
import type { ApiError } from "@/lib/schemas/common";
import type { RecommendResponse } from "@/lib/schemas/recommend";

/**
 * Generate recommendations. Modeled as a query so the page can auto-run on visit
 * and cache the result; `refetch()` powers an explicit "Regenerate" action.
 * The POST does persist a recommendation row server-side, which is acceptable.
 */
export function useRecommend(limit = 5) {
  return useQuery<RecommendResponse, ApiError>({
    queryKey: ["recommendations", limit],
    queryFn: () => getRecommendations(limit),
    staleTime: Infinity,
    refetchOnWindowFocus: false,
    retry: false,
  });
}
