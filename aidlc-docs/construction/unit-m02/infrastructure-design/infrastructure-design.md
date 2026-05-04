# Unit-M02 — Infrastructure Design

Hereda stack base de Unit-M24. Específicos:

## RDS PostgreSQL

### Particionado de snapshots
```sql
CREATE TABLE liquidacion_empleado (
  id UUID NOT NULL,
  tenant_id UUID NOT NULL,
  periodo_id UUID NOT NULL,
  vinculacion_id UUID NOT NULL,
  snapshot_version INT NOT NULL,
  estado VARCHAR(20) NOT NULL,
  conceptos_calculados JSONB NOT NULL,
  total_devengos NUMERIC(15,6) NOT NULL,
  total_deducciones NUMERIC(15,6) NOT NULL,
  neto NUMERIC(15,6) NOT NULL,
  input_hash VARCHAR(64) NOT NULL,
  ejecutado_por UUID NOT NULL,
  ejecutado_at TIMESTAMPTZ NOT NULL,
  PRIMARY KEY (id, ejecutado_at)
) PARTITION BY RANGE (ejecutado_at);

CREATE INDEX ix_liq_periodo_vinc ON liquidacion_empleado (periodo_id, vinculacion_id, snapshot_version DESC);
CREATE UNIQUE INDEX uq_liq_periodo_vinc_version ON liquidacion_empleado (periodo_id, vinculacion_id, snapshot_version);

-- Auto-creación de particiones futuras vía Celery Beat
```

### Sizing
- Conceptos por tenant: ~200 vigentes promedio → 12.000 rows totales (200 × 50 tenants × 1.2 versiones promedio)
- Snapshots: 10K empleados × 12 períodos/año × 50 tenants = 6M rows/año → particionado mensual obligatorio

## Redis (caché de parámetros)
```
namespace: param:
keys:
  param:global:SMLMV → "1750905"
  param:{tenant_id}:UVT → "52374"
ttl: 86400 (24h)
invalidación: por evento parametro.actualizado
```

## CloudWatch Metrics & Alarms
| Métrica | Tipo | Alarma |
|---|---|---|
| `m02_calcular_empleado_duration_ms` | histogram | P95 > 100ms → Slack |
| `m02_calcular_periodo_duration_s` | histogram | P95 > 300s para 10K → PagerDuty |
| `m02_topological_sort_duration_ms` | histogram | P95 > 100ms → Slack |
| `m02_circular_rejections_total` | counter | (informativo) |
| `m02_liquidacion_errors_per_period` | gauge | > 0 al cierre → Slack |

## OpenTelemetry Tracing
```python
@tracer.start_as_current_span("m02.calcular_empleado")
def calcular_empleado(contexto):
    span = trace.get_current_span()
    span.set_attribute("vinculacion_id", str(contexto.vinculacion_id))
    span.set_attribute("num_conceptos", len(self._conceptos_ordenados))
    ...
```

## Performance Test Suite
```
tests/perf/
├── test_motor_10k_empleados.py    # NFR-M02-P4 — TARGET CRÍTICO
├── test_topological_sort_200_conceptos.py
├── test_evaluator_1000_runs.py    # Idempotencia + benchmark
└── test_validacion_formula_p95.py
```
