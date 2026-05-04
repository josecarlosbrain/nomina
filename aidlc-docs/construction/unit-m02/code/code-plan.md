# Unit-M02 — Code Plan

## Files

### Domain
- [x] `m02_conceptos/domain/entities.py` — Concepto, ParametroNormativo, TipoConcepto, RoundingRule
- [ ] `m02_conceptos/domain/entities_extra.py` — FormulaVersion, ConceptoAplicabilidad
- [x] `m02_conceptos/domain/topological_sorter.py` — Kahn's algorithm
- [x] `m02_conceptos/domain/formula_evaluator.py` — Parser DSL recursivo descendente
- [x] `m02_conceptos/domain/calculation_engine.py` — Orquestador
- [ ] `m02_conceptos/domain/value_objects.py` — ContextoEvaluacion (estratificado), LiquidacionEmpleado snapshot
- [ ] `m02_conceptos/domain/exceptions.py` — Errores específicos

### Infrastructure
- [x] `m02_conceptos/infrastructure/orm_models.py`
- [x] `m02_conceptos/infrastructure/repositories.py`
- [ ] `m02_conceptos/infrastructure/parametro_cache.py` — Redis wrapper
- [ ] `m02_conceptos/infrastructure/liquidacion_repository.py`

### Application
- [ ] `m02_conceptos/application/concepto_service.py` — CRUD + validación topológica
- [ ] `m02_conceptos/application/periodo_calculation_service.py` — Use Case principal
- [ ] `m02_conceptos/application/formula_validation_service.py` — Validación contra catálogo

### API
- [x] `m02_conceptos/api/v1.py` — POST /conceptos, POST /validar-formula, GET/POST /parametros-normativos
- [ ] Endpoint adicional: GET /conceptos/arbol-dependencias

### Tests
- [x] `tests/unit/test_decimal_arithmetic.py` — TC-05
- [x] `tests/unit/test_formula_evaluator.py` — Parser + anti-injection
- [x] `tests/unit/test_calculation_engine.py` — TC-01..08, idempotencia, ciclos
- [ ] `tests/unit/test_concepto_service.py` — Validación topológica al persistir
- [ ] `tests/integration/test_motor_e2e.py` — Pipeline completo con DB
- [ ] `tests/perf/test_motor_10k_empleados.py` — NFR-M02-P4 (CRÍTICO)
- [ ] `tests/perf/test_topological_sort_200.py`
- [ ] `tests/integration/test_idempotencia_input_hash.py`

### Migrations
- [x] `alembic/versions/0002_m01_m02_schema.py`
- [ ] `alembic/versions/0002d_liquidacion_empleado_partitioned.py`
- [ ] `alembic/versions/0002e_formula_version_table.py`

## Status leyenda
- [x] = Generado en Sprint S1 build
- [ ] = Pendiente (próxima iteración)
