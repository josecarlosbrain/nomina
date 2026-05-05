import { test, expect } from "@playwright/test";
import { getToken as login, get, post, patch } from "./helpers";

let token: string;
let vinculacionId: string;

test.beforeAll(async ({ request }) => {
  token = await login(request);
  // Get a vinculacion
  const personas = await get(request, token, "/api/v1/maestros/personas");
  const body = await personas.json();
  if (body.length > 0) {
    const vincs = await get(request, token, `/api/v1/maestros/vinculaciones?persona_id=${body[0].id}`);
    const vBody = await vincs.json();
    if (vBody.length > 0) vinculacionId = vBody[0].id;
  }
});

test("K01 — listar documentos de expediente (vacío)", async ({ request }) => {
  if (!vinculacionId) test.skip();
  const res = await get(request, token, `/api/v1/expediente/${vinculacionId}/documentos`);
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body).toHaveProperty("items");
  expect(body).toHaveProperty("total");
});

test("K02 — buscar documentos sin resultados", async ({ request }) => {
  const res = await get(request, token, "/api/v1/expediente/buscar?query=inexistente");
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  expect(body.items).toHaveLength(0);
});

test("K03 — error: documento no encontrado", async ({ request }) => {
  const fakeId = "00000000-0000-0000-0000-000000000099";
  const res = await get(request, token, `/api/v1/expediente/documentos/${fakeId}`);
  expect(res.status()).toBe(404);
});

test("K04 — error: descargar documento no encontrado", async ({ request }) => {
  const fakeId = "00000000-0000-0000-0000-000000000099";
  const res = await get(request, token, `/api/v1/expediente/documentos/${fakeId}/descargar`);
  expect(res.status()).toBe(404);
});
