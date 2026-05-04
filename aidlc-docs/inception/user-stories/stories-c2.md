# User Stories — Ciclo 2: Gestion Humana

**Formato**: Clasico (As a... I want... So that...)
**Organizacion**: Epics por sub-modulo funcional
**Granularidad**: Fino (5-8 stories por modulo)
**Acceptance Criteria**: Positivo + negativo + edge cases

---

## GRUPO 1 — GESTION HUMANA (Prioridad)

---

### Epic E-HojaVida: Hoja de Vida Integral (F4.1)

#### HV-01: Registrar formacion academica
**As a** Jefe de Talento Humano (P8),
**I want** registrar la formacion academica de un empleado con titulo, institucion, nivel, SNIES, modalidad, pais y adjunto de diploma,
**So that** tenga un registro completo y verificable de la formacion de cada empleado.

**Acceptance Criteria:**
- Positivo: Al registrar formacion con todos los campos obligatorios (titulo, institucion, fecha_grado, nivel), el registro se crea exitosamente y aparece en la pestania de formacion del empleado
- Positivo: El adjunto de diploma se sube a S3 y queda vinculado al registro con URL pre-firmada
- Negativo: Si falta el titulo o la institucion, el sistema muestra error de validacion y no crea el registro
- Negativo: Si el archivo adjunto supera 10MB, el sistema rechaza el upload con mensaje descriptivo
- Edge case: Si se registra un titulo con fecha de grado futura, el sistema lo acepta pero lo marca como "en curso"

**Personas**: P8 (crea/edita), P6 (consulta propia), P4 (audita)

---

#### HV-02: Registrar experiencia laboral
**As a** Jefe de Talento Humano (P8),
**I want** registrar la experiencia laboral de un empleado con cargo, entidad, funciones, fechas y tipo (publica/privada/independiente),
**So that** pueda validar si cumple los requisitos de experiencia del cargo.

**Acceptance Criteria:**
- Positivo: Al registrar experiencia con campos obligatorios, el registro se crea y el total de meses de experiencia se recalcula automaticamente
- Positivo: Se pueden registrar multiples experiencias y se ordenan cronologicamente
- Negativo: Si fecha_hasta es anterior a fecha_desde, el sistema rechaza el registro
- Edge case: Experiencia actual sin fecha_hasta se interpreta como vigente y calcula meses hasta hoy

**Personas**: P8 (crea/edita), P6 (consulta propia)

---

#### HV-03: Registrar tarjeta profesional
**As a** Jefe de Talento Humano (P8),
**I want** registrar la tarjeta profesional del empleado (numero, entidad expedidora, fecha, vigencia),
**So that** pueda verificar habilitacion profesional para cargos que la requieren.

**Acceptance Criteria:**
- Positivo: Registro exitoso con numero, entidad, fecha de expedicion
- Negativo: Numero de tarjeta duplicado en el mismo tenant genera error
- Edge case: Tarjeta con vigencia vencida se registra pero genera alerta visual

**Personas**: P8 (crea/edita), P4 (audita)

---

#### HV-04: Registrar competencias y certificaciones
**As a** Jefe de Talento Humano (P8),
**I want** registrar competencias (tecnicas/comportamentales) y certificaciones del empleado,
**So that** tenga un perfil completo de habilidades para evaluacion y asignacion de cargos.

**Acceptance Criteria:**
- Positivo: Se registra competencia con nombre, tipo, nivel de dominio y certificacion asociada opcional
- Positivo: Certificaciones incluyen adjunto en S3 con fecha de vigencia
- Negativo: No se puede registrar competencia sin nombre ni tipo
- Edge case: Certificacion con vigencia vencida se muestra con indicador visual de vencimiento

**Personas**: P8 (crea/edita), P6 (consulta propia)

---

#### HV-05: Gestionar foto del empleado
**As a** Jefe de Talento Humano (P8),
**I want** subir y actualizar la foto del empleado,
**So that** se muestre en la ficha del empleado y en reportes PDF.

**Acceptance Criteria:**
- Positivo: Upload de foto JPG/PNG, crop en frontend, almacenamiento en S3
- Negativo: Formatos no soportados (BMP, TIFF) son rechazados
- Edge case: Foto mayor a 5MB se redimensiona automaticamente antes de subir

**Personas**: P8 (sube), P6 (consulta)

---

#### HV-06: Vista consolidada de hoja de vida
**As a** Empleada (P6),
**I want** ver mi hoja de vida completa con formacion, experiencia, competencias y certificaciones en una sola vista,
**So that** pueda verificar que mi informacion esta actualizada.

**Acceptance Criteria:**
- Positivo: La vista muestra todas las pestanias: datos personales, formacion, experiencia, competencias, certificaciones, tarjeta profesional
- Positivo: Cada seccion muestra conteo de registros y fecha de ultima actualizacion
- Negativo: Empleado solo puede ver su propia hoja de vida (RLS enforced)
- Edge case: Hoja de vida sin registros en alguna seccion muestra "Sin registros" en vez de error

**Personas**: P6 (consulta propia), P8 (consulta cualquiera), P4 (audita)

---

#### HV-07: Generar PDF de hoja de vida
**As a** Jefe de Talento Humano (P8),
**I want** generar un PDF de la hoja de vida completa de un empleado,
**So that** pueda imprimirla o adjuntarla a procesos de seleccion o actos administrativos.

**Acceptance Criteria:**
- Positivo: PDF generado con ReportLab incluye logo de entidad, foto, todas las secciones, fecha de generacion
- Positivo: PDF descargable con nombre formato "HV_{cedula}_{fecha}.pdf"
- Negativo: Si el empleado no existe o no pertenece al tenant, retorna 404
- Edge case: Hoja de vida con muchos registros genera PDF multipagina correctamente

**Personas**: P8 (genera)

---

#### HV-08: Validar cumplimiento de requisitos del cargo
**As a** Jefe de Talento Humano (P8),
**I want** que el sistema valide automaticamente si la formacion y experiencia del empleado cumplen los requisitos definidos en el manual de funciones de su cargo,
**So that** pueda identificar empleados que no cumplen requisitos y tomar acciones.

**Acceptance Criteria:**
- Positivo: El sistema compara nivel educativo, area de conocimiento y meses de experiencia del empleado vs requisitos del cargo y muestra resultado (cumple/no cumple/parcial)
- Positivo: Se aplican equivalencias configuradas (experiencia por educacion y viceversa)
- Negativo: Si el cargo no tiene manual de funciones con requisitos definidos, muestra "Requisitos no definidos"
- Edge case: Empleado que cumple por equivalencia muestra indicador diferente a cumplimiento directo

