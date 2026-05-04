# Requisitos — Ciclo 2: Gestion Humana y Administrativa

## Intent Analysis

- **User Request**: Extender el sistema de nomina existente (30+ modulos) hacia un sistema integral de gestion administrativa (EVO Admin), cubriendo gestion de talento humano, evaluacion de desempeno, manuales de funciones, estructura organizacional, planta de cargos, calendario institucional, integraciones y reportes.
- **Request Type**: New Feature (extension de sistema existente)
- **Scope**: System-wide — 8 fases, ~30 modulos funcionales nuevos
- **Complexity**: Complex — multiples modulos con logica de negocio, normatividad colombiana, integracion con modulos existentes
- **Reference Document**: `docs/plan-ejecucion-completo.md` v1.0 (2026-04-25)

---

## Decisiones del Usuario (Q&A)

| Decision | Valor |
|----------|-------|
| Alcance | 8 fases completas (F1-F8) |
| Orden de ejecucion | Fases 4-6 primero, luego 1-3, luego 7-8 |
| Bienestar (F4.4) | Diferido — omitir por ahora |
| Situaciones Admin (F4.3) | Extender M03 existente |
| Hoja de Vida (F4.1) | Completa + validacion auto vs cargo |
| Expediente Digital (F4.5) | AWS S3 + URLs pre-firmadas |
| Evaluacion desempeno (F5) | Modelo generico configurable (publico + privado) |
| Manuales funciones (F6) | Acto admin obligatorio publico, opcional privado |
| Dotacion (F4.6) | Gestion completa con inventario |
| Testing | TDD estricto (unit + E2E Playwright) |
| Arquitectura | DDD + PostgreSQL RLS multi-tenant (identico Ciclo 1) |
| Reportes | PDF (ReportLab) para todos los modulos |
| Security | SECURITY-01 a SECURITY-15 mantenidas como bloqueantes |

---

## Orden de Implementacion

Basado en Q7=C (Fases 1-3 no son prerequisito), el orden optimizado es:

```
GRUPO 1 (Gestion Humana — prioridad del usuario):
  Fase 4 — Talento Humano (sin F4.4 Bienestar)
  Fase 5 — Evaluacion de Desempeno
  Fase 6 — Manuales de Funciones

GRUPO 2 (Fundamentos — se agregan despues):
  Fase 1 — Calendario, Sedes, Datos Institucionales
  Fase 2 — Estructura Organizacional (Organigrama)
  Fase 3 — Planta de Cargos Mejorada

GRUPO 3 (Avanzados — al final):
  Fase 7 — Integraciones (SIGEP, DAFP, Workflow, Notificaciones)
  Fase 8 — Reportes y BI
```

---

## Requisitos Funcionales

### RF-F4: Talento Humano

#### RF-F4.1: Hoja de Vida Integral
- **RF-F4.1.01**: Registrar formacion academica: titulo, institucion, fecha de grado, nivel (tecnico, tecnologo, profesional, especializacion, maestria, doctorado), SNIES, modalidad (presencial/virtual/distancia), duracion semestres, pais, adjunto de diploma
- **RF-F4.1.02**: Registrar tarjeta profesional: numero, entidad expedidora, fecha expedicion, vigencia
- **RF-F4.1.03**: Registrar experiencia laboral: cargo, entidad, funciones, fecha inicio, fecha fin, tipo (publica/privada/independiente)
- **RF-F4.1.04**: Registrar competencias: nombre, tipo (tecnica/comportamental), nivel de dominio, certificacion asociada
- **RF-F4.1.05**: Registrar certificaciones: nombre, entidad certificadora, fecha, vigencia, adjunto
- **RF-F4.1.06**: Foto del empleado: upload, crop, almacenamiento en S3
- **RF-F4.1.07**: Vista consolidada de hoja de vida con todas las pestanias
- **RF-F4.1.08**: Generacion PDF de hoja de vida completa
- **RF-F4.1.09**: Validacion automatica de formacion/experiencia contra requisitos del cargo (cross-reference con F6.3)
- **RF-F4.1.10**: Indicador visual de cumplimiento de requisitos del cargo (cumple/no cumple/parcial)

