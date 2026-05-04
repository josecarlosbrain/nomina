# Requirements Document — Sistema de Liquidación de Nómina Colombia

## Intent Analysis

| Aspecto | Valor |
|---|---|
| **User Request** | Plataforma SaaS enterprise de liquidación de nómina inteligente para entidades públicas y privadas en Colombia |
| **Request Type** | New Project (Greenfield) |
| **Scope Estimate** | System-wide — 29 módulos interconectados, multi-tenant, multi-agente IA |
| **Complexity Estimate** | Complex — sistema financiero/legal regulado, normatividad colombiana, SaaS multi-tenant |
| **PRD Source** | PRD_Nomina_Colombia_v8.0.md — I&T Barranquilla — Abril 2026 |

---

## 1. MVP Scope — Fases 0 a 3 del DAG + Portal Básico Empleado

### Módulos incluidos en el MVP

| Fase DAG | Módulos | Descripción |
|---|---|---|
| Fase 0 — Fundamentos | M24, M01, M02 | Multi-tenant BD + RLS, Maestro entidades/empleados, Motor de conceptos |
| Fase 1 — Motor core | M04, M03, M05 | Historia laboral, Encargos, Tipos de nómina paralelas |
| Fase 2 — Ciclo liquidación | M17, M13, M07 | Pre-nómina/aprobación, SS y PILA, Sustitución pensional |
| Fase 3 — Prestaciones/novedades | M08, M09, M12 | Vacaciones, Incapacidades/licencias, Liquidación definitiva |
| Adicional MVP | M22 (parcial) | Portal básico empleado: desprendibles, saldo vacaciones, consulta libranzas |

### Módulos diferidos (post-MVP)

| Fase DAG | Módulos | Notas |
|---|---|---|
| Fase 4 | M10, M11, M20 | Libranzas, Embargos, Mesada dividida |
| Fase 5 | M14, M26, M27 | DIAN electrónica, Dispersión bancaria, Presupuestal |
| Fase 6 | M21, M28, M29 | Aumentos/retroactivos, F220, Deducciones tributarias |
| Fase 7 | M16, M18, M19 | Convenciones colectivas, Portal operadoras, Conciliación PILA |
| Fase 8 | M15, M23, M22 (completo), M25 | Asistente IA, Multi-agente, Reportes completos, Migración |

**Nota migración**: Aunque M25 (Migración) está en Fase 8 del DAG, la existencia de datos históricos para el primer cliente requiere definir el esquema `historico_migrado` desde Fase 0. La tabla debe crearse en la migración inicial de Alembic con la siguiente estructura mínima:

```sql
CREATE TABLE historico_migrado (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES empresa(id),
    vinculacion_id UUID NOT NULL REFERENCES vinculacion(id),
    periodo DATE NOT NULL,
    conceptos_migrados JSONB NOT NULL,  -- snapshot completo de la nómina histórica
    total_devengos DECIMAL(15,6) NOT NULL,
    total_deducciones DECIMAL(15,6) NOT NULL,
    neto DECIMAL(15,6) NOT NULL,
    origen ENUM('SISTEMA_ANTERIOR','EXCEL','TXT','PLANTILLA_IT') NOT NULL,
    archivo_fuente VARCHAR(500),
    usuario_carga_id UUID NOT NULL,
    fecha_carga TIMESTAMPTZ NOT NULL DEFAULT now(),
    inmutable BOOL NOT NULL DEFAULT true
);
-- RLS policy
ALTER TABLE historico_migrado ENABLE ROW LEVEL SECURITY;
```

Esto garantiza que el modelo de datos está listo para M25 sin romper la arquitectura al migrar al primer cliente.

---

## 2. Functional Requirements — MVP

### 2.1 M24 — Multi-Tenant (Fase 0)

| RF | Descripción | Prioridad |
|---|---|---|
| RF-24.1 | Cada empresa (tenant) con parámetros propios: tipo, régimen, calendario, banco, exoneraciones | MUST |
| RF-24.2 | Tipos de nómina independientes por empresa con conceptos, período y estado propios | MUST |
| RF-24.3 | Agentes IA con scope de tenant: implementar interfaz abstracta `LLMClient` inyectable desde Fase 0. En el MVP se usa un stub `NoOpLLMClient` que retorna `NotImplementedError`. Post-MVP se inyecta `BedrockLLMClient` (AWS Bedrock). Esto evita reescribir código al integrar M15/M23 en Fase 8. | MUST |
| RF-24.4 | Rol super-admin I&T con acceso a métricas agregadas sin datos individuales | MUST |
| RF-24.5 | Tabla de parametrización normativa por empresa | MUST |
| RF-24.6 | Reportes siempre dentro del scope del tenant | MUST |
| RF-24.7 | Períodos activos simultáneos para diferentes empresas y tipos de nómina | MUST |
| RF-24.8 | Dashboard multi-período por empresa | MUST |

**Implementación técnica**:
- PostgreSQL RLS (Row Level Security) en todas las tablas
- JWT con claims: `tenant_id`, `empresa_id`, `nomina_id`, `rol`, `sub`
- Middleware de validación de tenant en toda la API

### 2.2 M01 — Maestro de Entidades, Cargos y Empleados (Fase 0)

| RF | Descripción | Prioridad |
|---|---|---|
| RF-01.1 | Naturaleza jurídica como determinante del régimen | MUST |
| RF-01.2 | Calendario de nómina configurable (mensual, quincenal, catorcenal, semanal) | MUST |
| RF-01.3 | Exoneración automática SENA/ICBF < 10 SMLMV | MUST |
| RF-01.4 | Múltiples tipos de nómina por entidad | MUST |
| RF-01.5 | Cargo con código, nivel, grado, AB, clase riesgo ARL, vigencia | MUST |
| RF-01.6 | Conceptos por cargo con 3 niveles de herencia: global → cargo → individual | MUST |
| RF-01.7 | Historial de cambios de cargo con fechas de vigencia | MUST |
| RF-01.8 | Separación persona (permanente) vs. vinculación (instancia laboral) | MUST |
| RF-01.9 | Reingreso: búsqueda por cédula, recuperación de contadores | MUST |
| RF-01.10 | Régimen pensional del empleado (RPM, RAIS, transición) | MUST |
| RF-01.11 | Afiliación sindical (sindicato, fechas afiliación/desafiliación) | MUST |

### 2.3 M02 — Motor de Conceptos Parametrizables (Fase 0)

| RF | Descripción | Prioridad |
|---|---|---|
| RF-02.* | Todos los devengos salariales definidos en PRD §4.2.1 | MUST |
| RF-02.1-02.6 | Devengos no salariales (aux. transporte, viáticos, primas) | MUST |
| RF-02.7 | Salario integral: IBC = 70% del salario integral | MUST |
| RF-02.8 | Tope cotización 25 SMLMV automático | MUST |
| Motor reglas | Evaluación topológica con prioridades 0-1000 (PRD §B.3.3) | MUST |
| Motor reglas | JSON Schema canónico por concepto (PRD §B.3.1) | MUST |
| Motor reglas | Variables de sistema en fórmulas (PRD §B.3.2) | MUST |
| Motor reglas | Detección de referencias circulares en tiempo de parametrización | MUST |
| Motor reglas | Aritmética Decimal(6), redondeo ROUND_CEILING al peso | MUST |

### 2.4 M04 — Historia Laboral Discontinua (Fase 1)

| RF | Descripción | Prioridad |
|---|---|---|
| RF-04.1 | Registro único por cédula enlazado a todas las vinculaciones | MUST |
| RF-04.2 | Reingreso: búsqueda por cédula + historial completo | MUST |
| RF-04.3 | Validación de liquidación anterior completada antes de nueva vinculación | MUST |
| Modos cómputo | Continuo, acumulado discontinuo, con tolerancia, sector público total | MUST |

### 2.5 M03 — Gestión de Encargos (Fase 1)

| RF | Descripción | Prioridad |
|---|---|---|
| RF-03.1 | In dubio pro operario: conserva salario mayor | MUST |
| RF-03.2 | Cupo endeudamiento siempre sobre cargo titular | MUST |
| RF-03.3 | Prestaciones sobre promedio ponderado por días | MUST |
| RF-03.4 | Alertas de vencimiento a 75 y 165 días | MUST |

### 2.6 M05 — Tipos de Nómina Paralelas (Fase 1)

| RF | Descripción | Prioridad |
|---|---|---|
| RF-05.1 | Nóminas adicionales para posesiones/retiros extemporáneos | MUST |
| RF-05.2 | Calendario, conceptos y exoneraciones propias por tipo | MUST |
| RF-05.3 | Aprendices SENA: lectiva vs productiva, 75% SMLMV | MUST |
| Tipos | Planta permanente, trabajadores oficiales, ESE, pensionados, temporal, aprendices, adicional | MUST |

