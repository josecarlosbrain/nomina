# Execution Plan — Sistema de Nómina Colombia MVP

## Detailed Analysis Summary

### Change Impact Assessment
| Área | Impacto |
|---|---|
| **User-facing changes** | Sí — Dashboard de cierre, portal empleado, formularios de novedades, reportes |
| **Structural changes** | Sí — Greenfield, monolito modular con bounded contexts nuevos |
| **Data model changes** | Sí — 12+ entidades nuevas, RLS, particionado, JSONB para flexibilidad |
| **API changes** | Sí — ~45 endpoints REST nuevos, OpenAPI 3.0 |
| **NFR impact** | Sí — Multi-tenant, AES-256, TLS 1.3, 2FA, performance < 5min para 10K, 99.5% uptime |

### Risk Assessment
| Aspecto | Nivel |
|---|---|
| **Risk Level** | **HIGH** — sistema financiero/legal regulado, multi-tenant SaaS, normatividad colombiana, datos sensibles |
| **Rollback Complexity** | Difficult — datos transaccionales con cumplimiento legal (PILA, DIAN, F220) |
| **Testing Complexity** | Complex — cálculos aritméticos exactos, casos límite, multi-tenant, normatividad |
| **Compliance Risk** | Critical — Ley 1581/2012 (habeas data), Ley 1527/2012 (libranzas), DIAN, PILA |

---

## Workflow Visualization

```mermaid
flowchart TD
    Start(["User Request"])

    subgraph INCEPTION["🔵 INCEPTION PHASE"]
        WD["Workspace Detection<br/><b>COMPLETED</b>"]
        RA["Requirements Analysis<br/><b>COMPLETED</b>"]
        US["User Stories<br/><b>COMPLETED</b>"]
        WP["Workflow Planning<br/><b>IN PROGRESS</b>"]
        AD["Application Design<br/><b>EXECUTE</b>"]
        UG["Units Generation<br/><b>EXECUTE</b>"]
    end

    subgraph CONSTRUCTION["🟢 CONSTRUCTION PHASE"]
        FD["Functional Design<br/><b>EXECUTE per unit</b>"]
        NFRA["NFR Requirements<br/><b>EXECUTE per unit</b>"]
        NFRD["NFR Design<br/><b>EXECUTE per unit</b>"]
        ID["Infrastructure Design<br/><b>EXECUTE per unit</b>"]
        CG["Code Generation<br/><b>EXECUTE per unit</b>"]
        BT["Build and Test<br/><b>EXECUTE</b>"]
    end

    subgraph OPERATIONS["🟡 OPERATIONS PHASE"]
        OPS["Operations<br/><b>PLACEHOLDER</b>"]
    end

    Start --> WD
    WD --> RA
    RA --> US
    US --> WP
    WP --> AD
    AD --> UG
    UG --> FD
    FD --> NFRA
    NFRA --> NFRD
    NFRD --> ID
    ID --> CG
    CG -.->|Next Unit| FD
    CG --> BT
    BT --> OPS
    BT --> End(["Complete"])

    style WD fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style RA fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style US fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style WP fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style AD fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style UG fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style FD fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style NFRA fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style NFRD fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style ID fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style CG fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style BT fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style OPS fill:#BDBDBD,stroke:#424242,stroke-width:2px,stroke-dasharray: 5 5,color:#000
    style INCEPTION fill:#BBDEFB,stroke:#1565C0,stroke-width:3px,color:#000
    style CONSTRUCTION fill:#C8E6C9,stroke:#2E7D32,stroke-width:3px,color:#000
    style OPERATIONS fill:#FFF59D,stroke:#F57F17,stroke-width:3px,color:#000
    style Start fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000
    style End fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000

    linkStyle default stroke:#333,stroke-width:2px
```

### Text Alternative (fallback)
```
INCEPTION PHASE
- Workspace Detection (COMPLETED)
- Requirements Analysis (COMPLETED)
- User Stories (COMPLETED)
- Workflow Planning (IN PROGRESS)
- Application Design (EXECUTE)
- Units Generation (EXECUTE)

CONSTRUCTION PHASE (per unit loop)
- Functional Design (EXECUTE per unit)
- NFR Requirements (EXECUTE per unit)
- NFR Design (EXECUTE per unit)
- Infrastructure Design (EXECUTE per unit)
- Code Generation (EXECUTE per unit)
- Build and Test (EXECUTE)

OPERATIONS PHASE
- Operations (PLACEHOLDER)
```

