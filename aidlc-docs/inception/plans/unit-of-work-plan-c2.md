# Unit of Work Plan — Ciclo 2: Gestion Humana

## Plan Overview
Descomponer los 16 componentes nuevos en unidades de trabajo siguiendo el patron monolito modular del Ciclo 1. Cada unit es un modulo Python con domain/application/infrastructure/api layers.

## Questions

### Question 1
La agrupacion de sprints fue aprobada en Workflow Planning. Para las unidades de trabajo, se mantiene el mismo mapeo 1:1 (un sprint = una unidad)?

A) Si, cada sprint del execution plan es una unidad de trabajo (10 unidades)
B) Agrupar mas — cada grupo es una unidad (3 unidades: G1-TalentoHumano, G2-Fundamentos, G3-Avanzados)
C) Desagrupar mas — cada componente es una unidad independiente (16 unidades)
X) Other (please describe after [Answer]: tag below)

[A]: 

---

### Question 2
La estructura de directorios para los nuevos modulos — donde ubicarlos en el arbol existente?

A) Bajo `src/nomina/modules/` con prefijo de fase: `f41_hoja_vida/`, `f42_seleccion/`, `f43_situaciones/`, etc.
B) Bajo `src/nomina/modules/` agrupados por BC: `talento_humano/hoja_vida/`, `talento_humano/seleccion/`, etc.
C) Directamente bajo `src/nomina/modules/` con nombres descriptivos sin prefijo: `hoja_vida/`, `seleccion/`, `evaluacion/`, etc.
X) Other (please describe after [Answer]: tag below)

[b]: 

---

## Execution Plan

### Part 1 — Planning
- [x] Step 1: Plan created
- [x] Step 2: Questions answered (Q1=A 10 units, Q2=B grouped by BC)
- [x] Step 3: Answers analyzed — no ambiguities
- [x] Step 4: Plan approved ("continua")

### Part 2 — Generation
- [x] Step 5: Generate unit-of-work-c2.md — 10 units, code org by BC
- [x] Step 6: Generate unit-of-work-dependency-c2.md — dependency matrix + execution order
- [x] Step 7: Generate unit-of-work-story-map-c2.md — all 76 stories mapped
- [x] Step 8: Validate all stories assigned — 76/76 confirmed
- [ ] Step 9: Review and approval — AWAITING USER