#### RF-F4.2: Proceso de Seleccion
- **RF-F4.2.01**: Crear convocatoria: cargo, requisitos, fecha apertura, fecha cierre, dependencia
- **RF-F4.2.02**: Registrar postulantes: datos basicos, documentos, hoja de vida
- **RF-F4.2.03**: Evaluar postulantes: criterios configurables, puntaje, observaciones
- **RF-F4.2.04**: Flujo de seleccion: Convocatoria -> Inscripcion -> Evaluacion -> Seleccion -> Nombramiento
- **RF-F4.2.05**: Generar acta de seleccion PDF
- **RF-F4.2.06**: Vincular seleccionado con modulo M01 (crear vinculacion)

#### RF-F4.3: Situaciones Administrativas (Extension de M03)
- **RF-F4.3.01**: Extender M03 para soportar tipos adicionales: comision de servicios, comision de estudios, licencia ordinaria, licencia no remunerada, suspension, vacaciones (link a M08), permiso
- **RF-F4.3.02**: Cada situacion tiene: tipo, fecha inicio, fecha fin, acto administrativo (resolucion/decreto), motivo, estado (solicitada/aprobada/activa/finalizada/cancelada)
- **RF-F4.3.03**: State machine por tipo de situacion con transiciones validas
- **RF-F4.3.04**: Impacto en nomina: comision de estudios suspende salario (o no, segun configuracion), licencia no remunerada suspende salario
- **RF-F4.3.05**: Alertas de vencimiento de situaciones activas
- **RF-F4.3.06**: Validaciones Decreto 1083/2015: duracion maxima por tipo, requisitos por tipo
- **RF-F4.3.07**: Historial completo de situaciones por empleado

#### RF-F4.5: Gestion Documental del Empleado (Expediente Digital)
- **RF-F4.5.01**: Tipos de documento: acta de posesion, resolucion de nombramiento, certificacion laboral, soporte de formacion, evaluacion de desempeno, acto administrativo de situacion, otro
- **RF-F4.5.02**: Upload de archivos a AWS S3: PDF, imagen (JPG/PNG), maximo 10MB por archivo
- **RF-F4.5.03**: Metadata por documento: tipo, nombre, descripcion, fecha del documento, fecha de upload, usuario que sube
- **RF-F4.5.04**: URLs pre-firmadas para descarga segura (expiracion configurable)
- **RF-F4.5.05**: Busqueda y filtrado por tipo de documento, fecha, empleado
- **RF-F4.5.06**: Vinculacion de documentos con situaciones administrativas, formacion, experiencia

#### RF-F4.6: Control de Dotacion
- **RF-F4.6.01**: Catalogo de articulos de dotacion: nombre, tipo (vestimenta/calzado/EPP), tallas disponibles
- **RF-F4.6.02**: Registro de tallas por empleado: camisa, pantalon, calzado, con historial
- **RF-F4.6.03**: Proveedores: razon social, NIT, contacto, articulos que suministra
- **RF-F4.6.04**: Ordenes de compra: proveedor, articulos, cantidades, valor, estado
- **RF-F4.6.05**: Registro de entregas: empleado, articulos, tallas, fecha, firma digital o constancia
- **RF-F4.6.06**: Cumplimiento legal: 3 entregas/anio (abril, agosto, diciembre), alerta de entregas pendientes
- **RF-F4.6.07**: Reportes: entregas por periodo, inventario, costos por dependencia

### RF-F5: Evaluacion de Desempeno

#### RF-F5.1: Periodos de Evaluacion
- **RF-F5.1.01**: Crear periodo de evaluacion: nombre, fecha inicio, fecha fin, estado (configuracion/concertacion/seguimiento/calificacion/cerrado)
- **RF-F5.1.02**: Periodos configurables por tenant (no atados a Feb 1 - Ene 31)
- **RF-F5.1.03**: Corte intermedio (seguimiento a mitad de periodo)
- **RF-F5.1.04**: State machine: Configuracion -> Concertacion -> Seguimiento -> Calificacion -> Cerrado

