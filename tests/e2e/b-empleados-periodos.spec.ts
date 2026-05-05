import { test, expect } from "@playwright/test";
import { getToken as login, get, post } from "./helpers";

let token: string;

test.beforeAll(async ({ request }) => {
  token = await login(request);
});

// B1. Verificar empleados existentes
test("B1 — listar empleados activos", async ({ request }) => {
  const res = await get(request, token, "/api/v1/maestros/personas?limit=10");
  expect(res.ok()).toBeTruthy();
  const personas = await res.json();
  expect(personas.length).toBeGreaterThan(0);
});

// B4. Verificar vinculaciones
test("B4 — listar vinculaciones", async ({ request }) => {
  const res = await get(request, token, "/api/v1/maestros/vinculaciones");
  expect(res.ok()).toBeTruthy();
  const vincs = await res.json();
  expect(vincs.length).toBeGreaterThan(0);
  // Verificar que tengan salario_base
  const conSalario = vincs.filter((v: any) => v.salario_base > 0);
  expect(conSalario.length).toBeGreaterThan(0);
});

// C1. Crear periodo mensual
test("C1 — crear periodo mensual", async ({ request }) => {
  // Obtener tipo nomina
  const tn = await get(request, token, "/api/v1/config/tipos-nomina");
  const tipos = await tn.json();
  const mensual = tipos.find((t: any) => t.periodicidad === "MENSUAL");
  expect(mensual).toBeTruthy();

  const res = await post(request, token, "/api/v1/periodos", {
    tipo_nomina_id: mensual.id,
    fecha_inicio: "2026-04-01",
    fecha_fin: "2026-04-30", tipo: "MENSUAL",
  });
  expect(res.status()).toBe(201);
  const periodo = await res.json();
  expect(periodo.estado).toBe("ABIERTO");
  expect(periodo.tipo).toBe("MENSUAL");
});

// C4. No crear periodo duplicado
test("C4 — no permitir periodo duplicado", async ({ request }) => {
  const tn = await get(request, token, "/api/v1/config/tipos-nomina");
  const tipos = await tn.json();
  const mensual = tipos.find((t: any) => t.periodicidad === "MENSUAL");

  const res = await post(request, token, "/api/v1/periodos", {
    tipo_nomina_id: mensual.id,
    fecha_inicio: "2026-04-01",
    fecha_fin: "2026-04-30", tipo: "MENSUAL",
  });
  expect(res.status()).toBe(409);
});

// C2. Crear periodo quincenal
test("C2 — crear periodo quincenal Q1", async ({ request }) => {
  const tn = await get(request, token, "/api/v1/config/tipos-nomina");
  const tipos = await tn.json();
  const quincenal = tipos.find((t: any) => t.periodicidad === "QUINCENAL");
  if (!quincenal) { test.skip(); return; }

  const res = await post(request, token, "/api/v1/periodos", {
    tipo_nomina_id: quincenal.id,
    fecha_inicio: "2026-04-01",
    fecha_fin: "2026-04-15", tipo: "QUINCENAL",
  });
  // Puede ser 201 o 409 si ya existe
  expect([201, 409]).toContain(res.status());
});
