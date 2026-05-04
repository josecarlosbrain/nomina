# Unit-M24 — NFR Design

## Performance Patterns

### JWT Verification (NFR-M24-P1)
- Cache de JWT public key en memoria al startup (no fetch en cada request)
- RSA verification es O(1), no necesita caché de tokens

### Audit Log Write Overhead (NFR-M24-P3)
- Escritura en MISMA transacción del cambio (outbox lite)
- Índice solo sobre `(tenant_id, tabla_afectada, timestamp)` y `(tenant_id, registro_id)`
- Particionado mensual reduce tamaño de índices

### RLS Overhead (NFR-M24-P4)
- Política PostgreSQL con expresión simple: `tenant_id = current_setting('app.tenant_id')::uuid`
- Setting via `SET LOCAL` (scope transaccional, no afecta otras conexiones)
- Connection pool: cada conexión configura el setting al inicio de cada request

## Security Patterns

### Credentials Storage (NFR-M24-S3)
```python
from passlib.context import CryptContext
pwd = CryptContext(schemes=["bcrypt"], bcrypt__rounds=12)

# Verify
pwd.verify(plain, hashed)  # constant-time

# Hash
pwd.hash(plain)  # returns $2b$12$... format
```

### Secret Management
- JWT private key: AWS Secrets Manager → cargado al startup
- KMS encryption para `mfa_secret.secret_encrypted`
- DB credentials via IAM authentication (no hardcoded)
- Rotation automática cada 90 días

### CORS Configuration
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://nomina.it.com.co"],  # NO wildcard
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
```

### Security Headers Middleware
```python
@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    return response
```

## Logical Components

```
src/nomina/core/
├── auth/
│   ├── domain/
│   │   ├── entities.py        # User, RefreshToken, MFASecret, ConfirmationToken
│   │   ├── value_objects.py   # TokenPair, JWTClaims, Role
│   │   └── exceptions.py
│   ├── infrastructure/
│   │   ├── orm_models.py      # SQLAlchemy models
│   │   ├── repositories.py    # UserRepository, RefreshTokenRepository, etc.
│   │   ├── jwt_provider.py    # PyJWT wrapper
│   │   └── totp_provider.py   # pyotp wrapper
│   ├── application/
│   │   ├── auth_service.py
│   │   ├── mfa_service.py
│   │   ├── confirmation_window_service.py
│   │   └── token_manager.py
│   └── api/
│       └── v1.py              # /auth/* endpoints
├── tenant/
│   ├── domain/
│   │   └── tenant_context.py  # ContextVar
│   ├── infrastructure/
│   │   └── rls_policy.py      # SQL helpers
│   └── application/
│       └── tenant_middleware.py
├── audit/
│   ├── domain/
│   │   └── entities.py        # AuditLog
│   ├── infrastructure/
│   │   ├── orm_models.py
│   │   ├── repositories.py
│   │   └── sqlalchemy_hooks.py # event listeners
│   └── application/
│       └── audit_logger.py
└── llm/
    ├── domain/
    │   └── llm_client.py      # ABC LLMClient + LLMResponse
    └── infrastructure/
        └── noop_llm_client.py # NoOpLLMClient stub
```
