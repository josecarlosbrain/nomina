# Unit-M01 — Code Plan

## Files

### Domain
- [x] `m01_maestros/domain/entities.py` — EmpleadoPersona, Cargo, Vinculacion, HistoriaCargo
- [x] `m01_maestros/domain/value_objects.py` — Enums (TipoDocumento, NivelJerarquico, ClaseRiesgoARL, EstadoVinculacion, RegimenPensional, Genero)
- [ ] `m01_maestros/domain/catalogos.py` — Banco, EPS, AFP catálogo in-memory
- [ ] `m01_maestros/domain/exceptions.py` — PersonaDuplicateError, VinculacionActiveError, etc.

### Infrastructure
- [x] `m01_maestros/infrastructure/orm_models.py`
- [x] `m01_maestros/infrastructure/repositories.py` — PersonaRepository, CargoRepository, VinculacionRepository
- [ ] `m01_maestros/infrastructure/kms_client.py` — Cifrado bank account

### Application
- [ ] `m01_maestros/application/persona_service.py` — Use Case 1
- [ ] `m01_maestros/application/vinculacion_service.py` — Use Cases 2, 3, 4
- [ ] `m01_maestros/application/cargo_service.py` — Use Case 5
- [ ] `m01_maestros/application/parametro_service.py` — Use Case 6 + cache invalidation
- [ ] `m01_maestros/application/tenant_bootstrap_service.py` — Onboarding nuevo cliente

### API
- [x] `m01_maestros/api/v1.py` — POST/GET /personas, POST /cargos, POST /vinculaciones

### Tests
- [x] `tests/unit/test_m01_entities.py` — Cargo invariants, Vinculacion state machine
- [ ] `tests/unit/test_persona_service.py`
- [ ] `tests/unit/test_vinculacion_service.py`
- [ ] `tests/integration/test_cargo_vigencia_no_overlap.py` — Constraint exclusion BD
- [ ] `tests/integration/test_persona_rls.py` — BR-M01-06 enforcement
- [ ] `tests/integration/test_kms_bank_account.py`

### Migrations
- [x] `alembic/versions/0002_m01_m02_schema.py`
- [ ] `alembic/versions/0002b_btree_gist_constraints.py` — Cargo exclusion constraint
- [ ] `alembic/versions/0002c_seed_catalogos.py` — Banco, EPS, AFP

## Status leyenda
- [x] = Generado en Sprint S1 build
- [ ] = Pendiente (próxima iteración)