#### RF-F5.2: Compromisos Laborales
- **RF-F5.2.01**: Definir compromisos por empleado dentro de un periodo: descripcion, peso porcentual (suma = 100%), meta, indicador de medicion
- **RF-F5.2.02**: Registrar evidencias por compromiso: descripcion, adjuntos (S3)
- **RF-F5.2.03**: Evaluacion de resultado por compromiso: puntaje, observaciones
- **RF-F5.2.04**: Aprobacion de compromisos por evaluador (jefe inmediato)

#### RF-F5.3: Calificacion
- **RF-F5.3.01**: Escalas configurables por tenant: nombre, rangos de puntaje, etiqueta (ej: Sobresaliente 90-100, Satisfactorio 70-89, No satisfactorio 0-69)
- **RF-F5.3.02**: Puntaje total calculado: promedio ponderado de compromisos + competencias
- **RF-F5.3.03**: Calificacion final por evaluador con observaciones
- **RF-F5.3.04**: Notificacion al evaluado (en-app)
- **RF-F5.3.05**: Generacion PDF de evaluacion completa

#### RF-F5.4: Competencias Comportamentales
- **RF-F5.4.01**: Catalogo de competencias configurable: nombre, descripcion, tipo (comun/nivel jerarquico/area funcional)
- **RF-F5.4.02**: Asignar competencias requeridas por cargo/nivel
- **RF-F5.4.03**: Evaluar competencias por empleado: puntaje por competencia, observaciones
- **RF-F5.4.04**: Peso configurable de competencias vs compromisos en calificacion final

#### RF-F5.5: Reportes de Evaluacion
- **RF-F5.5.01**: Consolidado por dependencia: promedio, distribucion por escala
- **RF-F5.5.02**: Ranking de evaluados por periodo
- **RF-F5.5.03**: Alertas de empleados no evaluados
- **RF-F5.5.04**: Exportar a PDF y Excel

### RF-F6: Manuales de Funciones

#### RF-F6.1: Fichas de Cargo
- **RF-F6.1.01**: Crear ficha de cargo: proposito principal, funciones esenciales (lista), contribuciones individuales, conocimientos basicos/esenciales
- **RF-F6.1.02**: Nomenclatura segun Decreto 785/2005: codigo DAFP, denominacion oficial, grado, nivel jerarquico
- **RF-F6.1.03**: Vinculacion con cargo existente (M01)

#### RF-F6.2: Competencias por Cargo
- **RF-F6.2.01**: Asignar competencias requeridas: comunes + por nivel jerarquico + por area funcional
- **RF-F6.2.02**: Nivel de dominio esperado por competencia
- **RF-F6.2.03**: Cross-reference con evaluacion de desempeno (F5.4)

#### RF-F6.3: Requisitos de Estudio y Experiencia
- **RF-F6.3.01**: Definir requisitos: nivel educativo minimo, areas de conocimiento, experiencia minima (meses), tipo de experiencia
- **RF-F6.3.02**: Equivalencias: experiencia por educacion y viceversa (configurable)
- **RF-F6.3.03**: Validacion automatica contra hoja de vida del empleado (cross-ref F4.1.09)
- **RF-F6.3.04**: Reporte de cumplimiento: empleados que cumplen/no cumplen requisitos de su cargo

#### RF-F6.4: Versionamiento
- **RF-F6.4.01**: Historial de versiones del manual por cargo
- **RF-F6.4.02**: Sector publico: acto administrativo obligatorio (tipo, numero, fecha) para cada version
- **RF-F6.4.03**: Sector privado: acto administrativo opcional, registro de quien aprueba y fecha
- **RF-F6.4.04**: Comparacion entre versiones (diff)
- **RF-F6.4.05**: Generacion PDF del manual de funciones completo

### RF-F1: Fundamentos (Grupo 2)

#### RF-F1.1: Calendario Institucional
- **RF-F1.1.01**: Tabla de festivos nacionales colombianos pre-cargados (2024-2030)
- **RF-F1.1.02**: Festivos locales/departamentales configurables por sede
- **RF-F1.1.03**: Eventos institucionales: nombre, fecha, tipo (festivo/jornada especial/capacitacion)
- **RF-F1.1.04**: Integracion con calculo de horas extras (M32) y vacaciones (M08)

