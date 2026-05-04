# M01 — Maestros: Code Report

**Estado**: ✅ Verde (28 tests M01 + 38 M24 = 66 total, 2.95s)
**Fecha**: 2026-04-07
**Metodología**: TDD estricto (rojo → verde)

## Alcance entregado

### Domain (`src/nomina/modules/m01_maestros/domain/`)
- `entities.py`:
  - `TipoDocumento`, `NivelCargo`, `RegimenPensional`, `VinculacionEstado` (con `es_activa()`).
  - `EmpleadoPersona` con `validate_cedula()` (BR-M01-09: CC/TI numérico 6–10; PASAPORTE/PEP/CE alfanum).
  - `Cargo` inmutable cuando `vigencia_hasta != None` (`__setattr__` lock); `cerrar()`, `validate_ab_against_smlmv()`, `vigente_en()`.
  - `Vinculacion` con máquina de estados: `activate()` (BORRADOR→ACTIVA), `retirar()` (activa→EN_LIQUIDACION) con validación `fecha_retiro >= fecha_ingreso`.
  - `ParametroNormativo.crear_override_tenant()` aplicando **LEGAL-04** (override tenant ≥ valor global).
- `exceptions.py`: jerarquía `M01Error` con `PersonaDuplicadaError(persona_id=...)`, `CargoVigenciaInvalidError`, `TransicionEstadoInvalidError`, `FechaRetiroInvalidError`, `ParametroOverrideInvalidError`, `VinculacionActivaExistenteError`, `CargoNoVigenteError`, `CedulaInvalidError`.

### Application (`.../application/`)
- `PersonaService.crear()` — **BR-M01-02** duplicado por cédula incluye historial (raise con `persona_id`).
- `CargoService.nueva_vigencia()` — **BR-M01-03**: cierra vigencia anterior, crea nueva, rechaza fechas anteriores/iguales.
- `VinculacionService.crear()` — valida activa existente, cargo vigente, AB ≥ SMLMV; activa al guardar.
- `ParametroLookup.obtener_valor()` — delega prioridad tenant>global al repo (**BR-M01-05 / LEGAL-04**).
- `SMLMVChecker.cargos_bajo_smlmv()` — **BR-M01-01 / LEGAL-05**: solo retorna alertas, **no muta** cargos.

### Infrastructure (`.../infrastructure/orm_models.py`)
- `EmpleadoPersonaModel`, `CargoModel`, `VinculacionModel`, `ParametroNormativoModel`, `SindicatoModel`, `HistoriaCargoModel`.
- Todos con `tenant_id`, índices y unique constraints. `parametro_normativo.tenant_id` permite NULL (global).

### Migración Alembic `0002_m01_maestros.py`
- Crea las 6 tablas con FKs, índices, constraints (`asignacion_basica > 0`, `vigencia_hasta > vigencia_desde`, `fecha_retiro >= fecha_ingreso`).
- **Índice parcial único** `uq_vinc_persona_activa` que garantiza una sola vinculación activa por persona en estados activos.
- RLS habilitado y `FORCE` sobre todas las tablas (`tenant_id = current_setting('app.tenant_id')`); `parametro_normativo` con expresión `tenant_id IS NULL OR tenant_id = current_setting(...)` para permitir lectura del catálogo global.
- `historia_cargo` append-only vía trigger `raise_historia_cargo_immutable` (BEFORE UPDATE/DELETE).
- GRANTs sobre `nomina_app`.

## Tests

| Archivo | Tests | Cobertura |
|---|---|---|
| `tests/unit/test_m01_domain.py` | 17 | cédula, Cargo inmutable + AB vs SMLMV, máquina de estados Vinculacion, LEGAL-04 override |
| `tests/unit/test_m01_services.py` | 11 | Persona duplicado, Cargo nueva vigencia, Vinculacion creación + rechazos, ParametroLookup, SMLMVChecker no muta |

**Total M01**: 28/28 verde. **Suite global**: 66/66 en 2.95 s.

## Reglas de negocio mapeadas
- BR-M01-01 ✅ (alerta sin mutar — LEGAL-05)
- BR-M01-02 ✅ (duplicado con historial)
- BR-M01-03 ✅ (cierre + nueva vigencia)
- BR-M01-04 ⏳ (tabla `historia_cargo` lista; orquestación en M03/M04)
- BR-M01-05 ✅ (lookup tenant>global)
- BR-M01-09 ✅ (validación cédula CC/TI/PASAPORTE)

## Decisiones LEGAL aplicadas
- **LEGAL-04**: override por tenant validado en `ParametroNormativo.crear_override_tenant` y permitido en RLS.
- **LEGAL-05**: `SMLMVChecker` solo alerta, no auto-ajusta cargos.

## Pendientes / deuda explícita
1. **Repos concretos SQLAlchemy** (in-memory fakes en tests). Pendiente para integración con M02.
2. **Migración 0002 no ejecutada contra Postgres real** (mismo motivo que M24: sandbox sin DB).
3. **API router FastAPI** `/maestros/*` (no incluido en MVP de unidad — se conectará en bloque API).
4. **Tests de RLS runtime** para tablas M01 (replicar patrón `test_m24_rls_runtime`).
5. **`HistoriaCargoModel` orquestación**: el snapshot se escribirá desde M03 (encargos) y al cambiar cargo en M01 (futuro endpoint `cambiar_cargo`).

## Trazabilidad
- Dossier: `aidlc-docs/construction/unit-m01/{domain-entities,business-rules,business-logic-model}.md`
- Plan regeneración: `aidlc-docs/construction/plans/regeneration-plan.md` → marcar M01 como ✅ verde.