**Personas**: P8 (consulta), P4 (audita)

---

### Epic E-Seleccion: Proceso de Seleccion (F4.2)

#### SEL-01: Crear convocatoria
**As a** Jefe de Talento Humano (P8),
**I want** crear una convocatoria para un cargo vacante con requisitos, fechas de apertura/cierre y dependencia,
**So that** pueda iniciar un proceso de seleccion formal.

**Acceptance Criteria:**
- Positivo: Convocatoria creada con cargo, requisitos (auto-cargados desde manual de funciones si existe), fecha apertura, fecha cierre, dependencia
- Positivo: Estado inicial "Abierta", visible para registro de postulantes
- Negativo: Fecha cierre anterior a fecha apertura genera error de validacion
- Negativo: No se puede crear convocatoria sin cargo asociado
- Edge case: Cargo sin manual de funciones permite crear convocatoria con requisitos manuales

**Personas**: P8 (crea)

---

#### SEL-02: Registrar postulantes
**As a** Jefe de Talento Humano (P8),
**I want** registrar postulantes a una convocatoria con datos basicos y documentos soporte,
**So that** tenga un registro organizado de candidatos.

**Acceptance Criteria:**
- Positivo: Postulante registrado con nombre, cedula, email, telefono, documentos (S3)
- Positivo: Se pueden registrar multiples postulantes por convocatoria
- Negativo: Postulante duplicado (misma cedula) en la misma convocatoria genera error
- Negativo: No se pueden registrar postulantes en convocatoria cerrada
- Edge case: Postulante que ya es empleado del tenant se marca con indicador "Interno"

**Personas**: P8 (registra)

---

#### SEL-03: Evaluar postulantes
**As a** Jefe de Talento Humano (P8),
**I want** evaluar postulantes con criterios configurables y puntaje,
**So that** pueda comparar candidatos objetivamente.

**Acceptance Criteria:**
- Positivo: Criterios de evaluacion configurables por convocatoria (nombre, peso porcentual, puntaje maximo)
- Positivo: Evaluacion por postulante: puntaje por criterio, observaciones, puntaje total ponderado
- Negativo: Peso porcentual de criterios que no suma 100% genera advertencia
- Edge case: Postulante sin evaluacion completa no aparece en ranking final

**Personas**: P8 (evalua)

---

#### SEL-04: Flujo de seleccion
**As a** Jefe de Talento Humano (P8),
**I want** que la convocatoria siga un flujo de estados (Abierta -> Inscripcion -> Evaluacion -> Seleccion -> Cerrada),
**So that** cada etapa tenga controles y validaciones apropiadas.

**Acceptance Criteria:**
- Positivo: Transiciones de estado validas segun state machine
- Positivo: Al pasar a "Seleccion", se puede marcar al postulante seleccionado
- Negativo: No se puede pasar a "Evaluacion" sin al menos un postulante registrado
- Negativo: No se puede cerrar sin al menos un postulante seleccionado o declarar desierta
- Edge case: Convocatoria declarada desierta pasa a estado "Cerrada-Desierta"

**Personas**: P8 (gestiona flujo)

---

#### SEL-05: Vincular seleccionado con M01
**As a** Jefe de Talento Humano (P8),
**I want** crear la vinculacion del postulante seleccionado directamente desde el proceso de seleccion,
**So that** la transicion de candidato a empleado sea fluida y sin re-digitacion.

**Acceptance Criteria:**
- Positivo: Al vincular, se crea persona (si no existe) y vinculacion en M01 con datos del postulante
- Positivo: La convocatoria se marca como "Cerrada" con referencia a la vinculacion creada
- Negativo: No se puede vincular si el postulante no tiene estado "Seleccionado"
- Edge case: Postulante interno (ya empleado) genera vinculacion adicional o actualizacion de cargo

**Personas**: P8 (vincula)

---

#### SEL-06: Generar acta de seleccion PDF
**As a** Jefe de Talento Humano (P8),
**I want** generar un acta PDF del proceso de seleccion con resultados de evaluacion y decision,
**So that** quede soporte documental del proceso.

**Acceptance Criteria:**
- Positivo: PDF incluye datos de convocatoria, postulantes, puntajes, seleccionado, fecha
- Negativo: No se genera acta si la convocatoria no esta en estado "Seleccion" o "Cerrada"

**Personas**: P8 (genera), P4 (audita)

---

### Epic E-SituacionesAdmin: Situaciones Administrativas (F4.3 — Extension M03)

#### SA-01: Crear situacion administrativa
**As a** Jefe de Talento Humano (P8),
**I want** crear una situacion administrativa para un empleado (comision de servicios, comision de estudios, licencia ordinaria, licencia no remunerada, suspension, permiso),
**So that** quede registro formal de la novedad con acto administrativo soporte.

**Acceptance Criteria:**
- Positivo: Situacion creada con tipo, fecha inicio, fecha fin, acto administrativo (resolucion/decreto), motivo
- Positivo: Estado inicial "Solicitada"
- Negativo: No se puede crear situacion para empleado sin vinculacion activa
- Negativo: Fechas que se solapan con otra situacion activa del mismo empleado generan error
- Edge case: Situacion sin fecha fin (indefinida) se acepta para ciertos tipos (comision de servicios)

**Personas**: P8 (crea), P1 (consulta impacto nomina)

---

#### SA-02: State machine de situaciones
**As a** Jefe de Talento Humano (P8),
**I want** que cada situacion siga un flujo de estados (Solicitada -> Aprobada -> Activa -> Finalizada),
**So that** haya control y trazabilidad del proceso.

**Acceptance Criteria:**
- Positivo: Transiciones validas: Solicitada->Aprobada, Aprobada->Activa, Activa->Finalizada, Solicitada->Cancelada
- Positivo: Cada transicion registra usuario, fecha y motivo en audit log
- Negativo: Transicion invalida (ej: Solicitada->Finalizada directamente) es rechazada
- Edge case: Situacion que vence su fecha fin se marca automaticamente como "Finalizada" en job nocturno o al consultar

**Personas**: P8 (gestiona), P4 (audita)

---

#### SA-03: Impacto en nomina
**As a** Jefe de Nomina (P1),
**I want** que las situaciones administrativas que afectan el salario (licencia no remunerada, suspension) se reflejen automaticamente como novedad en la nomina,
**So that** no tenga que registrar manualmente la deduccion.

