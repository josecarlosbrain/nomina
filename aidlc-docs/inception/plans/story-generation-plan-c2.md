# Story Generation Plan — Cycle 2: Gestion Humana

## Plan Overview
Generar user stories para los modulos de gestion humana (Fases 4-6 prioridad, luego F1-F3, luego F7-F8), reutilizando personas existentes del Ciclo 1 y creando nuevas personas especificas para gestion humana.

---

## Questions

### Question 1
Para los modulos de gestion humana se necesitan nuevas personas. Ademas de las 7 personas existentes (Gloria-Jefe Nomina, Carlos-Auxiliar, Fernando-Admin, Diana-Auditora, Roberto-Directivo, Ana Lucia-Empleada, Super-Admin), que personas adicionales se requieren?

A) Agregar solo P8-Jefe de Talento Humano (gestiona hoja de vida, seleccion, situaciones, dotacion, evaluacion)
B) Agregar P8-Jefe de Talento Humano + P9-Evaluador de Desempeno (jefe directo que evalua su equipo, diferente de P5 Roberto que solo ve costos)
C) Agregar P8-Jefe de Talento Humano + P9-Evaluador + P10-Postulante Externo (proceso de seleccion)
D) Usar solo las personas existentes — P5 Roberto actua como evaluador, P3 Fernando gestiona talento humano
X) Other (please describe after [Answer]: tag below)

[A]: 

---

### Question 2
Que formato de stories se prefiere para este ciclo?

A) BDD (Given/When/Then) — igual que Ciclo 1
B) Formato clasico (As a... I want... So that...) con acceptance criteria en lista
C) Hibrido: formato clasico para el story statement + BDD para acceptance criteria
X) Other (please describe after [Answer]: tag below)

[b: 

---

### Question 3
Como organizar las stories — por epics correspondientes a cada fase/modulo funcional?

A) Un epic por fase: E-F4 Talento Humano, E-F5 Evaluacion, E-F6 Manuales, E-F1 Fundamentos, E-F2 Organigrama, E-F3 Planta, E-F7 Integraciones, E-F8 Reportes
B) Un epic por sub-modulo funcional: E-HojaVida, E-Seleccion, E-SituacionesAdmin, E-Expediente, E-Dotacion, E-EvalDesempeno, E-Manuales, etc.
C) Epics por journey de usuario: E-GestionEmpleado, E-CicloEvaluacion, E-ProcesoSeleccion, E-ConsultaReportes
X) Other (please describe after [Answer]: tag below)

[b]: 

---

### Question 4
Nivel de granularidad de las stories — cuantas stories por modulo funcional aproximadamente?

A) Fino: 5-8 stories por modulo (cada RF importante es una story) — ~80+ stories total
B) Medio: 3-5 stories por modulo agrupando RFs relacionados — ~50 stories total
C) Grueso: 1-3 stories por modulo cubriendo journeys completos — ~25 stories total
X) Other (please describe after [Answer]: tag below)

[A]: 

---

### Question 5
Los acceptance criteria deben incluir escenarios negativos y edge cases?

A) Si, cada story incluye al menos 1 escenario positivo + 1 negativo + edge cases relevantes
B) Solo escenarios positivos (happy path) — los negativos se derivan en testing
C) Escenarios positivos para todas, negativos solo para stories con logica de negocio compleja (evaluacion, situaciones admin, seleccion)
X) Other (please describe after [Answer]: tag below)

[A]: 

---

## Execution Plan

### Part 1 — Planning (this document)
- [x] Step 1: Assessment validated (user-stories-assessment-c2.md)
- [x] Step 2: Story plan created (this file)
- [x] Step 3: Questions generated and embedded
- [x] Step 4: User answers collected (Q1=A, Q2=B, Q3=B, Q4=A, Q5=A)
- [x] Step 5: Answers analyzed — no ambiguities detected
- [x] Step 6: Plan approved by user ("continua")

### Part 2 — Generation
- [x] Step 7: Generate/update personas (personas-c2.md) — P8 Marcela Duarte (Jefe TH) + mapeo existentes
- [x] Step 8: Generate stories Grupo 1 — F4 Talento Humano (26 stories: HV 8, SEL 6, SA 7, EXP 5)
- [x] Step 9: Generate stories Grupo 1 — F5 Evaluacion de Desempeno (8 stories)
- [x] Step 10: Generate stories Grupo 1 — F6 Manuales de Funciones (8 stories)
- [x] Step 11: Generate stories Grupo 2 — F1 Fundamentos (9 stories: CAL 4, SED 3, DI 2)
- [x] Step 12: Generate stories Grupo 2 — F2 Estructura Organizacional (5 stories)
- [x] Step 13: Generate stories Grupo 2 — F3 Planta de Cargos (4 stories)
- [x] Step 14: Generate stories Grupo 3 — F7 Integraciones (4 stories)
- [x] Step 15: Generate stories Grupo 3 — F8 Reportes y BI (5 stories)
- [x] Step 16: Cross-reference persona-story mapping (tabla resumen en stories-c2.md)
- [x] Step 17: INVEST criteria verification (compliance section in stories-c2.md)
- [x] Step 18: Final review and approval — User approved ("aprobado")

## Story Breakdown Approach
Se utilizara el enfoque seleccionado en Question 3, con stories que sigan el formato de Question 2, al nivel de granularidad de Question 4.

## Mandatory Artifacts
- [ ] `aidlc-docs/inception/user-stories/personas-c2.md` — Personas nuevas + actualizacion de existentes
- [ ] `aidlc-docs/inception/user-stories/stories-c2.md` — Stories completas con acceptance criteria
- [ ] Mapeo persona -> stories
- [ ] INVEST criteria compliance
