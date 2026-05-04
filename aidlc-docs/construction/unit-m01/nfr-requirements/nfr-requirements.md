# Unit-M01 — NFR Requirements

## Performance
- **NFR-M01-P1**: `find_by_cedula` < 20ms (P95) — índice unique en `empleado_persona.cedula`
- **NFR-M01-P2**: `find_activa_by_persona` < 30ms (P95) — índice compuesto `(tenant_id, persona_id, estado)`
- **NFR-M01-P3**: `find_vigente` (cargo) < 30ms (P95) — índice `(tenant_id, codigo, vigencia_desde DESC)`
- **NFR-M01-P4**: `POST /vinculaciones` end-to-end < 200ms (P95) — incluye validaciones y audit
- **NFR-M01-P5**: Lookup parámetro normativo < 5ms (P95) con cache Redis hit; < 30ms con miss

## Capacidad
- **NFR-M01-C1**: 50 tenants concurrentes
- **NFR-M01-C2**: Hasta 250.000 personas globales en MVP
- **NFR-M01-C3**: Hasta 50.000 vinculaciones activas por tenant
- **NFR-M01-C4**: Hasta 5.000 cargos por tenant (todas las versiones históricas)

## Security
- **NFR-M01-S1**: Hereda RLS de Unit-M24 para cargo, vinculacion, historia_cargo (políticas creadas en migración 0002)
- **NFR-M01-S2**: `empleado_persona` SIN RLS pero con BR-M01-06 enforcement en repository
- **NFR-M01-S3**: Cuenta bancaria cifrada con KMS (BR-M01-07); número completo solo visible para JEFE_NOMINA con 2FA
- **NFR-M01-S4**: Catálogos soporte (Banco, EPS, AFP) inmutables vía seed (no CRUD por usuario)
- **NFR-M01-S5**: Auditoría de toda lectura del número completo de cuenta bancaria

## Data Integrity
- **NFR-M01-D1**: Constraint exclusion en BD para evitar vigencias solapadas (BR-M01-03)
- **NFR-M01-D2**: FK constraints entre vinculacion → cargo, persona, empresa
- **NFR-M01-D3**: HistoriaCargo append-only enforced por trigger (similar a audit_log de M24)

## Observability
- **NFR-M01-O1**: Métricas: `personas_creadas_total`, `personas_duplicadas_rejected_total`, `vinculaciones_activas_count_per_tenant`, `cargos_below_smlmv_count`
- **NFR-M01-O2**: Alerta cuando `cargos_below_smlmv_count > 0` (post-actualización SMLMV)
