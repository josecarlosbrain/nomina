# M03 — Encargos: Code Report

**Estado**: ✅ Verde (12 tests M03 + 18 M04 + 36 M02 + 28 M01 + 38 M24 = 132 total, 3.21 s)
**Fecha**: 2026-04-07
**Metodología**: TDD estricto

## Alcance entregado

### Domain (`src/nomina/modules/m03_encargos/domain/`)
- `encargo.py`:
  - `EstadoEncargo` (VIGENTE, FINALIZADO, REVOCADO).
  - `Encargo` dataclass con `vinculacion_id`, `cargo_titular_id`, `cargo_encargo_id`, fechas, acto_administrativo y motivo_revocacion.
  - Validación `fecha_fin >= fecha_inicio` en `__post_init__`.
  - `dias()` inclusivo (+1).
  - Máquina de estados: `finalizar()` y `revocar(motivo)` solo desde VIGENTE.
- `exceptions.py`: `EncargoFechaInvalidaError`, `EncargoSolapadoError`, `TransicionEncargoInvalidaError`.

### Application (`.../application/encargo_service.py`)
- `validar_no_solapa(existentes, inicio, fin)` — rechaza solapamientos con encargos VIGENTES o FINALIZADOS; **ignora REVOCADOS** (no produjeron efectos jurídicos).
- **`cargo_efectivo_para_liquidacion(cargo_titular, cargo_encargo)`** — FIX legal:
  - `encargo.AB > titular.AB` → encargo
  - `titular.AB > encargo.AB` → titular (defensivo)
  - **`empate` → TITULAR** (*in dubio pro operario*)
- `a_segmento_historia(encargo)` — integración con M04: genera `SegmentoHistoria` con `tipo=ENCARGO` listo para persistir en historia laboral.

### Infrastructure (`infrastructure/orm_models.py`)
- `EncargoModel` con FKs a `vinculacion` y `cargo` (titular + encargo), índices por tenant+vinculación y por tenant+estado.

### Migración Alembic `0005_m03_encargos.py`
- Tabla `encargo` con CHECK `fecha_fin >= fecha_inicio` y CHECK `estado IN ('VIGENTE','FINALIZADO','REVOCADO')`.
- **Constraint de exclusión GIST** parcial `WHERE (estado <> 'REVOCADO')` — garantiza no-solapamiento a nivel DB solo para encargos con efectos jurídicos.
- RLS forzado + GRANTs.

## Tests

| Archivo | Tests | Cobertura |
|---|---|---|
| `tests/unit/test_m03_encargos.py` | 12 | Validación fechas, `dias()` inclusivo, transiciones VIGENTE→FINALIZADO/REVOCADO, rechazo de revocar ya finalizado, solapamientos (rechazo, adyacente OK, revocado ignorado), **cargo efectivo: encargo mayor / titular mayor / empate→TITULAR (FIX)**, generación de segmento M04 |

**Suite global**: **132/132 verde en 3.21 s**.

## Bug corregido (trazabilidad)

> Del audit-consolidado punto 8: "M03 con regla 'in dubio pro operario' usando TITULAR en empate."

| Aspecto | Antes (deprecated S2) | Ahora |
|---|---|---|
| Empate en AB titular vs encargo | devolvía encargo / indeterminado | **TITULAR** (art. 2 CST, art. 53 CP) |
| Solapamiento de encargos | sin validación | dominio + constraint GIST parcial |
| Encargos revocados | contaban como vigentes | **ignorados** en validación de solapamiento |
| Integración M04 | inexistente | `a_segmento_historia()` crea `SegmentoHistoria` tipo ENCARGO |

Test sentinel del fix: `test_cargo_efectivo_empate_devuelve_TITULAR_FIX_IN_DUBIO_PRO_OPERARIO` — dos cargos con AB=2500000, el efectivo devuelto es el titular (codigo="T").

## Fundamento legal

- **Art. 53 CP** — "In dubio pro operario" como principio mínimo fundamental.
- **Art. 2 CST** — favorabilidad en caso de duda sobre la aplicación de normas.
- **Decreto 648/2017** (empleo público) — encargo no extingue el vínculo con el cargo titular.

## Pendientes / deuda explícita

1. Repos concretos y endpoints REST `/encargos/*`.
2. Migración `0005` no ejecutada contra Postgres real (valida la sintaxis `EXCLUDE USING gist ... WHERE`).
3. Tests RLS runtime M03.
4. Hook transaccional que al crear un `Encargo` persiste en M04 `SegmentoHistoria` (en MVP queda en orquestador superior; `a_segmento_historia()` ya lo entrega).
5. Reglas adicionales (quién puede ser encargado, requisitos de perfil, topes) — fuera del MVP del fix.

## Trazabilidad

- Bug referenciado en `aidlc-docs/audit-consolidado.md` §S2 deprecated y Fase 2 Bloque C punto 8.
- Plan regeneración: marcar M03 como ✅ verde con fix *in dubio pro operario* cerrado.