**Acceptance Criteria:**
- Positivo: Licencia no remunerada activa genera novedad de deduccion proporcional a los dias
- Positivo: Suspension activa genera deduccion total del salario por los dias
- Positivo: Comision de servicios NO afecta salario (se mantiene)
- Negativo: Si la situacion no esta en estado "Activa", no genera impacto en nomina
- Edge case: Situacion que inicia a mitad de quincena genera deduccion proporcional

**Personas**: P1 (ve impacto), P8 (configura)

---

#### SA-04: Alertas de vencimiento
**As a** Jefe de Talento Humano (P8),
**I want** recibir alertas cuando una situacion administrativa esta proxima a vencer,
**So that** pueda tomar acciones oportunas (renovar, finalizar, o retornar al empleado).

**Acceptance Criteria:**
- Positivo: Alerta 15 dias antes del vencimiento, alerta 5 dias antes, alerta el dia del vencimiento
- Positivo: Dashboard de TH muestra situaciones proximas a vencer
- Edge case: Situacion sin fecha fin no genera alertas de vencimiento

**Personas**: P8 (recibe alertas)

---

#### SA-05: Validaciones Decreto 1083/2015
**As a** Jefe de Talento Humano (P8),
**I want** que el sistema valide las reglas del Decreto 1083/2015 para cada tipo de situacion,
**So that** no se creen situaciones que violen la normatividad.

**Acceptance Criteria:**
- Positivo: Comision de servicios: duracion maxima validada segun decreto
- Positivo: Licencia ordinaria: dias maximos por anio validados
- Negativo: Situacion que excede duracion maxima legal es rechazada con referencia al articulo del decreto
- Edge case: Entidad privada puede desactivar validaciones de decreto (configurable por tenant)

**Personas**: P8 (crea), P3 (configura reglas)

---

#### SA-06: Historial de situaciones
**As a** Jefe de Talento Humano (P8),
**I want** ver el historial completo de situaciones administrativas de un empleado,
**So that** tenga contexto al tomar decisiones sobre nuevas situaciones.

**Acceptance Criteria:**
- Positivo: Lista cronologica de todas las situaciones (activas, finalizadas, canceladas)
- Positivo: Filtros por tipo, estado, rango de fechas
- Positivo: Exportacion PDF del historial
- Negativo: Empleado solo ve sus propias situaciones (RLS)

**Personas**: P8 (consulta), P6 (consulta propias), P4 (audita)

---

#### SA-07: Link con vacaciones (M08) y encargos (M03)
**As a** Jefe de Talento Humano (P8),
**I want** que las vacaciones registradas en M08 y los encargos en M03 aparezcan como situaciones administrativas,
**So that** tenga una vista unificada de todas las situaciones del empleado.

**Acceptance Criteria:**
- Positivo: Vacaciones aprobadas en M08 se reflejan como situacion tipo "Vacaciones" (solo lectura)
- Positivo: Encargos activos en M03 se reflejan como situacion tipo "Encargo" (solo lectura)
- Negativo: No se pueden editar desde situaciones admin — se redirige al modulo correspondiente

**Personas**: P8 (consulta unificada)

---

### Epic E-Expediente: Expediente Digital del Empleado (F4.5)

#### EXP-01: Subir documentos al expediente
**As a** Jefe de Talento Humano (P8),
**I want** subir documentos al expediente digital de un empleado clasificados por tipo,
**So that** tenga un archivo digital organizado y accesible.

**Acceptance Criteria:**
- Positivo: Upload a S3 con metadata: tipo de documento, nombre, descripcion, fecha del documento
- Positivo: Tipos soportados: PDF, JPG, PNG. Maximo 10MB
- Negativo: Archivos de tipo no soportado (exe, zip) son rechazados
- Negativo: Upload sin tipo de documento seleccionado genera error
- Edge case: Documento con nombre duplicado agrega sufijo numerico automaticamente

**Personas**: P8 (sube), P4 (audita)

---

#### EXP-02: Clasificar documentos por tipo
**As a** Jefe de Talento Humano (P8),
**I want** clasificar documentos en categorias predefinidas (acta de posesion, resolucion, certificacion, soporte de formacion, evaluacion, acto administrativo, otro),
**So that** pueda encontrar documentos rapidamente.

**Acceptance Criteria:**
- Positivo: Tipos predefinidos disponibles en dropdown al subir
- Positivo: Filtro por tipo de documento en la vista del expediente
- Edge case: Tipo "Otro" requiere descripcion obligatoria

**Personas**: P8 (clasifica)

---

#### EXP-03: Descargar documentos con URL pre-firmada
**As a** Jefe de Talento Humano (P8),
**I want** descargar documentos del expediente mediante URLs pre-firmadas de S3,
**So that** el acceso sea seguro y controlado.

**Acceptance Criteria:**
- Positivo: URL pre-firmada generada con expiracion configurable (default 1 hora)
- Positivo: Descarga exitosa del documento original
- Negativo: URL expirada retorna 403
- Negativo: Empleado de otro tenant no puede acceder (RLS + S3 policy)

**Personas**: P8 (descarga), P6 (descarga propios), P4 (audita)

---

#### EXP-04: Buscar en expediente
**As a** Jefe de Talento Humano (P8),
**I want** buscar documentos por tipo, fecha, nombre o empleado,
**So that** pueda localizar un documento especifico rapidamente.

**Acceptance Criteria:**
- Positivo: Busqueda por texto en nombre/descripcion, filtro por tipo, rango de fechas
- Positivo: Resultados paginados ordenados por fecha descendente
- Negativo: Busqueda sin resultados muestra mensaje "Sin documentos que coincidan"

**Personas**: P8 (busca), P4 (busca para auditoria)

---

#### EXP-05: Vincular documentos con entidades
**As a** Jefe de Talento Humano (P8),
**I want** vincular documentos del expediente con situaciones administrativas, registros de formacion o experiencia,
**So that** los soportes esten asociados al registro que respaldan.

**Acceptance Criteria:**
- Positivo: Al crear situacion administrativa, se puede adjuntar documento del expediente o subir nuevo
- Positivo: Desde el documento se puede ver a que entidades esta vinculado
- Edge case: Un documento puede estar vinculado a multiples entidades

**Personas**: P8 (vincula)

---

### Epic E-Dotacion: Control de Dotacion (F4.6)

#### DOT-01: Gestionar catalogo de articulos
**As a** Administrador del Sistema (P3),
**I want** mantener un catalogo de articulos de dotacion (nombre, tipo, tallas disponibles),
**So that** se pueda seleccionar de un catalogo estandarizado al registrar entregas.

