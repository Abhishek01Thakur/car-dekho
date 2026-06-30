"use client";

import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { useOwnership } from "@/lib/hooks/useOwnership";
import { formatINR } from "@/lib/format";
import type { CarDetail } from "@/lib/schemas/car";

function Row({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="flex justify-between border-b py-1.5 text-sm last:border-0">
      <span className="text-muted-foreground">{label}</span>
      <span className="font-medium">{value}</span>
    </div>
  );
}

export function OwnershipCalculator({ car }: { car: CarDetail }) {
  const initial = car.ownership_costs[0];
  const [variantId, setVariantId] = useState("");
  const [km, setKm] = useState<number>(initial?.annual_running_km ?? 12000);
  const ownership = useOwnership();

  // Show the live estimate if available, else the stored breakdown.
  const data = ownership.data ?? (initial ? { ...initial, summary: null } : null);

  const estimate = () =>
    ownership.mutate({
      car_id: car.id,
      variant_id: variantId || undefined,
      annual_running_km: km,
    });

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">Ownership cost estimate</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          {car.variants.length > 0 && (
            <div className="space-y-2">
              <Label htmlFor="variant">Variant</Label>
              <Select
                id="variant"
                value={variantId}
                onChange={(e) => setVariantId(e.target.value)}
              >
                <option value="">Base</option>
                {car.variants.map((v) => (
                  <option key={v.id} value={v.id}>
                    {v.name}
                  </option>
                ))}
              </Select>
            </div>
          )}
          <div className="space-y-2">
            <Label htmlFor="km">Annual running (km)</Label>
            <Input
              id="km"
              type="number"
              inputMode="numeric"
              value={km}
              onChange={(e) => setKm(Number(e.target.value) || 0)}
            />
          </div>
        </div>

        <Button onClick={estimate} disabled={ownership.isPending}>
          {ownership.isPending ? "Estimating…" : "Estimate"}
        </Button>

        {ownership.isError && (
          <p className="text-sm text-destructive">{ownership.error.detail}</p>
        )}

        {data ? (
          <div className="space-y-1">
            <Row label="Fuel" value={formatINR(data.fuel_cost)} />
            <Row label="Insurance" value={formatINR(data.insurance)} />
            <Row label="Maintenance" value={formatINR(data.maintenance)} />
            <Row label="Service" value={formatINR(data.service)} />
            <Row label="Depreciation" value={formatINR(data.depreciation)} />
            <Row
              label={`5-year total @ ${data.annual_running_km.toLocaleString("en-IN")} km/yr`}
              value={
                <span className="text-base font-semibold">
                  {formatINR(data.five_year_total)}
                </span>
              }
            />
            {data.summary && (
              <p className="pt-2 text-sm text-muted-foreground">{data.summary}</p>
            )}
          </div>
        ) : (
          <p className="text-sm text-muted-foreground">
            No ownership data available for this car yet.
          </p>
        )}
      </CardContent>
    </Card>
  );
}
