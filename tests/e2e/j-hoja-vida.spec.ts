import { test, expect } from "@playwright/test";
import { getToken as login, get, post, put, patch } from "./helpers";

let token: string;
let personaId: string;
let nivelProfesionalId: string;

test.beforeAll(async ({ request }) => {
  token = await login(request);

  // Ensure we have a persona to work with
  const personas = await get(request, token, "/api/v1/maestros/personas");
  const body = await personas.json();
  if (body.length > 0) {
    personaId = body[0].id;
  }

  // Get or create nivel educativo
  const niveles = await get(request, token, "/api/v1/niveles-educativos");
  const nBody = await niveles.json();
  if (nBody.length > 0) {
    nivelProfesionalId = nBody.find((n: any) => n.nombre === "Profesional")?.id || nBody[0].id;
  } else {
    const res = await post(request, token, "/api/v1/niveles-educativos", {
      nombre: "Profesional", orden: 4,
    });
    const created = await res.json();
    nivelProfesionalId = created.id;
  }
});

// ── Niveles Educativos ────────────────────────────────────────

test("J01 — listar niveles educativos", async ({ request }) => {
  const res = await get(request, token, "/api/v1/niveles-educativos");
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(Array.isArray(body)).toBe(true);
});

test("J02 — crear nivel educativo", async ({ request }) => {
  const res = await post(request, token, "/api/v1/niveles-educativos", {
    nombre: `Test_${Date.now()}`, orden: 99,
  });
  expect([201, 409]).toContain(res.status());
});

// ── Formación Académica ───────────────────────────────────────

test("J03 — registrar formación académica", async ({ request }) => {
  if (!personaId) test.skip();
  const res = await post(request, token, `/api/v1/hoja-vida/${personaId}/formacion`, {
    titulo: "Ingeniería de Sistemas",
    institucion: "Universidad Nacional",
    nivel_educativo_id: nivelProfesionalId,
    fecha_grado: "2018-06-15",
    pais: "Colombia",
    modalidad: "presencial",
  });
  expect([201, 400]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    expect(body.titulo).toBe("Ingeniería de Sistemas");
    expect(body.en_curso).toBe(false);
  }
});

test("J04 — registrar formación en curso (sin fecha_grado)", async ({ request }) => {
  if (!personaId) test.skip();
  const res = await post(request, token, `/api/v1/hoja-vida/${personaId}/formacion`, {
    titulo: "Maestría en IA",
    institucion: "MIT",
    nivel_educativo_id: nivelProfesionalId,
    pais: "USA",
    modalidad: "virtual",
  });
  expect([201, 400]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    expect(body.en_curso).toBe(true);
  }
});

test("J05 — listar formación de persona", async ({ request }) => {
  if (!personaId) test.skip();
  const res = await get(request, token, `/api/v1/hoja-vida/${personaId}/formacion`);
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(Array.isArray(body)).toBe(true);
});

// ── Experiencia Laboral ───────────────────────────────────────

test("J06 — registrar experiencia laboral", async ({ request }) => {
  if (!personaId) test.skip();
  const res = await post(request, token, `/api/v1/hoja-vida/${personaId}/experiencia`, {
    cargo: "Desarrollador Senior",
    entidad: "Tech Corp",
    tipo: "privada",
    fecha_desde: "2018-07-01",
    fecha_hasta: "2022-06-30",
    funciones: "Desarrollo de software empresarial",
  });
  expect([201, 400]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    expect(body.es_actual).toBe(false);
    expect(body.meses).toBeGreaterThan(0);
  }
});

test("J07 — registrar experiencia actual (sin fecha_hasta)", async ({ request }) => {
  if (!personaId) test.skip();
  const res = await post(request, token, `/api/v1/hoja-vida/${personaId}/experiencia`, {
    cargo: "Arquitecto de Software",
    entidad: "Gov Corp",
    tipo: "publica",
    fecha_desde: "2022-07-01",
  });
  expect([201, 400]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    expect(body.es_actual).toBe(true);
  }
});

test("J08 — error: experiencia con fecha_hasta antes de fecha_desde", async ({ request }) => {
  if (!personaId) test.skip();
  const res = await post(request, token, `/api/v1/hoja-vida/${personaId}/experiencia`, {
    cargo: "Test", entidad: "Test", tipo: "privada",
    fecha_desde: "2022-06-30", fecha_hasta: "2020-01-01",
  });
  expect(res.status()).toBe(400);
});

// ── Tarjeta Profesional ───────────────────────────────────────

test("J09 — registrar tarjeta profesional", async ({ request }) => {
  if (!personaId) test.skip();
  const res = await post(request, token, `/api/v1/hoja-vida/${personaId}/tarjeta-profesional`, {
    numero: `TP-${Date.now()}`,
    entidad_expedidora: "Consejo Profesional de Ingeniería",
    fecha_expedicion: "2019-01-15",
  });
  expect([201, 400, 409]).toContain(res.status());
});

// ── Competencias ──────────────────────────────────────────────

test("J10 — registrar competencia del empleado", async ({ request }) => {
  if (!personaId) test.skip();
  // First create a competencia in catalog
  const compRes = await post(request, token, "/api/v1/competencias", {
    nombre: `Comp_E2E_${Date.now()}`, tipo: "tecnica",
  });
  if (compRes.status() === 201) {
    const comp = await compRes.json();
    const res = await post(request, token, `/api/v1/hoja-vida/${personaId}/competencias`, {
      competencia_id: comp.id, nivel_dominio: "avanzado",
    });
    expect([201, 400, 409]).toContain(res.status());
  }
});

// ── Certificaciones ───────────────────────────────────────────

test("J11 — registrar certificación", async ({ request }) => {
  if (!personaId) test.skip();
  const res = await post(request, token, `/api/v1/hoja-vida/${personaId}/certificaciones`, {
    nombre: "AWS Solutions Architect",
    entidad_certificadora: "Amazon Web Services",
    fecha_obtencion: "2023-03-15",
    vigencia_hasta: "2026-03-15",
  });
  expect([201, 400]).toContain(res.status());
});

// ── Hoja de Vida Completa ─────────────────────────────────────

test("J12 — obtener hoja de vida completa", async ({ request }) => {
  if (!personaId) test.skip();
  const res = await get(request, token, `/api/v1/hoja-vida/${personaId}/completa`);
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.persona_id).toBe(personaId);
  expect(body).toHaveProperty("formacion");
  expect(body).toHaveProperty("experiencia");
  expect(body).toHaveProperty("total_meses_experiencia");
  expect(body.total_meses_experiencia).toBeGreaterThanOrEqual(0);
});

// ── PDF ───────────────────────────────────────────────────────

test("J13 — generar PDF hoja de vida", async ({ request }) => {
  if (!personaId) test.skip();
  const res = await get(request, token, `/api/v1/hoja-vida/${personaId}/pdf`);
  expect(res.ok()).toBeTruthy();
  const ct = res.headers()["content-type"];
  expect(ct).toContain("application/pdf");
});

// ── Cumplimiento ──────────────────────────────────────────────

test("J14 — validar cumplimiento de requisitos (sin manual definido)", async ({ request }) => {
  if (!personaId) test.skip();
  const fakeCargoId = "00000000-0000-0000-0000-000000000099";
  const res = await get(request, token, `/api/v1/hoja-vida/${personaId}/cumplimiento/${fakeCargoId}`);
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.estado).toBe("requisitos_no_definidos");
});