### 2.7 M17 — Ciclo de Pre-nómina y Aprobación (Fase 2)

| RF | Descripción | Prioridad |
|---|---|---|
| RF-17.1 | Pre-liquidación ilimitada | MUST |
| RF-17.2 | Snapshot comparativo entre pre-liquidaciones | MUST |
| RF-17.3 | Historial de todas las pre-liquidaciones | MUST |
| RF-17.4 | Aprobación con doble confirmación — irreversible | MUST |
| RF-17.5 | Nómina de ajuste post-cierre | MUST |
| RF-17.6 | Alertas de consistencia pre-cierre | MUST |
| RF-17.7 | Reapertura controlada con doble autorización + auditoría | MUST |
| State machine | ABIERTO → EN_PRELIQUIDACION → ABIERTO → EN_REVISION → CERRADO → AJUSTE_PENDIENTE (PRD §B.5.1) | MUST |

### 2.8 M13 — Seguridad Social y PILA (Fase 2)

| RF | Descripción | Prioridad |
|---|---|---|
| RF-13.1 | Generación archivo plano PILA al cierre | MUST |
| RF-13.2 | Gestión novedades PILA (IGN, RET, ING, MAT, VSP) | MUST |
| RF-13.3 | IBC diferenciado para períodos mixtos (incapacidades) | MUST |
| RF-13.4 | Aprendices SENA: sin SS en lectiva, completo en productiva | MUST |
| RF-13.5 | Trazabilidad planilla/transmisión/pago | MUST |
| RF-13.6 | Verificación mora en aportes antes de cierre | MUST |

### 2.9 M07 — Sustitución Pensional (Fase 2)

**Prerequisito explícito**: M07 requiere que M05 (Tipos de Nómina Paralelas) tenga el tipo `PENSIONADOS` completamente funcional: calendario propio, conceptos diferenciados (sin aporte pensión, salud solo 4%, mesada 14 en junio, reajuste IPC/SMLMV), y al menos un empleado de prueba con vinculación tipo pensionado. Sin este prerequisito, los tests de integración de M07 no pueden validar la distribución de mesada entre beneficiarios.

| RF | Descripción | Prioridad |
|---|---|---|
| RF-07.1 | Invariante: suma cuotas = 100% mesada | MUST |
| RF-07.2 | Acrecimiento automático al extinguirse beneficiario | MUST |
| RF-07.3 | Distribución proporcional cónyuge/compañero(a) | MUST |
| RF-07.4 | Cuota en suspenso con provisión contable | MUST |
| RF-07.5 | Reajuste anual IPC/SMLMV (el mayor) | MUST |

### 2.10 M08 — Vacaciones y Compensatorios (Fase 3)

| RF | Descripción | Prioridad |
|---|---|---|
| RF-08.1–08.3 | Cuenta corriente de vacaciones con causación automática | MUST |
| RF-08.4–08.9 | Vacaciones ordinarias, anticipadas, colectivas, proporcionales, saldo negativo | MUST |
| RF-08.10 | Prima vacaciones + bonificación recreación automáticas (sector público) | MUST |
| RF-08.11 | Interrupción por incapacidad y reanudación | MUST |
| RF-08.12 | Compensatorios sector público con prescripción 3 años | MUST |

### 2.11 M09 — Incapacidades y Licencias (Fase 3)

| RF | Descripción | Prioridad |
|---|---|---|
| RF-09.1 | IBC en período mixto | MUST |
| RF-09.2 | Auxilio incapacidad ≥ 1 SMLMV proporcional | MUST |
| RF-09.3 | Alertas días 120, 150, 180, 540 | MUST |
| RF-09.4 | Transcripción: estado pendiente bloquea pago | MUST |
| RF-09.5 | Flujo cobro EPS/ARL/AFP | MUST |
| Licencias | Maternidad, paternidad, parental compartida/flexible, familia crianza, luto, ordinaria, sindical | MUST |

### 2.12 M12 — Liquidación Definitiva (Fase 3)

| RF | Descripción | Prioridad |
|---|---|---|
| RF-12.1 | Cesantías definitivas en 15 días hábiles (sector público) — sanción mora | MUST |
| RF-12.2 | Deducciones en liquidación: SS, embargos, anticipos. NO libranzas sobre prestaciones | MUST |
| RF-12.3 | Documentos: liquidación firmada PDF, PILA novedad retiro. **XML DIAN en MVP**: generar el XML UBL 2.1 y validarlo localmente contra el XSD de la DIAN, pero **sin transmisión** (la transmisión es M14, Fase 5). El XML queda en estado `GENERADO_LOCAL` listo para envío cuando M14 se implemente. Reporte a operadoras/juzgados solo si M10/M11 están implementados. | MUST |
| Conceptos | Salario, cesantías, intereses, prima proporcional, vacaciones acumuladas, prima navidad, bonificación, compensatorios, indemnización | MUST |

### 2.13 M22 (parcial) — Portal Básico Empleado (MVP)

| RF | Descripción | Prioridad |
|---|---|---|
| RF-22.8 (parcial) | Portal individual: desprendibles históricos, saldo vacaciones | MUST |
| RF-22.6 | Desprendibles automáticos al cierre del período | MUST |
| RF-22.3–22.4 | Dashboard de cierre mensual con 10 pasos y acciones directas | MUST |

---

## 3. Non-Functional Requirements

### 3.1 Precisión y Cálculo
| RNF | Descripción |
|---|---|
| RNF-01 | Motor con 6 decimales intermedios. Redondeo final ROUND_CEILING al peso. Sin truncamiento. |
| RNF-02 | Período cerrado es inmutable. Correcciones vía documentos de ajuste. |
| RNF-03 | Resultados idénticos en cada recálculo del mismo período con mismos datos. |

### 3.2 Actualización Normativa
| RNF | Descripción |
|---|---|
| RNF-04 | Parámetros normativos actualizables sin cambio de código en ≤ 48h. |
| RNF-05 | Historial completo de versiones de parámetros con fecha de vigencia. |

### 3.3 Rendimiento
| RNF | Descripción |
|---|---|
| RNF-06 | Liquidación 10.000 empleados < 5 minutos. |
| RNF-07 | Consultas individuales < 2s (P95). |
| RNF-08 | Disponibilidad 99.5% mensual. |

### 3.4 Seguridad y Privacidad
| RNF | Descripción |
|---|---|
| RNF-09 | AES-256 en reposo. TLS 1.3 en tránsito. |
| RNF-10 | Auditoría inmutable: usuario, fecha/hora, acción, datos before/after. |
| RNF-11 | Acciones críticas: 2FA + autorización de segundo usuario supervisor. |
| RNF-12 | Cumplimiento Ley 1581/2012 (habeas data colombiano). |

### 3.5 Trazabilidad
| RNF | Descripción |
|---|---|
| RNF-13–16 | Logs detallados por módulo: embargos, libranzas, historial laboral, convenciones. |

### 3.6 Integración
| RNF | Descripción |
|---|---|
| RNF-17 | API REST OpenAPI 3.0 documentada. |
| RNF-18 | Preparación para SIIF Nación (post-MVP). |
| Contable | API REST genérica configurable por cliente para su sistema contable. |

### 3.7 Roles y Permisos
| Rol | Permisos |
|---|---|
| Administrador del sistema | Parametrización. No puede liquidar ni aprobar. |
| Jefe de nómina | Cierre, aprobación, embargos, retiros. 2FA para irreversibles. |
| Auxiliar de nómina | Novedades, libranzas, incapacidades, consultas. No cierra. |
| Revisor/auditor | Solo lectura + logs. |
| Directivo | Resumen de su área + aprobación vacaciones equipo. |

---

## 4. Technical Decisions (from User Answers)

