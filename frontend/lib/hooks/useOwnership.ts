"use client";

import { useMutation } from "@tanstack/react-query";

import { estimateOwnership } from "@/lib/api/ownership";
import type { ApiError } from "@/lib/schemas/common";
import type { OwnershipRequest, OwnershipResponse } from "@/lib/schemas/ownership";

export function useOwnership() {
  return useMutation<OwnershipResponse, ApiError, OwnershipRequest>({
    mutationFn: estimateOwnership,
  });
}
