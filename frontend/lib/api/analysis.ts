import { api } from "@/lib/api/client";
import {
  reviewSummarySchema,
  variantAdviceSchema,
} from "@/lib/schemas/analysis";

/** POST /reviews/summarize — public. */
export async function summarizeReviews(carId: string) {
  const res = await api.post("/reviews/summarize", { car_id: carId });
  return reviewSummarySchema.parse(res.data);
}

/** POST /variant — public. */
export async function getVariantAdvice(carId: string) {
  const res = await api.post("/variant", { car_id: carId });
  return variantAdviceSchema.parse(res.data);
}