**Acceptance Criteria:**
- Positivo: CRUD de articulos con nombre, tipo (vestimenta/calzado/EPP), tallas disponibles (lista)
- Negativo: Articulo sin nombre o tipo genera error de validacion
- Edge case: Articulo desactivado no aparece en seleccion pero se mantiene en historial de entregas

**Personas**: P3 (administra catalogo)

---

#### DOT-02: Registrar tallas por empleado
**As a** Jefe de Talento Humano (P8),
**I want** registrar las tallas de cada empleado (camisa, pantalon, calzado) con historial de cambios,
**So that** las ordenes de compra se generen con las tallas correctas.

**Acceptance Criteria:**
- Positivo: Registro de tallas por tipo de prenda, con fecha de registro
- Positivo: Historial de cambios de talla visible
- Edge case: Empleado sin tallas registradas genera alerta al intentar crear entrega

**Personas**: P8 (registra)

---

#### DOT-03: Gestionar proveedores
**As a** Jefe de Talento Humano (P8),
**I want** mantener un registro de proveedores de dotacion (razon social, NIT, contacto, articulos que suministra),
**So that** pueda gestionar las compras con proveedores registrados.

**Acceptance Criteria:**
- Positivo: CRUD de proveedores con validacion de NIT unico por tenant
- Positivo: Asociacion proveedor-articulos (muchos a muchos)
- Negativo: NIT duplicado en el mismo tenant genera error

**Personas**: P8 (gestiona)

---

#### DOT-04: Crear ordenes de compra
**As a** Jefe de Talento Humano (P8),
**I want** crear ordenes de compra de dotacion con proveedor, articulos, cantidades y valor,
**So that** tenga control presupuestal y trazabilidad de las compras.

**Acceptance Criteria:**
- Positivo: Orden con proveedor, lineas de detalle (articulo, talla, cantidad, valor unitario), valor total calculado
- Positivo: Estados: Borrador -> Aprobada -> Recibida -> Cerrada
- Negativo: No se puede aprobar orden sin al menos una linea de detalle
- Edge case: Orden parcialmente recibida permite registrar recepcion parcial

**Personas**: P8 (crea), P5 (aprueba)

---

#### DOT-05: Registrar entregas de dotacion
**As a** Jefe de Talento Humano (P8),
**I want** registrar la entrega de dotacion a cada empleado con articulos, tallas y fecha,
**So that** quede constancia de cumplimiento legal.

**Acceptance Criteria:**
- Positivo: Registro de entrega con empleado, articulos entregados, tallas, fecha, constancia (adjunto S3 opcional)
- Positivo: Se descuenta del inventario de la orden de compra
- Negativo: No se puede entregar articulo sin stock disponible
- Edge case: Empleado que rechaza dotacion se registra como "Rechazada" con motivo

**Personas**: P8 (registra)

---

#### DOT-06: Control de cumplimiento legal
**As a** Jefe de Talento Humano (P8),
**I want** que el sistema controle que cada empleado reciba 3 entregas de dotacion al anio (abril, agosto, diciembre),
**So that** cumpla con la obligacion legal.

**Acceptance Criteria:**
- Positivo: Dashboard muestra estado de entregas: verde (al dia), amarillo (proxima entrega), rojo (entrega vencida)
- Positivo: Alerta antes de cada periodo de entrega (marzo, julio, noviembre)
- Negativo: Empleados con menos de 3 meses de vinculacion no requieren dotacion del primer periodo
- Edge case: Empleado que ingresa a mitad de anio tiene entregas prorrateadas

**Personas**: P8 (monitorea), P4 (audita cumplimiento)

---

#### DOT-07: Reportes de dotacion
**As a** Jefe de Talento Humano (P8),
**I want** generar reportes de entregas por periodo, inventario disponible y costos por dependencia,
**So that** tenga visibilidad del gasto y cumplimiento.

**Acceptance Criteria:**
- Positivo: Reporte PDF/Excel de entregas por periodo con totales
- Positivo: Reporte de inventario actual (comprado vs entregado)
- Positivo: Reporte de costos agrupado por dependencia

**Personas**: P8 (genera), P4 (audita)

---

### Epic E-EvalDesempeno: Evaluacion de Desempeno (F5)

#### ED-01: Configurar periodo de evaluacion
**As a** Jefe de Talento Humano (P8),
**I want** crear y configurar un periodo de evaluacion con nombre, fechas, y escala de calificacion,
**So that** se establezca el marco temporal y criterios del ciclo de evaluacion.

**Acceptance Criteria:**
- Positivo: Periodo creado con nombre, fecha inicio, fecha fin, estado "Configuracion"
- Positivo: Escala de calificacion configurable: nombre del nivel, rango minimo, rango maximo (ej: Sobresaliente 90-100)
- Negativo: Fechas que se solapan con otro periodo activo generan advertencia (no bloqueo, pueden coexistir)
- Edge case: Periodo sin escala configurada no puede pasar a estado "Concertacion"

**Personas**: P8 (configura), P3 (asiste en parametrizacion)

---

#### ED-02: Concertar compromisos laborales
**As a** Directivo/Evaluador (P5),
**I want** definir compromisos laborales para cada empleado de mi equipo con descripcion, peso y meta,
**So that** queden claras las expectativas para el periodo.

**Acceptance Criteria:**
- Positivo: Compromisos creados con descripcion, peso porcentual, meta, indicador de medicion
- Positivo: Suma de pesos debe ser 100% para aprobar la concertacion
- Negativo: No se pueden concertar compromisos si el periodo no esta en estado "Concertacion"
- Negativo: Peso de 0% no es valido
- Edge case: Empleado que ingresa a mitad de periodo tiene concertacion proporcional

**Personas**: P5 (define), P6 (acepta/ve sus compromisos)

---

#### ED-03: Registrar seguimiento intermedio
**As a** Directivo/Evaluador (P5),
**I want** registrar un seguimiento a mitad de periodo con observaciones y avance por compromiso,
**So that** el empleado tenga retroalimentacion oportuna.

**Acceptance Criteria:**
- Positivo: Registro de avance porcentual por compromiso, observaciones del evaluador
- Positivo: El periodo debe estar en estado "Seguimiento"
- Negativo: No se puede registrar seguimiento sin compromisos concertados
- Edge case: Seguimiento sin observaciones se acepta pero se marca como "Sin retroalimentacion"

**Personas**: P5 (registra), P6 (consulta)

---

