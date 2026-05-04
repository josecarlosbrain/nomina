# Unit-M24 — Business Rules

## BR-AUTH-01: Password Policy
- Mínimo 12 caracteres
- Verificación contra lista de breached passwords (HIBP API o lista local en MVP)
- Hash con bcrypt cost ≥ 12 (SECURITY-12)
- Usuarios admin (ADMIN, JEFE_NOMINA) requieren MFA configurado obligatoriamente

## BR-AUTH-02: Account Lockout
- 5 intentos fallidos consecutivos → bloqueo 15 minutos
- Reset del contador al login exitoso
- Notificación por email al usuario en intento de login durante bloqueo
- Audit log: cada intento fallido y cada bloqueo

## BR-AUTH-03: JWT Claims
```
{
  "sub": "<user_id>",
  "tenant_id": "<empresa_id>",  // omitido para SUPER_ADMIN
  "rol": "<role>",
  "mfa_verified": <bool>,
  "iat": <timestamp>,
  "exp": <timestamp>,             // iat + 1 hora
  "iss": "nomina-it",
  "aud": "nomina-api"
}
```
- Algoritmo: RS256 (asimétrico). Clave privada en AWS Secrets Manager
- Refresh token rotativo con TTL 7 días
- Detección de reuso → revocar todos los tokens del usuario

## BR-AUTH-04: Operaciones Irreversibles (HITL)
Las siguientes operaciones requieren:
1. `mfa_verified=true` en JWT
2. `ConfirmationToken` con edad ≥ 5 segundos al consumir (anti-bot)
3. Doble confirmación explícita en UI

| Operación | Endpoint | Audit action |
|---|---|---|
| Cierre de período | POST /periodos/{id}/aprobar | CONFIRM |
| Aprobación liquidación definitiva | POST /liquidaciones-definitivas/{id}/aprobar | CONFIRM |
| Reapertura período (excepcional) | POST /periodos/{id}/reabrir | CONFIRM |
| Activación embargo (post-MVP) | POST /embargos/{id}/activar | CONFIRM |
| Retiro de empleado | POST /vinculaciones/{id}/retirar | CONFIRM |

## BR-TENANT-01: RLS Enforcement
- TODA tabla de datos de negocio incluye columna `tenant_id UUID NOT NULL`
- Política RLS PostgreSQL: `CREATE POLICY tenant_isolation ON <tabla> USING (tenant_id = current_setting('app.tenant_id')::uuid)`
- TenantMiddleware (FastAPI) ejecuta `SET LOCAL app.tenant_id = '<jwt.tenant_id>'` al inicio de cada transacción
- SUPER_ADMIN puede hacer `SET LOCAL app.tenant_id = '00000000-0000-0000-0000-000000000000'` (sentinel) para bypassar RLS solo para métricas agregadas

## BR-TENANT-02: Cross-tenant Prevention
- Si una query intenta acceder a datos con `tenant_id != jwt.tenant_id`, RLS retorna 0 filas (silenciosamente)
- KPI `rls_violation_attempts` se incrementa cuando una query intencional retorna 0 filas en una tabla donde se esperaba al menos 1
- Investigación manual y alerta PagerDuty

## BR-AUDIT-01: Operaciones Auditables
Toda operación INSERT/UPDATE/DELETE/CONFIRM en tablas críticas se loguea automáticamente vía SQLAlchemy event hook:
- Tablas críticas: empresa, vinculacion, cargo, concepto, periodo_nomina, liquidacion_empleado, novedad, audit_log (meta), confirmation_token
- Captura `valores_antes` y `valores_despues` como JSONB
- `usuario_id` extraído de TenantContext.current()
- `timestamp` con precisión de microsegundos UTC

## BR-AUDIT-02: Inmutabilidad
- Trigger PostgreSQL: `CREATE TRIGGER audit_immutable BEFORE UPDATE OR DELETE ON audit_log EXECUTE FUNCTION raise_immutable_error()`
- La función SQL `raise_immutable_error()` lanza excepción
- Aplicación NO tiene permisos UPDATE/DELETE sobre `audit_log` (rol PostgreSQL `nomina_app` solo SELECT/INSERT)

## BR-AUDIT-03: Particionamiento
- Particionado RANGE por `timestamp` mensual
- Auto-creación de particiones futuras (Celery Beat)
- Particiones antiguas se archivan a S3 con object lock después de 90 días
- Después de archivar, se eliminan de PostgreSQL para mantener performance

## BR-LLM-01: NoOp Stub MVP
```python
class NoOpLLMClient(LLMClient):
    async def complete(self, prompt: str, context: dict) -> LLMResponse:
        raise NotImplementedError(
            "LLM client is disabled in MVP. M15/M23 will be enabled in Phase 8 with BedrockLLMClient."
        )
```
- La interfaz `LLMClient` se inyecta vía DI
- Cualquier código que invoque LLM en MVP recibe el stub y debe manejar la excepción explícitamente
- Tests verifican que ningún módulo MVP invoca LLM en flujos críticos
