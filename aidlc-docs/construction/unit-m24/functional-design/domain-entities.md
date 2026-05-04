# Unit-M24 — Domain Entities

## Aggregate: Tenant (root)

### Entity: Empresa (Tenant root)
| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK, immutable |
| nit | str(15) | Unique, formato NIT colombiano |
| razon_social | str(200) | Required |
| naturaleza_juridica | enum | PUBLICA_NACIONAL \| PUBLICA_DEPARTAMENTAL \| PUBLICA_MUNICIPAL \| PRIVADA \| MIXTA |
| regimen_nomina | enum | PUBLICO \| PRIVADO \| MIXTO |
| activa | bool | Default true |
| created_at | datetime | UTC, immutable |
| updated_at | datetime | UTC |

**Invariantes**:
- INV-EMP-01: `nit` debe ser único globalmente
- INV-EMP-02: Una vez creada, `id` es inmutable y es el `tenant_id`
- INV-EMP-03: Si `activa=false`, ningún usuario puede operar sobre datos del tenant (excepto super-admin para auditoría)

---

## Aggregate: User (per tenant)

### Entity: User
| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| tenant_id | UUID | FK empresa.id, NOT NULL (excepto super_admin) |
| email | str(200) | Unique per tenant |
| password_hash | str(255) | bcrypt cost ≥ 12 |
| nombre_completo | str(200) | Required |
| rol | enum | ADMIN \| JEFE_NOMINA \| AUXILIAR \| AUDITOR \| DIRECTIVO \| EMPLEADO \| SUPER_ADMIN |
| activo | bool | Default true |
| failed_login_attempts | int | Default 0 |
| locked_until | datetime \| null | Para account lockout |
| last_login_at | datetime \| null | |
| created_at | datetime | UTC |

**Invariantes**:
- INV-USR-01: `email` único dentro del mismo tenant (no globalmente)
- INV-USR-02: `password_hash` nunca expuesto en API responses
- INV-USR-03: SUPER_ADMIN no tiene `tenant_id` (es global), todos los demás roles sí
- INV-USR-04: Después de 5 intentos fallidos → `locked_until = now() + 15 min`

### Entity: RefreshToken
| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| user_id | UUID | FK |
| token_hash | str(255) | sha256 del refresh token |
| expires_at | datetime | now + 7 days |
| revoked | bool | Default false |
| created_at | datetime | |
| used_at | datetime \| null | Para detección de reuso (rotation) |

**Invariantes**:
- INV-RT-01: Token rotativo: cada uso genera uno nuevo, el anterior se marca `used_at`
- INV-RT-02: Si un token con `used_at != null` se reutiliza → revocar TODOS los tokens del usuario (posible robo)

### Entity: MFASecret
| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| user_id | UUID | FK, unique |
| secret_encrypted | bytes | Cifrado con AWS KMS |
| verified | bool | Default false |
| created_at | datetime | |

### Entity: ConfirmationToken
| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| user_id | UUID | FK |
| operation | str(100) | Identifica la operación (e.g., "cierre_periodo") |
| issued_at | datetime | UTC con precisión ms |
| consumed_at | datetime \| null | Cuando se consumió |
| expires_at | datetime | issued_at + 5 min |

**Invariantes**:
- INV-CT-01: Edad mínima al consumir: `(consumed_at - issued_at) >= 5 segundos`. Si menor → HTTP 429
- INV-CT-02: Un token solo puede consumirse una vez
- INV-CT-03: Tokens expirados no pueden consumirse

---

## Aggregate: Audit

### Entity: AuditLog
| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| tenant_id | UUID \| null | null para acciones de SUPER_ADMIN |
| tabla_afectada | str(100) | Required |
| registro_id | UUID | Required |
| accion | enum | INSERT \| UPDATE \| DELETE \| CONFIRM \| QUERY |
| usuario_id | UUID | Required |
| valores_antes | jsonb \| null | null para INSERT |
| valores_despues | jsonb \| null | null para DELETE |
| metadata | jsonb | IP, user_agent, request_id, etc. |
| timestamp | datetime | UTC, índice particionado por mes |

**Invariantes (CRÍTICOS)**:
- INV-AUD-01: APPEND-ONLY. Ningún UPDATE ni DELETE permitido. Enforced por trigger PostgreSQL
- INV-AUD-02: Particionado mensual por `timestamp` (RANGE partitioning)
- INV-AUD-03: Datos archivados a S3 con object lock cada 24h (Celery Beat)
- INV-AUD-04: Retención mínima 5 años (DIAN), 10 años para datos de empleados retirados

---

## Aggregate: LLM Stub (preparación post-MVP)

### Value Object: LLMResponse
| Field | Type |
|---|---|
| content | str |
| model | str |
| tokens_used | int |
| finish_reason | enum |

**Notas**:
- Sin entidad persistente en MVP
- Stub `NoOpLLMClient` lanza `NotImplementedError("LLM disabled in MVP")`
- Interface `LLMClient` (abstract) lista para inyección de `BedrockLLMClient` post-MVP
