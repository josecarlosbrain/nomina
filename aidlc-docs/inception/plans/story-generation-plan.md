# Story Generation Plan — Sistema de Nómina Colombia

## Plan Overview
Generar user stories para el MVP (Fases 0-3 + Portal básico empleado) organizadas por bounded context y persona.

## Story Generation Steps

- [x] Step 1: Define personas based on PRD §5.7 roles + user answers — 7 personas created
- [x] Step 2: Generate Epic structure by user journey (8 journeys)
- [x] Step 3: Generate stories for Payroll Core (M24, M01, M02) — US-001 to US-006
- [x] Step 4: Generate stories for Motor Core (M04, M03, M05) — US-008, US-010, US-028
- [x] Step 5: Generate stories for Period Lifecycle (M17, M07) — US-011 to US-014, US-017, US-018, US-019, US-024
- [x] Step 6: Generate stories for Calculation Engine (M13, M08, M09, M12) — US-007, US-008, US-009, US-015, US-020, US-021
- [x] Step 7: Generate stories for Employee Portal (M22 parcial) — US-016, US-022, US-023
- [x] Step 8: Generate cross-cutting stories (security, audit, multi-tenant) — US-025, US-026
- [x] Step 9: Map personas to stories — mapping table in stories.md
- [x] Step 10: Validate INVEST criteria and acceptance criteria coverage — all 28 stories have BDD criteria

---

## Planning Questions

Please answer the following questions to guide story generation.

## Question 1
¿Cuál es el enfoque preferido para organizar las user stories?

A) Domain-Based — Stories agrupadas por bounded context (Payroll Core, Calculation Engine, Period Lifecycle, etc.)
B) Persona-Based — Stories agrupadas por rol de usuario (Jefe de nómina, Auxiliar, Administrador, etc.)
C) User Journey-Based — Stories siguiendo el flujo del ciclo mensual de nómina (apertura → novedades → preliquidación → cierre)
D) Epic-Based — Epics por módulo del PRD (M01, M02, M17, etc.) con sub-stories
X) Other (please describe after [Answer]: tag below)

[C]:

## Question 2
¿Qué nivel de granularidad desea para las stories?

A) Coarse-grained — Epics grandes con pocos stories por módulo (1-3 stories por módulo, cada story puede tardar varios días)
B) Medium-grained — Stories por funcionalidad principal de cada módulo (3-8 stories por módulo, cada story ~1-2 días)
C) Fine-grained — Stories por cada RF individual del PRD (~195 stories, cada story < 1 día)
X) Other (please describe after [Answer]: tag below)

[B]:

## Question 3
¿El formato de acceptance criteria debe ser Given/When/Then (BDD) o checklist simple?

A) Given/When/Then (BDD) — Para todos los stories, ideal para TDD estricto
B) Checklist — Lista de verificación simple por cada story
C) Mixto — BDD para stories de cálculo y negocio, checklist para stories de CRUD/UI
X) Other (please describe after [Answer]: tag below)

[A]:

## Question 4
¿Cuál es la persona más importante para el MVP? (Esto determinará la priorización de stories)

A) Jefe de nómina — El usuario que cierra el período y aprueba liquidaciones
B) Auxiliar de nómina — El usuario que ingresa novedades y hace el trabajo operativo diario
C) Administrador del sistema — El que parametriza entidades, cargos, conceptos y configura el sistema
D) Ambos A y B son igualmente prioritarios — Los operadores de nómina son el core
X) Other (please describe after [Answer]: tag below)

[A]:

## Question 5
¿Las stories deben incluir criterios de rendimiento específicos (e.g., "la preliquidación de 10.000 empleados completa en < 5 min")?

A) Sí — Incluir criterios de rendimiento en las stories de operaciones batch
B) No — Los RNFs de rendimiento se gestionan por separado, no en las stories
C) Solo en stories críticas (preliquidación, cierre, generación PILA)
X) Other (please describe after [Answer]: tag below)

[C]:
