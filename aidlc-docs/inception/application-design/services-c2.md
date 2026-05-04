# Services — Ciclo 2: Gestion Humana

Servicios de orquestacion que coordinan multiples componentes para casos de uso de negocio.

---

## SVC-C2-1 — CicloEvaluacionOrchestrator
**Proposito**: Orquestar el ciclo completo de evaluacion de desempeno (Configuracion -> Concertacion -> Seguimiento -> Calificacion -> Cerrado).

**Componentes que coordina**: C-EVALUACION, C-CATALOGO-COMPETENCIA, C-MANUAL-FUNCIONES, C-PERSONA, C-STORAGE, C-NOTIFICACION, C-AUDIT

**Flujo de orquestacion**:
```
1. EvaluacionService.crear_periodo(data) -> periodo en estado CONFIGURACION
2. EvaluacionService.configurar_escala(periodo_id, escalas)
3. EvaluacionService.configurar_pesos(periodo_id, peso_comp, peso_compet)
4. ManualFuncionesService.obtener_competencias_por_cargo(cargo_id) -> competencias requeridas
5. EvaluacionService.cambiar_estado_periodo(CONCERTACION)
6. NotificacionService.crear(evaluadores, "Periodo de concertacion abierto")
7. [Per evaluado] EvaluacionService.concertar_compromisos(periodo_id, vinc_id, compromisos)
8. EvaluacionService.cambiar_estado_periodo(SEGUIMIENTO)
9. [Per evaluado] EvaluacionService.registrar_seguimiento(compromiso_id, avance, obs)
10. EvaluacionService.cambiar_estado_periodo(CALIFICACION)
11. [Per evaluado] EvaluacionService.evaluar_competencias(periodo_id, vinc_id, evals)
12. [Per evaluado] EvaluacionService.calificar(periodo_id, vinc_id, obs) -> calificacion
13. NotificacionService.crear(evaluado, "Su evaluacion ha sido calificada")
14. AuditLogger.log("calificacion", id, INSERT, ...)
15. EvaluacionService.cambiar_estado_periodo(CERRADO)
```

**Eventos**: `evaluacion.periodo_cerrado`, `evaluacion.calificacion_registrada`

**Manejo de errores**:
- Si paso 7 tiene pesos que no suman 100% -> ValidationError
- Si paso 12 intenta calificar sin compromisos -> ValidationError
- Si paso 15 intenta cerrar con evaluados pendientes -> lista de no_evaluados como advertencia (no bloquea)

---

## SVC-C2-2 — ProcesoSeleccionOrchestrator
**Proposito**: Orquestar el flujo completo desde convocatoria hasta vinculacion del seleccionado.

**Componentes que coordina**: C-SELECCION, C-MANUAL-FUNCIONES, C-PERSONA, C-STORAGE, C-AUDIT

**Flujo de orquestacion**:
```
1. SeleccionService.crear_convocatoria(data) -> convocatoria ABIERTA
2. ManualFuncionesService.obtener_vigente(cargo_id) -> requisitos auto-cargados
3. SeleccionService.cambiar_estado(INSCRIPCION)
4. [Per postulante] SeleccionService.registrar_postulante(conv_id, data)
5. SeleccionService.configurar_criterios(conv_id, criterios)
6. SeleccionService.cambiar_estado(EVALUACION)
7. [Per postulante] SeleccionService.evaluar_postulante(post_id, evaluaciones)
8. SeleccionService.obtener_ranking(conv_id) -> ranking
9. SeleccionService.cambiar_estado(SELECCION)
10. SeleccionService.seleccionar_postulante(conv_id, post_id) | declarar_desierta(conv_id, motivo)
11. SeleccionService.vincular_seleccionado(conv_id) -> vinculacion_id (crea persona + vinculacion en M01)
12. AuditLogger.log("convocatoria", id, CONFIRM, ...)
13. SeleccionService.generar_acta_pdf(conv_id)
```

**Manejo de errores**:
- Si paso 6 sin postulantes -> ValidationError
- Si paso 10 declara desierta -> estado CERRADA_DESIERTA, no ejecuta paso 11

---

## SVC-C2-3 — GestionSituacionOrchestrator
**Proposito**: Orquestar situaciones administrativas con validacion normativa e impacto en nomina.

