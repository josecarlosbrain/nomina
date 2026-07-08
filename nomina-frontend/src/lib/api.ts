/**
 * Cliente HTTP del backend nómina.
 * Inyecta Bearer token automáticamente y emite eventos de 401 para que
 * el AuthProvider deslogee cuando el token expire.
 */
export const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? (
  typeof window !== "undefined" && window.location.hostname !== "localhost"
    ? `${window.location.protocol}//${window.location.hostname}:8765`
    : "http://localhost:8765"
);

class ApiError extends Error {
  status: number;
  detail: unknown;
  constructor(status: number, message: string, detail: unknown) {
    super(message);
    this.status = status;
    this.detail = detail;
  }
}
export { ApiError };

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("nomina:access_token");
}

function getTenantIdFromToken(): string | null {
  const token = getToken();
  if (!token) return null;
  const claims = decodeJwt(token);
  return claims?.tenant_id ?? null;
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export async function api<T = any>(
  path: string,
  init: RequestInit & { json?: unknown; auth?: boolean } = {}
): Promise<T> {
  const { json, auth = true, headers, ...rest } = init;
  const h = new Headers(headers);
  if (json !== undefined) {
    h.set("content-type", "application/json");
    rest.body = JSON.stringify(json);
  }
  if (auth) {
    const token = getToken();
    if (token) h.set("authorization", `Bearer ${token}`);
  }
  if (!h.has("x-tenant-id")) {
    const tenantId = getTenantIdFromToken();
    if (tenantId) h.set("x-tenant-id", tenantId);
  }

  const res = await fetch(`${API_BASE}${path}`, { ...rest, headers: h });
  const text = await res.text();
  let parsed: unknown;
  try {
    parsed = text ? JSON.parse(text) : null;
  } catch {
    parsed = text;
  }

  if (!res.ok) {
    if (res.status === 401 && typeof window !== "undefined" && auth) {
      window.dispatchEvent(new CustomEvent("nomina:unauthorized"));
    }
    const detail =
      (parsed as { detail?: unknown } | null)?.detail ?? parsed ?? res.statusText;
    throw new ApiError(
      res.status,
      typeof detail === "string" ? detail : `HTTP ${res.status}`,
      detail
    );
  }
  return parsed as T;
}

// ----- Tipos compartidos -----

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: "bearer";
}

export interface JwtClaims {
  sub: string;
  rol: string;
  tenant_id: string | null;
  mfa_verified: boolean;
  exp: number;
  iat: number;
}

export function decodeJwt(token: string): JwtClaims | null {
  try {
    const payload = token.split(".")[1];
    const json = atob(payload.replace(/-/g, "+").replace(/_/g, "/"));
    return JSON.parse(json);
  } catch {
    return null;
  }
}

// ----- Helpers de formato -----

export const fmtCOP = (value: number | string) => {
  const n = typeof value === "string" ? Number(value) : value;
  if (Number.isNaN(n)) return "—";
  return new Intl.NumberFormat("es-CO", {
    style: "currency",
    currency: "COP",
    maximumFractionDigits: 0,
  }).format(n);
};

export const fmtNum = (value: number | string, digits = 0) => {
  const n = typeof value === "string" ? Number(value) : value;
  if (Number.isNaN(n)) return "—";
  return new Intl.NumberFormat("es-CO", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(n);
};

export const fmtDate = (iso: string) => {
  // Parse as local date (not UTC) to avoid timezone shift
  const [y, m, d] = iso.split("-").map(Number);
  const date = new Date(y, m - 1, d);
  return new Intl.DateTimeFormat("es-CO", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  }).format(date);
};
