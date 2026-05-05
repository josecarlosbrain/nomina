import { APIRequestContext } from "@playwright/test";

const API = "http://localhost:8765";
const TENANT_ID = "00000000-0000-0000-0000-000000000001";

// Pre-seeded test data IDs
export const PERSONA_ID = "00000000-0000-0000-0000-000000000003";
export const CARGO_ID = "00000000-0000-0000-0000-000000000004";
export const VINCULACION_ID = "00000000-0000-0000-0000-000000000005";
export const NIVEL_PROFESIONAL_ID = "00000000-0000-0000-0000-100000000004";

let _cachedToken: string | null = null;

export async function getToken(request: APIRequestContext): Promise<string | null> {
  if (_cachedToken) return _cachedToken;
  try {
    const res = await request.post(`${API}/api/v1/auth/login`, {
      data: { email: "admin@nomina.local", password: "Admin123!" },
    });
    if (res.ok()) {
      const body = await res.json();
      _cachedToken = body.access_token;
      return _cachedToken;
    }
  } catch {}
  return null;
}

export function headers(token: string | null) {
  const h: Record<string, string> = { "X-Tenant-Id": TENANT_ID };
  if (token) h["Authorization"] = `Bearer ${token}`;
  return h;
}

export async function get(request: APIRequestContext, token: string | null, path: string) {
  return request.get(`${API}${path}`, { headers: headers(token) });
}

export async function post(request: APIRequestContext, token: string | null, path: string, data: any) {
  return request.post(`${API}${path}`, { headers: headers(token), data });
}

export async function patch(request: APIRequestContext, token: string | null, path: string, data: any) {
  return request.patch(`${API}${path}`, { headers: headers(token), data });
}

export async function put(request: APIRequestContext, token: string | null, path: string, data: any) {
  return request.put(`${API}${path}`, { headers: headers(token), data });
}
