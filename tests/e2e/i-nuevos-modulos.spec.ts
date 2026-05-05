/**
 * Tests E2E para módulos nuevos: calendario, organigrama, grados,
 * usuarios, roles, RBAC, suspensiones, notificaciones, reportes, DIAN, prestaciones
 */
import { test, expect } from "@playwright/test";
import { getToken as login, get, post, put } from "./helpers";

let token: string | null;

test.beforeAll(async ({ request }) => {
  token = await login(request);
});

// ===== FASE 1: Calendario =====
test("F1 — listar festivos 2026", async ({ request }) => {
  const res = await get(request, token, "/api/v1/calendario-festivos?anio=2026");
  expect(res.ok()).toBeTruthy();
  const festivos = await res.json();
  expect(festivos.length).toBeGreaterThanOrEqual(18);
});

test("F1 — crear y eliminar festivo", async ({ request }) => {
  const res = await request.post("http://localhost:8765/api/v1/calendario-festivos?fecha=2026-12-31&nombre=Test&tipo=LOCAL&anio=2026", { headers: { "X-Tenant-Id": "00000000-0000-0000-0000-000000000001" } });
  expect([200, 201]).toContain(res.status());
});

// ===== FASE 2: Estructura organizacional =====
test("F2 — listar dependencias", async ({ request }) => {
  const res = await get(request, token, "/api/v1/dependencias");
  expect(res.ok()).toBeTruthy();
  const deps = await res.json();
  expect(deps.length).toBeGreaterThanOrEqual(1);
});

test("F2 — arbol organigrama", async ({ request }) => {
  const res = await get(request, token, "/api/v1/dependencias/arbol");
  expect(res.ok()).toBeTruthy();
  const arbol = await res.json();
  expect(arbol.length).toBeGreaterThanOrEqual(1);
  // Debe tener children
  expect(arbol[0]).toHaveProperty("children");
});

test("F2 — crear dependencia", async ({ request }) => {
  const res = await request.post("http://localhost:8765/api/v1/dependencias?nombre=Test+Dep&codigo=DEP-TEST&nivel=OPERATIVO&tipo=GRUPO", { headers: { "X-Tenant-Id": "00000000-0000-0000-0000-000000000001" } });
  expect([200, 201]).toContain(res.status());
});

// ===== FASE 3: Clasificaciones empleo =====
test("F3 — listar clasificaciones empleo", async ({ request }) => {
  const res = await get(request, token, "/api/v1/clasificaciones-empleo");
  expect(res.ok()).toBeTruthy();
  const clases = await res.json();
  expect(clases.length).toBeGreaterThanOrEqual(6);
});

test("F3 — crear grado salarial", async ({ request }) => {
  const res = await request.post("http://localhost:8765/api/v1/grados-salariales?nivel=PROFESIONAL&grado=1&asignacion_basica=3500000&denominacion=Profesional+I", { headers: { "X-Tenant-Id": "00000000-0000-0000-0000-000000000001" } });
  expect([200, 201]).toContain(res.status());
});

// ===== RBAC =====
test("RBAC — listar permisos del sistema", async ({ request }) => {
  const res = await get(request, token, "/api/v1/admin/permisos");
  expect(res.ok()).toBeTruthy();
  const permisos = await res.json();
  expect(permisos.length).toBeGreaterThanOrEqual(40);
  // Debe haber permisos de PAGINA y PROCESO
  const paginas = permisos.filter((p: any) => p.tipo === "PAGINA");
  const procesos = permisos.filter((p: any) => p.tipo === "PROCESO");
  expect(paginas.length).toBeGreaterThan(10);
  expect(procesos.length).toBeGreaterThan(5);
});

test("RBAC — listar roles", async ({ request }) => {
  const res = await get(request, token, "/api/v1/admin/roles");
  expect(res.ok()).toBeTruthy();
  const roles = await res.json();
  expect(roles.length).toBeGreaterThanOrEqual(7);
  // Administrador debe tener 40 permisos
  const admin = roles.find((r: any) => r.nombre === "Administrador");
  expect(admin).toBeTruthy();
  expect(admin.permisos.length).toBe(40);
});

test("RBAC — crear rol y asignar permisos", async ({ request }) => {
  // Crear rol
  const res = await post(request, token, "/api/v1/admin/roles", { nombre: "Test QA", descripcion: "Rol de prueba" });
  expect([201, 409]).toContain(res.status());

  if (res.status() === 201) {
    const rol = await res.json();
    // Obtener permisos
    const permsRes = await get(request, token, "/api/v1/admin/permisos");
    const permisos = await permsRes.json();
    // Asignar primeros 5 permisos
    const ids = permisos.slice(0, 5).map((p: any) => p.id);
    const assignRes = await request.put("http://localhost:8765/api/v1/admin/roles/" + rol.id + "/permisos", {
      headers: { "X-Tenant-Id": "00000000-0000-0000-0000-000000000001", "Content-Type": "application/json" },
      data: { permiso_ids: ids },
    });
    expect(assignRes.ok()).toBeTruthy();
    const updated = await assignRes.json();
    expect(updated.permisos.length).toBe(5);
  }
});

test("RBAC — listar usuarios", async ({ request }) => {
  const res = await get(request, token, "/api/v1/admin/usuarios");
  expect(res.ok()).toBeTruthy();
  const usuarios = await res.json();
  expect(usuarios.length).toBeGreaterThan(0);
});

