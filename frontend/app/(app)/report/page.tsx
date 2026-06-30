"use client";

import Link from "next/link";
import { useMemo } from "react";

import { Badge } from "@/components/ui/badge";
import { Button, buttonVariants } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useCarDetails } from "@/lib/hooks/useCars";
import { useDownloadReport, useReport } from "@/lib/hooks/useReport";
import { formatINRShort } from "@/lib/format";
import { formatValue, humanizeKey } from "@/lib/persona";
import type { CarDetail } from "@/lib/schemas/car";

function carName(car: CarDetail | undefined, id: string) {
  return car ? `${car.brand} ${car.model}` : `Car ${id.slice(0, 8)}`;
}

export default function ReportPage() {
  const report = useReport();
  const download = useDownloadReport();
  const sections = report.data?.sections;

  const recIds = useMemo(
    () => sections?.recommendations.map((r) => r.car_id) ?? [],
    [sections],
  );
  const { byId } = useCarDetails(recIds);

  const handleDownload = () => {
    download.mutate(undefined, {
      onSuccess: (res) => {
        if (!res.markdown) return;
        const blob = new Blob([res.markdown], { type: "text/markdown" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "carcompass-report.md";
        a.click();
        URL.revokeObjectURL(url);
      },
    });
  };

  if (report.isLoading) {
    return <Skeleton className="h-96 w-full" />;
  }
  if (report.isError) {
    return <p className="text-destructive">{report.error.detail}</p>;
  }

  const hasProfile = Boolean(sections?.buyer_profile);

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Your buyer report</h1>
          <p className="text-muted-foreground">
            Profile, shortlist, comparison, and cost — in one place.
          </p>
        </div>
        {hasProfile && (
          <div className="flex flex-col items-end gap-1">
            <Button onClick={handleDownload} disabled={download.isPending}>
              {download.isPending ? "Preparing…" : "Download (Markdown)"}
            </Button>
            {download.data?.artifact_task_id && (
              <span className="text-xs text-muted-foreground">
                A PDF is being generated in the background.
              </span>
            )}
            {download.isError && (
              <span className="text-xs text-destructive">{download.error.detail}</span>
            )}
          </div>
        )}
      </div>

      {!hasProfile && (
        <Card>
          <CardContent className="space-y-3 py-6 text-center">
            <p className="text-muted-foreground">
              Your report is empty. Build a profile and generate recommendations first.
            </p>
            <Link href="/chat" className={buttonVariants()}>
              Talk to the advisor
            </Link>
          </CardContent>
        </Card>
      )}

      {sections?.buyer_profile && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Buyer profile</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {sections.buyer_profile.traits.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {sections.buyer_profile.traits.map((t) => (
                  <Badge key={t} variant="secondary">
                    {t}
                  </Badge>
                ))}
              </div>
            )}
            <dl className="space-y-1">
              {Object.entries(sections.buyer_profile.preferences).map(([k, v]) => (
                <div key={k} className="flex justify-between gap-3 text-sm">
                  <dt className="text-muted-foreground">{humanizeKey(k)}</dt>
                  <dd className="text-right font-medium">{formatValue(v)}</dd>
                </div>
              ))}
            </dl>
          </CardContent>
        </Card>
      )}

      {sections && sections.recommendations.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Recommendations</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {sections.recommendations.map((r, i) => (
              <div key={r.car_id} className="space-y-1 border-b pb-3 last:border-0 last:pb-0">
                <div className="flex items-center justify-between gap-2">
                  <Link
                    href={`/cars/${r.car_id}`}
                    className="font-medium text-primary underline"
                  >
                    #{i + 1} {carName(byId.get(r.car_id), r.car_id)}
                  </Link>
                  <Badge variant="outline">{r.match_score}/100</Badge>
                </div>
                {r.reasons.length > 0 && (
                  <p className="text-sm text-muted-foreground">{r.reasons.join("; ")}</p>
                )}
                {r.expected_ownership_cost != null && (
                  <p className="text-sm">
                    <span className="text-muted-foreground">5-year ownership: </span>
                    <span className="font-medium">
                      {formatINRShort(r.expected_ownership_cost)}
                    </span>
                  </p>
                )}
              </div>
            ))}
          </CardContent>
        </Card>
      )}

      {sections?.comparison && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Comparison verdict</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm">{sections.comparison.verdict}</p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