| Decisión | Valor | Impacto |
|---|---|---|
| **Cloud Provider** | AWS | Terraform AWS, RDS PostgreSQL, ECS/EKS, S3 para logs inmutables, Secrets Manager |
| **Security Rules** | Enforced (SECURITY-01 a 15) | Todas las reglas de seguridad son blocking constraints en cada stage |
| **Identity Provider** | JWT + OAuth2 interno | Implementación propia de auth con RS256, refresh token rotativo, TOTP para 2FA |
| **Language** | Solo español colombiano | UI, mensajes de error, reportes, documentación — todo en español |
| **Tenants Year 1** | 21-50 empresas | Diseño para escala media: particionamiento, indexación, RLS optimizado |
| **Environments** | Dev + Prod + Staging efímero | 2 ambientes permanentes (Dev + Prod). Staging efímero bajo demanda: un ECS task que se levanta solo cuando hay cambios normativos (decretos salariales retroactivos, cambio de UVT, actualización de tarifas SS). El staging se destruye después de validar. Costo mínimo (~$0 cuando no está activo). Esto mitiga el riesgo de aplicar un decreto retroactivo directamente a producción. |
| **LLM Provider** | AWS Bedrock | Claude vía Bedrock para M15/M23 (post-MVP). Preparar interfaces abstractas. |
| **Testing Strategy** | TDD estricto | Tests antes del código. pytest + fixtures por tenant. Cobertura > 85%. |
| **Migration Data** | Sí — datos históricos existen | Esquema de historización desde Fase 0. M25 implementación en fase posterior. |
| **Employee Portal** | En MVP | Portal básico con desprendibles y saldo vacaciones. |
| **Accounting Integration** | API REST genérica | Endpoints configurables por tenant. Formatos: JSON, CSV, Excel. |
| **Bank Integration** | Formato genérico ACH Colombia | Un formato estándar. Bancos específicos post-MVP. |

---

## 5. Architecture Summary (from PRD Appendices A & B)

### 5.1 Pattern
**Monolito Modular** con bounded contexts bien definidos, preparado para extracción a microservicios.

### 5.2 Stack
| Layer | Technology |
|---|---|
| Backend | Python 3.12+ / FastAPI 0.115+ / SQLAlchemy 2.0 async / PostgreSQL 16+ |
| Calculation | Python Decimal stdlib — NUNCA float para valores monetarios |
| Queue | Redis 7 + Celery 5 |
| Auth | JWT RS256 + OAuth2 + TOTP 2FA |
| Cache | Redis 7+ |
| Docs/PDF | WeasyPrint + Jinja2 |
| XML DIAN | lxml + xmlsig |
| Frontend | Next.js 14+ (App Router) / shadcn/ui + Tailwind / Zustand / React Hook Form + Zod / TanStack Table v8 / Recharts |
| Infra | Docker + Kubernetes / GitHub Actions / Terraform AWS / OpenTelemetry + Grafana + Prometheus |
| Secrets | AWS Secrets Manager |
| Logs | PostgreSQL + S3 (object lock inmutable) |

### 5.3 Bounded Contexts (MVP)
| Context | Modules | Consistency |
|---|---|---|
| Payroll Core | M01, M02, M04, M05 | Strong — ACID |
| Calculation Engine | M08, M09, M12, M13 | Strong — ACID |
| Period Lifecycle | M17, M03, M07 | Strong — ACID + State Machine |
| Multi-tenant & Security | M24, roles, RLS | Strong — transversal middleware |

### 5.4 Data Model
Definido en PRD §B.4: 12 entidades principales con tipos, PKs, índices. RLS obligatorio. Inmutabilidad de historiales. JSONB para flexibilidad. Particionado por fecha en audit_log y liquidacion_empleado.

---

## 6. Valores Normativos 2026

| Parámetro | Valor |
|---|---|
| SMLMV | $1.750.905 |
| Auxilio de transporte | $249.095 |
| Salario integral mínimo | $22.761.765 |
| UVT 2026 | $52.374 (único valor en el MVP — el valor 2025 de $49.799 solo aplica para M28 Formulario 220, que es post-MVP) |
| Tope exoneración parafiscal | < 10 SMLMV ($17.509.050) |
| Tope auxilio transporte | < 2 SMLMV ($3.501.810) |
| Tope cotización máxima SS | 25 SMLMV ($43.772.625) |
| Jornada máxima semanal | 44h (desde jul/2025) → 42h (jul/2026) |

---

## 7. Constraints

1. **Aritmética**: `from decimal import Decimal, ROUND_CEILING`. Precision 6 decimales. NUNCA `float` ni `round()` nativo.
2. **Multi-tenant**: Toda query incluye `WHERE tenant_id = :tenant_id`. RLS en PostgreSQL. JWT con claim de tenant.
3. **Inmutabilidad**: `historial_salario`, `audit_log`, `liquidacion_empleado` (estado=CERRADO) son append-only.
4. **Prelación de descuentos**: Orden legal inmutable (PRD §6): SS → Alimentos menores → Alimentos otros → Cooperativas → Ordinarios → Libranzas → Sindical → Fondos → Otros. **En el MVP (Fases 0-3)**: los slots de Libranzas (M10), Embargos (M11) y Cooperativas se reservan en el algoritmo de prelación con valor `Decimal("0")` y estado `SLOT_RESERVADO`. El motor de cálculo recorre todos los slots pero los módulos no implementados producen $0. Esto evita que el Builder intente implementar M10/M11 prematuramente y garantiza que al activarlos en Fase 4 el orden de prelación ya está correcto.
5. **Idioma**: Todo en español colombiano.
6. **TDD**: Tests antes del código. Cobertura > 85%. Quality gates por tipo de módulo (PRD §A.4).

---

## 8. Matriz de Dependencias entre Módulos MVP

### 8.1 Grafo de dependencias (orden de construcción)

```
Nivel 0 (sin dependencias — construir primero):
  M24 Multi-tenant BD + RLS

Nivel 1 (depende de M24):
  M01 Maestro entidades/cargos/empleados
  M02 Motor de conceptos parametrizables

Nivel 2 (depende de M01 + M02):
  M04 Historia laboral discontinua
  M03 Gestión de encargos
  M05 Tipos de nómina paralelas

Nivel 3 (depende de Nivel 2):
  M17 Pre-nómina y aprobación ........... requiere M01, M02, M05
  M13 Seguridad social y PILA ........... requiere M01, M02, M04, M05
  M07 Sustitución pensional ............. requiere M01, M05 (tipo PENSIONADOS funcional)

Nivel 4 (depende de Nivel 3):
  M08 Vacaciones ....................... requiere M02, M04, M17
  M09 Incapacidades y licencias ........ requiere M02, M04, M13, M17

Nivel 5 (depende de Nivel 4):
  M12 Liquidación definitiva ........... requiere M08, M09, M13, M17
  M22 Portal básico empleado ........... requiere M17, M12 (desprendibles post-cierre)
```

### 8.2 Matriz de dependencias funcionales

| Módulo | Depende de | Es prerequisito de | Interfaces que expone |
|---|---|---|---|
| M24 | — | Todos | `TenantContext`, RLS policies, JWT middleware |
| M01 | M24 | M02, M03, M04, M05, M07, M13 | `PersonaService`, `VinculacionService`, `CargoService` |
| M02 | M24, M01 | M03, M05, M08, M09, M12, M13, M17 | `ConceptoEngine`, `FormulaEvaluator`, `TopologicalSorter` |
| M04 | M01, M02 | M08, M09, M12, M13 | `HistoriaLaboralService`, `ComputadorTiempo` |
| M03 | M01, M02 | M17 | `EncargoService`, `SalarioEfectivoResolver` |
| M05 | M01, M02 | M07, M13, M17 | `TipoNominaService`, `CalendarioNomina` |
| M17 | M01, M02, M05 | M08, M09, M12, M13, M22 | `PeriodoStateMachine`, `PreliquidadorService`, `SnapshotService` |
| M13 | M01, M02, M04, M05 | M12 | `PILAGeneratorService`, `IBCCalculator`, `NovedadPILA` |
| M07 | M01, M05 | M12 | `SustitucionService`, `MesadaDistributor` |
| M08 | M02, M04, M17 | M12 | `VacacionesService`, `CuentaCorrienteVacaciones` |
| M09 | M02, M04, M13, M17 | M12 | `IncapacidadService`, `LicenciaService`, `IBCMixtoCalculator` |
| M12 | M08, M09, M13, M17 | M22 | `LiquidacionDefinitivaService`, `ConceptoLiquidacion` |
| M22 | M17, M12 | — | `DashboardService`, `DesprendibleGenerator`, `PortalEmpleadoAPI` |

### 8.3 Orden de construcción recomendado (sprints)

| Sprint | Módulos | Criterio de completitud |
|---|---|---|
| S0 | M24 | RLS funcional, JWT con claims, middleware tenant, tests aislamiento |
| S1 | M01, M02 (en paralelo) | CRUD completo, motor de fórmulas con evaluación topológica, 3 niveles herencia |
| S2 | M04, M03, M05 (en paralelo) | Historia laboral con 4 modos cómputo, encargos con in dubio pro operario, 7 tipos nómina |
| S3 | M17, M13 (en paralelo), M07 | State machine período, preliquidación, PILA, sustitución pensional |
| S4 | M08, M09 (en paralelo) | Vacaciones 4 modalidades, incapacidades con IBC mixto, licencias |
| S5 | M12, M22 | Liquidación definitiva completa, portal básico empleado con desprendibles |

