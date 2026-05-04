# M33 — Migracion IA: Code Report

**Estado**: ✅ Verde
**Fecha**: 2026-04-23
**Descripcion**: Agente de migracion asistido por LLM para importar datos de sistemas de nomina anteriores. Soporta chat interactivo, analisis de archivos CSV/Excel, deteccion automatica de conceptos de nomina y generacion de planes de carga.

## Domain Model

### Flujo secuencial (pasos del agente)

```
INICIO -> ANALISIS -> MAPEO -> VALIDACION -> CARGA_EMPLEADOS -> CARGA_SALARIOS
-> CARGA_VACACIONES -> CARGA_EMBARGOS -> CARGA_ACUMULADOS -> CARGA_CONCEPTOS -> COMPLETADO
```

### Entidades principales

- **`AgenteMigracion`** (`src/nomina/modules/m33_migracion/application/agente_migracion.py`):
  - Orquesta la conversacion con el LLM para analizar archivos, confirmar mapeos, generar planes de carga, validar datos y generar informes finales.
  - System prompt especializado en nomina colombiana con conocimiento de campos destino, porcentajes legales (salud 4%, pension 4%, ARL 0.522%, SENA 2%, ICBF 3%, CCF 4%).

- **`LLMClient`** (`src/nomina/modules/m33_migracion/infrastructure/llm_client.py`):
  - Cliente parametrizable multi-proveedor: OpenAI, Anthropic, Ollama.
  - Configuracion via `LLMConfig` (proveedor, api_key, modelo, endpoint opcional).

## API Endpoints

Router: `/api/v1/migracion` (`src/nomina/modules/m33_migracion/api/router.py`)

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/migracion/config-llm` | Listar configuraciones LLM |
| POST | `/migracion/config-llm` | Crear/activar configuracion LLM (desactiva anteriores del mismo proveedor) |
| POST | `/migracion/sesiones` | Crear sesion de migracion (mensaje de bienvenida automatico) |
| GET | `/migracion/sesiones` | Listar sesiones del tenant |
| GET | `/migracion/sesiones/{id}` | Obtener sesion con historial completo de mensajes |
| POST | `/migracion/sesiones/{id}/archivo` | Subir archivo CSV/Excel (max 50 MB), analisis automatico con LLM |
| POST | `/migracion/sesiones/{id}/mensaje` | Enviar mensaje de chat, avance de pasos por confirmacion |

### Reglas de negocio en API
- Requiere LLM configurado y activo para operar (422 si no hay).
- Archivos mayores a 50 MB son rechazados (413).
- Confirmaciones del usuario ("si", "confirmo", "ok", "dale", "procede") avanzan el paso automaticamente.
- Al llegar a COMPLETADO, el estado de la sesion cambia a COMPLETADA.
- Soporte de Excel via openpyxl con conversion interna a CSV.

## Database Tables

| Tabla | Columnas clave | RLS |
|---|---|---|
| `config_llm` | id (UUID), tenant_id (nullable), proveedor, api_key, modelo, endpoint, activo (bool), created_at | Si |
| `sesion_migracion` | id (UUID), tenant_id, estado, paso_actual, archivo_nombre, archivo_ruta, mapeo_columnas (JSONB), conceptos_detectados (JSONB), resumen (JSONB), created_at, updated_at | Si |
| `mensaje_migracion` | id (UUID), sesion_id, rol (user/assistant), contenido (Text), metadata (JSONB), created_at | Si |

### Repositories (`src/nomina/modules/m33_migracion/infrastructure/orm.py`)
- ORM models directos sin repository pattern separado; queries inline en el router.

## Frontend Pages

- **`/migracion`** (`nomina-frontend/src/app/migracion/page.tsx`): interfaz de chat con el agente de migracion, subida de archivos, visualizacion del progreso por pasos.

## Test Coverage

- Tests unitarios en `tests/unit/test_m25_migracion.py` cubriendo agente y LLM client.
- Tests E2E Playwright cubriendo el flujo de migracion.

## Decisiones arquitectonicas

- **Multi-proveedor LLM**: soporte para OpenAI, Anthropic y Ollama permite usar modelos locales o cloud.
- **Chat persistente**: historial completo de mensajes almacenado en BD para auditoria y continuidad.
- **Archivos en disco**: uploads guardados en `uploads/migracion/` con nombre basado en sesion_id.
- **System prompt especializado**: conocimiento embebido de nomina colombiana (campos destino, porcentajes legales, validaciones).
