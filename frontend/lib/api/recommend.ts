import { api } from "@/lib/api/client";
import { recommendResponseSchema } from "@/lib/schemas/recommend";

/**
 * POST /recommend — auth required. `buyer_profile_id`/`session_id` are optional;
 * the backend falls back to the user's latest buyer profile.
 */
export async function getRecommendations(limit = 5) {
  const res = await api.post("/recommend", { limit });
  return recommendResponseSchema.parse(res.data);
}
