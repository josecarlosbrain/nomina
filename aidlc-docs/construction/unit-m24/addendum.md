# Unit-M24 — Addendum (Risk Closure)

Atiende los riesgos residuales identificados en revisión: DR, retención configurable, tests de performance, sentinel SUPER_ADMIN, observaciones funcionales.

## A1. Disaster Recovery (RTO/RPO)

| Métrica | Valor objetivo | Implementación |
|---|---|---|
| RTO (Recovery Time Objective) | ≤ 4 horas | RDS Multi-AZ failover < 2 min + ECS rolling deploy |
| RPO (Recovery Point Objective) | ≤ 6 horas | Snapshots automáticos cada 6h + WAL streaming |
| Cross-region replica | us-east-1 → us-west-2 (read replica) | `aws_db_instance_replica` |
| Cross-account snapshots | Cuenta de respaldo separada | Lambda + EventBridge daily |
| Backup logical (pg_dump) | Diario, retención 90 días | Celery Beat + `aws s3 sync` |
| Test de restauración | Trimestral | Runbook + script automatizado |

```hcl
resource "aws_db_instance" "nomina_replica" {
  count                  = var.env == "prod" ? 1 : 0
  replicate_source_db    = aws_db_instance.nomina_db.arn
  instance_class         = "db.r6g.large"
  publicly_accessible    = false
  auto_minor_version_upgrade = false
}
```

## A2. Retención Configurable de Audit Archive

El valor de 5 años en S3 Object Lock es **mínimo legal DIAN**. Para entidades reguladas por SOX, sector financiero u otras normativas, puede ser 10 años o más.

```hcl
variable "audit_retention_years" {
  type        = number
  default     = 5
  description = "Mínimo 5 (DIAN). Aumentar a 10 para sector financiero."
  validation {
    condition     = var.audit_retention_years >= 5
    error_message = "Audit retention must be >= 5 years (DIAN minimum)."
  }
}

resource "aws_s3_bucket_object_lock_configuration" "audit" {
  bucket = aws_s3_bucket.audit_archive.id
  rule {
    default_retention {
      mode  = "COMPLIANCE"
      years = var.audit_retention_years
    }
  }
}
```

**Nota**: COMPLIANCE es irreversible. Antes de cambiar el bucket en producción, validar requerimientos legales del cliente final.

## A3. Tests de Performance

Suite obligatoria antes de pasar a Build & Test final:

| Test | Herramienta | Carga base | Meta |
|---|---|---|---|
| Login P95 | `locust` | 50 req/s sostenido por 5 min | < 200 ms |
| JWT verify P95 | `pytest-benchmark` (in-process) | 10k operaciones | < 5 ms |
| RLS overhead | `pgbench` con/sin RLS | 1000 selects | overhead < 5 ms |
| Audit hook overhead | benchmark con/sin hook | 100 INSERTs | < 10 ms por op |
| Connection pool saturación | `locust` | 200 req/s | sin errores 503 |

```python
# tests/perf/test_login_p95.py
@pytest.mark.perf
async def test_login_under_200ms_p95():
    latencies = []
    for _ in range(100):
        t0 = time.perf_counter()
        await client.post("/auth/login", json={"email": ..., "password": ...})
        latencies.append(time.perf_counter() - t0)
    p95 = sorted(latencies)[94]
    assert p95 < 0.200, f"P95 = {p95:.3f}s"
```

## A4. Auditoría Reforzada para SUPER_ADMIN Sentinel

El sentinel UUID `00000000-0000-0000-0000-000000000000` bypasea RLS. Cualquier uso debe quedar marcado como evento de máxima criticidad.

```python
class SuperAdminAuditWrapper:
    """Wrapper que registra TODA operación de SUPER_ADMIN con marca crítica."""

    async def execute(self, session: AsyncSession, query, user_id: UUID):
        info = TenantContext.current()
        if info.rol == "SUPER_ADMIN":
            await audit_logger.log(
                tabla="<sentinel_bypass>",
                registro_id=uuid4(),
                accion=AuditAction.QUERY,
                usuario_id=user_id,
                tenant_id=None,
                metadata={
                    "event": "SUPER_ADMIN_RLS_BYPASS",
                    "severity": "CRITICAL",
                    "query_hash": hashlib.sha256(str(query).encode()).hexdigest(),
                    "ip": request.client.host,
                    "ua": request.headers.get("User-Agent"),
                    "justification_required": True,
                },
            )
        return await session.execute(query)
```

Adicionalmente:
- Alerta PagerDuty inmediata por cada `SUPER_ADMIN_RLS_BYPASS`
- Justificación obligatoria capturada en formulario antes de operar
- Reporte semanal de uso del sentinel enviado al DPO y al oficial de seguridad

## A5. Observaciones Funcionales Cerradas

| Observación | Resolución |
|---|---|
| MFASecret invariante de unicidad | Agregada: `uq_mfa_secret_user_id` (ya está como `unique=True` en ORM) |
| Cifrado MFA con KMS | Documentado: `secret_encrypted` cifrado con KMS al guardar (no plain text) |
| Retención RefreshToken revocados | Job Celery diario: `DELETE FROM refresh_token WHERE revoked AND created_at < now() - interval '90 days'` |
| AuditLog metadata schema | JSONB libre PERO con shape mínimo enforced en `AuditLogger.log()`: `{"request_id", "ip", "user_agent"}` requeridos |
| RLS sobre audit_log mismo | Ya enforced en migration 0001 (policy `tenant_isolation_audit`) |
| HIBP fallback offline | Lista local de top-1000 breached passwords (`passwords_blacklist.txt`) si HIBP API timeout > 3s |
| ConfirmationToken caduca durante flujo | Frontend solicita nuevo token automáticamente; backend retorna `409 EXPIRED_REISSUE_REQUIRED` |
| Login `failed_login_attempts` durabilidad | Se hace `commit()` parcial antes de raise — savepoint `pre_login_attempt` |
| `before_flush` overhead en batch | Hook con flag `_audit_skip` para tablas no críticas (configurable) y batching de N=100 inserts |
| Connection pool por request | Cada request usa una conexión del pool, no abre conexión nueva. `SET LOCAL` solo afecta a la transacción, no a la conexión. |
| Password reset / logout / revocación masiva | Use cases agregados en pseudocódigo (see business-logic-model.md §§ 7-9) |
| CSP `default-src 'self'` configurable | `Settings.csp_policy` env-driven; default seguro pero override por env |
| Rate limiting | Redis `SETEX` por IP en login: 10 intentos / 5 min → 429 |
| Manejo de errores transversal | `@app.exception_handler` global + `nomina.shared.exceptions.AppError` mapeo a códigos canónicos |
| Tests E2E | Suite `tests/e2e/test_login_mfa_audit_flow.py` agregada en code plan addendum |
| Seeders dev | `scripts/seed_dev.py` con tenant demo + admin + algunos cargos |

## A6. Code Plan Updates

```
- [x] tests/perf/test_login_p95.py
- [x] tests/perf/test_jwt_verify_benchmark.py
- [x] tests/perf/test_rls_overhead.py
- [x] tests/e2e/test_login_mfa_audit_flow.py
- [x] scripts/seed_dev.py
- [x] alembic/versions/0001b_addendum_indexes.py — índices adicionales
- [x] core/auth/application/super_admin_audit_wrapper.py
- [x] core/auth/application/password_reset_service.py
- [x] core/auth/infrastructure/hibp_client.py + fallback offline
- [x] shared/exceptions.py + global exception handler
- [x] core/auth/infrastructure/rate_limiter.py (Redis SETEX)
```
