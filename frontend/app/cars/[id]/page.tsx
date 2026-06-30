"use client";

import Link from "next/link";
import { useParams } from "next/navigation";

import { OwnershipCalculator } from "@/components/car/ownership-calculator";
import { ReviewSummary } from "@/components/car/review-summary";
import { VariantAdvice } from "@/components/car/variant-advice";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useCar } from "@/lib/hooks/useCars";
import { formatINRShort } from "@/lib/format";

function Spec({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="space-y-0.5">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className="text-sm font-medium">{value}</p>
    </div>
  );
}

export default function CarDetailPage() {
  const params = useParams<{ id: string }>();
  const id = params?.id;
  const { data: car, isLoading, isError, error } = useCar(id);

  if (isLoading) {
    return <Skeleton className="h-96 w-full" />;
  }
  if (isError) {
    return (
      <div className="space-y-4">
        <p className="text-destructive">{error.detail}</p>
        <Link href="/cars" className={buttonVariants({ variant: "outline" })}>
          Back to catalog
        </Link>
      </div>
    );
  }
  if (!car) return null;

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-2">
          <Link
            href="/cars"
            className="text-sm text-muted-foreground hover:text-foreground"
          >
            ← Back to catalog
          </Link>
          <h1 className="text-3xl font-bold tracking-tight">
            {car.brand} {car.model}
          </h1>
          <div className="flex flex-wrap gap-2">
            <Badge variant="secondary">{car.body_type}</Badge>
            <Badge variant="secondary">{car.fuel}</Badge>
            <Badge variant="secondary">{car.transmission}</Badge>
            <Badge variant="outline">{"★".repeat(Math.max(0, car.safety_rating))} safety</Badge>
          </div>
        </div>
        <p className="text-3xl font-semibold">{formatINRShort(car.base_price)}</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Specifications</CardTitle>
        </CardHeader>
        <CardContent className="grid grid-cols-2 gap-4 sm:grid-cols-4">
          <Spec label="Mileage" value={`${car.mileage} kmpl`} />
          <Spec label="Seats" value={car.seats} />
          <Spec label="Safety" value={`${car.safety_rating} / 5`} />
          <Spec
            label="Resale value"
            value={car.resale_value != null ? formatINRShort(car.resale_value) : "—"}
          />
          {car.available_cities && car.available_cities.length > 0 && (
            <div className="col-span-2 space-y-0.5 sm:col-span-4">
              <p className="text-xs text-muted-foreground">Available in</p>
              <p className="text-sm font-medium">{car.available_cities.join(", ")}</p>
            </div>
          )}
        </CardContent>
      </Card>

      {car.variants.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Variants</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            {car.variants.map((v) => (
              <div
                key={v.id}
                className="flex items-center justify-between border-b py-2 last:border-0"
              >
                <div>
                  <p className="text-sm font-medium">{v.name}</p>
                  <p className="text-xs text-muted-foreground">{v.tier}</p>
                </div>
                <p className="text-sm font-semibold">{formatINRShort(v.price)}</p>
              </div>
            ))}
          </CardContent>
        </Card>
      )}

      <OwnershipCalculator car={car} />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <ReviewSummary carId={car.id} />
        {car.variants.length > 0 && (
          <VariantAdvice carId={car.id} variants={car.variants} />
        )}
      </div>
    </div>
  );
}