---

## 9. Contratos API — Endpoints Principales MVP

### 9.1 Convenciones globales

```
Base URL:        /api/v1
Auth:            Bearer JWT RS256 (header Authorization)
Tenant:          Extraído del JWT claim tenant_id — NUNCA en la URL
Content-Type:    application/json
Pagination:      ?page=1&page_size=50 (máx. 200)
Sorting:         ?sort_by=campo&sort_order=asc|desc
Filtering:       ?campo=valor (query params)
Errors:          { "detail": "mensaje", "code": "ERROR_CODE", "field": "campo" }
HTTP Codes:      200 OK, 201 Created, 204 No Content, 400 Bad Request,
                 401 Unauthorized, 403 Forbidden, 404 Not Found,
                 409 Conflict, 422 Unprocessable Entity, 500 Internal Server Error
```

### 9.2 M24 — Multi-tenant & Auth

| Method | Path | Description | Request Body | Response |
|---|---|---|---|---|
| POST | `/auth/login` | Login con credenciales | `{email, password}` | `{access_token, refresh_token, expires_in}` |
| POST | `/auth/refresh` | Renovar token | `{refresh_token}` | `{access_token, refresh_token}` |
| POST | `/auth/2fa/verify` | Verificar TOTP | `{totp_code}` | `{access_token}` (con claim 2fa_verified) |
| GET | `/empresas` | Listar empresas del tenant | — | `[{id, nit, razon_social, naturaleza_juridica, regimen}]` |
| POST | `/empresas` | Crear empresa | `{nit, razon_social, naturaleza_juridica, ...}` | `{id, ...}` 201 |
| GET | `/empresas/{id}` | Detalle empresa | — | `{id, nit, razon_social, calendario, parametros_normativos}` |

### 9.3 M01 — Maestros

| Method | Path | Description |
|---|---|---|
| GET | `/personas` | Buscar personas por cédula/nombre |
| POST | `/personas` | Crear persona (busca duplicado por cédula primero) |
| GET | `/personas/{cedula}/historial` | Historial completo de vinculaciones |
| POST | `/vinculaciones` | Crear vinculación (valida liquidación anterior completada) |
| PATCH | `/vinculaciones/{id}` | Actualizar vinculación (estado, EPS, AFP, sindicato) |
| GET | `/cargos` | Listar cargos con vigencias |
| POST | `/cargos` | Crear cargo con AB, nivel, grado, clase riesgo |
| GET | `/cargos/{id}/historial` | Historial de cambios del cargo |

### 9.4 M02 — Motor de Conceptos

| Method | Path | Description |
|---|---|---|
| GET | `/conceptos` | Listar conceptos por tipo/vigencia |
| POST | `/conceptos` | Crear concepto con fórmula y dependencias |
| PUT | `/conceptos/{id}` | Actualizar fórmula/vigencia (solo si no hay períodos cerrados que lo usen) |
| POST | `/conceptos/validar-formula` | Validar fórmula: detectar circulares, verificar dependencias, evaluar con datos de prueba |
| GET | `/conceptos/arbol-dependencias` | Grafo topológico de conceptos activos |
| GET | `/parametros-normativos` | Parámetros vigentes (SMLMV, UVT, tarifas SS) |
| PUT | `/parametros-normativos/{id}` | Actualizar parámetro con nueva vigencia (crea versión, no sobreescribe) |

### 9.5 M17 — Pre-nómina y Ciclo de Período

| Method | Path | Description |
|---|---|---|
| GET | `/periodos` | Listar períodos por tipo de nómina y estado |
| GET | `/periodos/{id}` | Detalle del período con estado actual del checklist 10 pasos |
| POST | `/periodos/{id}/preliquidar` | Ejecutar preliquidación — genera snapshot |
| GET | `/periodos/{id}/snapshots` | Historial de preliquidaciones con diffs |
| GET | `/periodos/{id}/snapshots/{version}/diff` | Comparativo entre dos snapshots |
| POST | `/periodos/{id}/enviar-revision` | Transición ABIERTO → EN_REVISION |
| POST | `/periodos/{id}/aprobar` | Transición EN_REVISION → CERRADO (requiere 2FA) |
| POST | `/periodos/{id}/rechazar` | Transición EN_REVISION → ABIERTO |
| POST | `/periodos/{id}/reabrir` | Reapertura excepcional (requiere doble auth) |
| GET | `/periodos/{id}/alertas` | Alertas de consistencia pre-cierre |
| POST | `/novedades` | Registrar novedad (incapacidad, vacaciones, ingreso, retiro, etc.) |
| GET | `/novedades?periodo_id={id}` | Listar novedades del período |

### 9.6 M13 — Seguridad Social y PILA

| Method | Path | Description |
|---|---|---|
| GET | `/periodos/{id}/pila/preview` | Vista previa del archivo PILA antes de generar |
| POST | `/periodos/{id}/pila/generar` | Generar archivo plano PILA |
| GET | `/periodos/{id}/pila/archivo` | Descargar archivo PILA generado |
| GET | `/periodos/{id}/pila/novedades` | Novedades PILA del período (IGN, RET, ING, MAT, VSP) |
| GET | `/empleados/{id}/ibc` | IBC calculado del empleado para el período activo |

### 9.7 M08, M09, M12 — Prestaciones y Liquidación

| Method | Path | Description |
|---|---|---|
| GET | `/empleados/{id}/vacaciones/saldo` | Cuenta corriente de vacaciones |
| POST | `/vacaciones/programar` | Programar vacaciones (ordinarias, anticipadas, colectivas) |
| POST | `/vacaciones/compensar` | Compensar vacaciones en dinero |
| POST | `/incapacidades` | Registrar incapacidad con origen, días, EPS |
| PATCH | `/incapacidades/{id}/transcribir` | Registrar transcripción oficial |
| POST | `/licencias` | Registrar licencia (maternidad, paternidad, luto, etc.) |
| POST | `/liquidaciones-definitivas` | Iniciar liquidación por retiro |
| GET | `/liquidaciones-definitivas/{id}` | Detalle con todos los conceptos calculados |
| POST | `/liquidaciones-definitivas/{id}/aprobar` | Aprobar liquidación (requiere 2FA) |
| GET | `/liquidaciones-definitivas/{id}/documentos` | PDF liquidación, XML DIAN local, PILA retiro |

### 9.8 M22 — Dashboard y Portal Empleado

| Method | Path | Description |
|---|---|---|
| GET | `/dashboard/cierre` | Estado del checklist 10 pasos del período activo |
| GET | `/dashboard/alertas` | Alertas pendientes agrupadas por tipo |
| GET | `/portal/desprendibles` | Desprendibles del empleado autenticado |
| GET | `/portal/desprendibles/{periodo_id}/pdf` | PDF del desprendible de un período |
| GET | `/portal/vacaciones/saldo` | Saldo de vacaciones del empleado autenticado |

---

## 10. Eventos de Dominio — Catálogo MVP

### 10.1 Eventos del ciclo de período

| Evento | Productor | Consumidores | Payload |
|---|---|---|---|
| `periodo.abierto` | M17 | Dashboard M22 | `{tenant_id, periodo_id, tipo_nomina_id, fecha_inicio, fecha_fin}` |
| `novedad.registrada` | M17 | Preliquidador (invalida snapshot), Dashboard | `{periodo_id, vinculacion_id, tipo_novedad, valor, usuario_id}` |
| `preliquidacion.completada` | M17 | Validador, Dashboard | `{periodo_id, snapshot_version, total_devengos, total_deducciones, neto, diff_pct}` |
| `periodo.en_revision` | M17 | Dashboard, Notificaciones | `{periodo_id, usuario_id}` |
| `periodo.cerrado` | M17 | PILA M13, Desprendibles M22, Audit Log | `{periodo_id, usuario_aprobador_id, hash_nomina, timestamp}` |
| `periodo.reabierto` | M17 | Dashboard, Audit Log | `{periodo_id, usuario_admin_id, justificacion, timestamp}` |

### 10.2 Eventos de empleado y vinculación

