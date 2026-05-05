import { test, expect } from "@playwright/test";
import { getToken as login, get, post, patch, put } from "./helpers";

let token: string;
let sedeId: string;
let dependenciaId: string;

test.beforeAll(async ({ request }) => {
  token = await login(request);
});

// ── Calendario ────────────────────────────────────────────────

test("O01 — listar festivos 2026", async ({ request }) => {
  const res = await get(request, token, "/api/v1/calendario/festivos?anio=2026");
  expect(res.ok()).toBeTruthy();
  expect(Array.isArray(await res.json())).toBe(true);
});

test("O02 — crear festivo", async ({ request }) => {
  const res = await post(request, token, "/api/v1/calendario/festivos", {
    fecha: "2026-08-07",
    nombre: "Batalla de Boyacá",
    ambito: "nacional",
    anio: 2026,
  });
  expect([201, 400]).toContain(res.status());
});

test("O03 — cargar festivos nacionales (rango)", async ({ request }) => {
  const res = await post(request, token, "/api/v1/calendario/festivos/cargar-nacionales?anio_desde=2027&anio_hasta=2027", {});
  expect([201, 400]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    expect(body.count).toBeGreaterThan(0);
  }
});

test("O04 — crear evento institucional", async ({ request }) => {
  const res = await post(request, token, "/api/v1/calendario/eventos", {
    nombre: "Jornada de capacitación TH",
    fecha: "2026-09-15",
    tipo: "capacitacion",
    aplica_como_no_laborable: false,
  });
  expect([201, 400]).toContain(res.status());
});

test("O05 — calcular días hábiles", async ({ request }) => {
  const res = await get(request, token, "/api/v1/calendario/dias-habiles?fecha_desde=2026-01-01&fecha_hasta=2026-01-31");
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.dias_habiles).toBeGreaterThan(0);
  expect(body.dias_habiles).toBeLessThanOrEqual(23);
});

// ── Sedes ─────────────────────────────────────────────────────

test("O06 — crear sede", async ({ request }) => {
  const res = await post(request, token, "/api/v1/sedes", {
    nombre: "Sede Principal",
    tipo: "principal",
    direccion: "Cra 45 #26-85",
    ciudad: "Barranquilla",
    departamento: "Atlántico",
  });
  expect([201, 400]).toContain(res.status());
  if (res.status() === 201) sedeId = (await res.json()).id;
});

test("O07 — listar sedes", async ({ request }) => {
  const res = await get(request, token, "/api/v1/sedes");
  expect(res.ok()).toBeTruthy();
  expect(Array.isArray(await res.json())).toBe(true);
});

test("O08 — actualizar sede", async ({ request }) => {
  if (!sedeId) test.skip();
  const res = await put(request, token, `/api/v1/sedes/${sedeId}`, {
    nombre: "Sede Principal Actualizada",
    tipo: "principal",
    ciudad: "Barranquilla",
  });
  expect(res.ok()).toBeTruthy();
});

// ── Entidades ─────────────────────────────────────────────────

test("O09 — crear entidad institucional", async ({ request }) => {
  const res = await post(request, token, "/api/v1/entidades", {
    nit: `800${Date.now().toString().slice(-6)}`,
    razon_social: "Alcaldía de Barranquilla",
    representante_legal: "Alcalde Municipal",
    direccion: "Calle 34 #43-31",
  });
  expect([201, 400]).toContain(res.status());
});

test("O10 — listar entidades", async ({ request }) => {
  const res = await get(request, token, "/api/v1/entidades");
  expect(res.ok()).toBeTruthy();
  expect(Array.isArray(await res.json())).toBe(true);
});

// ── Organigrama ───────────────────────────────────────────────

test("O11 — crear dependencia raíz", async ({ request }) => {
  const res = await post(request, token, "/api/v1/organigrama/dependencias", {
    nombre: "Despacho del Alcalde",
    codigo: `DEP_${Date.now().toString().slice(-6)}`,
    nivel: "despacho",
    orden: 1,
  });
  expect([201, 400, 409]).toContain(res.status());
  if (res.status() === 201) dependenciaId = (await res.json()).id;
});

test("O12 — crear dependencia hija", async ({ request }) => {
  if (!dependenciaId) test.skip();
  const res = await post(request, token, "/api/v1/organigrama/dependencias", {
    nombre: "Secretaría General",
    codigo: `SEC_${Date.now().toString().slice(-6)}`,
    nivel: "secretaria",
    parent_id: dependenciaId,
    orden: 1,
  });
  expect([201, 400, 409]).toContain(res.status());
});

test("O13 — obtener árbol organigrama", async ({ request }) => {
  const res = await get(request, token, "/api/v1/organigrama/arbol");
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(Array.isArray(body)).toBe(true);
});

test("O14 — dependencias sin responsable", async ({ request }) => {
  const res = await get(request, token, "/api/v1/organigrama/sin-responsable");
  expect(res.ok()).toBeTruthy();
  expect(Array.isArray(await res.json())).toBe(true);
});

// ── Planta de Cargos ──────────────────────────────────────────

test("O15 — crear grado salarial", async ({ request }) => {
  const res = await post(request, token, "/api/v1/planta-cargos/grados", {
    nivel: "PROFESIONAL",
    grado: "20",
    denominacion: "Profesional Especializado Grado 20",
    asignacion_basica: 4500000,
    vigencia_desde: "2026-01-01",
  });
  expect([201, 400]).toContain(res.status());
});

test("O16 — listar grados salariales", async ({ request }) => {
  const res = await get(request, token, "/api/v1/planta-cargos/grados");
  expect(res.ok()).toBeTruthy();
  expect(Array.isArray(await res.json())).toBe(true);
});

test("O17 — listar clasificaciones", async ({ request }) => {
  const res = await get(request, token, "/api/v1/planta-cargos/clasificaciones");
  expect(res.ok()).toBeTruthy();
});

test("O18 — listar nomenclatura DAFP", async ({ request }) => {
  const res = await get(request, token, "/api/v1/planta-cargos/nomenclatura-dafp");
  expect(res.ok()).toBeTruthy();
});
