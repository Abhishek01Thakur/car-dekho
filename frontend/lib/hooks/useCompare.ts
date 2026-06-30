"use client";

import { useMutation } from "@tanstack/react-query";

import { compareCars } from "@/lib/api/compare";
import type { ApiError } from "@/lib/schemas/common";
import type { CompareResponse } from "@/lib/schemas/compare";

export function useCompare() {
  return useMutation<CompareResponse, ApiError, string[]>({
    mutationFn: compareCars,
  });
}
