# M31 — Centros de Costo: Code Report

**Estado**: ✅ Verde
**Fecha**: 2026-04-23
**Descripcion**: Gestión de centros de costo y asignación porcentual de empleados a uno o varios centros. Permite distribuir el costo de nómina entre diferentes centros contables.

## Domain Model

### Entidades

- **`CentroCosto`** (ORM en `src/nomina/modules/m31_centros_costo/infrastructure/orm.py`):
  - `id`, `tenant_id`, `codigo` (String 30), `nombre` (String 200), `estado` (ACTIVO por defecto), `created_at`.

- **`AsignacionCentroCosto`** (ORM):
  - `id`, `tenant_id`, `vinculacion_id`, `centro_costo_id` (FK a `centro_costo.id`), `porcentaje` (NUMERIC 5,2), `created_at`.

### Regla de negocio principal
- Las asignaciones de un empleado deben sumar exactamente 100%. Validado en `AsignacionRepository.set_asignaciones()`.

## API Endpoints

Router: `/api/v1/centros-costo` (`src/nomina/modules/m31_centros_costo/api/router.py`)

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/centros-costo` | Listar centros de costo del tenant |
| POST | `/centros-costo` | Crear centro de costo (codigo + nombre) |
| PATCH | `/centros-costo/{id}` | Actualizar centro (nombre, estado) |
| GET | `/centros-costo/asignaciones/{vinculacion_id}` | Listar asignaciones de un empleado (incluye nombre/codigo del centro) |
| PUT | `/centros-costo/asignaciones` | Reemplazar todas las asignaciones de un empleado (valida suma = 100%) |

### Reglas de negocio en API
- PUT asignaciones reemplaza atomicamente todas las asignaciones del empleado.
- Valida que los porcentajes sumen exactamente 100% (422 si no).
- Respuesta incluye nombre y codigo del centro de costo enriquecido.

## Database Tables

| Tabla | Columnas clave | RLS |
|---|---|---|
| `centro_costo` | id (UUID), tenant_id, codigo (VARCHAR 30), nombre (VARCHAR 200), estado (VARCHAR 10), created_at | Si |
| `asignacion_centro_costo` | id (UUID), tenant_id, vinculacion_id, centro_costo_id (FK), porcentaje (NUMERIC 5,2), created_at | Si |

### Repositories (`src/nomina/modules/m31_centros_costo/infrastructure/orm.py`)
- **`CentroCostoRepository`**: add, list_all, get, update (filtrado por tenant_id).
- **`AsignacionRepository`**: list_by_vinculacion, set_asignaciones (delete + recreate atomico, valida suma 100%), list_all.

## Frontend Pages

- **`/centros-costo`** (`nomina-frontend/src/app/centros-costo/page.tsx`): listado de centros de costo y gestion de asignaciones por empleado.

## Test Coverage

- Tests E2E Playwright en `tests/e2e/g-convenios-centros.spec.ts` cubriendo CRUD de centros y asignaciones.
- Tests unitarios cubriendo repositories y validacion de porcentajes.
