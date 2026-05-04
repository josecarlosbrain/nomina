# M30 — Convenios: Code Report

**Estado**: ✅ Verde
**Fecha**: 2026-04-23
**Descripcion**: Gestión de convenios (servicios opcionales con descuento en nómina) y suscripciones de empleados. Ejemplos: seguros funerarios, medicina prepagada, gimnasio, seguros de vida.

## Domain Model

### Entidades (`src/nomina/modules/m30_convenios/domain/convenio.py`)

- **`Convenio`**: servicio ofrecido a empleados con descuento en nómina.
  - `id`, `tenant_id`, `nombre`, `proveedor`, `descripcion`, `valor_cuota` (Decimal), `periodicidad` (MENSUAL/QUINCENAL), `estado` (ACTIVO/SUSPENDIDO/INACTIVO), `fecha_creacion`.
  - Validaciones en `__post_init__`: nombre y proveedor obligatorios, `valor_cuota > 0`.

- **`Suscripcion`**: inscripción de un empleado (vinculacion) a un convenio.
  - `id`, `tenant_id`, `convenio_id`, `vinculacion_id`, `estado` (ACTIVA/SUSPENDIDA/CANCELADA), `fecha_inicio`, `fecha_fin`.

### Enums
- `EstadoConvenio`: ACTIVO, SUSPENDIDO, INACTIVO
- `EstadoSuscripcion`: ACTIVA, SUSPENDIDA, CANCELADA
- `Periodicidad`: MENSUAL, QUINCENAL

## API Endpoints

Router: `/api/v1/convenios` (`src/nomina/modules/m30_convenios/api/router.py`)

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/convenios` | Listar convenios del tenant (incluye conteo de suscritos) |
| POST | `/convenios` | Crear convenio |
| GET | `/convenios/{id}` | Obtener convenio por ID |
| PATCH | `/convenios/{id}` | Actualizar convenio (nombre, proveedor, valor, estado) |
| GET | `/convenios/{id}/suscripciones` | Listar suscripciones de un convenio |
| POST | `/convenios/{id}/suscripciones` | Suscribir empleado (valida convenio activo, sin duplicados) |
| PATCH | `/convenios/{id}/suscripciones/{sub_id}` | Cambiar estado de suscripción |

### Reglas de negocio en API
- No se puede suscribir a un convenio que no esté ACTIVO (409 Conflict).
- No se permite suscripción activa duplicada al mismo convenio para el mismo empleado (409 Conflict).

## Database Tables

| Tabla | Columnas clave | RLS |
|---|---|---|
| `convenio` | id, tenant_id, nombre, proveedor, descripcion, valor_cuota (NUMERIC 18,2), periodicidad, estado, fecha_creacion, created_at | Si |
| `suscripcion_convenio` | id, tenant_id, convenio_id, vinculacion_id, estado, fecha_inicio, fecha_fin, created_at | Si |

### Repositories (`src/nomina/modules/m30_convenios/infrastructure/orm.py`)
- **`ConvenioRepository`**: add, get, list_all, update (filtrado por tenant_id).
- **`SuscripcionRepository`**: add, list_by_convenio, list_by_vinculacion, get, cambiar_estado, count_activas.

## Frontend Pages

- **`/convenios`** (`nomina-frontend/src/app/convenios/page.tsx`): listado y gestión de convenios, suscripción de empleados.

## Test Coverage

- Tests E2E Playwright en `tests/e2e/g-convenios-centros.spec.ts` cubriendo flujo completo de convenios.
- Tests unitarios cubriendo domain model, validaciones y repositories.
