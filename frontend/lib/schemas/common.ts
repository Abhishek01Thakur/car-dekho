import { AxiosError } from "axios";

/** Normalized API error surfaced to the UI. */
export interface ApiError {
  status: number;
  detail: string;
  /** Field-level messages parsed from a FastAPI 422 (keyed by field name). */
  fieldErrors?: Record<string, string>;
}

interface Pydantic422Item {
  loc: (string | number)[];
  msg: string;
}

/** Convert any thrown value (usually an AxiosError) into a stable ApiError. */
export function normalizeError(error: unknown): ApiError {
  if (error instanceof AxiosError) {
    const status = error.response?.status ?? 0;
    const data = error.response?.data as
      | { detail?: string | Pydantic422Item[] }
      | undefined;

    // FastAPI validation errors come back as detail: [{ loc, msg }, ...]
    if (status === 422 && Array.isArray(data?.detail)) {
      const fieldErrors: Record<string, string> = {};
      for (const item of data.detail) {
        const field = String(item.loc[item.loc.length - 1] ?? "form");
        fieldErrors[field] = item.msg;
      }
      return { status, detail: "Please fix the highlighted fields.", fieldErrors };
    }

    if (typeof data?.detail === "string") {
      return { status, detail: data.detail };
    }

    return {
      status,
      detail: error.message || "Request failed. Please try again.",
    };
  }

  return { status: 0, detail: "Unexpected error. Please try again." };
}
