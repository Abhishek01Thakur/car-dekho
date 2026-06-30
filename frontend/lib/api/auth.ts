import { api } from "@/lib/api/client";
import {
  loginRequestSchema,
  registerRequestSchema,
  registerResponseSchema,
  tokenPairSchema,
  type LoginRequest,
  type RegisterRequest,
} from "@/lib/schemas/auth";

export async function register(payload: RegisterRequest) {
  const body = registerRequestSchema.parse(payload);
  const res = await api.post("/auth/register", body);
  return registerResponseSchema.parse(res.data);
}

export async function login(payload: LoginRequest) {
  const body = loginRequestSchema.parse(payload);
  const res = await api.post("/auth/login", body);
  return tokenPairSchema.parse(res.data);
}

export async function logout() {
  await api.post("/auth/logout");
}