#### RF-F1.2: Sedes y Ubicaciones
- **RF-F1.2.01**: CRUD de sedes: nombre, tipo (principal/administrativa/punto de atencion), direccion, ciudad, departamento, telefono, estado
- **RF-F1.2.02**: Asignar sede a vinculacion (campo nuevo en M01)
- **RF-F1.2.03**: Sede tiene centro de costo asociado (link a M31)

#### RF-F1.3: Datos Institucionales
- **RF-F1.3.01**: Datos de entidad por tenant: NIT, razon social, representante legal, direccion, telefono, email, logo
- **RF-F1.3.02**: Multi-entidad: un tenant puede tener multiples entidades
- **RF-F1.3.03**: Logo para reportes y comprobantes PDF

### RF-F2: Estructura Organizacional (Grupo 2)

#### RF-F2.1: Organigrama Jerarquico
- **RF-F2.1.01**: Dependencias con jerarquia: Despacho > Secretaria > Subsecretaria > Direccion > Subdireccion > Grupo
- **RF-F2.1.02**: Cada dependencia: nombre, codigo, sigla, nivel, tipo, estado, orden de presentacion
- **RF-F2.1.03**: Dependencia tiene centro de costo (link M31) y sede (link F1.2)
- **RF-F2.1.04**: Responsable de dependencia: vinculacion_id (link M01)

#### RF-F2.2: Vinculacion Dependencia-Cargo
- **RF-F2.2.01**: Cada cargo pertenece a una dependencia
- **RF-F2.2.02**: Campo dependencia_id en cargo (M01)

#### RF-F2.3: Visualizacion Organigrama
- **RF-F2.3.01**: Vista arbol interactiva en frontend
- **RF-F2.3.02**: Busqueda por nombre de dependencia o responsable
- **RF-F2.3.03**: Filtros por nivel y secretaria

#### RF-F2.4: Reportes Organizacionales
- **RF-F2.4.01**: Estructura completa PDF
- **RF-F2.4.02**: Distribucion por niveles
- **RF-F2.4.03**: Dependencias sin responsable asignado

### RF-F3: Planta de Cargos Mejorada (Grupo 2)

#### RF-F3.1: Grados y Niveles Salariales
- **RF-F3.1.01**: Escalafon salarial: nivel, grado, denominacion, asignacion basica, vigencia
- **RF-F3.1.02**: Decreto 1042/1978 para empleados publicos (pre-cargable)
- **RF-F3.1.03**: Escalas personalizables para sector privado

#### RF-F3.2: Clasificacion de Empleos
- **RF-F3.2.01**: Tipos: carrera administrativa, libre nombramiento y remocion, provisional, temporal
- **RF-F3.2.02**: Campo clasificacion en cargo (M01)

#### RF-F3.3: Nomenclatura de Cargos
- **RF-F3.3.01**: Codigo DAFP, denominacion oficial, naturaleza del empleo
- **RF-F3.3.02**: Catalogo DAFP pre-cargable

#### RF-F3.4: Planta Global vs Estructural
- **RF-F3.4.01**: Planta global: cantidad total de cargos por tipo
- **RF-F3.4.02**: Planta estructural: distribucion de cargos por dependencia
- **RF-F3.4.03**: Reporte de vacantes (cargos sin vinculacion activa)

### RF-F7: Integraciones y Avanzados (Grupo 3)

#### RF-F7.1: Integracion SIGEP
- **RF-F7.1.01**: Exportacion de datos de empleados en formato SIGEP II
- **RF-F7.1.02**: Mapeo de campos sistema -> SIGEP

#### RF-F7.2: Integracion DAFP
- **RF-F7.2.01**: Estructura para reporte al DAFP
- **RF-F7.2.02**: Formato oficial de planta de personal

#### RF-F7.3: Workflow Configurable
- **RF-F7.3.01**: Disenador de flujos: estados, transiciones, responsables, condiciones
- **RF-F7.3.02**: Aplicable a: situaciones administrativas, evaluaciones, convocatorias, dotaciones

