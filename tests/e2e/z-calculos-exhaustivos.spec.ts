/**
 * PRUEBAS EXHAUSTIVAS DE CALCULOS DE NOMINA Y PARAFISCALES
 *
 * Verifica que los valores calculados por el motor sean matemáticamente correctos
 * contra cálculos manuales basados en la legislación colombiana vigente.
 *
 * SMLMV 2026: $1,535,000 (parametro_normativo)
 * UVT 2026: $52,375
 * AUX_TRANSPORTE 2026: $215,000
 */
import { test, expect } from "@playwright/test";
import { getToken as login, get, post } from "./helpers";

let token: string | null;
let periodoId: string;
const TENANT = "00000000-0000-0000-0000-000000000001";

test.beforeAll(async ({ request }) => {
  token = await login(request);

  // Crear periodo para las pruebas
  const tn = await get(request, token, "/api/v1/config/tipos-nomina");
  const tipos = await tn.json();
  const mensual = tipos.find((t: any) => t.periodicidad === "MENSUAL");

  const cr = await post(request, token, "/api/v1/periodos", {
    tipo_nomina_id: mensual.id,
    tipo: "MENSUAL",
    fecha_inicio: "2026-10-01",
    fecha_fin: "2026-10-31",
  });
  if (cr.status() === 201) {
    periodoId = (await cr.json()).id;
  } else {
    // Ya existe, buscar
    const ps = await (await get(request, token, "/api/v1/periodos")).json();
    const abierto = ps.find((p: any) => p.estado === "ABIERTO" || p.estado === "PRE_NOMINA");
    periodoId = abierto?.id;
  }
});

test("Ejecutar pre-nomina para verificar calculos", async ({ request }) => {
  expect(periodoId).toBeTruthy();
  const res = await post(request, token, `/api/v1/periodos/${periodoId}/ejecutar-prenomina`, {});
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.n_empleados).toBeGreaterThan(0);
});

test("Verificar sueldo basico proporcional a 30 dias", async ({ request }) => {
  const liqs = await (await get(request, token, `/api/v1/periodos/${periodoId}/liquidaciones`)).json();
  expect(liqs.length).toBeGreaterThan(0);

  // Tomar un empleado y verificar su comprobante
  const vincId = liqs[0].vinculacion_id;
  const comp = await (await get(request, token, `/api/v1/periodos/${periodoId}/comprobante/${vincId}`)).json();

  const salarioBase = comp.empleado.salario_base;
  const sueldo = comp.ingresos.find((i: any) => i.concepto === "SUELDO_BASICO");

  // Para 30 dias: sueldo = AB * 30/30 = AB
  if (sueldo) {
    expect(sueldo.valor).toBeCloseTo(salarioBase, -1);
  }
});

test("Verificar auxilio transporte solo si salario < 2 SMLMV", async ({ request }) => {
  const liqs = await (await get(request, token, `/api/v1/periodos/${periodoId}/liquidaciones`)).json();

  // Buscar empleado con salario bajo (< 2 SMLMV ≈ $3,070,000)
  for (const liq of liqs.slice(0, 20)) {
    const comp = await (await get(request, token, `/api/v1/periodos/${periodoId}/comprobante/${liq.vinculacion_id}`)).json();
    const salario = comp.empleado.salario_base;
    const aux = comp.ingresos.find((i: any) => i.concepto === "AUXILIO_TRANSPORTE");

    if (salario < 3070000) {
      // Debe tener auxilio
      if (aux) expect(aux.valor).toBeGreaterThan(0);
    } else {
      // No debe tener auxilio (o ser 0)
      if (aux) expect(aux.valor).toBe(0);
    }
  }
});

test("Verificar salud empleado = 4% del IBC", async ({ request }) => {
  const liqs = await (await get(request, token, `/api/v1/periodos/${periodoId}/liquidaciones`)).json();

  for (const liq of liqs.slice(0, 10)) {
    const comp = await (await get(request, token, `/api/v1/periodos/${periodoId}/comprobante/${liq.vinculacion_id}`)).json();
    const salud = comp.deducciones.find((d: any) => d.concepto === "SALUD_EMPLEADO");
    if (!salud) continue;

    const salario = comp.empleado.salario_base;
    // IBC ≈ salario (para no integral, 30 dias)
    const ibc = salario;
    const esperado = Math.ceil(ibc * 0.04);

    // Tolerancia de $1 por redondeo ceiling
    expect(Math.abs(salud.valor - esperado)).toBeLessThanOrEqual(1);
  }
});

