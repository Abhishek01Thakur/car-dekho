import { z } from "zod";

/** Mirrors backend `OwnershipCostBrief`. */
export const ownershipCostBriefSchema = z.object({
  five_year_total: z.number(),
  currency: z.string().default("INR"),
});

/** Mirrors backend `RecommendationItem`. */
export const recommendationItemSchema = z.object({
  car_id: z.string().uuid(),
  match_score: z.number().int(),
  reasons: z.array(z.string()).default([]),
  pros: z.array(z.string()).default([]),
  cons: z.array(z.string()).default([]),
  suitable_for: z.array(z.string()).default([]),
  unsuitable_for: z.array(z.string()).default([]),
  expected_ownership_cost: ownershipCostBriefSchema.nullable().optional(),
  alternatives: z.array(z.string().uuid()).default([]),
});
export type RecommendationItem = z.infer<typeof recommendationItemSchema>;

/** Mirrors backend `RecommendResponse`. */
export const recommendResponseSchema = z.object({
  recommendations: z.array(recommendationItemSchema),
});
export type RecommendResponse = z.infer<typeof recommendResponseSchema>;
