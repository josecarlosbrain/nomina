# Performance Test Instructions

## Estado actual

No hay tests de performance ejecutables en la suite. El pyproject declara
`pytest-benchmark` y un marker `perf`, pero no existen casos `@pytest.mark.perf`
todavía.

## Plan recomendado (deuda explícita)

Cuando se aborde, los benchmarks deben cubrir el camino caliente:

1. **Motor de conceptos** (`tests/perf/test_engine_perf.py`)
   - `MotorConceptos.evaluar` con 100/500/1000 conceptos topológicamente ordenados.
   - Objetivo: ≤ 50 ms para 100 conceptos por empleado en CPython 3.13.
2. **Pre-nómina período completo** (`tests/perf/test_prenomina_perf.py`)
   - `PreNominaService.ejecutar` con 1k/5k/10k empleados.
   - Objetivo: ≤ 20 s para 10k empleados con 30 conceptos cada uno.
3. **Generación PILA** (`tests/perf/test_pila_perf.py`)
   - `PilaService.generar_planilla` + persistencia con 10k líneas.
4. **Liquidación masiva de incapacidades** (`tests/perf/test_incapacidades_perf.py`).

## Ejecución

```bash
PYTHONPATH=src python -m pytest -m perf --benchmark-only
```

## RNF de referencia (del PRD v8.0)

| RNF | Descripción | Umbral |
|---|---|---|
| RNF-01 | Latencia API p99 | ≤ 800 ms |
| RNF-02 | Throughput nómina | 10k empleados / 20 s |
| RNF-03 | Idempotencia (input_hash) | 100% reproducibilidad |
| RNF-04 | Multi-tenant isolation | RLS forzado, 0 fugas en 1M requests |
