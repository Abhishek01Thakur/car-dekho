import { z } from "zod";

/** Mirrors backend `UserOut` (app/schemas/user.py). */
export const userSchema = z.object({
  id: z.string().uuid(),
  email: z.string().email(),
  full_name: z.string().nullable().optional(),
  city: z.string().nullable().optional(),
  state: z.string().nullable().optional(),
  role: z.string(),
});
export type User = z.infer<typeof userSchema>;

/** Mirrors backend `UserUpdate`. */
export const userUpdateSchema = z.object({
  full_name: z.string().min(1, "Required").nullable().optional(),
  city: z.string().nullable().optional(),
  state: z.string().nullable().optional(),
});
export type UserUpdate = z.infer<typeof userUpdateSchema>;
