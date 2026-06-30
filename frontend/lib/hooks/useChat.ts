"use client";

import { useMutation } from "@tanstack/react-query";

import { sendChat } from "@/lib/api/advisor";
import type { ApiError } from "@/lib/schemas/common";
import type { ChatResponse } from "@/lib/schemas/advisor";
import { useConversationStore } from "@/lib/stores/conversationStore";

/**
 * Send a chat turn. The user message is appended optimistically by the caller;
 * here we wire the response back into the conversation store (reply, session id,
 * and accumulated persona).
 */
export function useSendMessage() {
  const sessionId = useConversationStore((s) => s.sessionId);
  const setSessionId = useConversationStore((s) => s.setSessionId);
  const appendAssistant = useConversationStore((s) => s.appendAssistant);
  const mergePersona = useConversationStore((s) => s.mergePersona);

  return useMutation<ChatResponse, ApiError, string>({
    mutationFn: (message) => sendChat(message, sessionId),
    onSuccess: (res) => {
      setSessionId(res.session_id);
      appendAssistant(res.reply, res.intent);
      mergePersona(res.persona_updates);
    },
  });
}
