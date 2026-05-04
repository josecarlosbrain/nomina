# Preguntas de Verificacion de Requisitos — Ciclo 2: Gestion Humana

Por favor responda cada pregunta seleccionando la opcion que mejor aplique, escribiendo la letra despues de la etiqueta `[Answer]:`. Si ninguna opcion aplica, seleccione la ultima opcion (Other) y describa su preferencia.

---

## Question 1
Cual es el alcance de este ciclo de desarrollo? El plan completo tiene 8 fases (Fundamentos, Estructura Organizacional, Planta de Cargos, Talento Humano, Evaluacion de Desempeno, Manuales de Funciones, Integraciones, Reportes/BI). Quiere implementar todas o un subconjunto?

A) Solo Fases 4-6 (Talento Humano, Evaluacion de Desempeno, Manuales de Funciones)
B) Fases 1-6 (Fundamentos + Estructura + Planta + Talento + Evaluacion + Manuales)
C) Todas las 8 fases del plan completo
D) Solo Fase 4 (Talento Humano) como MVP de gestion humana
X) Other (please describe after [Answer]: tag below)

[c]: 

---

## Question 2
Para las Situaciones Administrativas (F4.3 — comisiones, encargos, licencias, suspensiones segun Decreto 1083/2015), ya existe el modulo M03 (Encargos) con state machine. Como se debe manejar la integracion?

A) Extender M03 para cubrir todas las situaciones administrativas (comision de servicios, comision de estudios, licencia ordinaria, suspension)
B) Crear un modulo nuevo separado de Situaciones Administrativas que reemplace M03 para este contexto
C) Mantener M03 como esta y crear un modulo complementario solo para las situaciones nuevas (comisiones, licencias, suspension)
X) Other (please describe after [Answer]: tag below)

[a]: 

---

## Question 3
Respecto a la Hoja de Vida Integral (F4.1), que nivel de detalle se requiere para la formacion academica?

A) Basico: titulo, institucion, fecha de grado, nivel (pregrado/posgrado/tecnico)
B) Completo: lo anterior + tarjeta profesional, SNIES, modalidad, duracion, pais, adjunto de diploma
C) Completo + validacion automatica contra requisitos del cargo (F6.3)
X) Other (please describe after [Answer]: tag below)

[c]: 

---

## Question 4
El Expediente Digital del Empleado (F4.5) — que tipo de almacenamiento de archivos se requiere?

A) Almacenamiento local en servidor (filesystem) con metadata en DB
B) Almacenamiento en AWS S3 con URLs pre-firmadas y metadata en DB
C) Solo metadata y URLs — los documentos se almacenan en un sistema documental externo
X) Other (please describe after [Answer]: tag below)

[b]: 

---

## Question 5
Para la Evaluacion de Desempeno (Fase 5), el flujo sigue el modelo CNSC (Comision Nacional del Servicio Civil) para entidades publicas?

A) Si, estrictamente CNSC: periodos Feb 1 - Ene 31, compromisos laborales con pesos, escala 1-100, competencias comportamentales por nivel jerarquico
B) Modelo CNSC como base pero con flexibilidad para que cada entidad configure sus propios criterios y escalas
C) Modelo generico configurable — no atado a CNSC, que sirva para sector publico y privado
X) Other (please describe after [Answer]: tag below)

[c]: 

---

## Question 6
Los Manuales de Funciones (Fase 6) siguen el Decreto 785/2005 para nomenclatura y requisitos. Se requiere versionamiento con acto administrativo?

A) Si, cada cambio al manual requiere numero de acto administrativo (resolucion/decreto) y fecha de vigencia
B) Versionamiento simple con historial de cambios (quien, cuando, que cambio) sin acto administrativo obligatorio
C) Ambos: acto administrativo obligatorio para entidades publicas, opcional para privadas
X) Other (please describe after [Answer]: tag below)

[c]: 

---

## Question 7
Se necesitan las Fases 1-3 (Calendario Institucional, Estructura Organizacional, Planta de Cargos Mejorada) como prerequisito, o los modulos de Gestion Humana (Fases 4-6) pueden funcionar independientemente con la estructura actual de M01 (Maestros)?

A) Las Fases 1-3 son prerequisito — implementarlas primero
B) Solo Fase 2 (Estructura Organizacional/Organigrama) es prerequisito — las demas pueden ir en paralelo
C) Los modulos de Gestion Humana pueden funcionar con la estructura actual (M01) y las Fases 1-3 se agregan despues
X) Other (please describe after [Answer]: tag below)

[c]: 

---

## Question 8
Para Bienestar e Incentivos (F4.4), que funcionalidad se espera?

A) Registro basico: programas de bienestar, participantes, fechas, presupuesto
B) Gestion completa: programas, inscripciones, seguimiento, evaluacion de impacto, presupuesto por programa
C) Omitir este modulo por ahora — prioridad baja segun el plan
X) Other (please describe after [Answer]: tag below)

[c]: 

---

## Question 9
Para Control de Dotacion (F4.6), que nivel de funcionalidad?

A) Registro basico: entregas por empleado, tallas, fechas (cumplimiento legal 3 entregas/anio)
B) Gestion completa: inventario, tallas, proveedores, ordenes de compra, entregas, reportes
C) Omitir este modulo por ahora — prioridad baja segun el plan
X) Other (please describe after [Answer]: tag below)

[b]: 

---

## Question 10
Respecto a la estrategia de testing para estos nuevos modulos, se mantiene el mismo enfoque TDD del Ciclo 1?

A) Si, TDD estricto igual que Ciclo 1 (unit tests + E2E Playwright)
B) TDD para logica de negocio, tests de integracion para APIs, sin E2E por ahora
C) Tests unitarios solamente para acelerar el desarrollo
X) Other (please describe after [Answer]: tag below)

[A]: 

---

## Question 11
Los nuevos modulos deben mantener la misma arquitectura del Ciclo 1 (DDD con domain/application/infrastructure/api layers, PostgreSQL con RLS multi-tenant)?

A) Si, exactamente la misma arquitectura y patrones
B) Misma arquitectura base pero simplificar donde no se justifique DDD completo (ej: CRUD simples)
C) Evaluar caso por caso — algunos modulos son CRUD simples y otros tienen logica compleja
X) Other (please describe after [Answer]: tag below)

[A]: 

---

## Question 12
Se requiere generacion de reportes PDF para los nuevos modulos? (ej: hoja de vida, manual de funciones, evaluacion de desempeno)

A) Si, reportes PDF para todos los modulos nuevos usando ReportLab (igual que comprobante de nomina)
B) Solo para Hoja de Vida y Manual de Funciones — los demas en pantalla
C) Todos los reportes como exportacion Excel/CSV ademas de PDF
X) Other (please describe after [Answer]: tag below)

[A]: 

---

## Question 13
Security Extensions — Se mantienen las reglas de seguridad SECURITY-01 a SECURITY-15 del Ciclo 1 para estos nuevos modulos?

A) Si — mantener todas las reglas de seguridad como constraints bloqueantes (recomendado para datos sensibles de empleados)
B) No — relajar seguridad para estos modulos (solo para prototipos)
X) Other (please describe after [Answer]: tag below)

[A]: 
