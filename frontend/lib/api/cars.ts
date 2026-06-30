import { api } from "@/lib/api/client";
import {
  carDetailSchema,
  carListResponseSchema,
  type CarFilters,
} from "@/lib/schemas/car";

function toParams(filters: CarFilters, page: number, pageSize: number) {
  const params: Record<string, string | number> = { page, page_size: pageSize };
  for (const [key, value] of Object.entries(filters)) {
    if (value !== undefined && value !== "" && value !== null) {
      params[key] = value as string | number;
    }
  }
  return params;
}

export async function listCars(filters: CarFilters, page = 1, pageSize = 12) {
  const res = await api.get("/cars", { params: toParams(filters, page, pageSize) });
  return carListResponseSchema.parse(res.data);
}

export async function searchCars(
  q: string,
  filters: CarFilters,
  page = 1,
  pageSize = 12,
) {
  const res = await api.get("/cars/search", {
    params: { ...toParams(filters, page, pageSize), q },
  });
  return carListResponseSchema.parse(res.data);
}

export async function getCar(id: string) {
  const res = await api.get(`/cars/${id}`);
  return carDetailSchema.parse(res.data);
}
