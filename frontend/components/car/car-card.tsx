import Link from "next/link";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatINRShort } from "@/lib/format";
import type { Car } from "@/lib/schemas/car";

export function CarCard({ car }: { car: Car }) {
  return (
    <Link href={`/cars/${car.id}`} className="group">
      <Card className="h-full transition-shadow group-hover:shadow-md">
        <CardHeader>
          <div className="flex items-start justify-between gap-2">
            <CardTitle className="text-lg">
              {car.brand} {car.model}
            </CardTitle>
            <Badge variant="secondary">{"★".repeat(Math.max(0, car.safety_rating))}</Badge>
          </div>
          <p className="text-sm text-muted-foreground">
            {car.body_type} · {car.fuel} · {car.transmission}
          </p>
        </CardHeader>
        <CardContent className="space-y-3">
          <p className="text-2xl font-semibold">{formatINRShort(car.base_price)}</p>
          <div className="flex flex-wrap gap-2 text-xs text-muted-foreground">
            <span>{car.mileage} kmpl</span>
            <span>·</span>
            <span>{car.seats} seats</span>
          </div>
        </CardContent>
      </Card>
    </Link>
  );
}
