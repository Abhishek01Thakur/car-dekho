import { api } from "@/lib/api/client";
import {
  ownershipResponseSchema,
  type OwnershipRequest,
} from "@/lib/schemas/ownership";

/** POST /ownership — public. 404 if no ownership data exists for the car/variant. */
export async function estimateOwnership(payload: OwnershipRequest) {
  const res = await api.post("/ownership", {
    car_id: payload.car_id,
    ...(payload.variant_id ? { variant_id: payload.variant_id } : {}),
    ...(payload.annual_running_km != null
      ? { annual_running_km: payload.annual_running_km }
      : {}),
  });
  return ownershipResponseSchema.parse(res.data);
}
