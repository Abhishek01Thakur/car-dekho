import { z } from "zod";

/** Mirrors backend `ReviewsSummarizeResponse`. */
export const reviewSummarySchema = z.object({
  positive: z.array(z.string()),
  negative: z.array(z.string()),
  common_complaints: z.array(z.string()),
  overall_sentiment: z.string(),
});
export type ReviewSummary = z.infer<typeof reviewSummarySchema>;

// Variant-advisor picks are flexible dicts from the backend agent; they always
// carry a `variant_id` and usually a `why`, plus possibly tier/name.
const variantPickSchema = z
  .object({ variant_id: z.string().uuid(), why: z.string().optional() })
  .passthrough()
  .nullable();

/** Mirrors backend `VariantResponse`. */
export const variantAdviceSchema = z.object({
  best_value: variantPickSchema,
  luxury: variantPickSchema,
  budget: variantPickSchema,
  feature_differences: z.array(z.record(z.unknown())).default([]),
});
export type VariantAdvice = z.infer<typeof variantAdviceSchema>;