#### ED-04: Registrar evidencias
**As a** Empleada (P6),
**I want** adjuntar evidencias de cumplimiento a cada compromiso (descripcion, archivos),
**So that** soporte mi evaluacion con documentos verificables.

**Acceptance Criteria:**
- Positivo: Evidencia con descripcion y adjunto(s) en S3 vinculada a un compromiso especifico
- Positivo: Multiples evidencias por compromiso
- Negativo: No se pueden agregar evidencias a periodo cerrado
- Edge case: Archivo de evidencia mayor a 10MB es rechazado

**Personas**: P6 (sube), P5 (revisa)

---

#### ED-05: Evaluar competencias comportamentales
**As a** Directivo/Evaluador (P5),
**I want** evaluar las competencias comportamentales del empleado segun las competencias asignadas a su cargo/nivel,
**So that** la evaluacion sea integral (compromisos + competencias).

**Acceptance Criteria:**
- Positivo: Lista de competencias requeridas para el cargo/nivel del empleado, con puntaje por competencia
- Positivo: Peso configurable de competencias vs compromisos en calificacion final
- Negativo: Si no hay competencias definidas para el cargo, esta seccion se omite
- Edge case: Competencia sin puntaje no se incluye en el calculo del promedio

**Personas**: P5 (evalua), P8 (configura competencias)

---

#### ED-06: Calificar empleado
**As a** Directivo/Evaluador (P5),
**I want** registrar la calificacion final del empleado con puntaje total y observaciones,
**So that** quede formalizada la evaluacion del periodo.

**Acceptance Criteria:**
- Positivo: Puntaje total = promedio ponderado de compromisos * peso_compromisos + promedio competencias * peso_competencias
- Positivo: Nivel asignado automaticamente segun escala (ej: 92 -> "Sobresaliente")
- Positivo: Periodo debe estar en estado "Calificacion"
- Negativo: No se puede calificar sin al menos un compromiso evaluado
- Edge case: Puntaje en el limite entre dos niveles se asigna al nivel superior

**Personas**: P5 (califica), P6 (recibe notificacion)

---

#### ED-07: Generar PDF de evaluacion
**As a** Jefe de Talento Humano (P8),
**I want** generar un PDF de la evaluacion completa del empleado,
**So that** quede soporte documental firmable.

**Acceptance Criteria:**
- Positivo: PDF con datos del evaluado, evaluador, periodo, compromisos con resultados, competencias, puntaje final, nivel, observaciones
- Positivo: Espacio para firmas (evaluador, evaluado)
- Negativo: No se genera PDF si la evaluacion no esta calificada

**Personas**: P8 (genera), P5 (firma)

---

#### ED-08: Reportes de evaluacion
**As a** Jefe de Talento Humano (P8),
**I want** ver reportes consolidados de evaluacion por dependencia, periodo y ranking,
**So that** tenga visibilidad del desempeno organizacional.

**Acceptance Criteria:**
- Positivo: Consolidado por dependencia: promedio, distribucion por escala (grafico de barras)
- Positivo: Ranking de evaluados del periodo (top performers, no satisfactorios)
- Positivo: Alerta de empleados no evaluados al cierre del periodo
- Positivo: Exportacion PDF y Excel
- Edge case: Dependencia sin evaluaciones completadas muestra "Sin evaluaciones"

**Personas**: P8 (consulta), P4 (audita)

---

### Epic E-Manuales: Manuales de Funciones (F6)

#### MF-01: Crear ficha de cargo
**As a** Jefe de Talento Humano (P8),
**I want** crear una ficha de manual de funciones para un cargo con proposito, funciones esenciales, contribuciones y conocimientos,
**So that** cada cargo tenga su descripcion formal documentada.

**Acceptance Criteria:**
- Positivo: Ficha creada con proposito principal, funciones esenciales (lista), contribuciones individuales, conocimientos basicos y esenciales
- Positivo: Vinculada al cargo existente en M01
- Negativo: No se puede crear ficha para cargo que ya tiene una version vigente sin cerrar la anterior
- Edge case: Cargo sin ficha de manual muestra indicador "Sin manual definido"

**Personas**: P8 (crea)

---

#### MF-02: Nomenclatura Decreto 785/2005
**As a** Jefe de Talento Humano (P8),
**I want** que la ficha incluya nomenclatura segun Decreto 785/2005 (codigo DAFP, denominacion oficial, grado, nivel jerarquico),
**So that** cumpla con la normatividad para sector publico.

**Acceptance Criteria:**
- Positivo: Campos codigo DAFP, denominacion, grado, nivel cargados desde catalogo DAFP (si existe)
- Positivo: Catalogo DAFP pre-cargable por admin
- Edge case: Sector privado puede omitir campos DAFP (opcionales segun configuracion del tenant)

**Personas**: P8 (crea), P3 (administra catalogo DAFP)

---

#### MF-03: Definir competencias por cargo
**As a** Jefe de Talento Humano (P8),
**I want** asignar competencias requeridas al cargo (comunes + nivel jerarquico + area funcional) con nivel de dominio esperado,
**So that** sirva como base para evaluacion de desempeno y validacion de requisitos.

**Acceptance Criteria:**
- Positivo: Competencias seleccionables del catalogo compartido con evaluacion de desempeno
- Positivo: Nivel de dominio esperado por competencia (basico/intermedio/avanzado/experto)
- Negativo: No se puede asignar competencia que no existe en el catalogo
- Edge case: Cargo sin competencias asignadas no bloquea — se muestra advertencia

**Personas**: P8 (asigna)

---

#### MF-04: Definir requisitos de estudio y experiencia
**As a** Jefe de Talento Humano (P8),
**I want** definir los requisitos minimos de formacion y experiencia para el cargo con equivalencias configurables,
**So that** se pueda validar automaticamente si un empleado cumple.

**Acceptance Criteria:**
- Positivo: Requisitos: nivel educativo minimo, areas de conocimiento, experiencia minima (meses), tipo experiencia
- Positivo: Equivalencias configurables: X meses de experiencia equivalen a Y nivel educativo y viceversa
- Positivo: Cross-reference automatico con hoja de vida (HV-08)
- Negativo: Meses de experiencia negativos rechazados

**Personas**: P8 (define), P3 (configura equivalencias)

---

#### MF-05: Versionar manual con acto administrativo
**As a** Jefe de Talento Humano (P8),
**I want** versionar el manual de funciones con historial de cambios y acto administrativo soporte,
**So that** haya trazabilidad de cada modificacion.

