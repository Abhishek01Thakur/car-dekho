import { z } from "zod";

// --- Chat ------------------------------------------------------------------ //
/** Mirrors backend `ChatResponse`. */
export const chatResponseSchema = z.object({
  reply: z.string(),
  intent: z.string(),
  persona_updates: z.record(z.unknown()).default({}),
  session_id: z.string().uuid(),
});
export type ChatResponse = z.infer<typeof chatResponseSchema>;

// --- Persona --------------------------------------------------------------- //
/** Mirrors backend `PersonaResponse`. */
export const personaResponseSchema = z.object({
  buyer_profile_id: z.string().uuid(),
  traits: z.array(z.string()),
  derived_preferences: z.record(z.unknown()),
});
export type PersonaResponse = z.infer<typeof personaResponseSchema>;
