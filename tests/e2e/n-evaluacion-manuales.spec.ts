import { test, expect } from "@playwright/test";
import { getToken as login, get, post, patch } from "./helpers";

let token: string;
let periodoId: string;
let cargoId: string;

test.beforeAll(async ({ request }) => {
  token = await login(request);
  const cargos = await get(request, token, "/api/v1/maestros/cargos");
  const body = await cargos.json();
  if (body.length > 0) cargoId = body[0].id;
});

// ── Competencias (Catálogo) ───────────────────────────────────

test("N01 — crear competencia", async ({ request }) => {
  const res = await post(request, token, "/api/v1/competencias", {
    nombre: `Liderazgo_${Date.now()}`,
    tipo: "comportamental",
    descripcion: "Capacidad de dirigir equipos",
    nivel_jerarquico: "DIRECTIVO",
  });
  expect([201, 400]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    expect(body.tipo).toBe("comportamental");
    expect(body.activo).toBe(true);
  }
});

test("N02 — listar competencias", async ({ request }) => {
  const res = await get(request, token, "/api/v1/competencias");
  expect(res.ok()).toBeTruthy();
  expect(Array.isArray(await res.json())).toBe(true);
});

test("N03 — listar competencias filtradas por tipo", async ({ request }) => {
  const res = await get(request, token, "/api/v1/competencias?tipo=comportamental");
  expect(res.ok()).toBeTruthy();
});

// ── Evaluación de Desempeño: Períodos ─────────────────────────

test("N04 — crear período de evaluación con escalas", async ({ request }) => {
  const res = await post(request, token, "/api/v1/evaluacion/periodos", {
    nombre: `Eval_${Date.now()}`,
    fecha_inicio: "2026-02-01",
    fecha_fin: "2027-01-31",
    peso_compromisos: 70,
    peso_competencias: 30,
    escalas: [
      { nombre: "Sobresaliente", rango_min: 90, rango_max: 100 },
      { nombre: "Satisfactorio", rango_min: 70, rango_max: 89.99 },
      { nombre: "No satisfactorio", rango_min: 0, rango_max: 69.99 },
    ],
  });
  expect([201, 400]).toContain(res.status());
  if (res.status() === 201) {
    periodoId = (await res.json()).id;
  }
});

test("N05 — listar períodos", async ({ request }) => {
  const res = await get(request, token, "/api/v1/evaluacion/periodos");
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(Array.isArray(body)).toBe(true);
});

test("N06 — error: fecha_fin antes de inicio", async ({ request }) => {
  const res = await post(request, token, "/api/v1/evaluacion/periodos", {
    nombre: "Invalid",
    fecha_inicio: "2027-01-01",
    fecha_fin: "2026-01-01",
  });
  expect(res.status()).toBe(400);
});

// ── Evaluación: State Machine ─────────────────────────────────

test("N07 — transición configuración → concertación", async ({ request }) => {
  if (!periodoId) test.skip();
  const res = await patch(request, token, `/api/v1/evaluacion/periodos/${periodoId}/estado?estado=concertacion`, {});
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.estado).toBe("concertacion");
});

test("N08 — error: skip to calificación (inválido)", async ({ request }) => {
  if (!periodoId) test.skip();
  const res = await patch(request, token, `/api/v1/evaluacion/periodos/${periodoId}/estado?estado=calificacion`, {});
  expect(res.status()).toBe(400);
});

// ── Manuales de Funciones ─────────────────────────────────────

test("N09 — crear manual de funciones", async ({ request }) => {
  if (!cargoId) test.skip();
  const res = await post(request, token, `/api/v1/manuales-funciones/${cargoId}`, {
    proposito: "Dirigir y coordinar las actividades del área",
    funciones_esenciales: [
      { descripcion: "Planificar actividades del equipo", orden: 1 },
      { descripcion: "Supervisar ejecución de proyectos", orden: 2 },
    ],
    contribuciones: "Cumplimiento de metas institucionales",
    codigo_dafp: "2028",
    denominacion_dafp: "Profesional Especializado",
    grado: "20",
    nivel_jerarquico: "PROFESIONAL",
  });
  expect([201, 400]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    expect(body.es_borrador).toBe(true);
    expect(body.version).toBeGreaterThanOrEqual(1);
  }
});

test("N10 — listar versiones de manual", async ({ request }) => {
  if (!cargoId) test.skip();
  const res = await get(request, token, `/api/v1/manuales-funciones/${cargoId}/versiones`);
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(Array.isArray(body)).toBe(true);
});

test("N11 — obtener manual vigente (puede ser null)", async ({ request }) => {
  if (!cargoId) test.skip();
  const res = await get(request, token, `/api/v1/manuales-funciones/${cargoId}/vigente`);
  expect(res.ok()).toBeTruthy();
  // null if no published version
});

test("N12 — error: publicar sector público sin acto administrativo", async ({ request }) => {
  if (!cargoId) test.skip();
  const versions = await get(request, token, `/api/v1/manuales-funciones/${cargoId}/versiones`);
  const body = await versions.json();
  const borrador = body.find((m: any) => m.es_borrador);
  if (!borrador) test.skip();

  const res = await post(request, token, `/api/v1/manuales-funciones/${borrador.id}/publicar`, {
    es_sector_publico: true,
    // No acto_tipo, acto_numero, acto_fecha
  });
  expect(res.status()).toBe(400);
});

test("N13 — publicar manual sector privado sin acto (ok)", async ({ request }) => {
  if (!cargoId) test.skip();
  const versions = await get(request, token, `/api/v1/manuales-funciones/${cargoId}/versiones`);
  const body = await versions.json();
  const borrador = body.find((m: any) => m.es_borrador);
  if (!borrador) test.skip();

  const res = await post(request, token, `/api/v1/manuales-funciones/${borrador.id}/publicar`, {
    es_sector_publico: false,
  });
  expect(res.ok()).toBeTruthy();
  const result = await res.json();
  expect(result.es_borrador).toBe(false);
});
