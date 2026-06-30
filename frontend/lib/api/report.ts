import { api } from "@/lib/api/client";
import {
  reportResponseSchema,
  type ReportFormat,
} from "@/lib/schemas/report";

/**
 * GET /report — auth required. `json` returns inline sections; `md`/`pdf` also
 * return rendered markdown and enqueue an async Celery artifact (`artifact_task_id`).
 * There is no synchronous file URL — `md` markdown is downloaded client-side.
 */
export async function getReport(format: ReportFormat = "json", sessionId?: string | null) {
  const res = await api.get("/report", {
    params: { format, ...(sessionId ? { session_id: sessionId } : {}) },
  });
  return reportResponseSchema.parse(res.data);
}
