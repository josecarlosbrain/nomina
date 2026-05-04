# Plan de Regeneración Completa — 13 Units con TDD Estricto

**Fecha**: 2026-04-07
**Decisión del usuario**: regenerar los 13 units desde cero, TDD estricto, aprobación unit por unit.
**Código anterior**: movido a `nomina-backend-v0-deprecated/` (S0/S1 en `s0-s1/`, S2 en raíz).

## Principios

1. **Docs = fuente de verdad única.** Ningún código nuevo puede copiar del deprecated; solo leer docs en `aidlc-docs/` y deprecated como referencia de lectura cuando un patrón ya validado sirva.
2. **TDD estricto por unit**: (a) leer docs del unit → (b) escribir tests rojos que codifiquen requisitos + reglas de negocio + bugs del audit → (c) implementar hasta verde → (d) refactor → (e) aprobación del usuario antes del siguiente unit.
3. **Decisiones legales de Fase 1 son obligatorias** en cada unit donde apliquen (ver `audit-consolidado.md` sección "Decisiones Legales").
4. **CRIT-01/02/03 nacen resueltos.** M24 incluye RLS runtime en middleware; M02 incluye tope IBC 25×SMLMV + sentinel; `safe_divide` usa Decimal exacto + `ROUND_CEILING` único al persistir.
5. **Ningún unit se marca completo sin**: tests verdes, cobertura ≥85% de reglas documentadas, logs de audit verificables, migration Alembic reversible.

## Orden topológico (respeta dependencias)

| # | Unit | Sprint | Depende de | Decisiones legales aplicables |
|---|------|--------|-----------|-------------------------------|
| 1 | M24 — Core (auth/tenant/audit/RLS) | S0 | — | LEGAL-07, LEGAL-12 |
| 2 | M01 — Maestros | S1 | M24 | LEGAL-04, LEGAL-05, LEGAL-07 |
| 3 | M02 — Motor de Conceptos | S1 ‖ M01 | M24, M01 | LEGAL-01, LEGAL-02, LEGAL-03, LEGAL-08 |
| 4 | M04 — Historia Laboral | S2 | M01 | — (fix bug bloque-más-largo) |
| 5 | M03 — Encargos | S2 ‖ M04 | M01 | — (fix in dubio pro operario) |
| 6 | M05 — Tipos de Nómina | S2 ‖ M03/M04 | M01, M02 | LEGAL-09, LEGAL-10, LEGAL-11 |
| 7 | M17 — Período y Pre-nómina | S3 | M01, M02, M05 | LEGAL-01 (sentinel period-level) |
| 8 | M13 — Seguridad Social y PILA | S3 ‖ M17 | M01, M02, M04, M05 | LEGAL-01, LEGAL-02, LEGAL-08, LEGAL-09 |
| 9 | M07 — Sustitución Pensional | S3 | M01, M05 | LEGAL-09, LEGAL-10 |
| 10 | M08 — Vacaciones | S4 | M02, M04, M17 | — |
| 11 | M09 — Incapacidades y Licencias | S4 ‖ M08 | M02, M04, M13, M17 | — |
| 12 | M22-min — Portal Empleado | S4 ‖ M08/M09 | M17 | LEGAL-07 (audit POST_RETIREMENT_ACCESS) |
| 13 | M12 — Liquidación Definitiva + XML DIAN | S5 | M08, M09, M13, M17 | LEGAL-06 (embargos si aplica), LEGAL-12 |

**Nota**: M-EMB (embargos judiciales) queda como backlog fuera de los 13 canónicos; se decidirá en qué unit aterrizarlo durante M02/M17.

## Flujo TDD por unit

Para cada unit N, en este orden exacto dentro de una o varias sesiones:

1. **Lectura** (sin escribir código):
   - `aidlc-docs/inception/application-design/` — componentes, métodos, services del unit.
   - `aidlc-docs/construction/unit-mXX/` si existe; si no, generar el dossier del unit (functional-design, nfr-requirements, nfr-design, infrastructure-design) siguiendo el workflow AI-DLC **antes** de escribir un test.
   - `aidlc-docs/audit-consolidado.md` — bugs y decisiones legales del unit.
2. **Red**: escribir tests que fallen — unitarios + integración mínimos. Incluir regresiones para cada bug documentado del audit.
3. **Green**: implementar hasta que todos los tests pasen. Sin atajos; sin mocks que oculten lógica.
4. **Refactor**: limpiar, asegurar ≥85% cobertura sobre reglas de negocio documentadas.
5. **Migration Alembic** reversible + seed mínimo.
6. **Revisión**: generar reporte corto por unit en `aidlc-docs/construction/unit-mXX/code-report.md` con lista de archivos, tests y cobertura.
7. **Aprobación del usuario** antes de pasar al siguiente unit.

## Estructura de proyecto (greenfield limpio)

```
nomina-backend/
├── pyproject.toml
├── alembic.ini
├── alembic/versions/
├── src/nomina/
│   ├── core/{auth,tenant,audit,llm}/      # M24
│   ├── modules/m01_maestros/              # M01
│   ├── modules/m02_conceptos/             # M02
│   ├── ... (un paquete por unit)
│   ├── shared/{database,decimal_arithmetic,errors}.py
│   └── api/v1/                            # routers por unit
└── tests/{unit,integration,e2e}/
```

## Estado inicial (checkpoint 0)

- [x] `nomina-backend/` vacío (listo para regenerar).
- [x] `nomina-backend-v0-deprecated/` contiene histórico.
- [x] `audit-consolidado.md` con las 12 decisiones legales aprobadas.
- [ ] Unit M24 — pendiente iniciar.

## Estado por unit

| # | Unit | Docs | Tests rojos | Impl. verde | Migration | Cobertura | Aprobado |
|---|------|------|-------------|-------------|-----------|-----------|----------|
| 1 | M24 | ✅ existe | ⬜ | ⬜ | ⬜ | — | ⬜ |
| 2 | M01 | ✅ existe | ⬜ | ⬜ | ⬜ | — | ⬜ |
| 3 | M02 | ✅ existe | ⬜ | ⬜ | ⬜ | — | ⬜ |
| 4 | M04 | ⬜ generar | ⬜ | ⬜ | ⬜ | — | ⬜ |
| 5 | M03 | ⬜ generar | ⬜ | ⬜ | ⬜ | — | ⬜ |
| 6 | M05 | ⬜ generar | ⬜ | ⬜ | ⬜ | — | ⬜ |
| 7 | M17 | ⬜ generar | ⬜ | ⬜ | ⬜ | — | ⬜ |
| 8 | M13 | ⬜ generar | ⬜ | ⬜ | ⬜ | — | ⬜ |
| 9 | M07 | ⬜ generar | ⬜ | ⬜ | ⬜ | — | ⬜ |
| 10 | M08 | ⬜ generar | ⬜ | ⬜ | ⬜ | — | ⬜ |
| 11 | M09 | ⬜ generar | ⬜ | ⬜ | ⬜ | — | ⬜ |
| 12 | M22-min | ⬜ generar | ⬜ | ⬜ | ⬜ | — | ⬜ |
| 13 | M12 | ⬜ generar | ⬜ | ⬜ | ⬜ | — | ⬜ |

## Próximo paso

Arrancar **Unit M24** leyendo su dossier de docs, redactando tests rojos (incluyendo regresión CRIT-01 RLS runtime + LEGAL-07 + LEGAL-12) y pidiendo aprobación antes de implementar.
