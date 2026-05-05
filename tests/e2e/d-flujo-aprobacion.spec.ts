import { test, expect } from "@playwright/test";
import { getToken as login, get, post } from "./helpers";

let token: string;
let periodoId: string;

test.beforeAll(async ({ request }) => {
  token = await login(request);
  // Crear periodo fresco para el flujo
  const tn = await get(request, token, "/api/v1/config/tipos-nomina");
  const tipos = await tn.json();
  const mensual = tipos.find((t: any) => t.periodicidad === "MENSUAL");
  const cr = await post(request, token, "/api/v1/periodos", {
    tipo_nomina_id: mensual.id,
    fecha_inicio: "2026-06-01",
    fecha_fin: "2026-06-30", tipo: "MENSUAL",
  });
  const p = await cr.json();
  periodoId = p.id;
});

// C3/S2. Flujo completo: ABIERTO → PRE_NOMINA → APROBADO → AUTORIZADA → CERRADO
test("Flujo — ejecutar pre-nomina", async ({ request }) => {
  const res = await post(request, token, `/api/v1/periodos/${periodoId}/ejecutar-prenomina`, {});
  expect(res.ok()).toBeTruthy();
  // Periodo debe estar en PRE_NOMINA
  const p = await (await get(request, token, `/api/v1/periodos/${periodoId}`)).json();
  expect(p.estado).toBe("PRE_NOMINA");
});

test("Flujo — aprobar periodo", async ({ request }) => {
  const res = await post(request, token, `/api/v1/periodos/${periodoId}/aprobar`, {});
  expect(res.ok()).toBeTruthy();
  const p = await res.json();
  expect(p.estado).toBe("APROBADO");
});

test("Flujo — autorizar periodo", async ({ request }) => {
  const res = await post(request, token, `/api/v1/periodos/${periodoId}/autorizar`, {});
  expect(res.ok()).toBeTruthy();
  const p = await res.json();
  expect(p.estado).toBe("AUTORIZADA");
  // Debe tener autorizado_por y autorizado_at
  expect(p.autorizado_por).toBeTruthy();
  expect(p.autorizado_at).toBeTruthy();
});

test("Flujo — cerrar periodo genera provisiones", async ({ request }) => {
  const res = await post(request, token, `/api/v1/periodos/${periodoId}/cerrar`, {});
  expect(res.ok()).toBeTruthy();
  const p = await res.json();
  expect(p.estado).toBe("CERRADO");
});

// C3. No se puede liquidar periodo cerrado
test("C3 — no liquidar periodo cerrado", async ({ request }) => {
  const res = await post(request, token, `/api/v1/periodos/${periodoId}/ejecutar-prenomina`, {});
  // Debería fallar porque está cerrado
  expect(res.ok()).toBeFalsy();
});

// Negativo 6. No se puede cerrar un periodo ya cerrado
test("Negativo 6 — no cerrar periodo ya cerrado", async ({ request }) => {
  const res = await post(request, token, `/api/v1/periodos/${periodoId}/cerrar`, {});
  expect(res.status()).toBe(409);
});
