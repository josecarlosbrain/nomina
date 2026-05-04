# Functional Design Plan — Unit-G1S1: Hoja de Vida + Expediente + Storage

## Context
- **Unit**: G1S1 (13 stories: HV-01..HV-08, EXP-01..EXP-05)
- **Components**: C-HOJA-VIDA, C-EXPEDIENTE, C-STORAGE
- **Tables**: formacion_academica, experiencia_laboral, tarjeta_profesional, competencia_empleado, certificacion_empleado, expediente_digital

## Questions

### Question 1
Para la validacion de cumplimiento de requisitos (HV-08), las equivalencias permiten sustituir educacion por experiencia. Cual es la regla base de equivalencia?

A) Regla fija estandar: 1 anio de experiencia equivale a 1 nivel educativo menos (ej: maestria requerida, profesional + 12 meses exp = equivalente)
B) Tabla configurable por tenant: cada manual de funciones define sus propias equivalencias (ej: 24 meses experiencia publica = 1 anio de formacion)
C) Ambas: regla estandar por defecto, pero cada manual puede definir equivalencias personalizadas que la sobreescriben
X) Other (please describe after [Answer]: tag below)

[Answer]: 

---

### Question 2
Los niveles de formacion academica — cual es la jerarquia para validacion de cumplimiento?

A) Bachiller < Tecnico < Tecnologo < Profesional < Especializacion < Maestria < Doctorado (7 niveles)
B) Lo anterior + niveles intermedios: Bachiller < Tecnico < Tecnologo < Profesional < Especializacion_Tecnica < Especializacion < Maestria < Doctorado (8 niveles)
C) Configurable por tenant — cada entidad define su propia jerarquia de niveles
X) Other (please describe after [Answer]: tag below)

[Answer]: 

---

## Execution Plan

- [x] Step 1: Questions answered (Q1=B configurable, Q2=C configurable)
- [x] Step 2: Generate domain-entities.md — 7 entities, 3 VOs, 5 enums
- [x] Step 3: Generate business-rules.md — 14 business rules (BR-HV-01..10, BR-EXP-01..07, BR-STG-01..04)
- [x] Step 4: Generate business-logic-model.md — 12 BLMs + 1 orchestration
- [ ] Step 5: Review and approval — AWAITING USER
