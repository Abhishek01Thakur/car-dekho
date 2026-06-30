"use client";

import { useMutation, useQuery } from "@tanstack/react-query";

import { getReport } from "@/lib/api/report";
import type { ApiError } from "@/lib/schemas/common";
import type { ReportResponse } from "@/lib/schemas/report";

/** Inline JSON report sections, loaded on visit. */
export function useReport() {
  return useQuery<ReportResponse, ApiError>({
    queryKey: ["report", "json"],
    queryFn: () => getReport("json"),
    staleTime: 60_000,
    retry: false,
  });
}

/**
 * Fetch the markdown rendering (which also enqueues the async artifact) so the
 * caller can trigger a client-side download. Returns the full response, including
 * `artifact_task_id` for the background PDF.
 */
export function useDownloadReport() {
  return useMutation<ReportResponse, ApiError, void>({
    mutationFn: () => getReport("md"),
  });
}
