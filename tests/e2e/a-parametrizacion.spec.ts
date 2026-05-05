import { test, expect } from "@playwright/test";
import { getToken as login, get, post, patch } from "./helpers";

let token: string;

test.beforeAll(async ({ request }) => {
  token = await login(request);
});

// A1. Crear concepto salarial
test("A1 — crear concepto salarial y verificar disponibilidad", async ({ request }) => {
  const res = await post(request, token, "/api/v1/config/conceptos", {
    concept_code: "TEST_RETRO_SAL",
    concept_name: "Retroactivo salarial test",
    tipo: "DEVENGO_SALARIAL",
    formula: "AB * 0.05",
    depends_on: [],
    priority: 150,
    rounding_rule: "CEILING_PESO",
    is_salary_factor: true,
    enters_ibc: true,
    enters_parafiscal_base: true,
    is_taxable: true,
    legal_basis: "Test",
    vigencia_desde: "2024-01-01",
    applies_to_nomina_types: [],
    grupo: "DEVENGOS",
  });
  expect([201, 409]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    expect(body.concept_code).toBe("TEST_RETRO_SAL");
    expect(body.tipo).toBe("DEVENGO_SALARIAL");
  }
});

// A2. Crear concepto no salarial
test("A2 — crear concepto no salarial", async ({ request }) => {
  const res = await post(request, token, "/api/v1/config/conceptos", {
    concept_code: "TEST_BONO_NS",
    concept_name: "Bonificacion no salarial test",
    tipo: "DEVENGO_NO_SALARIAL",
    formula: "100000",
    depends_on: [],
    priority: 250,
    rounding_rule: "CEILING_PESO",
    is_salary_factor: false,
    enters_ibc: false,
    enters_parafiscal_base: false,
    is_taxable: false,
    legal_basis: "Test",
    vigencia_desde: "2024-01-01",
    applies_to_nomina_types: [],
    grupo: "DEVENGOS",
  });
  expect([201, 409]).toContain(res.status());
  if (res.status() === 201) {
    const body = await res.json();
    expect(body.is_salary_factor).toBe(false);
    expect(body.enters_ibc).toBe(false);
  }
});

// A3. Verificar parametros legales vigentes
test("A3 — parametros legales existen y son correctos", async ({ request }) => {
  const res = await get(request, token, "/api/v1/config/parametros");
  expect(res.ok()).toBeTruthy();
  const params = await res.json();
  const smlmv = params.find((p: any) => p.codigo === "SMLMV");
  expect(smlmv).toBeTruthy();
  expect(Number(smlmv.valor)).toBeGreaterThan(1000000);

  const uvt = params.find((p: any) => p.codigo === "UVT");
  expect(uvt).toBeTruthy();

  const aux = params.find((p: any) => p.codigo === "AUX_TRANSPORTE");
  expect(aux).toBeTruthy();
});

// A4. Variables disponibles para formulas
test("A4 — asistente de formulas retorna variables", async ({ request }) => {
  const res = await get(request, token, "/api/v1/config/conceptos/variables-disponibles");
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.variables_contexto.length).toBeGreaterThan(10);
  expect(body.funciones.length).toBe(5);
  expect(body.operadores.length).toBe(6);
  expect(body.ejemplos.length).toBeGreaterThan(0);
  // IBC debe estar como variable
  const ibc = body.variables_contexto.find((v: any) => v.nombre === "IBC");
  expect(ibc).toBeTruthy();
});

// A5. Validar DSL formula
test("A5 — validar formula DSL correcta e incorrecta", async ({ request }) => {
  const ok = await post(request, token, "/api/v1/config/conceptos/validar-dsl", {
    formula: "ceiling(IBC * 0.04)",
  });
  expect((await ok.json()).valido).toBe(true);

  const bad = await post(request, token, "/api/v1/config/conceptos/validar-dsl", {
    formula: "IBC ** 2",
  });
  expect((await bad.json()).valido).toBe(false);
});
