"use client";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import type { CarFilters } from "@/lib/schemas/car";

const BODY_TYPES = ["Hatchback", "Sedan", "SUV", "MUV", "Crossover"];
const FUELS = ["Petrol", "Diesel", "CNG", "Electric", "Hybrid"];

interface Props {
  filters: CarFilters;
  onChange: (patch: Partial<CarFilters>) => void;
  onReset: () => void;
}

/** Presentational filter bar. Numeric inputs are parsed to numbers (or undefined). */
export function CarFilters({ filters, onChange, onReset }: Props) {
  const num = (v: string): number | undefined => {
    const n = Number(v);
    return v === "" || Number.isNaN(n) ? undefined : n;
  };

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <div className="space-y-2 sm:col-span-2 lg:col-span-3">
        <Label htmlFor="q">Search</Label>
        <Input
          id="q"
          placeholder="Brand or model (e.g. Hyundai, Creta)"
          value={filters.q ?? ""}
          onChange={(e) => onChange({ q: e.target.value })}
        />
      </div>

      <div className="space-y-2">
        <Label htmlFor="body_type">Body type</Label>
        <Select
          id="body_type"
          value={filters.body_type ?? ""}
          onChange={(e) => onChange({ body_type: e.target.value || undefined })}
        >
          <option value="">Any</option>
          {BODY_TYPES.map((b) => (
            <option key={b} value={b}>
              {b}
            </option>
          ))}
        </Select>
      </div>

      <div className="space-y-2">
        <Label htmlFor="fuel">Fuel</Label>
        <Select
          id="fuel"
          value={filters.fuel ?? ""}
          onChange={(e) => onChange({ fuel: e.target.value || undefined })}
        >
          <option value="">Any</option>
          {FUELS.map((f) => (
            <option key={f} value={f}>
              {f}
            </option>
          ))}
        </Select>
      </div>

      <div className="space-y-2">
        <Label htmlFor="city">City</Label>
        <Input
          id="city"
          placeholder="e.g. Mumbai"
          value={filters.city ?? ""}
          onChange={(e) => onChange({ city: e.target.value || undefined })}
        />
      </div>

      <div className="space-y-2">
        <Label htmlFor="min_price">Min price (₹)</Label>
        <Input
          id="min_price"
          type="number"
          inputMode="numeric"
          value={filters.min_price ?? ""}
          onChange={(e) => onChange({ min_price: num(e.target.value) })}
        />
      </div>

      <div className="space-y-2">
        <Label htmlFor="max_price">Max price (₹)</Label>
        <Input
          id="max_price"
          type="number"
          inputMode="numeric"
          value={filters.max_price ?? ""}
          onChange={(e) => onChange({ max_price: num(e.target.value) })}
        />
      </div>

      <div className="flex items-end">
        <Button variant="outline" onClick={onReset} className="w-full">
          Reset filters
        </Button>
      </div>
    </div>
  );
}
