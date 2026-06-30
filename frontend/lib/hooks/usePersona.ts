"use client";

import { useMutation } from "@tanstack/react-query";

import { buildPersona } from "@/lib/api/advisor";
import type { ApiError } from "@/lib/schemas/common";
import type { PersonaResponse } from "@/lib/schemas/advisor";
import { useConversationStore } from "@/lib/stores/conversationStore";

/**
 * Build/refresh the buyer profile from the persona accumulated during the
 * conversation. Returns traits + derived preferences.
 */
export function useBuildPersona() {
  const sessionId = useConversationStore((s) => s.sessionId);
  const persona = useConversationStore((s) => s.persona);

  return useMutation<PersonaResponse, ApiError, void>({
    mutationFn: () => buildPersona(persona, sessionId),
  });
}