**Acceptance Criteria:**
- Positivo: Al modificar un manual se crea nueva version con numero consecutivo
- Positivo: Sector publico: acto administrativo obligatorio (tipo resolucion/decreto, numero, fecha)
- Positivo: Sector privado: acto administrativo opcional, se registra quien aprueba y fecha
- Negativo: Sector publico: no se puede crear version sin acto administrativo
- Edge case: Version borrador que nunca se aprueba se puede eliminar

**Personas**: P8 (versiona), P4 (audita)

---

#### MF-06: Comparar versiones
**As a** Jefe de Talento Humano (P8),
**I want** comparar dos versiones de un manual de funciones (diff),
**So that** pueda ver que cambio entre versiones.

**Acceptance Criteria:**
- Positivo: Diff visual entre dos versiones seleccionadas, mostrando campos agregados/modificados/eliminados
- Negativo: No se puede comparar si solo existe una version

**Personas**: P8 (compara), P4 (audita)

---

#### MF-07: Generar PDF del manual
**As a** Jefe de Talento Humano (P8),
**I want** generar un PDF del manual de funciones completo de un cargo,
**So that** pueda imprimirlo o adjuntarlo a actos administrativos.

**Acceptance Criteria:**
- Positivo: PDF con logo de entidad, nomenclatura, proposito, funciones, competencias, requisitos, acto administrativo, version, fecha
- Positivo: Formato estandarizado segun Decreto 785/2005

**Personas**: P8 (genera)

---

#### MF-08: Reporte de cumplimiento de requisitos
**As a** Jefe de Talento Humano (P8),
**I want** ver un reporte de todos los empleados mostrando si cumplen o no los requisitos de su cargo,
**So that** pueda identificar brechas de cumplimiento a nivel organizacional.

**Acceptance Criteria:**
- Positivo: Listado con empleado, cargo, estado de cumplimiento (cumple/parcial/no cumple), detalle de brechas
- Positivo: Filtros por dependencia, estado de cumplimiento
- Positivo: Exportacion PDF y Excel
- Edge case: Cargos sin manual definido se marcan como "Sin requisitos definidos"

**Personas**: P8 (consulta), P4 (audita)

---

## GRUPO 2 — FUNDAMENTOS

---

### Epic E-Calendario: Calendario Institucional (F1.1)

#### CAL-01: Gestionar festivos nacionales
**As a** Administrador del Sistema (P3),
**I want** mantener una tabla de festivos nacionales colombianos pre-cargados (2024-2030),
**So that** el sistema calcule correctamente horas extras y dias habiles.

**Acceptance Criteria:**
- Positivo: Tabla pre-cargada con festivos nacionales (Ley 51 de 1983)
- Positivo: CRUD para agregar/editar/desactivar festivos
- Negativo: Festivo sin fecha o nombre genera error
- Edge case: Festivo que cae en domingo no se duplica

**Personas**: P3 (administra)

---

#### CAL-02: Festivos locales por sede
**As a** Administrador del Sistema (P3),
**I want** configurar festivos locales/departamentales por sede,
**So that** cada sede tenga su calendario correcto.

**Acceptance Criteria:**
- Positivo: Festivo local asociado a una o mas sedes
- Positivo: Se distingue visualmente de festivos nacionales
- Edge case: Empleado sin sede asignada solo ve festivos nacionales

**Personas**: P3 (configura)

---

#### CAL-03: Eventos institucionales
**As a** Jefe de Talento Humano (P8),
**I want** registrar eventos institucionales (capacitaciones, jornadas especiales),
**So that** se tenga un calendario unificado de la entidad.

**Acceptance Criteria:**
- Positivo: Evento con nombre, fecha, tipo, descripcion, aplica_como_no_laborable (boolean)
- Negativo: Evento sin nombre o fecha genera error

**Personas**: P8 (crea), P3 (administra)

---

#### CAL-04: Integracion con horas extras y vacaciones
**As a** Jefe de Nomina (P1),
**I want** que el calculo de horas extras (M32) y dias habiles de vacaciones (M08) use el calendario de festivos,
**So that** los calculos sean precisos segun la sede del empleado.

**Acceptance Criteria:**
- Positivo: Calculo de horas extras excluye festivos para determinar si es hora dominical/festiva
- Positivo: Calculo de dias habiles de vacaciones excluye festivos
- Edge case: Festivo local aplica solo a empleados de esa sede

**Personas**: P1 (ve calculo correcto)

---

### Epic E-Sedes: Sedes y Ubicaciones (F1.2)

#### SED-01: CRUD de sedes
**As a** Administrador del Sistema (P3),
**I want** crear y gestionar sedes (nombre, tipo, direccion, ciudad, departamento, telefono),
**So that** la estructura fisica de la entidad este documentada.

**Acceptance Criteria:**
- Positivo: CRUD completo con validaciones de campos obligatorios
- Positivo: Tipos: principal, administrativa, punto de atencion
- Negativo: Sede sin nombre genera error
- Edge case: Solo puede existir una sede tipo "principal" activa

**Personas**: P3 (administra)

---

#### SED-02: Asignar sede a vinculacion
**As a** Jefe de Talento Humano (P8),
**I want** asignar una sede a la vinculacion de un empleado,
**So that** se sepa donde trabaja fisicamente cada empleado.

**Acceptance Criteria:**
- Positivo: Campo sede_id en vinculacion (M01), opcional
- Positivo: Historial de cambios de sede
- Edge case: Sede desactivada no se puede asignar a nuevas vinculaciones pero se mantiene en existentes

**Personas**: P8 (asigna)

---

#### SED-03: Sede con centro de costo
**As a** Administrador del Sistema (P3),
**I want** asociar un centro de costo (M31) a cada sede,
**So that** los costos se distribuyan correctamente por ubicacion.

**Acceptance Criteria:**
- Positivo: Campo centro_costo_id en sede, vinculado a M31
- Edge case: Sede sin centro de costo asignado genera advertencia

**Personas**: P3 (configura)

---

### Epic E-DatosInst: Datos Institucionales (F1.3)

#### DI-01: Gestionar datos de entidad
**As a** Administrador del Sistema (P3),
**I want** registrar los datos institucionales del tenant (NIT, razon social, representante legal, direccion, telefono, email, logo),
**So that** aparezcan en reportes y comprobantes.

**Acceptance Criteria:**
- Positivo: CRUD de datos con validacion de NIT colombiano
- Positivo: Logo uploadeable (JPG/PNG) a S3, usado en PDFs
- Negativo: NIT invalido genera error de validacion