| Evento | Productor | Consumidores | Payload |
|---|---|---|---|
| `vinculacion.creada` | M01 | M04 Historia, M05 Tipo nómina | `{persona_id, vinculacion_id, tipo_nomina_id, cargo_id, fecha_ingreso}` |
| `vinculacion.retirada` | M01 | M12 Liquidación, M13 PILA (novedad RET) | `{vinculacion_id, fecha_retiro, motivo_retiro}` |
| `cargo.salario_actualizado` | M01 | M02 Motor conceptos (recálculo) | `{cargo_id, ab_anterior, ab_nueva, vigencia_desde}` |
| `encargo.activado` | M03 | M02 (salario efectivo), M17 (preliquidación) | `{vinculacion_id, cargo_encargado_id, fecha_inicio}` |
| `encargo.finalizado` | M03 | M02, M17 | `{vinculacion_id, cargo_encargado_id, fecha_fin}` |

### 10.3 Eventos de prestaciones y novedades

| Evento | Productor | Consumidores | Payload |
|---|---|---|---|
| `vacaciones.programadas` | M08 | M17 (novedad), Dashboard | `{vinculacion_id, fecha_inicio, fecha_fin, modalidad, dias}` |
| `vacaciones.interrumpidas` | M08 | M09 (incapacidad cruzada), M17 | `{vinculacion_id, fecha_interrupcion, motivo}` |
| `incapacidad.registrada` | M09 | M17 (novedad), M08 (si interrumpe vacaciones), M13 (IBC mixto) | `{vinculacion_id, origen, dias, fecha_inicio, fecha_fin, eps_id}` |
| `incapacidad.transcrita` | M09 | M17 (desbloquea pago) | `{incapacidad_id, numero_certificado}` |
| `liquidacion.iniciada` | M12 | M08, M09, M13 (consolidar datos) | `{vinculacion_id, fecha_retiro}` |
| `liquidacion.aprobada` | M12 | M13 (PILA retiro), M22 (desprendible final) | `{liquidacion_id, neto_total, usuario_aprobador_id}` |

### 10.4 Eventos de seguridad social

| Evento | Productor | Consumidores | Payload |
|---|---|---|---|
| `pila.generada` | M13 | Dashboard, Audit Log | `{periodo_id, planilla_id, total_aportes, num_empleados}` |
| `pila.mora_detectada` | M13 | Notificaciones, Dashboard (alerta) | `{periodo_id, periodos_mora, impacto_incapacidades}` |

### 10.5 Implementación técnica de eventos

```python
# Bus de eventos: Redis Pub/Sub para MVP, migrable a SNS/SQS post-MVP
# Patrón: Domain Event -> EventBus -> Handler(s)
# Persistencia: cada evento se graba en audit_log ANTES de publicar (outbox pattern lite)
# Retry: Celery para handlers asíncronos, 3 reintentos con backoff exponencial
# Idempotencia: cada evento tiene event_id UUID, los handlers verifican duplicados
```

---

## 11. Máquinas de Estado — Entidades Críticas MVP

### 11.1 Período de Nómina (ya definida en PRD §B.5.1)

```
ABIERTO --> (preliquidar) --> EN_PRELIQUIDACION --> (snapshot_ok) --> ABIERTO
ABIERTO --> (enviar_revision) --> EN_REVISION
EN_REVISION --> (rechazar) --> ABIERTO
EN_REVISION --> (aprobar + 2FA) --> CERRADO
CERRADO --> (error_detectado) --> AJUSTE_PENDIENTE
AJUSTE_PENDIENTE --> (ajuste_procesado) --> CERRADO
CERRADO --> (doble_auth_admin) --> EN_REVISION  [reapertura excepcional]
```

### 11.2 Vinculación de Empleado

```
BORRADOR --> (completar_datos + acto_administrativo) --> ACTIVA
ACTIVA --> (encargo_activado) --> EN_ENCARGO
EN_ENCARGO --> (encargo_finalizado) --> ACTIVA
ACTIVA --> (suspension_disciplinaria) --> SUSPENDIDA
SUSPENDIDA --> (fin_suspension) --> ACTIVA
ACTIVA --> (licencia_no_remunerada) --> EN_LICENCIA_NR
EN_LICENCIA_NR --> (reincorporacion) --> ACTIVA
ACTIVA --> (retiro) --> EN_LIQUIDACION
EN_LIQUIDACION --> (liquidacion_aprobada) --> RETIRADA
RETIRADA --> (reingreso) --> ACTIVA  [nueva vinculación, misma persona]

Transiciones bloqueadas:
- RETIRADA no puede volver a ACTIVA sin crear nueva vinculación
- EN_LIQUIDACION no puede volver a ACTIVA (debe completar o anular la liquidación)
```

### 11.3 Vacaciones

```
PROGRAMADAS --> (inicio_disfrute) --> EN_DISFRUTE
EN_DISFRUTE --> (fin_disfrute) --> DISFRUTADAS
EN_DISFRUTE --> (incapacidad_sobrevenida) --> INTERRUMPIDAS
INTERRUMPIDAS --> (fin_incapacidad) --> EN_DISFRUTE  [reanuda automáticamente]
PROGRAMADAS --> (cancelacion_por_necesidad_servicio) --> CANCELADAS
DISFRUTADAS --> (cierre_periodo) --> LIQUIDADAS

Modalidad COMPENSACION:
SOLICITADA --> (aprobacion_jefe + acto_admin) --> APROBADA
APROBADA --> (cierre_periodo) --> COMPENSADA_EN_DINERO

Saldo negativo (anticipadas/colectivas):
ANTICIPADAS_OTORGADAS --> (retiro_antes_año) --> DESCUENTO_EN_LIQUIDACION
```

### 11.4 Incapacidad

```
REGISTRADA --> (pendiente_transcripcion) --> PENDIENTE_TRANSCRIPCION
PENDIENTE_TRANSCRIPCION --> (certificado_recibido) --> TRANSCRITA
TRANSCRITA --> (cierre_periodo) --> LIQUIDADA
LIQUIDADA --> (cobro_eps_radicado) --> EN_COBRO
EN_COBRO --> (pago_eps_recibido) --> RECOBRADA
EN_COBRO --> (rechazo_eps) --> RECHAZADA_POR_EPS
EN_COBRO --> (prescripcion_3_años) --> PRESCRITA

Alertas automáticas en días acumulados: 120, 150, 180, 540
PENDIENTE_TRANSCRIPCION bloquea el pago en el período
```

### 11.5 Licencia

```
SOLICITADA --> (aprobacion_jefe) --> APROBADA
APROBADA --> (inicio_licencia) --> EN_CURSO
EN_CURSO --> (fin_licencia) --> FINALIZADA
FINALIZADA --> (cierre_periodo) --> LIQUIDADA

Licencia maternidad/paternidad:
APROBADA --> (inicio) --> EN_CURSO
EN_CURSO --> (compartir_semanas_Ley2114) --> PARCIALMENTE_TRANSFERIDA
```

### 11.6 Sustitución Pensional (Beneficiario)

```
REGISTRADO --> (acto_administrativo) --> ACTIVO
ACTIVO --> (mayoría_edad_hijo) --> EXTINTO
ACTIVO --> (recuperacion_invalidez) --> EXTINTO
ACTIVO --> (fallecimiento) --> EXTINTO
ACTIVO --> (controversia_judicial) --> EN_SUSPENSO
EN_SUSPENSO --> (fallo_favorable) --> ACTIVO
EN_SUSPENSO --> (fallo_desfavorable) --> EXTINTO
EXTINTO --> acrecimiento automático: cuota redistribuida entre ACTIVOS del mismo orden
```

### 11.7 Liquidación Definitiva

```
INICIADA --> (calculo_conceptos) --> CALCULADA
CALCULADA --> (revision_jefe_nomina) --> EN_REVISION
EN_REVISION --> (solicitar_cambios) --> CALCULADA
EN_REVISION --> (aprobar + 2FA) --> APROBADA
APROBADA --> (generacion_documentos) --> DOCUMENTOS_GENERADOS
DOCUMENTOS_GENERADOS --> (pago_ejecutado) --> PAGADA
PAGADA --> (fin) --> CERRADA

Plazo legal sector público: 15 días hábiles desde INICIADA hasta PAGADA
Sanción por mora: 1 día de salario por cada día de retardo después de 15 días hábiles
```

---

## 12. Observabilidad — KPIs de Negocio y Operación

### 12.1 KPIs de negocio (Dashboard ejecutivo)

