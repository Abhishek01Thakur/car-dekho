import { api } from "@/lib/api/client";
import { userSchema, userUpdateSchema, type UserUpdate } from "@/lib/schemas/user";

export async function getMe() {
  const res = await api.get("/users/me");
  return userSchema.parse(res.data);
}

export async function updateMe(payload: UserUpdate) {
  const body = userUpdateSchema.parse(payload);
  const res = await api.put("/users/me", body);
  return userSchema.parse(res.data);
}
