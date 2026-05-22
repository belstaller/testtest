/**
 * Frontend type definitions for the User resource.
 *
 * These mirror the UserResponse / UserListResponse Pydantic models
 * on the backend.  They are interface-layer types — they should never
 * be used in domain or application logic.
 */

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: "admin" | "member" | "viewer";
  is_active: boolean;
  created_at: string; // ISO 8601 string
  updated_at: string; // ISO 8601 string
}

export interface UserListResponse {
  items: User[];
  total: number;
  limit: number;
  offset: number;
}

export interface CreateUserPayload {
  email: string;
  full_name: string;
  role: "admin" | "member" | "viewer";
}

export interface UpdateUserPayload {
  full_name?: string;
  role?: "admin" | "member" | "viewer";
}
