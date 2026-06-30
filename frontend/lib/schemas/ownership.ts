import { z } from "zod";

/** Mirrors backend `OwnershipResponse`. */
export const ownershipResponseSchema = z.object({
  fuel_cost: z.number(),
  insurance: z.number(),
  maintenance: z.number(),
  service: z.number(),
  depreciation: z.number(),
  five_year_total: z.number(),
  annual_running_km: z.number().int(),
  currency: z.string().default("INR"),
  summary: z.string().nullable().optional(),
});
export type OwnershipResponse = z.infer<typeof ownershipResponseSchema>;

export interface OwnershipRequest {
  car_id: string;
  variant_id?: string;
  annual_running_km?: number;
}
