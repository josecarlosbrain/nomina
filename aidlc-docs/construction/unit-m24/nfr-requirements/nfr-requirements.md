# Unit-M24 — NFR Requirements

## Performance
- **NFR-M24-P1**: JWT verification < 5ms (P95)
- **NFR-M24-P2**: Login (incluye bcrypt verify) < 200ms (P95)
- **NFR-M24-P3**: Audit log write overhead < 10ms por operación
- **NFR-M24-P4**: RLS policy overhead < 5ms por query
- **NFR-M24-P5**: Tenant context middleware < 2ms

## Security
- **NFR-M24-S1**: SECURITY-01 — TLS 1.3 obligatorio, HSTS max-age 31536000
- **NFR-M24-S2**: SECURITY-08 — Toda ruta con auth excepto `/health`, `/auth/login`
- **NFR-M24-S3**: SECURITY-12 — bcrypt cost ≥ 12, password ≥ 12 chars, MFA admin
- **NFR-M24-S4**: SECURITY-13 — Audit log inmutable, particionado, archivado S3 object lock
- **NFR-M24-S5**: SECURITY-14 — Alertas en login failures, MFA failures, RLS violations
- **NFR-M24-S6**: Secrets en AWS Secrets Manager (JWT private key, DB credentials, KMS keys)

## Reliability
- **NFR-M24-R1**: 99.5% uptime mensual
- **NFR-M24-R2**: Audit log nunca se pierde (transaction-bound writes)
- **NFR-M24-R3**: JWT refresh token rotativo previene robo

## Observability
- **NFR-M24-O1**: Métricas: login_success_rate, login_failure_rate, mfa_setup_rate, jwt_verify_p95_ms, rls_violation_attempts
- **NFR-M24-O2**: Logs estructurados JSON con request_id, tenant_id, user_id (nunca passwords/tokens)
- **NFR-M24-O3**: Traces OpenTelemetry desde middleware hasta DB

## Tech Stack (selected)
- **Framework**: FastAPI 0.115+
- **DB**: PostgreSQL 16+ con RLS
- **ORM**: SQLAlchemy 2.0 async
- **Auth**: PyJWT (RS256), passlib[bcrypt], pyotp
- **Cache**: Redis 7+ (sessions, rate limiting)
- **Testing**: pytest, pytest-asyncio, pytest-cov, factory_boy
