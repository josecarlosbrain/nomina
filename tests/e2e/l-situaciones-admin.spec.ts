import { test, expect } from "@playwright/test";
import { getToken as login, get, post, patch } from "./helpers";

let token: string;
let vinculacionId: string;
let situacionId: string;

test.beforeAll(async ({ request }) => {
  token = await login(request);
  const personas = await get(request, token, "/api/v1/maestros/personas");
  const body = await personas.json();
  if (body.length > 0) {
    const vincs = await get(request, token, `/api/v1/maestros/vinculaciones?persona_id=${body[0].id}`);
    const vBody = await vincs.json();
    if (vBody.length > 0) vinculacionId = vBody[0].id;
  }
});

// ── CRUD ──────────────────────────────────────────────────────

test("L01 — crear situación administrativa (comisión de servicios)", async ({ request }) => {
  if (!vinculacionId) test.skip();
  const res = await post(request, token, `/api/v1/situaciones-administrativas/${vinculacionId}`, {
    tipo: "comision_servicios",
    fecha_inicio: "2026-07-01",
    fecha_fin: "2026-09-30",
    acto_administrativo: "Res. 100/2026",
    motivo: "Asignación temporal a otra dependencia",
  });
  expect([201, 409]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    situacionId = body.id;
    expect(body.estado).toBe("solicitada");
    expect(body.impacto_nomina).toBe("ninguno");
    expect(body.dias).toBeGreaterThan(0);
  }
});

test("L02 — crear situación tipo suspensión (impacto total)", async ({ request }) => {
  if (!vinculacionId) test.skip();
  const res = await post(request, token, `/api/v1/situaciones-administrativas/${vinculacionId}`, {
    tipo: "suspension",
    fecha_inicio: "2026-10-01",
    fecha_fin: "2026-10-15",
    acto_administrativo: "Res. 200/2026",
    motivo: "Proceso disciplinario",
  });
  expect([201, 409]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    expect(body.impacto_nomina).toBe("total");
  }
});

test("L03 — crear situación tipo licencia no remunerada (impacto proporcional)", async ({ request }) => {
  if (!vinculacionId) test.skip();
  const res = await post(request, token, `/api/v1/situaciones-administrativas/${vinculacionId}`, {
    tipo: "licencia_no_remunerada",
    fecha_inicio: "2026-11-01",
    fecha_fin: "2026-11-30",
    acto_administrativo: "Res. 300/2026",
  });
  expect([201, 409]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    expect(body.impacto_nomina).toBe("proporcional");
  }
});

// ── State Machine ─────────────────────────────────────────────

test("L04 — transición solicitada → aprobada", async ({ request }) => {
  if (!situacionId) test.skip();
  const res = await patch(request, token, `/api/v1/situaciones-administrativas/cambiar-estado/${situacionId}`, {
    estado: "aprobada",
  });
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.estado).toBe("aprobada");
});

test("L05 — transición aprobada → activa", async ({ request }) => {
  if (!situacionId) test.skip();
  const res = await patch(request, token, `/api/v1/situaciones-administrativas/cambiar-estado/${situacionId}`, {
    estado: "activa",
  });
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.estado).toBe("activa");
});

test("L06 — transición activa → finalizada", async ({ request }) => {
  if (!situacionId) test.skip();
  const res = await patch(request, token, `/api/v1/situaciones-administrativas/cambiar-estado/${situacionId}`, {
    estado: "finalizada",
  });
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.estado).toBe("finalizada");
});

test("L07 — error: transición inválida (finalizada → activa)", async ({ request }) => {
  if (!situacionId) test.skip();
  const res = await patch(request, token, `/api/v1/situaciones-administrativas/cambiar-estado/${situacionId}`, {
    estado: "activa",
  });
  expect(res.status()).toBe(400);
});

// ── Validaciones Decreto 1083/2015 ────────────────────────────

test("L08 — error: permiso excede 3 días", async ({ request }) => {
  if (!vinculacionId) test.skip();
  const res = await post(request, token, `/api/v1/situaciones-administrativas/${vinculacionId}`, {
    tipo: "permiso",
    fecha_inicio: "2027-01-01",
    fecha_fin: "2027-01-15",
  });
  expect(res.status()).toBe(400);
  const body = await res.json();
  expect(body.detail).toContain("3");
});

// ── Consultas ─────────────────────────────────────────────────

test("L09 — listar situaciones por empleado", async ({ request }) => {
  if (!vinculacionId) test.skip();
  const res = await get(request, token, `/api/v1/situaciones-administrativas/${vinculacionId}`);
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(Array.isArray(body)).toBe(true);
  expect(body.length).toBeGreaterThan(0);
});

test("L10 — consultar alertas de vencimiento", async ({ request }) => {
  const res = await get(request, token, "/api/v1/situaciones-administrativas/alertas?dias=30");
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(Array.isArray(body)).toBe(true);
});

test("L11 — consultar impacto nómina", async ({ request }) => {
  if (!situacionId) test.skip();
  const res = await get(request, token, `/api/v1/situaciones-administrativas/impacto/${situacionId}`);
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body).toHaveProperty("tipo_impacto");
  expect(body).toHaveProperty("dias_afectados");
});

test("L12 — vista unificada", async ({ request }) => {
  if (!vinculacionId) test.skip();
  const res = await get(request, token, `/api/v1/situaciones-administrativas/unificada/${vinculacionId}`);
  expect(res.ok()).toBeTruthy();
  expect(Array.isArray(await res.json())).toBe(true);
});
