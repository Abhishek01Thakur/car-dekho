import axios, {
  AxiosError,
  type AxiosRequestConfig,
  type InternalAxiosRequestConfig,
} from "axios";

import { env } from "@/lib/env";
import { normalizeError } from "@/lib/schemas/common";
import { useAuthStore } from "@/lib/stores/authStore";

/** Shared axios instance. All app requests go through this. */
export const api = axios.create({
  baseURL: env.apiBaseUrl,
  headers: { "Content-Type": "application/json" },
});

// --- Request: attach the bearer token ------------------------------------- //
api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = useAuthStore.getState().accessToken;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// --- Response: silent refresh on 401, then replay once -------------------- //

// Single-flight: concurrent 401s share one refresh call.
let refreshInFlight: Promise<string> | null = null;

async function refreshAccessToken(): Promise<string> {
  const refreshToken = useAuthStore.getState().refreshToken;
  if (!refreshToken) throw new Error("No refresh token");

  // Use a bare axios call (not `api`) so this request skips the interceptors
  // and can never recurse into another refresh.
  const res = await axios.post(`${env.apiBaseUrl}/auth/refresh`, {
    refresh_token: refreshToken,
  });
  const accessToken = res.data.access_token as string;
  useAuthStore.getState().setTokens(accessToken);
  return accessToken;
}

type RetryableConfig = AxiosRequestConfig & { _retry?: boolean };

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const original = error.config as RetryableConfig | undefined;
    const status = error.response?.status;
    const hasRefreshToken = Boolean(useAuthStore.getState().refreshToken);

    if (status === 401 && original && !original._retry && hasRefreshToken) {
      original._retry = true;
      try {
        refreshInFlight = refreshInFlight ?? refreshAccessToken();
        const newAccess = await refreshInFlight;
        refreshInFlight = null;

        original.headers = {
          ...original.headers,
          Authorization: `Bearer ${newAccess}`,
        };
        return api(original);
      } catch {
        refreshInFlight = null;
        useAuthStore.getState().logout();
        if (typeof window !== "undefined") {
          window.location.href = "/login";
        }
      }
    }

    return Promise.reject(normalizeError(error));
  },
);
