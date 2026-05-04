# M22-min — Portal del Empleado: Code Report

**Estado**: ✅ Verde (13 tests M22 + 233 previos = **246 total**, 3.22 s)
**Fecha**: 2026-04-07
**Metodología**: TDD estricto

## Alcance MVP

Casos de uso:
1. Consultar desprendible propio.
2. Consultar saldo de vacaciones propio.
3. Radicar solicitud de vacaciones.
4. Descargar certificado de ingresos y retenciones.

### Domain
- `sesion_empleado.py`: `SesionEmpleado(tenant_id, vinculacion_id, estado, fecha_retiro)`, `EstadoVinculacionPortal` (ACTIVA / SUSPENDIDA / TERMINADA).
- `exceptions.py`: `AccesoNoAutorizadoError`, `TenantMismatchError`, `AccesoExpiradoError`.

### Application — `PortalService`
Guardas en orden estricto:
1. **`_verificar_self`**: el `vinculacion_id` del recurso debe coincidir con el de la sesión (bloquea empleado-a-empleado).
2. **`_verificar_tenant`**: si se pasa `tenant_recurso`, debe coincidir con `sesion.tenant_id` (sentinel multi-tenant).
3. **`_verificar_lectura` (LEGAL-07)**:
   - ACTIVA → lectura normal, no audita.
   - SUSPENDIDA → `AccesoNoAutorizadoError`.
   - TERMINADA → chequea `fecha_retiro` contra ventana **10 años** (CST art. 488). Fuera de ventana: `AccesoExpiradoError`. Dentro: devuelve `True` para que el caso de uso audite.
4. **`_verificar_escritura`**: solo ACTIVA puede radicar solicitudes (post-retiro es solo-lectura).
5. **`_auditar_post_retiro`**: inserta en `AuditLogStub` con `motivo=POST_RETIREMENT_ACCESS`, `vinculacion_id`, `tenant_id`, `recurso`, `detalle`.

`AuditLogStub` con `registrar(...)` y `entradas_por_motivo(motivo)`, inyectable (en prod → repositorio concreto sobre `portal_audit_log`).

### Infraestructura — migración `0012_m22_portal.py`
- `portal_sesion` con CHECK de estado.
- `portal_audit_log` con `(motivo, recurso, detalle JSONB, created_at)`, índice `(motivo, created_at)`.
- **Trigger append-only** `tg_portal_audit_append_only` sobre `portal_audit_log` que rechaza `UPDATE` y `DELETE` (LEGAL-07 requiere evidencia inmutable).
- RLS forzado en ambas tablas.

## Tests (`tests/unit/test_m22_portal.py`, 13)

| Grupo | Tests |
|---|---|
| Happy path empleado activo | 4 (desprendible, saldo, solicitud, certificado) |
| Aislamiento self | 3 (desprendible, solicitud, saldo ajenos) |
| Aislamiento multi-tenant | 1 (sentinel `TenantMismatchError`) |
| **LEGAL-07** POST_RETIREMENT_ACCESS | 5 (lectura dentro de 10 años, audit generado, activo NO audita, >10 años expira, ex-empleado NO puede escribir) |

## Decisiones LEGAL materializadas

| ID | Regla | Código | Test |
|---|---|---|---|
| LEGAL-07 | Acceso post-retiro 10 años solo-lectura + audit obligatorio | `_verificar_lectura` + `_auditar_post_retiro` + trigger DB append-only | 5 tests |
| — | Aislamiento empleado-a-empleado | `_verificar_self` | 3 tests |
| — | Aislamiento multi-tenant defensa en profundidad | `_verificar_tenant` + RLS DB | `test_sesion_no_puede_acceder_a_otro_tenant` |
| — | Post-retiro es solo-lectura | `_verificar_escritura` | `test_ex_empleado_NO_puede_radicar_solicitudes` |

## Pendientes

1. Integración real con M17 (desprendible), M08 (vacaciones), M13 (certificado ingresos).
2. Autenticación: OIDC + hash de contraseña; sesión firmada.
3. Rate limiting concreto (Redis token bucket).
4. Notificaciones al empleado (email/SMS) al radicar solicitudes.
5. Repos SQLAlchemy concretos para `portal_sesion` y `portal_audit_log`.
6. Migración `0012` no ejecutada contra Postgres real.
7. UI frontend (fuera del scope backend MVP).

## Trazabilidad

- Unidad **12/13**. Cierra **Sprint S4** (M08, M09, M22-min).
- Sigue Sprint S5 final: **M12 — Liquidación Definitiva + XML DIAN** (LEGAL-06, LEGAL-12).
