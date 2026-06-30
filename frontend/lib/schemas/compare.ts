import { z } from "zod";

/**
 * Mirrors backend `CompareResponse`. Rows are flexible per-car dicts (the offline
 * shape carries car_id/brand/model + price/mileage/safety/resale/ownership_cost,
 * but the LLM path may return others), so we keep them as open records keyed by
 * the dimension names.
 */
export const compareResponseSchema = z.object({
  dimensions: z.array(z.string()),
  rows: z.array(z.record(z.unknown())),
  verdict: z.string(),
});
export type CompareResponse = z.infer<typeof compareResponseSchema>;

export type CompareRow = Record<string, unknown> & {
  car_id?: string;
  brand?: string;
  model?: string;
};
