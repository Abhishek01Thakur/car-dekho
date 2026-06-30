import { api } from "@/lib/api/client";
import { compareResponseSchema } from "@/lib/schemas/compare";

/** POST /compare — public. Requires ≥2 car ids (backend returns 400 otherwise). */
export async function compareCars(carIds: string[]) {
  const res = await api.post("/compare", { car_ids: carIds });
  return compareResponseSchema.parse(res.data);
}
