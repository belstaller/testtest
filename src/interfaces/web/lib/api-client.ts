/**
 * API client — src/interfaces/web/lib/api-client.ts
 *
 * Thin wrapper around fetch for communicating with the FastAPI backend.
 * All API calls originate from here to keep base URL configuration
 * in one place.
 *
 * This is an interfaces-layer concern — it lives here and is never
 * imported from domain or application code.
 */

import type {
  CreateUserPayload,
  UpdateUserPayload,
  User,
  UserListResponse,
} from "@/types/user";

const BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(
  path: string,
  options?: RequestInit,
): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers ?? {}),
    },
    ...options,
  });

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new ApiError(
      res.status,
      body.detail ?? `Request failed with status ${res.status}`,
    );
  }

  return res.json() as Promise<T>;
}

// ── User endpoints ─────────────────────────────────────────────────────── //

export const userApi = {
  list: (params?: { limit?: number; offset?: number; active_only?: boolean }) => {
    const qs = new URLSearchParams();
    if (params?.limit !== undefined) qs.set("limit", String(params.limit));
    if (params?.offset !== undefined) qs.set("offset", String(params.offset));
    if (params?.active_only !== undefined)
      qs.set("active_only", String(params.active_only));
    return request<UserListResponse>(`/api/users/?${qs.toString()}`);
  },

  get: (userId: string) => request<User>(`/api/users/${userId}`),

  create: (payload: CreateUserPayload) =>
    request<User>("/api/users/", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  update: (userId: string, payload: UpdateUserPayload) =>
    request<User>(`/api/users/${userId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  deactivate: (userId: string, requestingUserId: string) =>
    request<User>(
      `/api/users/${userId}/deactivate?requesting_user_id=${requestingUserId}`,
      { method: "POST" },
    ),
};

export { ApiError };
