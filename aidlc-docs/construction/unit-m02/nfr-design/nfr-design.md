# Unit-M02 — NFR Design

## Performance Patterns

### Pre-computación del orden topológico
- `CalculationEngine.__init__` ejecuta `topological_sort` UNA VEZ.
- El mismo `engine` se reusa para todos los empleados del mismo período.
- Costo amortizado: O(N + E) en init, O(M conceptos) por empleado en runtime.

### Reuso del Evaluator
- `FormulaEvaluator` se instancia por empleado (variables distintas).
- El parser tokeniza la fórmula en cada `evaluate()`. Mejora futura: cache del AST por `formula` string.

### Plan de paralelización (si NFR-M02-P4 no se cumple en serial)
1. **Fase 1 — Mono-thread**: implementación inicial. Medir con 10K empleados.
2. **Fase 2 — multiprocessing.Pool**: si > 5 min, 4-8 workers, batch de 250 empleados/worker.
3. **Fase 3 — distribuido (post-MVP)**: Celery con shards por tenant si volumen lo justifica.

### Caché de parámetros normativos
- Resueltos UNA VEZ por período (no por empleado).
- Inyectados como inputs constantes en `ContextoEvaluacion`.

### Particionado de snapshots
```sql
CREATE TABLE liquidacion_empleado (
  ...
) PARTITION BY RANGE (ejecutado_at);

CREATE TABLE liquidacion_empleado_2026_04 PARTITION OF liquidacion_empleado
  FOR VALUES FROM ('2026-04-01') TO ('2026-05-01');
```

## Security Patterns

### Anti-injection en DSL
```python
# tests/unit/test_formula_evaluator.py
def test_no_eval_injection():
    e = FormulaEvaluator({})
    with pytest.raises((FormulaParseError, FormulaEvalError)):
        e.evaluate("__import__('os').system('rm -rf /')")
    # `__import__` falla porque hay paréntesis dentro de IDENT no permitido
```

### Validación de fórmula contra catálogo cerrado
```python
ALLOWED_SYSTEM_VARS = {
    "AB", "dias_laborados", "dias_periodo",
    "SMLMV", "UVT", "AUX_TRANSPORTE",
    "IBC_salud", "IBC_pension", "IBC_arl", "IBC_parafiscales",
    "horas_extras_diurnas", "horas_extras_nocturnas",
    "horas_extras_dominicales_diurnas", "horas_extras_dominicales_nocturnas",
    "factor_promedio_6m", "factor_promedio_12m",
}
ALLOWED_FUNCTIONS = {"min", "max", "if", "floor", "ceiling"}
```

## Idempotency Pattern

```python
def calcular_o_recuperar_snapshot(periodo_id, vinculacion_id, contexto) -> LiquidacionEmpleado:
    input_hash = sha256(json.dumps({
        "AB": str(contexto.AB),
        "dias_laborados": contexto.dias_laborados,
        ...
    }, sort_keys=True).encode()).hexdigest()

    existing = repo.find_latest(periodo_id, vinculacion_id)
    if existing and existing.input_hash == input_hash:
        return existing  # idempotencia: mismos inputs → mismo snapshot

    nuevo = engine.calcular_empleado(contexto)
    nuevo.input_hash = input_hash
    nuevo.snapshot_version = (existing.snapshot_version + 1) if existing else 1
    repo.save(nuevo)
    return nuevo
```

## Error Handling per-Employee

```python
async def calcular_periodo(periodo_id):
    snapshot_periodo = SnapshotPeriodo(periodo_id=periodo_id, errores=[])
    for vinculacion in empleados_activos:
        try:
            contexto = build_contexto(vinculacion, periodo_id)
            resultado = engine.calcular_empleado(contexto)
            snapshot_periodo.empleados.append(resultado)
        except Exception as e:
            snapshot_periodo.errores.append({
                "vinculacion_id": vinculacion.id,
                "error": str(e),
                "timestamp": utcnow(),
            })
            logger.error("calcular_empleado_failed", vinculacion_id=vinculacion.id, error=str(e))
    if snapshot_periodo.errores:
        snapshot_periodo.estado = "BLOQUEADO_POR_ERRORES"
    return snapshot_periodo
```

## Logical Components

```
src/nomina/modules/m02_conceptos/
├── domain/
│   ├── entities.py             # Concepto, ParametroNormativo, FormulaVersion, ConceptoAplicabilidad
│   ├── value_objects.py        # ContextoEvaluacion, ResultadoConcepto, ResultadoEmpleado
│   ├── formula_evaluator.py    # Parser DSL recursivo descendente
│   ├── topological_sorter.py   # Kahn's algorithm
│   ├── calculation_engine.py   # Orchestrador
│   └── exceptions.py           # FormulaParseError, FormulaEvalError, CircularDependencyError
├── infrastructure/
│   ├── orm_models.py
│   ├── repositories.py
│   └── parametro_cache.py      # Redis wrapper
├── application/
│   ├── concepto_service.py     # CRUD + validación topológica
│   ├── periodo_calculation_service.py
│   └── formula_validation_service.py
└── api/
    └── v1.py
```