**Personas**: P3 (administra)

---

#### DI-02: Multi-entidad por tenant
**As a** Administrador del Sistema (P3),
**I want** que un tenant pueda tener multiples entidades,
**So that** grupos empresariales puedan gestionarse desde un solo tenant.

**Acceptance Criteria:**
- Positivo: Multiples entidades por tenant, cada una con sus datos
- Positivo: Vinculaciones asociadas a una entidad especifica
- Edge case: Tenant con una sola entidad funciona igual que antes (retrocompatible)

**Personas**: P3 (configura)

---

### Epic E-Organigrama: Estructura Organizacional (F2)

#### ORG-01: CRUD de dependencias
**As a** Administrador del Sistema (P3),
**I want** crear y gestionar dependencias con jerarquia (parent_id), codigo, sigla, nivel y tipo,
**So that** la estructura organizacional este documentada.

**Acceptance Criteria:**
- Positivo: Dependencia con nombre, codigo, sigla, nivel (Despacho/Secretaria/Subsecretaria/Direccion/Subdireccion/Grupo), tipo, parent_id
- Positivo: Jerarquia ilimitada en profundidad
- Negativo: Codigo duplicado en el mismo tenant genera error
- Edge case: Dependencia raiz (sin parent) es el Despacho

**Personas**: P3 (administra)

---

#### ORG-02: Asignar responsable y centro de costo
**As a** Administrador del Sistema (P3),
**I want** asignar un responsable (vinculacion_id) y centro de costo a cada dependencia,
**So that** cada area tenga un jefe y presupuesto asignado.

**Acceptance Criteria:**
- Positivo: responsable_vinc_id referencia a vinculacion activa en M01
- Positivo: centro_costo_id referencia a M31
- Edge case: Dependencia sin responsable se muestra con indicador "Vacante"

**Personas**: P3 (configura), P8 (consulta)

---

#### ORG-03: Vincular cargo con dependencia
**As a** Administrador del Sistema (P3),
**I want** que cada cargo pertenezca a una dependencia,
**So that** la planta de cargos este distribuida en el organigrama.

**Acceptance Criteria:**
- Positivo: Campo dependencia_id en cargo (M01)
- Positivo: Lista de cargos por dependencia disponible
- Edge case: Cargo sin dependencia se muestra como "Sin asignar"

**Personas**: P3 (configura)

---

#### ORG-04: Visualizacion de organigrama
**As a** Directivo (P5),
**I want** ver el organigrama como arbol interactivo con busqueda y filtros,
**So that** pueda entender la estructura de la entidad.

**Acceptance Criteria:**
- Positivo: Vista arbol expandible/colapsable en frontend
- Positivo: Busqueda por nombre de dependencia o responsable
- Positivo: Filtros por nivel y secretaria
- Positivo: Click en dependencia muestra detalle (responsable, cargos, empleados)
- Edge case: Organigrama sin dependencias muestra mensaje vacio

**Personas**: P5 (consulta), P8 (consulta), P4 (audita)

---

#### ORG-05: Reportes organizacionales
**As a** Jefe de Talento Humano (P8),
**I want** generar reportes de estructura (completa PDF, distribucion por niveles, dependencias sin responsable),
**So that** tenga visibilidad organizacional.

**Acceptance Criteria:**
- Positivo: PDF de estructura completa con jerarquia
- Positivo: Reporte de distribucion de empleados por nivel
- Positivo: Lista de dependencias sin responsable asignado

**Personas**: P8 (genera), P4 (audita)

---

### Epic E-PlantaCargos: Planta de Cargos Mejorada (F3)

#### PC-01: Grados y niveles salariales
**As a** Administrador del Sistema (P3),
**I want** configurar escalafon salarial con nivel, grado, denominacion, asignacion basica y vigencia,
**So that** los salarios se asignen segun grado (Decreto 1042/1978 para sector publico).

**Acceptance Criteria:**
- Positivo: CRUD de grado_salarial con vigencia (desde fecha)
- Positivo: Decreto 1042 pre-cargable como datos iniciales
- Positivo: Escalas personalizables para sector privado
- Negativo: Grado duplicado (mismo nivel+grado+vigencia) genera error
- Edge case: Multiples vigencias del mismo grado se manejan con la mas reciente como activa

**Personas**: P3 (configura)

---

#### PC-02: Clasificacion de empleos
**As a** Administrador del Sistema (P3),
**I want** clasificar empleos por naturaleza (carrera administrativa, libre nombramiento, provisional, temporal),
**So that** se identifique el tipo de vinculacion de cada cargo.

**Acceptance Criteria:**
- Positivo: Campo clasificacion_empleo en cargo (M01)
- Positivo: Catalogo predefinido: carrera_admin, libre_nombramiento, provisional, temporal
- Edge case: Clasificacion afecta reglas de evaluacion de desempeno (solo carrera admin se evalua segun CNSC)

**Personas**: P3 (configura)

---

#### PC-03: Nomenclatura DAFP
**As a** Administrador del Sistema (P3),
**I want** mantener un catalogo de nomenclatura DAFP con codigo y denominacion oficial,
**So that** los cargos del sector publico cumplan con la nomenclatura oficial.

**Acceptance Criteria:**
- Positivo: Catalogo DAFP pre-cargable (CSV/JSON)
- Positivo: Campo codigo_dafp y denominacion_dafp en cargo (M01)
- Edge case: Sector privado puede ignorar nomenclatura DAFP

**Personas**: P3 (administra)

---

#### PC-04: Planta global y estructural
**As a** Jefe de Talento Humano (P8),
**I want** ver la planta global (cantidad total de cargos por tipo) y planta estructural (distribucion por dependencia),
**So that** tenga visibilidad de la capacidad y vacantes.

**Acceptance Criteria:**
- Positivo: Planta global: resumen por clasificacion de empleo con total de cargos creados vs ocupados
- Positivo: Planta estructural: cargos por dependencia con estado (ocupado/vacante)
- Positivo: Reporte de vacantes (cargos sin vinculacion activa)
- Positivo: Exportacion PDF y Excel

**Personas**: P8 (consulta), P4 (audita)

---

## GRUPO 3 — AVANZADOS

---

### Epic E-Integraciones: Integraciones (F7)

#### INT-01: Exportacion SIGEP
**As a** Jefe de Talento Humano (P8),
**I want** exportar datos de empleados en formato SIGEP II,
**So that** cumpla con la obligacion de reporte al SIGEP.

