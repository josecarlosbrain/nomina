import { test, expect } from "@playwright/test";
import { getToken as login, get, post } from "./helpers";

let token: string;
let periodoId: string;

test.beforeAll(async ({ request }) => {
  token = await login(request);
  // Obtener o crear periodo
  const res = await get(request, token, "/api/v1/periodos");
  const periodos = await res.json();
  const abierto = periodos.find((p: any) => p.estado === "ABIERTO" || p.estado === "PRE_NOMINA");
  if (abierto) {
    periodoId = abierto.id;
  } else {
    // Crear uno
    const tn = await get(request, token, "/api/v1/config/tipos-nomina");
    const tipos = await tn.json();
    const mensual = tipos.find((t: any) => t.periodicidad === "MENSUAL");
    const cr = await post(request, token, "/api/v1/periodos", {
      tipo_nomina_id: mensual.id,
      fecha_inicio: "2026-05-01",
      fecha_fin: "2026-05-31", tipo: "MENSUAL",
    });
    const p = await cr.json();
    periodoId = p.id;
  }
});

// D1. Ejecutar pre-nomina
test("D1 — ejecutar pre-nomina y verificar resultados", async ({ request }) => {
  const res = await post(request, token, `/api/v1/periodos/${periodoId}/ejecutar-prenomina`, {});
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.n_empleados).toBeGreaterThan(0);
  expect(body.total_devengos).toBeGreaterThan(0);
  expect(body.total_deducciones).toBeGreaterThan(0);
  expect(body.total_neto).toBeGreaterThan(0);
  // Devengos > deducciones (neto positivo)
  expect(body.total_devengos).toBeGreaterThan(body.total_deducciones);
});

// D1b. Verificar liquidaciones individuales
test("D1b — liquidaciones individuales tienen conceptos", async ({ request }) => {
  const res = await get(request, token, `/api/v1/periodos/${periodoId}/liquidaciones`);
  expect(res.ok()).toBeTruthy();
  const liqs = await res.json();
  expect(liqs.length).toBeGreaterThan(0);
  // Cada liquidacion tiene devengos y deducciones
  for (const liq of liqs.slice(0, 5)) {
    expect(liq.total_devengos).toBeGreaterThan(0);
    expect(liq.neto).toBeGreaterThanOrEqual(0);
  }
});

// H1-H2. Seguridad social calculada
test("H1-H2 — aportes salud y pension en comprobantes", async ({ request }) => {
  const liqs = await (await get(request, token, `/api/v1/periodos/${periodoId}/liquidaciones`)).json();
  if (liqs.length === 0) { test.skip(); return; }
  const vincId = liqs[0].vinculacion_id;
  const res = await get(request, token, `/api/v1/periodos/${periodoId}/comprobante/${vincId}`);
  expect(res.ok()).toBeTruthy();
  const comp = await res.json();
  // Debe tener deducciones
  expect(comp.deducciones.length).toBeGreaterThan(0);
  expect(comp.total_deducciones).toBeGreaterThan(0);
  // Neto debe ser positivo
  expect(comp.neto_a_pagar).toBeGreaterThan(0);
});

// P1. Comprobante PDF
test("P1 — generar comprobante PDF", async ({ request }) => {
  const liqs = await (await get(request, token, `/api/v1/periodos/${periodoId}/liquidaciones`)).json();
  if (liqs.length === 0) { test.skip(); return; }
  const vincId = liqs[0].vinculacion_id;
  const res = await get(request, token, `/api/v1/periodos/${periodoId}/comprobante/${vincId}/pdf`);
  expect(res.ok()).toBeTruthy();
  expect(res.headers()["content-type"]).toContain("application/pdf");
});

// Validaciones pre-cierre
test("Validaciones — verificar alertas pre-cierre", async ({ request }) => {
  const res = await get(request, token, `/api/v1/periodos/${periodoId}/validaciones`);
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.total_empleados).toBeGreaterThan(0);
  // No debería haber netos negativos en datos normales
  const errores = body.alertas.filter((a: any) => a.tipo === "ERROR");
  expect(errores.length).toBe(0);
});