---

## Phases to Execute

### 🔵 INCEPTION PHASE

- [x] **Workspace Detection** — COMPLETED — Greenfield, PRD v8.0 cargado
- [x] **Requirements Analysis** — COMPLETED — Comprehensive depth, 13 preguntas + 7 mejoras estratégicas
- [x] **User Stories** — COMPLETED — 7 personas, 9 epics, 29 stories en formato BDD
- [x] **Workflow Planning** — IN PROGRESS
- [ ] **Application Design** — **EXECUTE**
  - **Rationale**: Sistema con muchos componentes nuevos (12 módulos MVP, 4 bounded contexts), métodos de servicio que necesitan diseño explícito, dependencias entre módulos a clarificar (ya en §8 requirements). Critical para evitar drift entre Builder y arquitectura objetivo.
- [ ] **Units Generation** — **EXECUTE**
  - **Rationale**: Sistema requiere descomposición en unidades de trabajo independientes para construcción paralela. La matriz de dependencias (§8) define los niveles 0-5 y los sprints S0-S5. Cada módulo M0X es un Unit candidato.

### 🟢 CONSTRUCTION PHASE (per-unit loop)

- [ ] **Functional Design** (per unit) — **EXECUTE**
  - **Rationale**: Lógica de negocio densa por módulo: motor de conceptos topológico, IBC mixto, prelación de descuentos, state machines, cálculo Decimal exacto. Cada Unit necesita su diseño funcional explícito antes de generar código.
- [ ] **NFR Requirements** (per unit) — **EXECUTE**
  - **Rationale**: NFRs específicos por módulo: M02 motor con < 5 min para 10K, M13 PILA < 2 min, M24 RLS sin overhead > 50ms, M22 portal P95 < 2s. Cada módulo tiene targets de rendimiento, seguridad y observabilidad propios.
- [ ] **NFR Design** (per unit) — **EXECUTE**
  - **Rationale**: Patrones específicos a incorporar por módulo: caché Redis para parámetros normativos, particionado para audit_log, RLS policies, estructuras inmutables, outbox pattern para eventos.
- [ ] **Infrastructure Design** (per unit) — **EXECUTE**
  - **Rationale**: AWS-specific mapping: RDS PostgreSQL con RLS, ECS Fargate, S3 con object lock, Secrets Manager, ElastiCache Redis, EventBridge. Cada Unit necesita mapeo a recursos AWS reales con Terraform.
- [ ] **Code Generation** (per unit) — **EXECUTE** (ALWAYS)
  - **Rationale**: Implementación TDD estricto, cobertura > 85%, quality gates por tipo de módulo según PRD §A.4.
- [ ] **Build and Test** — **EXECUTE** (ALWAYS)
  - **Rationale**: Build, tests unitarios, integración entre Units, performance (10K empleados), security (RLS aislamiento), compliance (DIAN XSD, PILA layout).

### 🟡 OPERATIONS PHASE

- [ ] **Operations** — **EXECUTE — Mínimo viable obligatorio para Ley 1581/2012**
  - **Rationale**: Aunque el stage está marcado como PLACEHOLDER en el framework AI-DLC, este sistema procesa datos personales de empleados y tiene obligaciones legales bajo la Ley 1581/2012 (habeas data colombiano), Resolución DIAN 000013/2021 y Ley 100/1993. NO se puede ir a producción sin un mínimo operacional definido.

  **Contenido mínimo Operations Phase (MVP)**:

  1. **Runbook de incidentes de seguridad y privacidad**
     - Procedimiento de notificación de brechas (Ley 1581/2012 — máximo 15 días hábiles a SIC)
     - Plan de respuesta a violación de aislamiento multi-tenant (rls_violation_attempts > 0)
     - Procedimiento de revocación de tokens comprometidos
     - Contactos de emergencia: DPO, oficial de seguridad, asesoría legal

  2. **Plan de backup y recuperación**
     - Backup automático PostgreSQL cada 6h con retención 30 días
     - Backup S3 con object lock para audit_log inmutable (retención mínima 5 años — exigencia DIAN)
     - RTO objetivo: < 4 horas
     - RPO objetivo: < 6 horas
     - Test de restauración trimestral documentado

  3. **Plan de monitoreo continuo**
     - Dashboard Grafana con KPIs de §12 requirements.md
     - Alertas PagerDuty configuradas (SECURITY-14)
     - Revisión semanal de alertas de seguridad
     - Auditoría mensual del audit_log

  4. **Plan de retención y eliminación de datos**
     - Datos de empleados activos: vigencia indefinida durante vinculación
     - Datos de empleados retirados: retención 10 años (obligación contable y prestacional)
     - Logs de auditoría: retención mínima 5 años (DIAN)
     - Procedimiento de eliminación bajo solicitud habeas data (Ley 1581/2012)

  5. **Procedimientos de despliegue**
     - Pipeline CI/CD con quality gates obligatorios
     - Procedimiento de rollback documentado (RDS snapshots, ECS task definition versioning)
     - Validación en staging efímero para cambios normativos
     - Aprobación dual para despliegues a producción

  6. **Documentación de cumplimiento legal**
     - Política de tratamiento de datos personales registrada en SIC
     - Aviso de privacidad para empleados
     - Procedimiento de atención a derechos ARCO (acceso, rectificación, cancelación, oposición)
     - Registro de actividades de tratamiento

  **Sin estos elementos mínimos, el sistema NO PUEDE ir a producción legalmente**, independientemente de que el stage esté marcado como placeholder en el framework AI-DLC.