#### RF-F7.4: Notificaciones
- **RF-F7.4.01**: Alertas in-app: vencimientos, recordatorios, aprobaciones pendientes
- **RF-F7.4.02**: Email opcional (SMTP configurable)

### RF-F8: Reportes y BI (Grupo 3)

#### RF-F8.1: Reportes Operacionales
- **RF-F8.1.01**: Listados filtrados: empleados por dependencia, cargo, estado, sede
- **RF-F8.1.02**: Cargos vacantes
- **RF-F8.1.03**: Exportacion PDF y Excel

#### RF-F8.2: Reportes Gerenciales
- **RF-F8.2.01**: Costo de nomina por dependencia
- **RF-F8.2.02**: Tendencias y comparativos periodo a periodo
- **RF-F8.2.03**: Distribucion por tipo de vinculacion, edad, antiguedad

#### RF-F8.3: Reportes Legales
- **RF-F8.3.01**: Cumplimiento Ley 617 (limites de gasto de funcionamiento)
- **RF-F8.3.02**: Certificaciones para Contraloria
- **RF-F8.3.03**: Estructura de planta para entes de control

#### RF-F8.4: Dashboards Configurables
- **RF-F8.4.01**: KPIs por modulo con graficos interactivos
- **RF-F8.4.02**: Semaforos de cumplimiento

#### RF-F8.5: Medios Magneticos DIAN
- **RF-F8.5.01**: Formato 2276 (informacion exogena anual)
- **RF-F8.5.02**: Generacion y validacion de archivos

---

## Requisitos No Funcionales

### RNF-01: Arquitectura
- DDD (Domain-Driven Design) con capas domain/application/infrastructure/api
- PostgreSQL con RLS multi-tenant (identico a Ciclo 1)
- FastAPI (Python 3.14) backend
- Next.js 14 frontend

### RNF-02: Testing
- TDD estricto: unit tests para toda logica de negocio
- E2E tests con Playwright para flujos criticos
- Meta: mantener cobertura >80%

### RNF-03: Seguridad
- SECURITY-01 a SECURITY-15 como constraints bloqueantes
- Datos de hoja de vida son PII — cifrado, control de acceso, audit log
- URLs pre-firmadas S3 con expiracion
- RLS en todas las tablas nuevas

### RNF-04: Reportes
- PDF generados con ReportLab para todos los modulos
- Exportacion Excel/CSV donde aplique
- Logo de entidad en reportes (F1.3)

### RNF-05: Almacenamiento de Archivos
- AWS S3 para expediente digital y adjuntos
- URLs pre-firmadas para acceso seguro
- Limite 10MB por archivo
- Formatos: PDF, JPG, PNG

### RNF-06: Integracion con Modulos Existentes
- M01 (Maestros): campo sede, dependencia, clasificacion empleo
- M03 (Encargos): extension para situaciones administrativas
- M08 (Vacaciones): link desde situaciones administrativas
- M31 (Centros de costo): link desde dependencias y sedes
- M32 (Novedades): integracion con calendario de festivos

---

## Cross-References Criticas

| Modulo Nuevo | Modulo Existente | Tipo de Integracion |
|---|---|---|
| F4.1 Hoja de Vida | M01 Maestros | Extiende persona con formacion/experiencia |
| F4.1 Hoja de Vida | F6.3 Requisitos | Validacion auto de cumplimiento |
| F4.3 Situaciones Admin | M03 Encargos | Extension de M03 |
| F4.3 Situaciones Admin | M08 Vacaciones | Link tipo vacaciones |
| F4.5 Expediente Digital | AWS S3 | Almacenamiento de archivos |
| F5.4 Competencias Eval | F6.2 Competencias Cargo | Catalogo compartido |
| F1.1 Calendario | M32 Novedades (horas extras) | Festivos para calculo |
| F1.2 Sedes | M31 Centros de costo | Centro de costo por sede |
| F2.1 Organigrama | M01 Cargo | Dependencia por cargo |
| F3.1 Grados Salariales | M01 Cargo | Grado y asignacion basica |