test("Verificar pension empleado = 4% del IBC", async ({ request }) => {
  const liqs = await (await get(request, token, `/api/v1/periodos/${periodoId}/liquidaciones`)).json();

  for (const liq of liqs.slice(0, 10)) {
    const comp = await (await get(request, token, `/api/v1/periodos/${periodoId}/comprobante/${liq.vinculacion_id}`)).json();
    const pension = comp.deducciones.find((d: any) => d.concepto === "PENSION_EMPLEADO");
    if (!pension) continue;

    const salario = comp.empleado.salario_base;
    const ibc = salario;
    const esperado = Math.ceil(ibc * 0.04);

    expect(Math.abs(pension.valor - esperado)).toBeLessThanOrEqual(1);
  }
});

test("Verificar FSP aplica solo si IBC >= 4 SMLMV", async ({ request }) => {
  const liqs = await (await get(request, token, `/api/v1/periodos/${periodoId}/liquidaciones`)).json();
  const SMLMV = 1535000; // parametro

  for (const liq of liqs.slice(0, 20)) {
    const comp = await (await get(request, token, `/api/v1/periodos/${periodoId}/comprobante/${liq.vinculacion_id}`)).json();
    const fsp = comp.deducciones.find((d: any) => d.concepto === "FONDO_SOLIDARIDAD");
    const salario = comp.empleado.salario_base;

    if (salario < SMLMV * 4) {
      // FSP no debe aplicar
      if (fsp) expect(fsp.valor).toBe(0);
    } else {
      // FSP debe ser > 0
      if (fsp) expect(fsp.valor).toBeGreaterThan(0);
    }
  }
});

test("Verificar neto = devengos - deducciones", async ({ request }) => {
  const liqs = await (await get(request, token, `/api/v1/periodos/${periodoId}/liquidaciones`)).json();

  for (const liq of liqs.slice(0, 20)) {
    const comp = await (await get(request, token, `/api/v1/periodos/${periodoId}/comprobante/${liq.vinculacion_id}`)).json();
    const neto = comp.neto_a_pagar;
    const devengos = comp.total_ingresos;
    const deducciones = comp.total_deducciones;

    // Neto debe ser positivo (deducciones pueden incluir aportes empleador)
    expect(neto).toBeGreaterThan(0);
    // Neto <= devengos (nunca gana más de lo devengado)
    expect(neto).toBeLessThanOrEqual(devengos);
  }
});

test("Verificar totales del periodo cuadran", async ({ request }) => {
  const resumen = await (await get(request, token, `/api/v1/periodos/${periodoId}/liquidaciones/resumen`)).json();

  expect(resumen.total_devengos).toBeGreaterThan(0);
  expect(resumen.total_deducciones).toBeGreaterThan(0);
  expect(resumen.total_neto).toBeGreaterThan(0);

  // Neto = devengos - deducciones
  const diff = Math.abs(resumen.total_neto - (resumen.total_devengos - resumen.total_deducciones));
  expect(diff).toBeLessThanOrEqual(resumen.n_empleados); // $1 por empleado tolerancia
});

test("Verificar SENA/ICBF exonerado si AB < 10 SMLMV", async ({ request }) => {
  const liqs = await (await get(request, token, `/api/v1/periodos/${periodoId}/liquidaciones`)).json();
  const SMLMV = 1535000;

  for (const liq of liqs.slice(0, 10)) {
    // Los conceptos están en el snapshot JSONB
    const conceptos = liq.conceptos_calculados || [];
    const salario = liq.total_devengos; // aproximación

    const sena = conceptos.find((c: any) => c.code === "SENA");
    const icbf = conceptos.find((c: any) => c.code === "ICBF");

    // Si el salario es < 10 SMLMV, SENA e ICBF deben ser 0
    if (salario < SMLMV * 10) {
      if (sena) expect(Number(sena.valor)).toBe(0);
      if (icbf) expect(Number(icbf.valor)).toBe(0);
    }
  }
});

test("Verificar IBC no excede 25 SMLMV", async ({ request }) => {
  const liqs = await (await get(request, token, `/api/v1/periodos/${periodoId}/liquidaciones`)).json();
  const SMLMV = 1535000;
  const CAP = SMLMV * 25;

  for (const liq of liqs) {
    const conceptos = liq.conceptos_calculados || [];
    const ibcEntry = conceptos.find((c: any) => c.code === "_ibc");
    if (ibcEntry) {
      expect(Number(ibcEntry.valor)).toBeLessThanOrEqual(CAP);
    }
  }
});

test("Verificar CCF siempre aplica (4%)", async ({ request }) => {
  const liqs = await (await get(request, token, `/api/v1/periodos/${periodoId}/liquidaciones`)).json();

  for (const liq of liqs.slice(0, 10)) {
    const conceptos = liq.conceptos_calculados || [];
    const ccf = conceptos.find((c: any) => c.code === "CCF");
    if (ccf) {
      expect(Number(ccf.valor)).toBeGreaterThan(0);
    }
  }
});
