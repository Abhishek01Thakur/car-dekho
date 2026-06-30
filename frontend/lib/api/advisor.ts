import { api } from "@/lib/api/client";
import {
  chatResponseSchema,
  personaResponseSchema,
} from "@/lib/schemas/advisor";

/** POST /chat — auth required. `session_id` is omitted on the first turn. */
export async function sendChat(message: string, sessionId?: string | null) {
  const res = await api.post("/chat", {
    message,
    ...(sessionId ? { session_id: sessionId } : {}),
  });
  return chatResponseSchema.parse(res.data);
}

/** POST /persona — auth required. Builds/refreshes the buyer profile. */
export async function buildPersona(
  preferences: Record<string, unknown>,
  sessionId?: string | null,
) {
  const res = await api.post("/persona", {
    preferences,
    ...(sessionId ? { session_id: sessionId } : {}),
  });
  return personaResponseSchema.parse(res.data);
}
