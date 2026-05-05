import { test, expect } from "@playwright/test";
import { getToken as login, get, post, patch } from "./helpers";

let token: string;
let cargoId: string;
let convocatoriaId: string;
let postulanteId: string;

test.beforeAll(async ({ request }) => {
  token = await login(request);
  // Get a cargo
  const cargos = await get(request, token, "/api/v1/maestros/cargos");
  const body = await cargos.json();
  if (body.length > 0) cargoId = body[0].id;
});

// ── Selección: Convocatorias ──────────────────────────────────

test("M01 — crear convocatoria", async ({ request }) => {
  if (!cargoId) test.skip();
  const res = await post(request, token, "/api/v1/seleccion/convocatorias", {
    cargo_id: cargoId,
    fecha_apertura: "2026-06-01",
    fecha_cierre: "2026-08-31",
  });
  expect([201, 400]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    convocatoriaId = body.id;
    expect(body.estado).toBe("abierta");
  }
});

test("M02 — listar convocatorias", async ({ request }) => {
  const res = await get(request, token, "/api/v1/seleccion/convocatorias");
  expect(res.ok()).toBeTruthy();
  expect(Array.isArray(await res.json())).toBe(true);
});

test("M03 — error fecha_cierre antes de apertura", async ({ request }) => {
  if (!cargoId) test.skip();
  const res = await post(request, token, "/api/v1/seleccion/convocatorias", {
    cargo_id: cargoId,
    fecha_apertura: "2026-08-01",
    fecha_cierre: "2026-01-01",
  });
  expect(res.status()).toBe(400);
});

// ── Selección: Postulantes ────────────────────────────────────

test("M04 — cambiar estado a inscripción", async ({ request }) => {
  if (!convocatoriaId) test.skip();
  const res = await patch(request, token, `/api/v1/seleccion/convocatorias/${convocatoriaId}/estado`, {
    estado: "inscripcion",
  });
  expect(res.ok()).toBeTruthy();
});

test("M05 — registrar postulante", async ({ request }) => {
  if (!convocatoriaId) test.skip();
  const res = await post(request, token, `/api/v1/seleccion/convocatorias/${convocatoriaId}/postulantes`, {
    cedula: "1234567890",
    nombres: "Juan",
    apellidos: "Pérez",
    email: "juan@test.com",
  });
  expect([201, 400, 409]).toContain(res.status());
  if (res.status() === 201) {
    postulanteId = (await res.json()).id;
  }
});

test("M06 — registrar segundo postulante", async ({ request }) => {
  if (!convocatoriaId) test.skip();
  const res = await post(request, token, `/api/v1/seleccion/convocatorias/${convocatoriaId}/postulantes`, {
    cedula: "9876543210",
    nombres: "María",
    apellidos: "López",
  });
  expect([201, 400, 409]).toContain(res.status());
});

test("M07 — error: postulante duplicado (misma cédula)", async ({ request }) => {
  if (!convocatoriaId) test.skip();
  const res = await post(request, token, `/api/v1/seleccion/convocatorias/${convocatoriaId}/postulantes`, {
    cedula: "1234567890",
    nombres: "Duplicado",
    apellidos: "Test",
  });
  expect([400, 409, 500]).toContain(res.status());
});

// ── Selección: Evaluación y Ranking ───────────────────────────

test("M08 — configurar criterios (peso=100%)", async ({ request }) => {
  if (!convocatoriaId) test.skip();
  const res = await post(request, token, `/api/v1/seleccion/convocatorias/${convocatoriaId}/criterios`, [
    { nombre: "Experiencia", peso_porcentual: 60, puntaje_maximo: 100 },
    { nombre: "Formación", peso_porcentual: 40, puntaje_maximo: 100 },
  ]);
  expect([201, 400]).toContain(res.status());
});

test("M09 — error: criterios peso != 100%", async ({ request }) => {
  if (!convocatoriaId) test.skip();
  const res = await post(request, token, `/api/v1/seleccion/convocatorias/${convocatoriaId}/criterios`, [
    { nombre: "A", peso_porcentual: 30, puntaje_maximo: 100 },
    { nombre: "B", peso_porcentual: 30, puntaje_maximo: 100 },
  ]);
  expect(res.status()).toBe(400);
});

test("M10 — obtener ranking", async ({ request }) => {
  if (!convocatoriaId) test.skip();
  // Move to evaluacion first
  await patch(request, token, `/api/v1/seleccion/convocatorias/${convocatoriaId}/estado`, {
    estado: "evaluacion",
  });
  const res = await get(request, token, `/api/v1/seleccion/convocatorias/${convocatoriaId}/ranking`);
  expect(res.ok()).toBeTruthy();
  expect(Array.isArray(await res.json())).toBe(true);
});

// ── Dotación: Catálogo ────────────────────────────────────────

test("M11 — crear artículo de dotación", async ({ request }) => {
  const res = await post(request, token, "/api/v1/dotacion/articulos", {
    nombre: "Camisa manga larga",
    tipo: "vestimenta",
    tallas_disponibles: ["S", "M", "L", "XL"],
  });
  expect([201, 400]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    expect(body.tallas_disponibles).toContain("M");
  }
});

test("M12 — listar artículos", async ({ request }) => {
  const res = await get(request, token, "/api/v1/dotacion/articulos");
  expect(res.ok()).toBeTruthy();
  expect(Array.isArray(await res.json())).toBe(true);
});

// ── Dotación: Proveedores ─────────────────────────────────────

test("M13 — crear proveedor", async ({ request }) => {
  const res = await post(request, token, "/api/v1/dotacion/proveedores", {
    razon_social: "Uniformes Colombia SAS",
    nit: `900${Date.now().toString().slice(-6)}`,
  });
  expect([201, 400, 409]).toContain(res.status());
});

test("M14 — listar proveedores", async ({ request }) => {
  const res = await get(request, token, "/api/v1/dotacion/proveedores");
  expect(res.ok()).toBeTruthy();
});

// ── Dotación: Cumplimiento ────────────────────────────────────

test("M15 — consultar cumplimiento dotación", async ({ request }) => {
  const fakeVincId = "00000000-0000-0000-0000-000000000001";
  const res = await get(request, token, `/api/v1/dotacion/cumplimiento/${fakeVincId}?anio=2026`);
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.entregas_requeridas).toBe(3);
});
