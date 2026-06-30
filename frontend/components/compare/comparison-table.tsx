import { formatINRShort } from "@/lib/format";
import { formatValue, humanizeKey } from "@/lib/persona";
import type { CompareRow } from "@/lib/schemas/compare";

const MONEY_DIMS = new Set(["price", "ownership_cost", "resale"]);

function formatCell(dim: string, value: unknown): string {
  if (value === null || value === undefined) return "—";
  if (typeof value === "number") {
    if (MONEY_DIMS.has(dim)) return formatINRShort(value);
    if (dim === "mileage") return `${value} kmpl`;
    if (dim === "safety") return `${value} / 5`;
  }
  return formatValue(value);
}

function carLabel(row: CompareRow): string {
  if (row.brand || row.model) return `${row.brand ?? ""} ${row.model ?? ""}`.trim();
  return row.car_id ? `Car ${row.car_id.slice(0, 8)}` : "Car";
}

export function ComparisonTable({
  dimensions,
  rows,
}: {
  dimensions: string[];
  rows: CompareRow[];
}) {
  // Only show dimensions that at least one car carries a value for.
  const visibleDims = dimensions.filter((d) =>
    rows.some((r) => r[d] !== undefined && r[d] !== null),
  );

  return (
    <div className="overflow-x-auto rounded-lg border">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b bg-muted/50">
            <th className="p-3 text-left font-medium">Dimension</th>
            {rows.map((row, i) => (
              <th key={row.car_id ?? i} className="p-3 text-left font-medium">
                {carLabel(row)}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {visibleDims.map((dim) => (
            <tr key={dim} className="border-b last:border-0">
              <td className="p-3 text-muted-foreground">{humanizeKey(dim)}</td>
              {rows.map((row, i) => (
                <td key={row.car_id ?? i} className="p-3">
                  {formatCell(dim, row[dim])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
