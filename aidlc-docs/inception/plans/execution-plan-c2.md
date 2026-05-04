# Execution Plan — Ciclo 2: Gestion Humana

## Detailed Analysis Summary

### Transformation Scope
- **Transformation Type**: Feature extension — 14 sub-modulos nuevos sobre sistema brownfield existente (30+ modulos)
- **Primary Changes**: Nuevos dominios de gestion humana (hoja de vida, evaluacion, manuales, seleccion, situaciones admin, expediente digital, dotacion, calendario, sedes, organigrama, planta de cargos, integraciones, reportes)
- **Related Components**: M01 (Maestros — campos nuevos: sede, dependencia, clasificacion), M03 (Encargos — extension para situaciones admin), M08 (Vacaciones — link desde situaciones), M31 (Centros de costo — link desde sedes/dependencias), M32 (Novedades — integracion calendario festivos)

### Change Impact Assessment
- **User-facing changes**: Si — nuevas interfaces completas para gestion de TH, evaluacion, manuales, organigrama interactivo
- **Structural changes**: Si — 14 sub-modulos nuevos con domain/application/infrastructure/api layers
- **Data model changes**: Si — ~20 tablas nuevas, campos nuevos en tablas existentes (cargo, vinculacion)
- **API changes**: Si — ~40+ endpoints nuevos bajo /api/v1/*
- **NFR impact**: Si — almacenamiento S3 para expediente digital, PII en hojas de vida, nuevas migraciones Alembic

### Component Relationships
```
Modulos Nuevos                    Modulos Existentes
+------------------+              +------------------+
| F4.1 Hoja Vida   |----extend--->| M01 Maestros     |
| F4.3 Sit. Admin  |----extend--->| M03 Encargos     |
| F4.3 Sit. Admin  |-----link---->| M08 Vacaciones   |
| F4.5 Expediente  |-----uses---->| AWS S3           |
| F1.1 Calendario  |----integr--->| M32 Novedades    |
| F1.1 Calendario  |----integr--->| M08 Vacaciones   |
| F1.2 Sedes       |-----link---->| M31 Centros Costo|
| F2.1 Organigrama |-----link---->| M31 Centros Costo|
| F2.1 Organigrama |----extend--->| M01 Cargo        |
| F6.3 Requisitos  |---cross-ref->| F4.1 Hoja Vida   |
| F5.4 Competencias|---cross-ref->| F6.2 Comp. Cargo |
+------------------+              +------------------+
```

### Risk Assessment
- **Risk Level**: Medium — multiples modulos nuevos pero sobre arquitectura probada
- **Rollback Complexity**: Easy — modulos aditivos, no modifican logica existente significativamente
- **Testing Complexity**: Moderate — integracion con modulos existentes requiere tests de regresion

---

## Workflow Visualization

```mermaid
flowchart TD
    Start(["User Request: Gestion Humana"])
    
    subgraph INCEPTION["INCEPTION PHASE"]
        WD["Workspace Detection<br/><b>COMPLETED</b>"]
        RA["Requirements Analysis<br/><b>COMPLETED</b>"]
        US["User Stories<br/><b>COMPLETED</b>"]
        WP["Workflow Planning<br/><b>IN PROGRESS</b>"]
        AD["Application Design<br/><b>EXECUTE</b>"]
        UG["Units Generation<br/><b>EXECUTE</b>"]
    end
    
    subgraph CONSTRUCTION["CONSTRUCTION PHASE"]
        FD["Functional Design<br/><b>EXECUTE per-unit</b>"]
        NFRA["NFR Requirements<br/><b>EXECUTE per-unit</b>"]
        NFRD["NFR Design<br/><b>EXECUTE per-unit</b>"]
        ID["Infrastructure Design<br/><b>EXECUTE per-unit</b>"]
        CG["Code Generation<br/><b>EXECUTE per-unit</b>"]
        BT["Build and Test<br/><b>EXECUTE</b>"]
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
    style INCEPTION fill:#BBDEFB,stroke:#1565C0,stroke-width:3px,color:#000
    style CONSTRUCTION fill:#C8E6C9,stroke:#2E7D32,stroke-width:3px,color:#000
    style Start fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000
    style End fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000
    linkStyle default stroke:#333,stroke-width:2px
```

### Text Alternative
```
INCEPTION PHASE:
  1. Workspace Detection         — COMPLETED
  2. Requirements Analysis       — COMPLETED (13 Q&A, ~100 RFs)
  3. User Stories                 — COMPLETED (76 stories, 14 epics)
  4. Workflow Planning            — IN PROGRESS
  5. Application Design           — EXECUTE (new components + services)
  6. Units Generation             — EXECUTE (decompose into sprints)

CONSTRUCTION PHASE (per unit):
  7. Functional Design            — EXECUTE (domain entities, business rules)
  8. NFR Requirements             — EXECUTE (S3, PII, security)
  9. NFR Design                   — EXECUTE (NFR patterns)
  10. Infrastructure Design       — EXECUTE (migrations, S3 config)
  11. Code Generation             — EXECUTE (always)
  12. Build and Test              — EXECUTE (always)
```

---

## Phases to Execute

### INCEPTION PHASE
- [x] Workspace Detection — COMPLETED
- [x] Requirements Analysis — COMPLETED
- [x] User Stories — COMPLETED
- [x] Workflow Planning — IN PROGRESS
- [ ] Application Design — EXECUTE
  - **Rationale**: 14 sub-modulos nuevos requieren identificacion de componentes, servicios, dependencias. Nuevos domain entities, repositories, services, API routers.
- [ ] Units Generation — EXECUTE
  - **Rationale**: 76 stories en 14 epics requieren descomposicion en unidades de trabajo ordenadas por dependencias. Grupos 1-2-3 con sprints internos.

### CONSTRUCTION PHASE (per-unit)
- [ ] Functional Design — EXECUTE
  - **Rationale**: Cada unidad tiene nuevas entidades de dominio, business rules, y logica compleja (state machines en situaciones admin, calculo ponderado en evaluaciones, equivalencias en requisitos).
- [ ] NFR Requirements — EXECUTE
  - **Rationale**: S3 para almacenamiento de archivos (expediente digital), PII en hojas de vida, nuevas tablas con RLS, reportes PDF.
- [ ] NFR Design — EXECUTE
  - **Rationale**: Patrones NFR para S3 integration, upload seguro, URLs pre-firmadas, logging de acceso a PII.
- [ ] Infrastructure Design — EXECUTE
  - **Rationale**: ~20 tablas nuevas, migraciones Alembic, configuracion S3 bucket, campos nuevos en tablas existentes.
- [ ] Code Generation — EXECUTE (ALWAYS)
  - **Rationale**: Implementacion de codigo para cada unidad.
- [ ] Build and Test — EXECUTE (ALWAYS)
  - **Rationale**: TDD estricto, unit tests + E2E Playwright.

### OPERATIONS PHASE
- [ ] Operations — PLACEHOLDER

---

## Module Update Strategy

### Update Approach: Grouped Sequential
Los modulos se implementan en 3 grupos, con sprints dentro de cada grupo:

```
GRUPO 1 — Gestion Humana (prioridad usuario):
  Sprint G1-S1: F4.1 Hoja Vida + F4.5 Expediente (comparten S3, base persona)
  Sprint G1-S2: F4.3 Situaciones Admin (extension M03 + impacto nomina)
  Sprint G1-S3: F4.2 Seleccion + F4.6 Dotacion (flujos independientes)
  Sprint G1-S4: F5 Evaluacion Desempeno (complejo, depende competencias)
  Sprint G1-S5: F6 Manuales Funciones (cross-ref con F4.1 y F5)

GRUPO 2 — Fundamentos:
  Sprint G2-S1: F1.1 Calendario + F1.2 Sedes + F1.3 Datos Institucionales
  Sprint G2-S2: F2 Organigrama (depende de sedes y centros de costo)
  Sprint G2-S3: F3 Planta de Cargos (depende de organigrama)

GRUPO 3 — Avanzados:
  Sprint G3-S1: F7 Integraciones (SIGEP, DAFP, workflow, notificaciones)
  Sprint G3-S2: F8 Reportes y BI
```

### Critical Path
1. F4.1 Hoja Vida (base para validacion F6.3)
2. F4.5 Expediente (S3 infrastructure compartida)
3. F4.3 Situaciones Admin (depende de M03 extension)
4. F6 Manuales (depende de F4.1 para cross-ref requisitos)
5. F5 Evaluacion (depende de F6 para competencias por cargo)

### Coordination Points
- **S3 Infrastructure**: Compartida entre F4.1 (fotos, diplomas), F4.5 (expediente), F4.6 (constancias dotacion), F5 (evidencias evaluacion)
- **Catalogo Competencias**: Compartido entre F5 (evaluacion) y F6 (manuales)
- **Extension M01**: Campos nuevos (sede_id, dependencia_id, clasificacion) se agregan en G2
- **Extension M03**: Situaciones admin se extiende en G1-S2

---

## Success Criteria
- **Primary Goal**: Sistema integral de gestion de talento humano integrado con nomina existente
- **Key Deliverables**: 14 sub-modulos funcionales con API, frontend y tests
- **Quality Gates**:
  - Todos los unit tests pasando
  - E2E tests para flujos criticos (evaluacion, seleccion, situaciones admin)
  - RLS enforced en todas las tablas nuevas
  - Security baseline compliance (SECURITY-01 a SECURITY-15)
  - PDF reports generados correctamente
  - S3 integration funcional con URLs pre-firmadas

## Extension Compliance
| Extension | Status | Rationale |
|---|---|---|
| Security Baseline | Enabled | Datos PII de empleados requieren seguridad completa |
