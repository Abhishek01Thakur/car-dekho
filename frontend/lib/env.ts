/**
 * Public runtime config. Only `NEXT_PUBLIC_*` vars are available in the browser.
 *
 * The backend mounts routes at root; NGINX exposes them under `/api` (stripping the
 * prefix). So we keep relative paths in code and only swap this base per environment:
 *   - dev (direct uvicorn): http://localhost:8000
 *   - full stack via NGINX: /api
 */
export const env = {
  apiBaseUrl: process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000",
} as const;
