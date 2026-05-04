# Unit of Work Dependency Matrix

## Direct Dependencies

| Unit | Depends on | Build order constraint |
|---|---|---|
| Unit-M24 | — | Must be first |
| Unit-M01 | Unit-M24 | After M24 |
| Unit-M02 | Unit-M24, Unit-M01 (lee AB) | After M01 |
| Unit-M04 | Unit-M01 | After M01 |
| Unit-M03 | Unit-M01 | After M01 |
| Unit-M05 | Unit-M01, Unit-M02 | After M01, M02 |
| Unit-M17 | Unit-M01, Unit-M02, Unit-M05 | After M05 |
| Unit-M13 | Unit-M01, Unit-M02, Unit-M04, Unit-M05 | After M05 |
| Unit-M07 | Unit-M01, Unit-M05 (PENSIONADOS funcional) | After M05 with PENSIONADOS type complete |
| Unit-M08 | Unit-M02, Unit-M04, Unit-M17 | After M17 |
| Unit-M09 | Unit-M02, Unit-M04, Unit-M13, Unit-M17 | After M13 + M17 |
| Unit-M22-min | Unit-M17 (solo necesita períodos cerrados) | After M17 |
| Unit-M12 | Unit-M08, Unit-M09, Unit-M13, Unit-M17 | After M08, M09, M13 |

## Dependency Graph (Mermaid)

```mermaid
graph TD
    M24[Unit-M24<br/>Multi-tenant Core]
    M01[Unit-M01<br/>Maestros]
    M02[Unit-M02<br/>Motor Conceptos]
    M04[Unit-M04<br/>Historia Laboral]
    M03[Unit-M03<br/>Encargos]
    M05[Unit-M05<br/>Tipos Nómina]
    M17[Unit-M17<br/>Período/Prenómina]
    M13[Unit-M13<br/>SS/PILA]
    M07[Unit-M07<br/>Sustitución Pensional]
    M08[Unit-M08<br/>Vacaciones]
    M09[Unit-M09<br/>Incapacidades]
    M22[Unit-M22-min<br/>Portal/Dashboard]
    M12[Unit-M12<br/>Liquidación Definitiva]

    M24 --> M01
    M24 --> M02
    M01 --> M02
    M01 --> M04
    M01 --> M03
    M01 --> M05
    M02 --> M05
    M02 --> M17
    M02 --> M13
    M02 --> M08
    M02 --> M09
    M04 --> M13
    M04 --> M08
    M04 --> M09
    M05 --> M17
    M05 --> M13
    M05 --> M07
    M17 --> M08
    M17 --> M09
    M17 --> M22
    M17 --> M12
    M13 --> M09
    M13 --> M12
    M08 --> M12
    M09 --> M12

    style M24 fill:#4CAF50,stroke:#1B5E20,color:#fff
    style M12 fill:#FFA726,stroke:#E65100,color:#000
    style M07 fill:#FFA726,stroke:#E65100,color:#000
```

### Text Alternative
```
M24 (root) → M01 → {M02, M04, M03, M05}
M02 → {M05, M17, M13, M08, M09}
M04 → {M13, M08, M09}
M05 → {M17, M13, M07}
M17 → {M08, M09, M22-min, M12}
M13 → {M09, M12}
M08 → M12
M09 → M12
```

## Critical Path

**Longest dependency chain (defines minimum project duration)**:
```
M24 → M01 → M02 → M05 → M17 → M13 → M09 → M12
8 units sequential = ~12-14 weeks minimum
```

Other units (M03, M04, M07, M08, M22-min) execute in parallel within their sprint.

## Sprint Allocation Verification

| Sprint | Units | All dependencies satisfied? |
|---|---|---|
| S0 | M24 | Yes (no deps) |
| S1 | M01, M02 | Yes (only M24 needed) |
| S2 | M04, M03, M05 | Yes (M01, M02 done in S1) |
| S3 | M17, M13, M07 | Yes (M01, M02, M04, M05 done) |
| S4 | M08, M09, M22-min | Yes (M02, M04, M13, M17 done) |
| S5 | M12 | Yes (M08, M09, M13, M17 done) |

## Communication Patterns Between Units

### Synchronous (function calls within monolith)
- M02 → M01: Lee AB del cargo, datos del empleado
- M17 → M02: Invoca CalculationEngine para preliquidar
- M13 → M02 + M04: Lee conceptos calculados + tiempo trabajado
- M12 → M08 + M09 + M13: Consolida datos para liquidación
- M22-min → M17: Lee snapshot del período cerrado

### Asynchronous (events via Redis Pub/Sub)
- M17 → M22-min: `periodo.cerrado` → genera desprendibles
- M17 → M13: `periodo.cerrado` → genera PILA
- M01 → M04: `vinculacion.creada` → actualiza historia
- M01 → M12 + M13: `vinculacion.retirada` → inicia liquidación + novedad RET
- M09 → M08: `incapacidad.registrada` → interrumpe vacaciones
- M09 → M13: `incapacidad.registrada` → recalcula IBC mixto
- M17 → M02: `novedad.registrada` → invalida snapshot
- All units → M24-Audit: write audit_log entries (transversal)

## Verification: No Circular Dependencies

Verified by topological sort. The dependency graph is a DAG (Directed Acyclic Graph). No cycles detected.

## Independent vs Dependent Units

**Independent for development (can start as soon as previous sprint completes)**:
- M24 (no deps)
- M01, M02 (only M24)
- M04, M03 (only M01)

**Highly coupled (depend on multiple units)**:
- M12 (depends on 4 units: M08, M09, M13, M17) — bottleneck for MVP completion
- M17 (depends on M01+M02+M05) — central in critical path
- M13 (depends on M01+M02+M04+M05) — central in critical path
- M09 (depends on 4 units: M02+M04+M13+M17)
