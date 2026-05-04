# Unit-M02 — NFR Requirements

## Performance (CRÍTICO — núcleo del sistema)
- **NFR-M02-P1**: Evaluación de fórmula simple (1 concepto, 5 variables) < 1ms
- **NFR-M02-P2**: `topological_sort` de 200 conceptos < 50ms (parametrización, no runtime)
- **NFR-M02-P3**: `calcular_empleado` (50 conceptos típicos) < 50ms por empleado
- **NFR-M02-P4**: **TARGET CRÍTICO**: 10.000 empleados × 50 conceptos < 5 minutos (RNF-06)
- **NFR-M02-P5**: Validación de fórmula via API `/conceptos/validar-formula` < 100ms

## Capacidad
- **NFR-M02-C1**: Hasta 500 conceptos vigentes simultáneamente por tenant
- **NFR-M02-C2**: Snapshot por empleado en `LiquidacionEmpleado.conceptos_calculados` ~ 10KB JSONB
- **NFR-M02-C3**: 10.000 snapshots por período × 12 períodos/año = 120K rows/año/tenant
- **NFR-M02-C4**: Particionado mensual de `liquidacion_empleado` para mantener performance

## Security
- **NFR-M02-S1**: DSL parser custom — **NUNCA `eval()` Python**. Test anti-injection obligatorio
- **NFR-M02-S2**: Whitelist estricta de funciones (5 funciones)
- **NFR-M02-S3**: Hereda RLS de Unit-M24 para `concepto`, `parametro_normativo`, `liquidacion_empleado`
- **NFR-M02-S4**: `Concepto.formula` validada antes de persistir (BR-M02-04)
- **NFR-M02-S5**: Audit trail completo de cambios de fórmula vía `FormulaVersion` append-only

## Reliability / Determinism
- **NFR-M02-R1**: Idempotencia 100% (RNF-03) — test obligatorio TC-06 (3 ejecuciones idénticas)
- **NFR-M02-R2**: Inmutabilidad de fórmulas usadas en períodos cerrados (BR-M02-05)
- **NFR-M02-R3**: Errores aritméticos por empleado no abortan el período completo (BR-M02-09)

## Observability
- **NFR-M02-O1**: Métricas: `concepto_eval_duration_ms` (histogram), `formula_validation_failures_total`, `circular_dependency_rejections_total`, `liquidacion_empleado_errors_total`, `topological_sort_duration_ms`
- **NFR-M02-O2**: Tracing: cada `calcular_empleado` produce un span OpenTelemetry con vinculacion_id, periodo_id, num_conceptos
- **NFR-M02-O3**: Logging: WARN si `concepto_eval_duration_ms > 100ms` (concepto lento)