| KPI | Descripción | Meta | Fuente |
|---|---|---|---|
| `tiempo_cierre_periodo` | Minutos desde primera preliquidación hasta CERRADO | < 120 min para nóminas recurrentes | M17 timestamps |
| `num_preliquidaciones_periodo` | Veces que se preliquidó antes de cerrar | < 3 (indica calidad de novedades) | M17 snapshots |
| `tasa_reapertura` | % períodos reabiertos sobre total cerrados por mes | < 2% | M17 audit_log |
| `errores_postcierrre` | Nóminas de ajuste generadas por período | 0 ideal, < 1% | M17 ajustes |
| `tiempo_liquidacion_definitiva` | Días hábiles desde INICIADA hasta PAGADA | ≤ 15 días (legal sector público) | M12 timestamps |
| `incapacidades_pendientes_transcripcion` | Incapacidades en estado PENDIENTE al cierre | 0 al momento de cierre | M09 |
| `variacion_nomina_mensual` | % cambio del total de nómina vs período anterior | Alerta si > 15% sin justificación | M17 snapshots |
| `empleados_sin_ibc` | Empleados activos sin IBC calculado al cierre | 0 | M13 |
| `mora_aportes_ss` | Períodos con mora en aportes a SS | 0 | M13 |

### 12.2 KPIs operativos (Observabilidad técnica)

| KPI | Descripción | Meta | Herramienta |
|---|---|---|---|
| `latencia_preliquidacion` | Tiempo de ejecución del motor de cálculo por N empleados | < 5 min para 10.000 | Prometheus histogram |
| `latencia_api_p95` | Percentil 95 de tiempo de respuesta de la API | < 2s | OpenTelemetry |
| `tasa_error_api` | % de respuestas 5xx sobre total de requests | < 0.1% | Prometheus counter |
| `disponibilidad_mensual` | Uptime excluyendo mantenimientos programados | ≥ 99.5% | Grafana |
| `tamano_cola_celery` | Tareas pendientes en la cola de Celery | < 100 en operación normal | Redis metrics |
| `pila_generacion_exitosa` | % de archivos PILA generados sin error | 100% | M13 logs |
| `rls_violation_attempts` | Intentos de acceso cross-tenant bloqueados por RLS | 0 en operación normal (> 0 indica bug o ataque) | PostgreSQL logs |
| `audit_log_gap` | Diferencia entre último evento y último log archivado en S3 | < 24h | Celery Beat job |

### 12.3 Alertas configuradas

| Alerta | Condición | Severidad | Canal |
|---|---|---|---|
| Preliquidación lenta | `latencia_preliquidacion` > 10 min | Warning | Slack + email |
| Error rate alto | `tasa_error_api` > 1% por 5 min | Critical | PagerDuty |
| Cola saturada | `tamano_cola_celery` > 500 por 10 min | Warning | Slack |
| RLS violation | `rls_violation_attempts` > 0 | Critical | PagerDuty + email seguridad |
| Mora SS detectada | `mora_aportes_ss` > 0 | Critical | Email jefe nómina |
| Liquidación fuera de plazo | `tiempo_liquidacion_definitiva` > 12 días hábiles | Warning | Email jefe nómina |
| Incapacidad sin transcribir | `incapacidades_pendientes_transcripcion` > 0 a 2 días del cierre | Warning | Dashboard + email auxiliar |

---

## 13. Matriz de Pruebas Críticas — Escenarios de Mayor Riesgo

### 13.1 Motor de cálculo (M02) — Precisión aritmética

| ID | Escenario | Input | Output esperado | Riesgo |
|---|---|---|---|---|
| TC-01 | Salario mínimo exacto | AB = $1.750.905, 30 días | Salario = $1.750.905, IBC = $1.750.905, no aplica FSP | Error en tope mínimo |
| TC-02 | Tope 25 SMLMV | AB = $50.000.000 | IBC capped a $43.772.625 para salud y pensión | Cotización excesiva |
| TC-03 | Salario integral | AB = $25.000.000 (integral) | IBC = $17.500.000 (70%), parafiscales sobre 70% | Error en factor 70% |
| TC-04 | Período parcial 15 días | Ingreso día 16, AB = $3.000.000 | Salario = $1.500.000, aux transporte proporcional | Proporcionalidad incorrecta |
| TC-05 | Redondeo CEILING | Cálculo intermedio = $1.234.567,891234 | Resultado final = $1.234.568 (ceiling al peso) | Truncamiento vs ceiling |
| TC-06 | Recálculo idempotente | Mismo período, mismos datos, 3 ejecuciones | 3 resultados idénticos bit a bit | No determinismo |
| TC-07 | Exoneración parafiscal umbral | Salario = $17.509.050 (exacto 10 SMLMV) | NO exonerado (< 10 SMLMV, no ≤) | Off-by-one en umbral |
| TC-08 | Aux. transporte umbral | Salario = $3.501.810 (exacto 2 SMLMV) | NO aplica aux. transporte (< 2 SMLMV, no ≤) | Off-by-one en umbral |

### 13.2 Prelación de descuentos — Orden legal

| ID | Escenario | Input | Output esperado |
|---|---|---|---|
| TC-09 | Solo SS obligatorios | Salario = SMLMV, sin embargos, sin libranzas | Neto = SMLMV - 4% salud - 4% pensión |
| TC-10 | Embargo alimentos menores + SS | Salario = $3.000.000, embargo alimentos $800.000 | SS primero, luego embargo hasta 50% del total |
| TC-11 | Protección SMLMV en embargo ordinario | Salario = $2.000.000, embargo ordinario | Solo embargable 20% del excedente sobre SMLMV ($249.095 × 20% = $49.819) |
| TC-12 | Slots reservados Fase 4 | Sin M10/M11 implementados | Slots libranzas y embargos producen $0, no error |

### 13.3 Período de nómina — State machine

| ID | Escenario | Input | Output esperado |
|---|---|---|---|
| TC-13 | Cierre sin 2FA | Intentar aprobar período sin verificación TOTP | HTTP 403 — operación requiere 2FA |
| TC-14 | Novedad en período CERRADO | Intentar registrar novedad en período CERRADO | HTTP 409 — período cerrado, crear nómina de ajuste |
| TC-15 | Reapertura sin doble auth | Intentar reabrir con un solo usuario | HTTP 403 — requiere jefe_nomina + admin |
| TC-16 | Preliquidación idempotente | Preliquidar 3 veces sin cambiar novedades | 3 snapshots idénticos en valores, diferente version_id |

### 13.4 Vacaciones — Casos límite

| ID | Escenario | Input | Output esperado |
|---|---|---|---|
| TC-17 | Vacaciones anticipadas + retiro | Empleado disfrutó 15 días, causados solo 10 | Descuento 5 días × (salario/30) en liquidación definitiva |
| TC-18 | Interrupción por incapacidad | Vacaciones día 5 de 15, incapacidad 3 días | Vacaciones se extienden 3 días automáticamente |
| TC-19 | Colectivas sector público | 10 empleados, 3 sin año cumplido | 3 generan autorización de descuento, saldo negativo |
| TC-20 | Compensación sector público | Solicitud 15 días, máximo 1 año por autorización | Validar que no supere días causados en el año |

### 13.5 Incapacidades — IBC mixto

| ID | Escenario | Input | Output esperado |
|---|---|---|---|
| TC-21 | Incapacidad días 1-2 | Incapacidad común 2 días, salario $3M | Empleador paga 66.67% × 2 días. IBC SS = salario 28 días + auxilio 2 días |
| TC-22 | Período mixto 15/15 | 15 días trabajados + 15 días incapacidad | IBC salud/pensión = salario 15 días + auxilio 15 días. IBC parafiscal/ARL = solo 15 días trabajados |
| TC-23 | Auxilio mínimo SMLMV | Incapacidad 30 días, salario $1.750.905 | Auxilio = 66.67% × $1.750.905 = $1.167.270. Pero mínimo = SMLMV proporcional → $1.750.905 |

### 13.6 Multi-tenant — Aislamiento

| ID | Escenario | Input | Output esperado |
|---|---|---|---|
| TC-24 | Cross-tenant query | JWT de empresa A, query a datos de empresa B | HTTP 403 o resultado vacío (RLS bloquea) |
| TC-25 | SQL injection en tenant_id | `tenant_id = 'x; DROP TABLE empresa--'` | Query parameterizada, sin inyección |
| TC-26 | JWT sin tenant_id | Token válido pero sin claim tenant_id | HTTP 401 — token inválido |

### 13.7 Liquidación definitiva — Cálculos críticos

| ID | Escenario | Input | Output esperado |
|---|---|---|---|
| TC-27 | Cesantías definitivas | Salario $3M, 180 días trabajados en el año | Cesantías = ($3M + $249.095) × 180/360 = $1.624.548 (ceiling) |
| TC-28 | Intereses cesantías | Cesantías $1.624.548, 180 días | Intereses = $1.624.548 × 180 × 0.12 / 360 = $97.473 (ceiling) |
| TC-29 | Sanción mora sector público | Liquidación aprobada día 1, pago día 20 (5 días hábiles de mora) | Sanción = 5 × (salario/30) |
| TC-30 | Vacaciones proporcionales + saldo negativo | 8 meses trabajados, 15 días anticipados disfrutados | Causados = 10 días. Saldo = 10 - 15 = -5 días. Descuento = 5 × (salario/30) |