**Componentes que coordina**: C-SITUACION-ADMIN, C-PERSONA, C-VACACIONES (M08), C-AUDIT, C-NOTIFICACION

**Flujo de orquestacion**:
```
1. SituacionAdminService.crear_situacion(vinc_id, data) -> situacion SOLICITADA
2. SituacionAdminService.validar_decreto_1083(tipo, duracion, vinc_id) -> validacion
3. IF validacion.errores -> abort con detalle de articulo del decreto
4. SituacionAdminService.cambiar_estado(APROBADA) + acto administrativo
5. SituacionAdminService.cambiar_estado(ACTIVA)
6. SituacionAdminService.calcular_impacto_nomina(situacion_id) -> novedad automatica
7. NotificacionService.crear(empleado, "Situacion administrativa registrada")
8. AuditLogger.log("situacion_admin", id, INSERT, ...)
9. [Async] Monitor alertas vencimiento cada dia
10. IF fecha_fin alcanzada -> SituacionAdminService.cambiar_estado(FINALIZADA)
```

**Integracion nomina**:
- Licencia no remunerada -> deduccion proporcional automatica
- Suspension -> deduccion total automatica
- Comision de servicios -> sin impacto salarial
- Encargo (existente M03) -> resolver_salario_efectivo (in dubio pro operario)

---

## SVC-C2-4 — ValidacionRequisitoOrchestrator
**Proposito**: Orquestar la validacion cruzada entre hoja de vida del empleado y requisitos del cargo.

**Componentes que coordina**: C-HOJA-VIDA, C-MANUAL-FUNCIONES, C-CATALOGO-COMPETENCIA

**Flujo de orquestacion**:
```
1. ManualFuncionesService.obtener_vigente(cargo_id) -> manual con requisitos
2. HojaVidaService.obtener_hoja_vida_completa(persona_id) -> formacion + experiencia
3. RequisitoService.obtener_equivalencias(manual_id) -> tabla de equivalencias
4. Comparar nivel educativo empleado vs requerido
5. Comparar meses experiencia vs requeridos (por tipo)
6. Aplicar equivalencias si cumplimiento directo es parcial
7. Retornar ResultadoCumplimiento {cumple, parcial, no_cumple, brechas[], equivalencias_aplicadas[]}
```

---

## SVC-C2-5 — ExpedienteIntegradoOrchestrator
**Proposito**: Orquestar la gestion de expediente digital con vinculacion automatica a entidades.

**Componentes que coordina**: C-EXPEDIENTE, C-STORAGE, C-SITUACION-ADMIN, C-HOJA-VIDA, C-AUDIT

**Flujo de orquestacion**:
```
1. StorageService.validate_file(archivo, content_type, allowed_types, max_size)
2. StorageService.upload(prefix, tenant_id, filename, content, content_type) -> storage_result
3. ExpedienteService.subir_documento(vinc_id, tipo, nombre, ..., storage_result.key)
4. IF entidad_referencia -> ExpedienteService.vincular_con_entidad(doc_id, entidad_tipo, entidad_id)
5. AuditLogger.log("expediente_digital", doc_id, INSERT, ...)
```

---

## Resumen de Servicios

| ID | Servicio | Componentes | Journey |
|---|---|---|---|
| SVC-C2-1 | CicloEvaluacionOrchestrator | C-EVALUACION, C-CATALOGO-COMPETENCIA, C-MANUAL-FUNCIONES, C-NOTIFICACION | Ciclo anual de evaluacion |
| SVC-C2-2 | ProcesoSeleccionOrchestrator | C-SELECCION, C-MANUAL-FUNCIONES, C-PERSONA | Convocatoria -> vinculacion |
| SVC-C2-3 | GestionSituacionOrchestrator | C-SITUACION-ADMIN, C-VACACIONES, C-NOTIFICACION | Situacion -> impacto nomina |
| SVC-C2-4 | ValidacionRequisitoOrchestrator | C-HOJA-VIDA, C-MANUAL-FUNCIONES, C-CATALOGO-COMPETENCIA | Validar empleado vs cargo |
| SVC-C2-5 | ExpedienteIntegradoOrchestrator | C-EXPEDIENTE, C-STORAGE, C-AUDIT | Upload + vinculacion auto |
