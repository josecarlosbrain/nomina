import { test, expect } from "@playwright/test";
import { getToken as login, get } from "./helpers";

let token: string;

test.beforeAll(async ({ request }) => {
  token = await login(request);
});

// S2. Auditoría existe
test("S2 — endpoint auditoria responde", async ({ request }) => {
  const res = await get(request, token, "/api/v1/auditoria?limite=5");
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(Array.isArray(body)).toBeTruthy();
});

// Health check
test("Health — sistema operativo", async ({ request }) => {
  const res = await request.get("http://localhost:8765/health");
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.status).toBe("ok");
});

// Tipos de nomina tienen quincena_descuentos
test("Config — tipos nomina parametrizados", async ({ request }) => {
  const res = await get(request, token, "/api/v1/config/tipos-nomina");
  expect(res.ok()).toBeTruthy();
  const tipos = await res.json();
  for (const t of tipos) {
    expect(t.quincena_descuentos).toBeTruthy();
    expect(["PRIMERA", "SEGUNDA", "AMBAS"]).toContain(t.quincena_descuentos);
  }
});

// Conceptos de ley cargados
test("Config — 18 conceptos de ley", async ({ request }) => {
  const res = await get(request, token, "/api/v1/config/conceptos");
  expect(res.ok()).toBeTruthy();
  const conceptos = await res.json();
  expect(conceptos.length).toBeGreaterThanOrEqual(18);

  // Verificar grupos
  const grupos = new Set(conceptos.map((c: any) => c.grupo));
  expect(grupos.has("DEVENGOS")).toBeTruthy();
  expect(grupos.has("SEGURIDAD_SOCIAL")).toBeTruthy();
  expect(grupos.has("PARAFISCALES")).toBeTruthy();
  expect(grupos.has("APORTES_EMPLEADOR")).toBeTruthy();
  expect(grupos.has("RETENCION")).toBeTruthy();
});