---

## 14. Refinamiento del Alcance MVP

### 14.1 MVP Core (Fase 1 de producción — salida rápida)

Para acelerar la salida a producción y reducir la complejidad del primer despliegue, se recomienda dividir el MVP actual en dos sub-fases:

**MVP-A (Go-Live mínimo)**:

| Módulo | Justificación de inclusión |
|---|---|
| M24 Multi-tenant | Fundamento de todo el sistema |
| M01 Maestros | Sin maestros no hay empleados |
| M02 Motor conceptos | Sin motor no hay liquidación |
| M04 Historia laboral | Requerido para cómputo de tiempo en prestaciones |
| M05 Tipos nómina | Requerido para operar el primer tipo de nómina del cliente |
| M17 Pre-nómina | Ciclo de liquidación completo |
| M13 SS y PILA | Obligación legal mensual — no negociable |
| M08 Vacaciones | Alta frecuencia operativa — se usa cada período |
| M09 Incapacidades | Alta frecuencia operativa — afecta IBC y PILA |

**MVP-B (Ampliación post go-live, ~4-6 semanas después)**:

| Módulo | Justificación de diferimiento |
|---|---|
| M03 Encargos | Baja frecuencia — no todos los clientes lo usan en el primer mes |
| M07 Sustitución pensional | Solo aplica si el cliente tiene nómina de pensionados activa |
| M12 Liquidación definitiva | Se necesita cuando hay retiros — puede procesarse manualmente las primeras semanas |
| M22 Portal empleado | Valor alto pero no bloquea la operación de nómina |

### 14.2 Beneficios del split MVP-A / MVP-B

| Aspecto | MVP original (12 módulos) | MVP-A (9 módulos) | Reducción |
|---|---|---|---|
| Módulos a construir | 12 | 9 | -25% |
| Endpoints API | ~65 | ~45 | -30% |
| Tests críticos | ~30 | ~22 | -27% |
| Complejidad de integración | Alta (M12 depende de M08+M09+M13) | Media | Significativa |
| Riesgo primer despliegue | Alto | Medio | Controlado |

### 14.3 Criterio de activación MVP-B

MVP-B se activa cuando:
1. MVP-A ha procesado exitosamente al menos 1 cierre de período completo en producción
2. El archivo PILA generado fue aceptado por el operador sin rechazo
3. Los desprendibles son correctos (validado por el jefe de nómina del cliente)
4. No hay errores críticos pendientes en el backlog

**Nota**: La decisión de adoptar MVP-A/MVP-B o mantener el MVP original de 12 módulos queda a criterio del equipo. Ambos caminos son viables; MVP-A reduce riesgo a costa de funcionalidad diferida.

---

## 15. Functional Requirements — Ampliación (RF-30 a RF-45)

### 15.1 Convenios y Centros de Costo

| RF | Descripción | Prioridad |
|---|---|---|
| RF-30 | **Convenios con descuento en nómina**: Registro de convenios entre la entidad y terceros (cooperativas, fondos de empleados, aseguradoras, comercios). Cada convenio tiene: tercero beneficiario, tipo (cooperativa, fondo, seguro, otro), periodicidad del descuento, tope máximo por empleado, vigencia. El empleado se afilia al convenio con un valor fijo o porcentual. El descuento se aplica automáticamente en la preliquidación respetando la prelación legal (slot CONVENIOS entre Cooperativas y Ordinarios). Reportes de descuentos por convenio para conciliación con el tercero. | MUST |
| RF-31 | **Centros de costo con asignación porcentual**: Cada vinculación puede distribuirse en múltiples centros de costo con porcentaje de asignación. La suma de porcentajes de todos los centros de costo asignados a una vinculación debe ser exactamente 100% (validación estricta). La liquidación genera el detalle de costo por centro para integración contable. Los centros de costo son parametrizables por empresa (código, nombre, cuenta contable, estado activo/inactivo, vigencia). La distribución se refleja en reportes, desprendibles y en la API contable genérica. | MUST |

### 15.2 Novedades y Pre-nómina

| RF | Descripción | Prioridad |
|---|---|---|
| RF-32 | **Novedades integradas con pre-nómina**: Las novedades de período (suspensiones, horas extras, recargos, ingresos extemporáneos, retiros extemporáneos) se integran directamente con el ciclo de pre-nómina. Las suspensiones descuentan días calendario del período (suspensión disciplinaria, licencia no remunerada) y afectan proporcionalmente salario, auxilio de transporte y base de prestaciones. Las horas extras (diurnas, nocturnas, dominicales, festivos) se registran como novedad con cantidad de horas y tipo, y el motor las liquida según los recargos legales vigentes (HED 25%, HEN 75%, HEDD 100%, HEDN 150%, RN 35%, RDD 75%, RDN 110%). Cada novedad genera trazabilidad: usuario registrador, fecha, aprobación del jefe inmediato si aplica. | MUST |

### 15.3 Migración Histórica con IA

| RF | Descripción | Prioridad |
|---|---|---|
| RF-33 | **Migración histórica con agente IA (LLM parametrizable)**: Módulo de migración de datos históricos de nómina desde sistemas anteriores. El agente IA analiza archivos fuente (Excel, CSV, TXT, reportes PDF) y mapea automáticamente columnas/campos al esquema `historico_migrado`. El LLM es parametrizable: se inyecta via la interfaz abstracta `LLMClient` definida en RF-24.3 (en producción usa `BedrockLLMClient`). El agente propone un mapeo de campos que el usuario revisa y confirma antes de la carga. Validaciones automáticas: cuadre de totales devengos/deducciones/neto, detección de duplicados por período+vinculación, verificación de rangos (salarios dentro de escala del cargo). Registro de errores y excepciones para revisión manual. Los datos migrados quedan con flag `inmutable=true` y `origen` indicando la fuente. Auditoría completa de cada lote migrado. | SHOULD |

### 15.4 Nómina Electrónica DIAN

| RF | Descripción | Prioridad |
|---|---|---|
| RF-34 | **Nómina electrónica DIAN (XML UBL 2.1, Resolución 000013/2021)**: Generación del documento soporte de nómina electrónica según especificación técnica de la DIAN. El XML cumple con el estándar UBL 2.1 adaptado para Colombia. Incluye: información del empleador (NIT, razón social), información del trabajador (cédula, tipo contrato, tipo nómina), devengos detallados (salario, horas extras, comisiones, auxilios, bonificaciones, vacaciones, primas, cesantías, incapacidades, licencias), deducciones detalladas (salud, pensión, FSP, sindicato, libranzas, embargos, retención en la fuente, otros), totales. Cada nómina electrónica tiene CUNE (Código Único de Nómina Electrónica). Firma digital XML con certificado del empleador. Soporte de notas de ajuste (reemplaza, elimina) referenciando el CUNE original. Validación local contra XSD antes de transmisión. Estados del documento: GENERADO_LOCAL → EN_TRANSMISION → ACEPTADO_DIAN / RECHAZADO_DIAN. Almacenamiento del XML firmado y del acuse DIAN. | MUST |

### 15.5 Prestaciones Sociales

| RF | Descripción | Prioridad |
|---|---|---|
| RF-35 | **Prima semestral (junio/diciembre)**: Liquidación automática de prima de servicios semestral. Se calcula como 15 días de salario por semestre trabajado (proporcional si es fracción de semestre). Base de cálculo: promedio de lo devengado en el semestre (salario + aux. transporte si aplica + comisiones + horas extras habituales). Para sector público: prima de servicios (15 días) + prima de navidad (30 días en diciembre). La prima se genera como concepto del período de junio y diciembre. Incluye el cálculo proporcional para empleados que ingresaron o se retiraron durante el semestre. | MUST |
| RF-36 | **Cesantías anuales + intereses**: Liquidación de cesantías con corte anual (31 de diciembre) y consignación antes del 14 de febrero al fondo de cesantías. Base: salario + auxilio de transporte (si aplica) + promedio de horas extras y comisiones del año. Fórmula cesantías: base × días_trabajados / 360. Intereses de cesantías: cesantías × días_trabajados × 12% / 360. Para sector público: cesantías definitivas al retiro con régimen retroactivo (Ley 344/1996) o anualizado según la fecha de vinculación. Generación de reporte para consignación al fondo con formato estándar (NIT fondo, cédula trabajador, valor cesantías, valor intereses). | MUST |

### 15.6 Dashboard y Reportes