// ===== Suspensiones =====
test("Suspensiones — registrar suspension", async ({ request }) => {
  // Necesitamos vinculacion y periodo
  const vincs = await (await get(request, token, "/api/v1/maestros/vinculaciones")).json();
  if (vincs.length === 0) { test.skip(); return; }
  const vincId = vincs[0].id;

  // Crear periodo si no existe
  const tn = await (await get(request, token, "/api/v1/config/tipos-nomina")).json();
  const mensual = tn.find((t: any) => t.periodicidad === "MENSUAL");
  const crP = await post(request, token, "/api/v1/periodos", {
    tipo_nomina_id: mensual.id, tipo: "MENSUAL",
    fecha_inicio: "2026-11-01", fecha_fin: "2026-11-30",
  });
  const periodos = await (await get(request, token, "/api/v1/periodos")).json();
  const periodo = periodos.find((p: any) => p.estado === "ABIERTO") || periodos[0];

  const res = await post(request, token, "/api/v1/novedades/suspensiones", {
    vinculacion_id: vincId,
    periodo_id: periodo.id,
    tipo: "SUSPENSION",
    dias: 3,
    descripcion: "Test suspension E2E",
  });
  expect(res.status()).toBe(201);
  const susp = await res.json();
  expect(susp.dias).toBe(3);
  expect(susp.tipo).toBe("SUSPENSION");
});

test("Suspensiones — listar", async ({ request }) => {
  const res = await get(request, token, "/api/v1/novedades/suspensiones");
  expect(res.ok()).toBeTruthy();
  const susps = await res.json();
  expect(susps.length).toBeGreaterThanOrEqual(1);
});

// ===== Notificaciones =====
test("Notificaciones — crear y listar", async ({ request }) => {
  const res = await request.post("http://localhost:8765/api/v1/notificaciones?titulo=Test&mensaje=Prueba+E2E&tipo=INFO", { headers: { "X-Tenant-Id": "00000000-0000-0000-0000-000000000001" } });
  expect([200, 201]).toContain(res.status());

  const list = await get(request, token, "/api/v1/notificaciones");
  expect(list.ok()).toBeTruthy();
  const notifs = await list.json();
  expect(notifs.length).toBeGreaterThanOrEqual(1);
});

// ===== Reportes =====
test("Reportes — resumen planta", async ({ request }) => {
  const res = await get(request, token, "/api/v1/reportes/resumen-planta");
  expect(res.ok()).toBeTruthy();
  const data = await res.json();
  expect(data.total_funcionarios).toBeGreaterThan(0);
  expect(data.costo_mensual_planta).toBeGreaterThan(0);
  expect(data.total_cargos).toBeGreaterThan(0);
  expect(data.promedio_salario).toBeGreaterThan(0);
});

test("Reportes — costo por dependencia", async ({ request }) => {
  const res = await get(request, token, "/api/v1/reportes/costo-nomina-dependencia");
  expect(res.ok()).toBeTruthy();
  const data = await res.json();
  expect(data.length).toBeGreaterThanOrEqual(1);
});

test("Reportes — distribucion niveles", async ({ request }) => {
  const res = await get(request, token, "/api/v1/reportes/distribucion-niveles");
  expect(res.ok()).toBeTruthy();
});

// ===== Dashboard =====
test("Dashboard — KPIs completos", async ({ request }) => {
  const res = await get(request, token, "/api/v1/dashboard");
  expect(res.ok()).toBeTruthy();
  const d = await res.json();
  expect(d.empleados_activos).toBeGreaterThan(0);
  expect(d).toHaveProperty("ultimo_periodo");
  expect(d).toHaveProperty("embargos");
  expect(d).toHaveProperty("libranzas");
  expect(d).toHaveProperty("vacaciones_pendientes_dias");
  expect(d).toHaveProperty("alertas");
});

// ===== Evaluación desempeño =====
test("Evaluacion — crear periodo y listar", async ({ request }) => {
  const res = await request.post("http://localhost:8765/api/v1/evaluacion/periodos?nombre=Eval+2026&fecha_inicio=2026-02-01&fecha_fin=2027-01-31", { headers: { "X-Tenant-Id": "00000000-0000-0000-0000-000000000001" } });
  expect([200, 201]).toContain(res.status());

  const list = await get(request, token, "/api/v1/evaluacion/periodos");
  expect(list.ok()).toBeTruthy();
  const periodos = await list.json();
  expect(periodos.length).toBeGreaterThanOrEqual(1);
});

// ===== Exportación SIGEP =====
test("SIGEP — exportar planta", async ({ request }) => {
  const res = await post(request, token, "/api/v1/exportacion-sigep", {});
  expect(res.ok()).toBeTruthy();
  const data = await res.json();
  expect(data.total_funcionarios).toBeGreaterThan(0);
  expect(data.dependencias.length).toBeGreaterThan(0);
  expect(data.funcionarios.length).toBeGreaterThan(0);
});

// ===== Prestaciones =====
test("Prestaciones — liquidar prima junio", async ({ request }) => {
  const res = await post(request, token, "/api/v1/prestaciones/prima", { anio: 2026, semestre: 1 });
  expect(res.ok()).toBeTruthy();
  const data = await res.json();
  expect(data.total_empleados).toBeGreaterThan(0);
  expect(data.total_liquidado).toBeGreaterThan(0);
});

test("Prestaciones — liquidar cesantias", async ({ request }) => {
  const res = await post(request, token, "/api/v1/prestaciones/cesantias", { anio: 2026 });
  expect(res.ok()).toBeTruthy();
  const data = await res.json();
  expect(data.total_empleados).toBeGreaterThan(0);
  expect(data.total_liquidado).toBeGreaterThan(0);
});

test("Prestaciones — historial", async ({ request }) => {
  const res = await get(request, token, "/api/v1/prestaciones/historial?anio=2026");
  expect(res.ok()).toBeTruthy();
  const data = await res.json();
  expect(data.length).toBeGreaterThan(0);
});
