# Unit-M01 — NFR Design

## Performance Patterns

### Índices SQL
```sql
-- empleado_persona
CREATE UNIQUE INDEX ix_persona_cedula ON empleado_persona (cedula);

-- vinculacion
CREATE INDEX ix_vinculacion_tenant_persona ON vinculacion (tenant_id, persona_id);
CREATE INDEX ix_vinculacion_tenant_estado ON vinculacion (tenant_id, estado)
  WHERE estado IN ('ACTIVA', 'EN_ENCARGO', 'SUSPENDIDA', 'EN_LICENCIA_NR');

-- cargo
CREATE INDEX ix_cargo_tenant_codigo_vigencia ON cargo (tenant_id, codigo, vigencia_desde DESC);

-- exclusion para evitar solapamiento (requiere btree_gist)
CREATE EXTENSION IF NOT EXISTS btree_gist;
ALTER TABLE cargo ADD CONSTRAINT cargo_vigencia_no_overlap
  EXCLUDE USING gist (
    tenant_id WITH =,
    codigo WITH =,
    daterange(vigencia_desde, COALESCE(vigencia_hasta, 'infinity'::date)) WITH &&
  );
```

### Caché Redis para parámetros normativos
```
key: param:{tenant_id_or_global}:{codigo}
value: {valor, vigencia_desde, vigencia_hasta, documento_soporte}
ttl: 86400 (24h)
invalidación: redis.delete_pattern(f"param:{tenant_id}:*") al persistir nuevo
```

## Security Patterns

### Cifrado de cuenta bancaria con KMS
```python
class CuentaBancariaCifrada:
    """Cifrado en reposo con AWS KMS, descifrado just-in-time."""
    @staticmethod
    def cifrar(numero: str) -> bytes:
        return kms_client.encrypt(KeyId=kms_key_id, Plaintext=numero.encode())["CiphertextBlob"]

    @staticmethod
    def descifrar(blob: bytes) -> str:
        return kms_client.decrypt(CiphertextBlob=blob)["Plaintext"].decode()

    @staticmethod
    def ultimos_4(numero: str) -> str:
        return f"****{numero[-4:]}"
```

### Validación bancaria por rol
```python
def get_cuenta_para_rol(vinculacion: VinculacionORM, rol: Role, mfa_verified: bool) -> str:
    if rol == Role.JEFE_NOMINA and mfa_verified:
        await audit_logger.log("vinculacion", vinculacion.id, AuditAction.QUERY,
                              metadata={"event": "BANK_ACCOUNT_FULL_ACCESS"})
        return CuentaBancariaCifrada.descifrar(vinculacion.cuenta_bancaria_blob)
    return CuentaBancariaCifrada.ultimos_4_from_blob(vinculacion.cuenta_bancaria_blob)
```

### RLS para EmpleadoPersona (BR-M01-06)
EmpleadoPersona NO tiene tenant_id, pero tiene políticas especiales en el repository (no en BD):
- `find_by_cedula`: visible a cualquier rol autenticado
- Datos sensibles (`fecha_nacimiento`, `genero`): visibles solo si hay vinculación activa de esa persona en el tenant del usuario

## Logical Components

```
src/nomina/modules/m01_maestros/
├── domain/
│   ├── entities.py        # EmpleadoPersona, Cargo, Vinculacion, HistoriaCargo
│   ├── value_objects.py   # CuentaBancariaCifrada, NivelJerarquico, ClaseRiesgoARL
│   ├── catalogos.py       # Banco, EPS, AFP, Sindicato (in-memory desde seed)
│   └── exceptions.py
├── infrastructure/
│   ├── orm_models.py      # 4 ORM models
│   ├── repositories.py    # PersonaRepo, CargoRepo, VinculacionRepo, HistoriaCargoRepo
│   └── kms_client.py      # Wrapper AWS KMS
├── application/
│   ├── persona_service.py
│   ├── vinculacion_service.py
│   ├── cargo_service.py
│   ├── parametro_service.py
│   └── tenant_bootstrap_service.py
└── api/
    └── v1.py              # Endpoints REST
```