---

## Unit Decomposition Strategy

Basado en la matriz de dependencias del requirements.md §8, los Units se construyen en sprints:

| Sprint | Units (paralelizables dentro del sprint) | Duración estimada |
|---|---|---|
| **S0** | Unit-M24 (Multi-tenant + RLS + Auth + Audit log) | 1-2 semanas |
| **S1** | Unit-M01 (Maestros) ‖ Unit-M02 (Motor conceptos) | 2-3 semanas |
| **S2** | Unit-M04 (Historia) ‖ Unit-M03 (Encargos) ‖ Unit-M05 (Tipos nómina) | 2 semanas |
| **S3** | Unit-M17 (Pre-nómina) ‖ Unit-M13 (PILA) → Unit-M07 (Sustitución, requiere M05 con tipo PENSIONADOS funcional desde S2) | 3-4 semanas |
| **S4** | Unit-M08 (Vacaciones) ‖ Unit-M09 (Incapacidades) ‖ **Unit-M22-min (Portal básico, paralelizable — solo necesita M17 cerrado, no M12)** | 3-4 semanas |
| **S5** | Unit-M12 (Liquidación definitiva, requiere M08+M09+M13) | 2-3 semanas |
| **Total MVP** | 12 Units | **16-20 semanas (TDD estricto)** |

**Nota S3**: M07 (Sustitución pensional) tiene prerequisito explícito sobre M05 — el tipo de nómina `PENSIONADOS` debe estar funcional con calendario propio, conceptos diferenciados (sin pensión, salud 4%, mesada 14, reajuste IPC/SMLMV) y al menos un empleado de prueba. Sin esto, los tests de integración de M07 no pueden validar la distribución de mesada. Por eso M07 inicia después de M05 dentro del mismo sprint, no en paralelo.

**Nota S4**: M22-min (Portal básico empleado) solo depende de M17 (períodos cerrados) y la generación de desprendibles, NO de M12 (liquidación definitiva). Por tanto puede paralelizarse con M08 y M09 en S4 en lugar de esperar a S5. Esto reduce la ruta crítica.

**Justificación duración 16-20 semanas (no 12-15)**: Bajo TDD estricto cada Unit requiere: (1) escribir tests antes del código, (2) implementación, (3) refactorización, (4) cobertura > 85%, (5) quality gates específicos, (6) revisión de seguridad. La estimación 12-15 semanas era optimista. La estimación realista para TDD estricto sobre 12 Units con dominio normativo colombiano denso es 16-20 semanas, considerando 1-3 semanas por Unit promedio + buffer para integración entre sprints.

## Module Update Strategy
- **Update Approach**: Sequential by sprint, parallel within sprint
- **Critical Path**: M24 → M01/M02 → M17 → **M13** → M12 (M13 PILA es prerequisito de M12 porque la liquidación definitiva debe incluir IBC correcto, novedad PILA RET y aportes proporcionales a días trabajados)
- **Coordination Points**: Shared API contracts (§9), domain events (§10), state machines (§11)
- **Testing Checkpoints**: Per-unit (TDD) + per-sprint integration + per-MVP end-to-end

## Estimated Timeline

