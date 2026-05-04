# Application Design Plan — Ciclo 2: Gestion Humana

## Plan Overview
Disenar los componentes, servicios y dependencias para los 14 sub-modulos nuevos, siguiendo los patrones establecidos en Ciclo 1 (DDD, bounded contexts, service orchestration).

---

## Design Questions

### Question 1
El almacenamiento S3 es usado por multiples modulos (F4.1 fotos/diplomas, F4.5 expediente, F4.6 constancias, F5 evidencias). Como estructurar el servicio S3?

A) Un componente transversal C-STORAGE compartido por todos los modulos (un solo bucket con prefijos por tipo: /fotos/, /expedientes/, /evidencias/)
B) Cada modulo gestiona su propio acceso a S3 con un bucket por modulo
C) Un componente transversal C-STORAGE con un bucket pero object keys por tenant/modulo/entidad (tenant_id/expediente/vinc_id/doc.pdf)
X) Other (please describe after [Answer]: tag below)

[A]: 

---

### Question 2
El catalogo de competencias es compartido entre Evaluacion de Desempeno (F5) y Manuales de Funciones (F6). Donde ubicar este componente?

A) Componente compartido C-COMPETENCIA en un bounded context propio (BC-TalentoHumano)
B) Dentro del componente de Manuales de Funciones (F6) — evaluacion lo consume como dependencia
C) Componente independiente C-CATALOGO-COMPETENCIA que ambos modulos referencian
X) Other (please describe after [Answer]: tag below)

[c]: 

---

### Question 3
La extension de M03 para Situaciones Administrativas — como integrar con el codigo existente?

A) Extender el domain entity Encargo existente con nuevos tipos y state machine unificada
B) Crear un nuevo domain entity SituacionAdministrativa que coexiste con Encargo, con una vista unificada en API
C) Reemplazar Encargo por SituacionAdministrativa (Encargo se convierte en un tipo de situacion)
X) Other (please describe after [Answer]: tag below)

[A]: 

---

## Execution Plan

- [x] Step 1: Analyze requirements + stories context
- [x] Step 2: Design questions answered (Q1=A, Q2=C, Q3=A)
- [x] Step 3: Generate components-c2.md — 16 components, 4 new BCs (BC3-BC6) + 1 extension (BC1)
- [x] Step 4: Generate component-methods-c2.md — method signatures for all 16 components
- [x] Step 5: Generate services-c2.md — 5 orchestration services
- [x] Step 6: Generate component-dependency-c2.md — dependency matrix + data flow patterns
- [ ] Step 7: Review and approval — AWAITING USER
