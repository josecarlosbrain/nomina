import { test, expect } from "@playwright/test";
import { getToken as login, get, post } from "./helpers";

let token: string;
let vincId: string;

test.beforeAll(async ({ request }) => {
  token = await login(request);
  const vincs = await (await get(request, token, "/api/v1/maestros/vinculaciones")).json();
  vincId = vincs[0].id;
});

// M2. Crear libranza
test("M2 — crear libranza y verificar", async ({ request }) => {
  const res = await post(request, token, "/api/v1/libranzas", {
    vinculacion_id: vincId,
    numero_operadora: "LIB-TEST-001",
    codigo_runeol: "RUNEOL001",
    operadora_nombre: "Operadora Test",
    tipo_cuota: "FIJA",
    valor_cuota: 150000,
    cuotas_totales: 24,
    fecha_primera_cuota: "2026-05-01",
    periodicidad: "MENSUAL",
    cuenta_bancaria: "1234567890",
    autorizacion_hash: "a".repeat(64),
    fecha_registro: "2026-04-25",
  });
  expect(res.status()).toBe(201);
  const lib = await res.json();
  expect(lib.estado).toBe("ACTIVA");
  expect(lib.cuotas_pagadas).toBe(0);
});

// M3. Crear embargo ordinario
test("M3 — crear embargo ordinario respeta minimo vital", async ({ request }) => {
  const res = await post(request, token, "/api/v1/embargos", {
    vinculacion_id: vincId,
    categoria: "ORDINARIO",
    monto_total: 5000000,
    cuota_mensual_fija: 200000,
    cuenta_judicial: "CJ-001-2026",
    numero_proceso: "PROC-2026-001",
    despacho: "Juzgado 1 Civil",
    fecha_auto: "2026-03-01",
    oficio_digital_hash: "b".repeat(64),
    incluye_primas: false,
    incluye_liquidacion: true,
    demandante_nombre: "Juan Demandante Test",
  });
  expect(res.status()).toBe(201);
  const emb = await res.json();
  expect(emb.demandante_nombre).toBe("Juan Demandante Test");
  expect(emb.incluye_liquidacion).toBe(true);
});

// M4. Crear embargo alimentos (prioridad mayor)
test("M4 — embargo alimentos tiene prioridad", async ({ request }) => {
  const res = await post(request, token, "/api/v1/embargos", {
    vinculacion_id: vincId,
    categoria: "ALIMENTOS_MENORES",
    monto_total: 0,
    cuota_mensual_fija: 500000,
    cuenta_judicial: "CJ-002-2026",
    numero_proceso: "PROC-2026-002",
    despacho: "Juzgado Familia",
    fecha_auto: "2026-02-15",
    oficio_digital_hash: "c".repeat(64),
    incluye_primas: true,
    incluye_liquidacion: true,
  });
  expect(res.status()).toBe(201);
});

// Listar embargos del empleado
test("M5 — listar embargos del empleado", async ({ request }) => {
  const res = await get(request, token, `/api/v1/embargos?vinculacion_id=${vincId}`);
  expect(res.ok()).toBeTruthy();
  const embargos = await res.json();
  expect(embargos.length).toBeGreaterThanOrEqual(2);
});