### Cálculo de stage executions

| Phase | Cálculo | Total |
|---|---|---|
| INCEPTION | Workspace Detection (1) + Requirements Analysis (1) + User Stories (1) + Workflow Planning (1) + Application Design (1) + Units Generation (1) | **6** |
| CONSTRUCTION per-unit loop | (Functional Design + NFR Requirements + NFR Design + Infrastructure Design + Code Generation) × 12 Units = 5 × 12 | **60** |
| CONSTRUCTION final | Build and Test (1) | **1** |
| OPERATIONS | Operations placeholder (1) | **1** |
| **TOTAL** | | **68 stage executions** |

### Duración estimada
- **Duración MVP completo**: **16-20 semanas** (TDD estricto, dominio normativo denso, 12 módulos)
- **Distribución**: INCEPTION ~2 semanas + CONSTRUCTION ~14-18 semanas (12 Units en 5-6 sprints) + Build & Test final ~1-2 semanas

## Success Criteria

### Primary Goal
Sistema MVP capaz de procesar el ciclo mensual completo de nómina (preliquidación → cierre → PILA → desprendibles) para múltiples empresas (multi-tenant) cumpliendo la normatividad colombiana.

### Key Deliverables
1. **Backend**: 12 módulos en monolito modular (FastAPI + SQLAlchemy + PostgreSQL + Redis + Celery)
2. **Frontend**: Dashboard de cierre + portal básico de empleado (Next.js 14)
3. **Infraestructura**: Terraform AWS (RDS, ECS, S3, Secrets Manager, ElastiCache)
4. **Tests**: Cobertura > 85%, 30+ test cases críticos del §13, tests de aislamiento multi-tenant
5. **Documentación**: OpenAPI 3.0, runbooks de operación, guía de parametrización

### Quality Gates (per Unit)
1. Tests TDD ejecutados antes del código
2. mypy strict sin errores
3. Cobertura > 85%
4. Quality gates específicos por tipo de módulo (PRD §A.4)
5. Security compliance: 15 reglas SECURITY enforced
6. Aislamiento multi-tenant verificado (test de RLS violation)
7. Aritmética exacta verificada (Decimal, ROUND_CEILING, sin float)

### Compliance Gates (MVP)
- Normatividad colombiana: CST, Decreto 1042/1978, Ley 100/1993, Ley 1527/2012, Ley 1098/2006
- Habeas data: Ley 1581/2012
- PILA: layout válido para operadores de información
- Auditoría: trazabilidad completa de operaciones críticas

### Security Compliance Summary (Workflow Planning Stage)

| SECURITY Rule | Status | Rationale |
|---|---|---|
| SECURITY-01 (Encryption) | N/A in this stage | Will be enforced in Infrastructure Design and Code Generation |
| SECURITY-02 (Access logs) | N/A in this stage | Will be enforced in Infrastructure Design |
| SECURITY-03 (App logs) | Compliant | Logging requirements documented in requirements.md §3.4, §12 |
| SECURITY-04 (HTTP headers) | N/A in this stage | Will be enforced in Code Generation |
| SECURITY-05 (Input validation) | Compliant | Pydantic validation documented as constraint |
| SECURITY-06 (Least privilege) | Compliant | RBAC roles defined in requirements.md §3.7 |
| SECURITY-07 (Network) | N/A in this stage | Will be enforced in Infrastructure Design |
| SECURITY-08 (App access control) | Compliant | RLS, JWT, 2FA documented in requirements.md and stories |
| SECURITY-09 (Hardening) | N/A in this stage | Will be enforced in Code Generation and Infrastructure Design |
| SECURITY-10 (Supply chain) | Compliant | Stack pinned versions in requirements.md §5.2 |
| SECURITY-11 (Secure design) | Compliant | Bounded contexts, defense in depth, rate limiting (US-014 5s window) |
| SECURITY-12 (Auth/credentials) | Compliant | JWT RS256, 2FA TOTP, password policy documented |
| SECURITY-13 (Data integrity) | Compliant | Audit log inmutable, hash_nomina, RLS, append-only history |
| SECURITY-14 (Alerting) | Compliant | KPIs and alerts defined in requirements.md §12.3 |
| SECURITY-15 (Exception handling) | N/A in this stage | Will be enforced in Code Generation |

**Result**: 0 blocking security findings. All applicable rules are compliant or will be enforced in subsequent stages.
