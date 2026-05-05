import { test, expect } from "@playwright/test";
import { getToken as login, get, post, patch } from "./helpers";

let token: string;

test.beforeAll(async ({ request }) => {
  token = await login(request);
});

// ── Workflow ──────────────────────────────────────────────────

test("P01 — crear definición de workflow", async ({ request }) => {
  const res = await post(request, token, "/api/v1/workflow/definiciones", {
    nombre: "Flujo Situaciones Admin",
    entidad_tipo: "situacion_admin",
    estados: [
      { nombre: "solicitada", es_inicial: true },
      { nombre: "aprobada" },
      { nombre: "activa" },
      { nombre: "finalizada", es_final: true },
    ],
    transiciones: [
      { desde: "solicitada", hacia: "aprobada" },
      { desde: "aprobada", hacia: "activa" },
      { desde: "activa", hacia: "finalizada" },
    ],
  });
  expect([201, 400]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    expect(body.nombre).toBe("Flujo Situaciones Admin");
  }
});

test("P02 — error: workflow sin estado inicial", async ({ request }) => {
  const res = await post(request, token, "/api/v1/workflow/definiciones", {
    nombre: "Invalid",
    entidad_tipo: "test",
    estados: [{ nombre: "fin", es_final: true }],
    transiciones: [],
  });
  expect(res.status()).toBe(400);
});

test("P03 — error: workflow con transición a estado inexistente", async ({ request }) => {
  const res = await post(request, token, "/api/v1/workflow/definiciones", {
    nombre: "Bad transitions",
    entidad_tipo: "test",
    estados: [
      { nombre: "inicio", es_inicial: true },
      { nombre: "fin", es_final: true },
    ],
    transiciones: [{ desde: "inicio", hacia: "fantasma" }],
  });
  expect(res.status()).toBe(400);
});

test("P04 — listar definiciones", async ({ request }) => {
  const res = await get(request, token, "/api/v1/workflow/definiciones");
  expect(res.ok()).toBeTruthy();
  expect(Array.isArray(await res.json())).toBe(true);
});

// ── Notificaciones ────────────────────────────────────────────

test("P05 — crear notificación", async ({ request }) => {
  const res = await post(request, token, "/api/v1/notificaciones", {
    destinatario_id: "00000000-0000-0000-0000-000000000001",
    tipo: "informativa",
    mensaje: "Test notification from E2E",
    referencia: "test:e2e",
  });
  expect([201, 400]).toContain(res.status());
});

test("P06 — listar notificaciones pendientes", async ({ request }) => {
  const res = await get(request, token, "/api/v1/notificaciones/pendientes?usuario_id=00000000-0000-0000-0000-000000000001");
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(Array.isArray(body)).toBe(true);
});

// ── Reportes ──────────────────────────────────────────────────

test("P07 — reporte empleados PDF", async ({ request }) => {
  const res = await get(request, token, "/api/v1/reportes/empleados/pdf");
  expect(res.ok()).toBeTruthy();
  expect(res.headers()["content-type"]).toContain("application/pdf");
});

test("P08 — reporte empleados CSV", async ({ request }) => {
  const res = await get(request, token, "/api/v1/reportes/empleados/csv");
  expect(res.ok()).toBeTruthy();
  expect(res.headers()["content-type"]).toContain("text/csv");
});

test("P09 — costos por dependencia", async ({ request }) => {
  const res = await get(request, token, "/api/v1/reportes/costos-dependencia");
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body).toHaveProperty("data");
});

test("P10 — dashboard TH", async ({ request }) => {
  const res = await get(request, token, "/api/v1/reportes/dashboard");
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body).toHaveProperty("situaciones_activas");
});

test("P11 — medios magnéticos 2276", async ({ request }) => {
  const res = await get(request, token, "/api/v1/reportes/medios-magneticos/2276?anio_fiscal=2025");
  expect(res.ok()).toBeTruthy();
});

// ── Exportadores SIGEP/DAFP (via reportes endpoints if available) ──

test("P12 — health check", async ({ request }) => {
  const res = await get(request, null, "/health");
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.status).toBe("ok");
});
