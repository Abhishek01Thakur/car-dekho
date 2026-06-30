import Link from "next/link";

import { ScoreRing } from "@/components/recommendations/score-ring";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { formatINRShort } from "@/lib/format";
import type { CarDetail } from "@/lib/schemas/car";
import type { RecommendationItem } from "@/lib/schemas/recommend";

interface Props {
  rank: number;
  item: RecommendationItem;
  carsById: Map<string, CarDetail>;
}

function carName(car: CarDetail | undefined, fallbackId: string) {
  return car ? `${car.brand} ${car.model}` : `Car ${fallbackId.slice(0, 8)}`;
}

export function RecommendationCard({ rank, item, carsById }: Props) {
  const car = carsById.get(item.car_id);

  return (
    <Card>
      <CardHeader>
        <div className="flex items-start justify-between gap-4">
          <div className="space-y-1">
            <p className="text-xs font-medium text-muted-foreground">#{rank} pick</p>
            <CardTitle className="text-xl">{carName(car, item.car_id)}</CardTitle>
            {car && (
              <p className="text-sm text-muted-foreground">
                {car.body_type} · {car.fuel} · {formatINRShort(car.base_price)}
              </p>
            )}
          </div>
          <ScoreRing score={item.match_score} />
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        {item.reasons.length > 0 && (
          <div className="space-y-1">
            <p className="text-sm font-medium">Why this car</p>
            <ul className="list-inside list-disc text-sm text-muted-foreground">
              {item.reasons.map((r, i) => (
                <li key={i}>{r}</li>
              ))}
            </ul>
          </div>
        )}

        {(item.pros.length > 0 || item.cons.length > 0) && (
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            {item.pros.length > 0 && (
              <div className="space-y-1">
                <p className="text-sm font-medium text-green-600">Pros</p>
                <ul className="list-inside list-disc text-sm text-muted-foreground">
                  {item.pros.map((p, i) => (
                    <li key={i}>{p}</li>
                  ))}
                </ul>
              </div>
            )}
            {item.cons.length > 0 && (
              <div className="space-y-1">
                <p className="text-sm font-medium text-amber-600">Cons</p>
                <ul className="list-inside list-disc text-sm text-muted-foreground">
                  {item.cons.map((c, i) => (
                    <li key={i}>{c}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {(item.suitable_for.length > 0 || item.unsuitable_for.length > 0) && (
          <div className="flex flex-wrap gap-2">
            {item.suitable_for.map((s) => (
              <Badge key={`s-${s}`} variant="secondary">
                ✓ {s}
              </Badge>
            ))}
            {item.unsuitable_for.map((u) => (
              <Badge key={`u-${u}`} variant="outline">
                ✗ {u}
              </Badge>
            ))}
          </div>
        )}

        {item.expected_ownership_cost && (
          <p className="text-sm">
            <span className="text-muted-foreground">5-year ownership: </span>
            <span className="font-medium">
              {formatINRShort(item.expected_ownership_cost.five_year_total)}
            </span>
          </p>
        )}

        {item.alternatives.length > 0 && (
          <div className="space-y-1">
            <p className="text-sm font-medium">Also consider</p>
            <div className="flex flex-wrap gap-2">
              {item.alternatives.map((altId) => (
                <Link
                  key={altId}
                  href={`/cars/${altId}`}
                  className="text-sm text-primary underline"
                >
                  {carName(carsById.get(altId), altId)}
                </Link>
              ))}
            </div>
          </div>
        )}

        <Link
          href={`/cars/${item.car_id}`}
          className={buttonVariants({ variant: "outline", className: "w-full" })}
        >
          View full details
        </Link>
      </CardContent>
    </Card>
  );
}
