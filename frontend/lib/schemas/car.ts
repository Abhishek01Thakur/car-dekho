import { z } from "zod";

const flexibleObject = z.record(z.unknown()).nullable().optional();

/** Mirrors backend `CarVariantOut`. */
export const carVariantSchema = z.object({
  id: z.string().uuid(),
  name: z.string(),
  price: z.number(),
  tier: z.string(),
  feature_diff: flexibleObject,
});
export type CarVariant = z.infer<typeof carVariantSchema>;

/** Mirrors backend `OwnershipCostOut`. */
export const ownershipCostSchema = z.object({
  fuel_cost: z.number(),
  insurance: z.number(),
  maintenance: z.number(),
  service: z.number(),
  depreciation: z.number(),
  five_year_total: z.number(),
  annual_running_km: z.number().int(),
});
export type OwnershipCost = z.infer<typeof ownershipCostSchema>;

/** Mirrors backend `CarOut`. */
export const carSchema = z.object({
  id: z.string().uuid(),
  brand: z.string(),
  model: z.string(),
  body_type: z.string(),
  fuel: z.string(),
  transmission: z.string(),
  safety_rating: z.number().int(),
  base_price: z.number(),
  mileage: z.number(),
  seats: z.number().int(),
  resale_value: z.number().nullable().optional(),
  features: flexibleObject,
  dimensions: flexibleObject,
  available_cities: z.array(z.string()).nullable().optional(),
  created_at: z.string(),
});
export type Car = z.infer<typeof carSchema>;

/** Mirrors backend `CarDetailOut` (CarOut + variants + ownership). */
export const carDetailSchema = carSchema.extend({
  variants: z.array(carVariantSchema).default([]),
  ownership_costs: z.array(ownershipCostSchema).default([]),
});
export type CarDetail = z.infer<typeof carDetailSchema>;

/** Mirrors backend `CarListResponse`. */
export const carListResponseSchema = z.object({
  items: z.array(carSchema),
  page: z.number().int(),
  page_size: z.number().int(),
  total: z.number().int(),
});
export type CarListResponse = z.infer<typeof carListResponseSchema>;

/** Query params accepted by GET /cars and /cars/search. */
export interface CarFilters {
  q?: string;
  body_type?: string;
  fuel?: string;
  min_price?: number;
  max_price?: number;
  city?: string;
}