| RF | Descripción | Prioridad |
|---|---|---|
| RF-37 | **Dashboard ejecutivo con KPIs en tiempo real**: Panel de control para roles directivos (P5 Directivo) y jefe de nómina (P1 Gloria) con indicadores clave actualizados en tiempo real. KPIs incluidos: costo total nómina por tipo, variación mensual porcentual, distribución por centro de costo, top 10 conceptos por valor, empleados por tipo de nómina, índice de novedades del período, estado de cierre por tipo de nómina (barra de progreso), alertas activas agrupadas por severidad, tiempo promedio de cierre (tendencia últimos 6 meses), provisiones acumuladas (vacaciones, cesantías, primas). Filtros: por empresa, tipo de nómina, período, centro de costo. Exportable a PDF y Excel. Actualización via WebSocket para cambios en tiempo real durante el proceso de cierre. | SHOULD |
| RF-38 | **Detalle liquidación normalizado (una fila por concepto)**: La liquidación de cada empleado genera un detalle normalizado donde cada concepto liquidado ocupa exactamente una fila con: código concepto, nombre concepto, tipo (devengo/deducción), base de cálculo, cantidad (horas, días, porcentaje según aplique), valor calculado, valor redondeado, fórmula aplicada (referencia al concepto parametrizado). Este formato normalizado alimenta: el desprendible de pago, la nómina electrónica DIAN, los reportes contables, la API de integración contable, las comparaciones entre snapshots. Elimina la ambigüedad de formatos denormalizados y facilita la auditoría concepto por concepto. | MUST |

### 15.7 Motor de Conceptos — Extensiones

| RF | Descripción | Prioridad |
|---|---|---|
| RF-39 | **Conceptos 100% parametrizables via DSL con comparaciones**: Extensión del motor de conceptos (M02) para soportar un DSL (Domain Specific Language) que permita definir fórmulas con operadores de comparación y lógica condicional sin cambio de código. Operadores soportados: aritméticos (+, -, *, /), comparación (>, <, >=, <=, ==, !=), lógicos (AND, OR, NOT), condicionales (IF/THEN/ELSE), funciones (MIN, MAX, ROUND_CEILING, PROPORCIONAL, DIAS_ENTRE). Ejemplo: `IF salario_base > 4 * SMLMV THEN salario_base * 0.01 ELSE 0`. El DSL se valida en tiempo de parametrización: sintaxis, tipos de datos, existencia de variables referenciadas, detección de divisiones por cero potenciales. El evaluador del DSL opera sobre Decimal(6) exclusivamente. Las fórmulas DSL se almacenan como texto plano (no JSON) para facilitar lectura y edición por el usuario funcional. | MUST |
| RF-45 | **Asistente de fórmulas (variables disponibles)**: Herramienta de ayuda integrada en la interfaz de parametrización de conceptos que muestra al usuario las variables disponibles para usar en fórmulas DSL. Incluye: catálogo de variables del sistema (salario_base, dias_trabajados, horas_extras_diurnas, ibc_salud, etc.) con su descripción, tipo de dato y módulo de origen; autocompletado de variables al escribir la fórmula; vista previa del resultado de la fórmula con datos de prueba (empleado de ejemplo seleccionable); validación en tiempo real de la sintaxis mientras el usuario escribe; historial de fórmulas anteriores del mismo concepto para referencia. No requiere LLM — es una herramienta determinista de asistencia a la parametrización. | SHOULD |

### 15.8 Retención en la Fuente y Aportes

| RF | Descripción | Prioridad |
|---|---|---|
| RF-40 | **Retención en la fuente automática (Procedimiento 1, Art. 383 ET)**: Cálculo automático de retención en la fuente sobre ingresos laborales según el Procedimiento 1 del Estatuto Tributario (Art. 383). Pasos del cálculo: (1) Determinar ingreso laboral gravado del mes = total devengos - aportes obligatorios SS empleado - aportes voluntarios pensión (hasta 25% o 2.500 UVT/año) - AFC (hasta 25% o 2.500 UVT/año) - renta exenta 25% (hasta 240 UVT/mes); (2) Convertir a UVT (ingreso gravado / valor UVT vigente); (3) Aplicar tabla del Art. 383 ET con rangos escalonados; (4) Convertir resultado de UVT a pesos; (5) Redondear ROUND_CEILING al peso. La tabla del Art. 383 es parametrizable (RF-02 motor de conceptos) para actualizaciones por reforma tributaria. Soporte para deducciones adicionales: dependientes (hasta 10% sin exceder 32 UVT/mes), intereses de vivienda (hasta 100 UVT/mes), medicina prepagada (hasta 16 UVT/mes), aportes a educación (nuevas leyes). | MUST |
| RF-41 | **FSP escalonado desde tabla parametrizable**: Cálculo del Fondo de Solidaridad Pensional según tabla escalonada parametrizable. Tabla base 2026: 4-16 SMLMV = 1% solidaridad; 16-17 SMLMV = 1.2% adicional subsistencia; 17-18 SMLMV = 1.4%; 18-19 SMLMV = 1.6%; 19-20 SMLMV = 1.8%; >20 SMLMV = 2.0%. La tabla es parametrizable por vigencia (puede cambiar con nuevas leyes). El cálculo se aplica sobre el IBC de pensión. El FSP se descuenta del empleado (no es aporte del empleador). Se refleja como deducción en el desprendible y en la nómina electrónica DIAN. | MUST |
| RF-42 | **Tarifas ARL por clase de riesgo (tabla parametrizable)**: Cálculo del aporte a ARL según la clase de riesgo del cargo. Tabla base: Clase I = 0.522%, Clase II = 1.044%, Clase III = 2.436%, Clase IV = 4.350%, Clase V = 6.960%. La tarifa inicial es asignada por la ARL según la actividad económica de la empresa y el cargo. La tabla es parametrizable por empresa y vigencia (la ARL puede ajustar tarifas según siniestralidad). El aporte ARL es 100% a cargo del empleador. Se calcula sobre el IBC del empleado (con tope 25 SMLMV). Para encargos (M03): se usa la clase de riesgo del cargo encargado (no el titular). La clase de riesgo se hereda del cargo (RF-01.5) y se puede sobrescribir a nivel de vinculación individual si la ARL lo dictamina. | MUST |

### 15.9 Autorización de Nómina

| RF | Descripción | Prioridad |
|---|---|---|
| RF-43 | **Autorización de nómina (rol AUTORIZADOR, nuevo estado AUTORIZADA)**: Nuevo paso en el ciclo de vida del período de nómina entre EN_REVISION y CERRADO. Se crea el rol AUTORIZADOR (ordenador del gasto en entidades públicas o gerente en empresas privadas). Flujo: ABIERTO → EN_PRELIQUIDACION → ABIERTO → EN_REVISION (jefe nómina) → AUTORIZADA (autorizador) → CERRADO (jefe nómina con 2FA). El autorizador revisa el resumen ejecutivo (total devengos, total deducciones, neto, variación vs período anterior, comparativo presupuestal) y puede aprobar o devolver con observaciones. La devolución regresa el período a EN_REVISION. La autorización requiere 2FA del autorizador. El estado AUTORIZADA bloquea modificaciones — solo permite avanzar a CERRADO o devolver a EN_REVISION. Este paso es configurable por empresa: si la empresa no requiere autorizador, el flujo mantiene la transición directa EN_REVISION → CERRADO. Auditoría completa de la autorización con timestamp, usuario y observaciones. | MUST |

### 15.10 Retroactivos

| RF | Descripción | Prioridad |
|---|---|---|
| RF-44 | **Retroactivos vinculados a periodo de pago**: Gestión de pagos retroactivos originados por incrementos salariales, reclasificaciones de cargo, o correcciones normativas que aplican a períodos ya cerrados. Cada retroactivo se vincula al período de pago en que se liquida (período actual) y referencia los períodos de origen (períodos cerrados que se corrigen). El cálculo recorre cada período de origen, recalcula con los nuevos parámetros (nuevo salario, nueva tarifa, nuevo cargo), obtiene la diferencia contra lo ya pagado, y acumula las diferencias como conceptos de devengo o deducción adicional en el período actual. Los retroactivos generan: detalle por período de origen (mes a mes), concepto por concepto, diferencia positiva (a favor del empleado) o negativa (a favor de la entidad). La deducción de retroactivo negativo respeta la prelación legal y el límite de protección del SMLMV. Cada retroactivo tiene trazabilidad: acto administrativo o decreto que lo origina, períodos afectados, usuario que lo registra, aprobación del jefe de nómina. Impacto en nómina electrónica DIAN: genera nota de ajuste por cada período de origen corregido referenciando el CUNE original. | MUST |
