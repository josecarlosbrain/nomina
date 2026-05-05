import { test, expect } from "@playwright/test";
import { getToken as login, get, post, patch } from "./helpers";

let token: string;
let vincId: string;

test.beforeAll(async ({ request }) => {
  token = await login(request);
  const vincs = await (await get(request, token, "/api/v1/maestros/vinculaciones")).json();
  vincId = vincs[0].id;
});

// Convenios
test("Convenio — crear convenio y suscribir empleado", async ({ request }) => {
  const res = await post(request, token, "/api/v1/convenios", {
    nombre: "Seguro funerario test",
    proveedor: "Seguros Test S.A.",
    descripcion: "Seguro funerario familiar",
    valor_cuota: 35000,
    periodicidad: "MENSUAL",
  });
  expect(res.status()).toBe(201);
  const conv = await res.json();
  expect(conv.estado).toBe("ACTIVO");

  // Suscribir empleado
  const sub = await post(request, token, `/api/v1/convenios/${conv.id}/suscripciones`, {
    vinculacion_id: vincId,
    fecha_inicio: "2026-04-25",
  });
  expect(sub.status()).toBe(201);

  // Verificar suscritos
  const conv2 = await (await get(request, token, `/api/v1/convenios/${conv.id}`)).json();
  expect(conv2.suscritos).toBe(1);
});

// No suscribir duplicado
test("Convenio — no suscribir duplicado", async ({ request }) => {
  const convs = await (await get(request, token, "/api/v1/convenios")).json();
  if (convs.length === 0) { test.skip(); return; }
  const res = await post(request, token, `/api/v1/convenios/${convs[0].id}/suscripciones`, {
    vinculacion_id: vincId,
    fecha_inicio: "2026-04-25",
  });
  expect(res.status()).toBe(409);
});

// Centros de costo
test("Centro costo — crear y asignar empleado", async ({ request }) => {
  // Crear 2 centros
  const cc1 = await post(request, token, "/api/v1/centros-costo", {
    codigo: "ADM-001",
    nombre: "Administracion",
  });
  expect(cc1.status()).toBe(201);
  const centro1 = await cc1.json();

  const cc2 = await post(request, token, "/api/v1/centros-costo", {
    codigo: "VEN-001",
    nombre: "Ventas",
  });
  expect(cc2.status()).toBe(201);
  const centro2 = await cc2.json();

  // Asignar 60/40
  const asig = await request.put("http://localhost:8765/api/v1/centros-costo/asignaciones", {
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
    data: {
      vinculacion_id: vincId,
      asignaciones: [
        { centro_costo_id: centro1.id, porcentaje: 60 },
        { centro_costo_id: centro2.id, porcentaje: 40 },
      ],
    },
  });
  expect(asig.ok()).toBeTruthy();
  const result = await asig.json();
  expect(result.length).toBe(2);
});

// Centros de costo — no puede sumar != 100%
test("Centro costo — bloquear si no suma 100%", async ({ request }) => {
  const ccs = await (await get(request, token, "/api/v1/centros-costo")).json();
  if (ccs.length < 2) { test.skip(); return; }

  const asig = await request.put("http://localhost:8765/api/v1/centros-costo/asignaciones", {
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
    data: {
      vinculacion_id: vincId,
      asignaciones: [
        { centro_costo_id: ccs[0].id, porcentaje: 60 },
        { centro_costo_id: ccs[1].id, porcentaje: 30 },
      ],
    },
  });
  expect(asig.status()).toBe(422);
});
