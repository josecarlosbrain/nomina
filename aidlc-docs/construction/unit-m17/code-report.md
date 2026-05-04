# M17 — Período y Pre-nómina: Code Report

**Estado**: ✅ Verde (15 tests M17 + 145 previos = 160 total, 2.99 s)
**Fecha**: 2026-04-07
**Metodología**: TDD estricto

## Alcance entregado

### Domain (`src/nomina/modules/m17_periodo/domain/`)
- `periodo.py`:
  - `EstadoPeriodo`: ABIERTO → PRE_NOMINA → APROBADO → CERRADO.
  - `TipoPeriodo`: MENSUAL, QUINCENAL.
  - `Periodo` dataclass con validación `fecha_fin >= fecha_inicio` en `__post_init__` y máquina de estados (`marcar_pre_nomina`, `aprobar`, `cerrar`). Transiciones inválidas lanzan `PeriodoEstadoInvalidoError`.
- `exceptions.py`: `PeriodoFechaInvalidaError`, `PeriodoEstadoInvalidoError`.

### Application (`.../application/prenomina_service.py`)
- `SnapshotEmpleado` (vinculacion_id, conceptos, ibc, total_devengos, total_deducciones, neto, input_hash).
- `ErrorCalculo` y `ResultadoPreNomina` con `puede_cerrar()`, `totales_periodo()`, `agregar_error()`.
- **`PreNominaService.ejecutar(periodo, conceptos, contextos)`**: delega a `MotorConceptos.evaluar` por empleado, calcula IBC vía `m02.calcular_ibc` (CRIT-02 ya aplicado), totaliza devengos/deducciones/neto, guarda `input_hash = ctx.hash()` por snapshot (RNF-03).
- **BR-M02-09**: error en un empleado se captura en `errores[]` y el loop continúa con el resto.
- **`verificar_sentinel_ibc(resultado, smlmv)` → LEGAL-01 period-level**: recorre todos los snapshots y lanza `SentinelIBCViolationError` si alguno tiene `ibc > 25×SMLMV`. Defensa en profundidad: si CRIT-02 fallara en `calcular_ibc`, este sentinel lo detecta antes de persistir/aprobar.
- `aprobar_periodo(periodo, resultado)`: bloquea la transición a APROBADO si `resultado.puede_cerrar() is False`.

### Infrastructure + migración `0007_m17_periodo.py`
- `PeriodoModel` y tabla `periodo` con UNIQUE `(tenant_id, tipo_nomina_id, fecha_inicio, fecha_fin)`, CHECKs `fecha_fin >= fecha_inicio`, `tipo IN (MENSUAL,QUINCENAL)`, `estado IN (ABIERTO,PRE_NOMINA,APROBADO,CERRADO)`. RLS forzado.

## Tests

| Archivo | Tests | Cobertura |
|---|---|---|
| `tests/unit/test_m17_periodo.py` | 15 | Validación de fechas, estado inicial, transiciones válidas e inválidas, ejecución masiva, **BR-M02-09 (error en un empleado no aborta)**, bloqueo de cierre con errores, **LEGAL-01 sentinel period-level** (cap respetado + detección de manipulación), totalización, `input_hash` por snapshot |

**Suite global**: **160/160 verde en 2.99 s**.

## Decisiones LEGAL aplicadas

| ID | Regla | Implementación | Test sentinel |
|---|---|---|---|
| **LEGAL-01** | IBC cap 25×SMLMV (defensa en profundidad a nivel período) | `verificar_sentinel_ibc` | `test_LEGAL_01_sentinel_detecta_si_snapshot_fue_manipulado` |
| **BR-M02-09** | Falla individual no aborta el período | `ejecutar` captura por empleado | `test_pre_nomina_un_empleado_falla_no_aborta_periodo_BR_M02_09` |
| **RNF-03** | Idempotencia por `input_hash` | `SnapshotEmpleado.input_hash = ctx.hash()` | `test_input_hash_guardado_por_snapshot` |

## Pendientes / deuda explícita

1. Repositorio concreto SQLAlchemy + endpoints REST `/periodos/*`, `/pre-nomina/*`.
2. Persistencia de `SnapshotEmpleado` (tabla `liquidacion_empleado` ya existe en M02 — falta adapter).
3. Migración `0007` no ejecutada contra Postgres real.
4. Tests RLS runtime M17.
5. Trigger DB que refleje la máquina de estados (hoy solo CHECK de dominio de valores).

## Trazabilidad

- Decisiones en `aidlc-docs/audit-consolidado.md` LEGAL-01 y BR-M02-09.
- Plan regeneración: M17 cierra Sprint S2. Sigue S3 con M13 (PILA) y M07 (Sustitución Pensional).
