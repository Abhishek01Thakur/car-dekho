import { z } from "zod";

/** Mirrors backend `RegisterRequest` (password 8–128 chars). */
export const registerRequestSchema = z.object({
  email: z.string().email("Enter a valid email"),
  password: z
    .string()
    .min(8, "At least 8 characters")
    .max(128, "At most 128 characters"),
  full_name: z.string().min(1, "Required").optional(),
});
export type RegisterRequest = z.infer<typeof registerRequestSchema>;

/** Mirrors backend `RegisterResponse` — note: no tokens returned. */
export const registerResponseSchema = z.object({
  id: z.string().uuid(),
  email: z.string().email(),
  full_name: z.string().nullable().optional(),
});

export const loginRequestSchema = z.object({
  email: z.string().email("Enter a valid email"),
  password: z.string().min(1, "Required"),
});
export type LoginRequest = z.infer<typeof loginRequestSchema>;

/** Mirrors backend `TokenPair`. */
export const tokenPairSchema = z.object({
  access_token: z.string(),
  refresh_token: z.string(),
  token_type: z.string().default("bearer"),
});
export type TokenPair = z.infer<typeof tokenPairSchema>;

/** Mirrors backend `AccessToken` (refresh response — no new refresh token). */
export const accessTokenSchema = z.object({
  access_token: z.string(),
  token_type: z.string().default("bearer"),
});
