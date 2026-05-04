# Component Dependencies — Ciclo 2: Gestion Humana

## Dependency Matrix

```
                        DEPENDS ON -->
                   STORAGE  PERSONA  CARGO  VACAC  C.COSTO  COMP   HV    MF    SEDE  TENANT  AUDIT
C-HOJA-VIDA          X        X                              X                          X       
C-SELECCION          X        X                                     X                   X
C-SITUACION-ADMIN             X               X                                         X       X
C-EXPEDIENTE         X        X                                                         X       X
C-DOTACION           X        X                                                         X
C-CATALOGO-COMP                                                                         X
C-EVALUACION         X        X                              X           X              X       X
C-MANUAL-FUNCIONES            X       X                      X     X                    X
C-CALENDARIO                                                                     X      X
C-SEDE                                               X                                  X
C-ENTIDAD            X                                                                  X
C-ORGANIGRAMA                         X              X                           X      X
C-PLANTA-CARGOS                       X                                                 X
C-INTEGRACION                 X       X                                          X      X
C-REPORTES-BI        (read-only access to all components)
```

Leyenda columnas:
- STORAGE = C-STORAGE (S3)
- PERSONA = C-PERSONA (M01)
- CARGO = C-CARGO (M01)
- VACAC = C-VACACIONES (M08)
- C.COSTO = C-CENTRO-COSTO (M31)
- COMP = C-CATALOGO-COMPETENCIA
- HV = C-HOJA-VIDA
- MF = C-MANUAL-FUNCIONES
- SEDE = C-SEDE
- TENANT = C-TENANT
- AUDIT = C-AUDIT

## Dependency Graph (by Bounded Context)

```
+-------------------+     +-------------------+     +-------------------+
| BC1 - Security    |     | BC2 - Payroll     |     | BC3 - Talento     |
| (extension)       |     | Core (existente)  |     | Humano            |
|                   |     |                   |     |                   |
| C-STORAGE --------|-----|-------------------|---->| C-HOJA-VIDA       |
| C-TENANT ---------|-----|-------------------|---->| C-SELECCION       |
| C-AUDIT ----------|-----|-------------------|---->| C-SITUACION-ADMIN |
|                   |     | C-PERSONA --------|---->| C-EXPEDIENTE      |
|                   |     | C-CARGO ----------|---->| C-DOTACION        |
|                   |     | C-VACACIONES -----|---->|                   |
|                   |     | C-CENTRO-COSTO ---|---->|                   |
+-------------------+     +-------------------+     +-------------------+
                                                            |
                                                            v
+-------------------+     +-------------------+     +-------------------+
| BC6 - Integ/Rep   |     | BC5 - Estructura  |     | BC4 - Evaluacion  |
|                   |     | Organizacional    |     | y Competencias    |
|                   |     |                   |     |                   |
| C-INTEGRACION <---|-----| C-CALENDARIO      |     | C-CATALOGO-COMP <-|-- shared
| C-REPORTES-BI <---|-----| C-SEDE            |     | C-EVALUACION      |
|   (reads all)     |     | C-ENTIDAD         |     | C-MANUAL-FUNC     |
|                   |     | C-ORGANIGRAMA     |     |                   |
|                   |     | C-PLANTA-CARGOS   |     |                   |
+-------------------+     +-------------------+     +-------------------+
```

## Cross-References Criticas

| Desde | Hacia | Tipo | Descripcion |
|---|---|---|---|
| C-HOJA-VIDA | C-MANUAL-FUNCIONES | cross-ref | Validacion de cumplimiento de requisitos (HV-08, MF-04) |
| C-MANUAL-FUNCIONES | C-HOJA-VIDA | cross-ref | Reporte de cumplimiento (MF-08) |
| C-EVALUACION | C-MANUAL-FUNCIONES | dependency | Competencias por cargo para evaluacion (ED-05) |
| C-EVALUACION | C-CATALOGO-COMPETENCIA | dependency | Catalogo compartido de competencias |
| C-MANUAL-FUNCIONES | C-CATALOGO-COMPETENCIA | dependency | Competencias por cargo |
| C-SITUACION-ADMIN | C-VACACIONES (M08) | link | Vista unificada de situaciones (SA-07) |
| C-SITUACION-ADMIN | C-PERSONA (M03) | extension | Extiende Encargo con nuevos tipos (SA-01) |
| C-CALENDARIO | C-NOVEDADES (M32) | integration | Festivos para calculo horas extras (CAL-04) |
| C-CALENDARIO | C-VACACIONES (M08) | integration | Dias habiles para vacaciones (CAL-04) |
| C-ORGANIGRAMA | C-CARGO (M01) | extension | Campo dependencia_id en cargo (ORG-03) |
| C-PLANTA-CARGOS | C-CARGO (M01) | extension | Campos grado, clasificacion, codigo_dafp (PC-01/02/03) |
| C-SEDE | C-PERSONA (M01) | extension | Campo sede_id en vinculacion (SED-02) |

## Data Flow Patterns

### Pattern 1: Upload de Archivo (usado por HV, Expediente, Dotacion, Evaluacion, Entidad)
```
Client -> API Router -> [Module]Service -> StorageService.validate_file()
                                        -> StorageService.upload()
                                        -> [Module]Repository.save(metadata + s3_key)
                                        -> AuditLogger.log()
```

### Pattern 2: Descarga Segura
```
Client -> API Router -> [Module]Service -> [Module]Repository.get(doc_id)
                                        -> StorageService.generate_presigned_url(key)
                                        -> return URL (expires in 1h)
```

### Pattern 3: State Machine (Situaciones Admin, Convocatorias, Evaluaciones, Ordenes Compra)
```
Client -> API Router -> [Module]Service.cambiar_estado(id, nuevo_estado)
                        -> StateMachine.validar_transicion(actual, nuevo)
                        -> [Module]Repository.update(estado=nuevo)
                        -> AuditLogger.log(tabla, id, UPDATE, {estado_antes, estado_despues})
                        -> NotificacionService.crear(...) [si aplica]
```

### Pattern 4: Validacion Cruzada (HV vs Requisitos)
```
API Router -> ManualFuncionesService.validar_empleado_vs_requisitos(manual_id, persona_id)
           -> HojaVidaService.obtener_hoja_vida_completa(persona_id)
           -> ManualRepository.obtener_requisitos(manual_id)
           -> ManualRepository.obtener_equivalencias(manual_id)
           -> Comparar + aplicar equivalencias
           -> return ResultadoCumplimiento
```

## Campos Nuevos en Tablas Existentes

| Tabla Existente | Campo Nuevo | Tipo | Fase |
|---|---|---|---|
| vinculacion | sede_id | UUID FK -> sede | F1.2 |
| cargo | dependencia_id | UUID FK -> dependencia | F2 |
| cargo | grado_salarial_id | UUID FK -> grado_salarial | F3 |
| cargo | clasificacion_empleo_id | UUID FK -> clasificacion_empleo | F3 |
| cargo | codigo_dafp | VARCHAR | F3 |
| cargo | denominacion_dafp | VARCHAR | F3 |
| encargo (M03) | tipo_situacion | VARCHAR (nuevos tipos) | F4.3 |
| encargo (M03) | acto_administrativo | VARCHAR | F4.3 |
| encargo (M03) | motivo | TEXT | F4.3 |
| encargo (M03) | decreto_ref | VARCHAR | F4.3 |
