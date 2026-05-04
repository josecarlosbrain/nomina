# M02 — Motor de Conceptos: Code Report

**Estado**: ✅ Verde (36 tests M02 + 28 M01 + 38 M24 = 102 total, 3.04s)
**Fecha**: 2026-04-07
**Metodología**: TDD estricto (rojo → verde)

## Alcance entregado

### Domain (`src/nomina/modules/m02_motor/domain/`)
- `arithmetic.py` — `to_decimal()` (rechaza floats), `round_ceiling_peso()` (RNF-01), `safe_divide()` con precisión 6 ROUND_HALF_EVEN. `getcontext().prec = 28`.
- `dsl.py` — Tokenizer + parser recursivo (expr/term/factor) + evaluator. **Whitelist estricta** `{min, max, if, floor, ceiling}`. `FormulaParseError` y `FormulaEvalError` con mensajes con sugerencias. `extract_identifiers()` para validación previa.
- `concepto.py` — `TipoConcepto` enum (9 tipos), `PRIORITY_RANGES` por tipo (INV-CON-01), `Concepto` dataclass con validación de rangos, no auto-referencia (INV-CON-02), inmutabilidad post-cierre (INV-CON-06) vía `marcar_usado_en_cierre()` + `actualizar_formula()`.
- `topo.py` — Kahn topological sort con heap por `priority` como tiebreak (BR-M02-04 determinismo). Variables de sistema en `depends_on` se ignoran (no son nodos).
- `contexto.py` — `ContextoEvaluacion` value object con `to_variables()` (aplana a env Decimal) y `hash()` (sha256 determinístico para INV-LIQ-03 / RNF-03).
- `exceptions.py` — `CicloDetectadoError`, `ConceptoInmutableError`, `PriorityFueraDeRangoError`, `AutoReferenciaError`.

### Application (`.../application/`)
- `ibc_calculator.py`:
  - **`calcular_ibc(ctx)`** — base = AB (o AB×0.70 si integral); `min(base, 25×SMLMV)`; `round_ceiling_peso`. **CRIT-02 / LEGAL-01** garantizado.
  - **`parafiscal_aplica(ab, smlmv)`** → `ab < 10×smlmv` (estricto, **LEGAL-02**).
  - **`aux_transporte_aplica(ab, smlmv)`** → `ab < 2×smlmv` (estricto, **LEGAL-03**).
- `engine.py` — `MotorConceptos.evaluar(conceptos, ctx)`:
  1. `topological_sort(conceptos)` (orden determinístico).
  2. Construye env desde `ctx.to_variables()`.
  3. Por cada concepto en orden: `evaluate(formula, env)` → **redondeo solo al final** (CRIT-03 — no doble redondeo) → propaga al env.

### Infrastructure (`.../infrastructure/orm_models.py`)
- `ConceptoModel` (con `used_in_close`, ARRAY `depends_on`/`applies_to_nomina_types`).
- `FormulaVersionModel` (append-only).
- `ConceptoAplicabilidadModel` (relación N:M Concepto↔TipoNomina).
- `LiquidacionEmpleadoModel` (snapshot inmutable, JSONB conceptos_calculados, input_hash indexado).

### Migración Alembic `0003_m02_motor.py`
- 4 tablas con FKs, constraints, índices.
- RLS forzado en todas (`tenant_id = current_setting('app.tenant_id')`).
- Trigger `fv_no_mutate` sobre `formula_version` (append-only).
- Trigger `liq_inmutable` sobre `liquidacion_empleado` que rechaza UPDATE/DELETE cuando `OLD.estado IN ('APROBADO','CERRADO')` (RNF-02).
- CHECK constraints: `priority BETWEEN 0 AND 1000`, `vigencia_hasta > vigencia_desde`.
- GRANTs sobre `nomina_app`.

## Tests