**Acceptance Criteria:**
- Positivo: Archivo generado con mapeo de campos sistema -> SIGEP
- Positivo: Validacion pre-exportacion de datos requeridos
- Negativo: Campos obligatorios SIGEP vacios generan advertencia en reporte de validacion

**Personas**: P8 (exporta)

---

#### INT-02: Exportacion DAFP
**As a** Jefe de Talento Humano (P8),
**I want** exportar estructura de planta de personal en formato DAFP,
**So that** cumpla con reportes al Departamento Administrativo de la Funcion Publica.

**Acceptance Criteria:**
- Positivo: Formato oficial DAFP generado con planta global y estructural
- Negativo: Sin datos de planta configurados, genera archivo vacio con advertencia

**Personas**: P8 (exporta)

---

#### INT-03: Workflow configurable
**As a** Administrador del Sistema (P3),
**I want** configurar flujos de aprobacion con estados, transiciones y responsables,
**So that** procesos como situaciones administrativas, evaluaciones y convocatorias tengan flujos personalizables.

**Acceptance Criteria:**
- Positivo: Disenador de flujo: estados, transiciones, condiciones, responsable por transicion
- Positivo: Aplicable a: situaciones admin, evaluaciones, convocatorias, dotacion
- Negativo: Flujo sin estado inicial o final genera error de validacion
- Edge case: Flujo aplicado a entidades existentes no afecta las que ya estan en proceso

**Personas**: P3 (configura)

---

#### INT-04: Notificaciones in-app y email
**As a** Empleada (P6),
**I want** recibir notificaciones cuando hay acciones pendientes (evaluar compromisos, situacion por vencer, dotacion pendiente),
**So that** no se me pasen plazos importantes.

**Acceptance Criteria:**
- Positivo: Notificaciones in-app en campana del header del frontend
- Positivo: Email opcional (SMTP configurable por tenant)
- Positivo: Tipos: vencimiento, aprobacion pendiente, nueva asignacion
- Negativo: Sin SMTP configurado, solo notificaciones in-app

**Personas**: P6 (recibe), P5 (recibe), P8 (recibe)

---

### Epic E-Reportes: Reportes y BI (F8)

#### REP-01: Reportes operacionales
**As a** Jefe de Talento Humano (P8),
**I want** generar listados filtrados de empleados por dependencia, cargo, estado, sede,
**So that** tenga informacion operativa actualizada.

**Acceptance Criteria:**
- Positivo: Filtros combinables, resultados paginados
- Positivo: Exportacion PDF y Excel
- Positivo: Incluye cargos vacantes

**Personas**: P8 (genera)

---

#### REP-02: Reportes gerenciales
**As a** Directivo (P5),
**I want** ver reportes de costo de nomina por dependencia, tendencias y comparativos,
**So that** tome decisiones informadas sobre recursos humanos.

**Acceptance Criteria:**
- Positivo: Costo por dependencia con desglose devengos/deducciones
- Positivo: Comparativo periodo actual vs anterior
- Positivo: Graficos de tendencias

**Personas**: P5 (consulta), P8 (genera)

---

#### REP-03: Reportes legales
**As a** Jefe de Talento Humano (P8),
**I want** generar reportes de cumplimiento Ley 617 y certificaciones para Contraloria,
**So that** cumpla con obligaciones de reporte a entes de control.

**Acceptance Criteria:**
- Positivo: Reporte Ley 617 con limites de gasto de funcionamiento
- Positivo: Certificaciones de planta para Contraloria
- Positivo: Estructura de planta para entes de control

**Personas**: P8 (genera), P4 (valida)

---

#### REP-04: Dashboards configurables
**As a** Jefe de Talento Humano (P8),
**I want** ver dashboards con KPIs por modulo (dotacion, evaluaciones, situaciones, vacantes),
**So that** tenga una vista ejecutiva del estado de la gestion de talento.

**Acceptance Criteria:**
- Positivo: KPIs: % cumplimiento dotacion, % evaluaciones completadas, situaciones activas, vacantes
- Positivo: Semaforos de cumplimiento (verde/amarillo/rojo)
- Positivo: Graficos interactivos (barras, pie, tendencias)

**Personas**: P8 (consulta), P5 (consulta su area)

---

#### REP-05: Medios magneticos DIAN
**As a** Jefe de Nomina (P1),
**I want** generar archivos de medios magneticos DIAN (Formato 2276, informacion exogena anual),
**So that** cumpla con la obligacion tributaria anual.

**Acceptance Criteria:**
- Positivo: Formato 2276 generado con datos consolidados del anio fiscal
- Positivo: Validacion pre-generacion de datos requeridos (NIT empleados, montos)
- Negativo: Datos incompletos generan reporte de errores previo al archivo final
- Edge case: Empleados con multiples vinculaciones en el anio se consolidan en un solo registro

**Personas**: P1 (genera), P4 (valida)

---

## Resumen de Stories

| Epic | Modulo | Num Stories | Personas involucradas |
|---|---|---|---|
| E-HojaVida | F4.1 | 8 | P8, P6, P4 |
| E-Seleccion | F4.2 | 6 | P8, P4 |
| E-SituacionesAdmin | F4.3 | 7 | P8, P1, P6, P4, P3 |
| E-Expediente | F4.5 | 5 | P8, P6, P4 |
| E-Dotacion | F4.6 | 7 | P8, P3, P5, P4 |
| E-EvalDesempeno | F5 | 8 | P8, P5, P6, P3, P4 |
| E-Manuales | F6 | 8 | P8, P3, P4 |
| E-Calendario | F1.1 | 4 | P3, P8, P1 |
| E-Sedes | F1.2 | 3 | P3, P8 |
| E-DatosInst | F1.3 | 2 | P3 |
| E-Organigrama | F2 | 5 | P3, P5, P8, P4 |
| E-PlantaCargos | F3 | 4 | P3, P8, P4 |
| E-Integraciones | F7 | 4 | P8, P3, P6, P5 |
| E-Reportes | F8 | 5 | P8, P5, P1, P4 |
| **TOTAL** | | **76** | |

## Compliance INVEST

Todas las stories cumplen:
- **I**ndependent: Cada story puede implementarse sin dependencia directa de otra (excepto cross-references documentados)
- **N**egotiable: Acceptance criteria permiten negociar alcance
- **V**aluable: Cada story entrega valor al usuario final
- **E**stimable: Alcance claro para estimacion
- **S**mall: Granularidad fina (una funcionalidad por story)
- **T**estable: Acceptance criteria incluyen escenarios positivos, negativos y edge cases verificables