| Archivo | Tests | Cobertura |
|---|---|---|
| `tests/unit/test_m02_dsl.py` | 17 | parser, aritmética Decimal, whitelist, errores, extract_identifiers, to_decimal rechaza float, round_ceiling_peso |
| `tests/unit/test_m02_engine.py` | 19 | Concepto invariantes, topo sort + tiebreak + ciclos, hash determinístico, **IBC TC-01/02/03 + cap integral**, parafiscal LEGAL-02 estricto, aux transporte LEGAL-03 estricto, **CRIT-03 doble redondeo**, motor end-to-end con dependencias, idempotencia RNF-03 |

**Suite global**: **102/102 verde en 3.04 s**.

## CRIT issues — estado

- **CRIT-02** (IBC cap 25×SMLMV): ✅ resuelto en `calcular_ibc()`. Test `test_ibc_cap_25_smlmv_tc02_CRIT_02` + integral con cap (`test_ibc_integral_alto_tambien_aplica_cap`).
- **CRIT-03** (doble redondeo): ✅ resuelto en `MotorConceptos.evaluar()` — el evaluator devuelve Decimal exacto y solo el resultado final del concepto se redondea. Test `test_motor_no_dobla_redondeo_CRIT_03` con caso `(AB/30)*15` que diverge entre redondeo intermedio (617295) vs final (**617284 ✓**).

## Decisiones LEGAL aplicadas

- **LEGAL-01**: cap 25×SMLMV en `calcular_ibc` con regla en engine + test sentinel.
- **LEGAL-02**: parafiscal exoneración estricta `< 10×SMLMV` (no `<=`).
- **LEGAL-03**: aux transporte estricto `< 2×SMLMV`.
- **LEGAL-08** (ARL dinámica): habilitada vía consumo de `ParametroNormativo` por código (la tarifa se inyecta como variable en el contexto y la fórmula del concepto la usa). No requiere lógica adicional en M02 — la dinamización ocurre en M01 ParametroLookup.

## Reglas BR-M02 mapeadas

- BR-M02-01 ✅ Whitelist DSL
- BR-M02-02 ✅ Decimal exacto, ROUND_CEILING al peso, rechazo float, safe_divide
- BR-M02-03 ⏳ Cycle detection en runtime ✅; en endpoint POST/PUT pendiente (router)
- BR-M02-04 ✅ Idempotencia (Decimal + topo determinístico + hash + test 3×)
- BR-M02-05 ✅ Inmutabilidad de fórmulas usadas en cierre (`marcar_usado_en_cierre`)
- BR-M02-06 ✅ Convencionales vacíos en MVP (vía `convencion_valores={}`)
- BR-M02-07 ⏳ Conceptos manuales (`accepts_manual_value`) — diferido a M17
- BR-M02-08 ⏳ Paralelización — MVP serial
- BR-M02-09 ⏳ Manejo errores por empleado — pendiente en orquestador de período (M07)
- BR-M02-10 ⏳ Cache Redis parámetros — pendiente Redis adapter
- BR-M02-11 ⏳ Endpoint validar-formula con sugerencias Levenshtein — pendiente router
- BR-M02-12 ⏳ Audit trail — usa AuditLogger M24 (integración pendiente en repos)

## Pendientes / deuda explícita

1. **Repos concretos SQLAlchemy** y FastAPI router `/conceptos/*`, `/conceptos/validar-formula`.
2. **Migración 0003 no ejecutada contra Postgres real** (sandbox sin DB).
3. **Tests RLS runtime M02** (replicar patrón M24).
4. **Redis cache adapter** para `ParametroNormativo` (BR-M02-10).
5. **Orquestador de período** (M07) que invocará `MotorConceptos.evaluar()` por empleado y manejará errores BR-M02-09.
6. **Performance benchmark**: 10K empleados < 5 min (BR-M02-08) — pendiente perf test.
7. **`safe_divide` no integrado al DSL evaluator**: el operador `/` actualmente lanza `ZeroDivisionError` directo (cumple el contrato del test); el wrapper `safe_divide` queda disponible para fórmulas que requieran ratio con precisión intermedia explícita.

## Trazabilidad

- Dossier: `aidlc-docs/construction/unit-m02/functional-design/{domain-entities,business-rules,business-logic-model}.md`
- Plan regeneración: marcar M02 como ✅ verde con CRIT-02 y CRIT-03 cerrados.
