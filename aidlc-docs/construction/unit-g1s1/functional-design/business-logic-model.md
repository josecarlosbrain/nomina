# Business Logic Model — Unit-G1S1: Hoja de Vida + Expediente + Storage

## BLM-1: Registrar Formacion Academica

```
INPUT: persona_id, FormacionAcademicaDTO {titulo, institucion, fecha_grado?, nivel_educativo_id, snies?, modalidad?, duracion_semestres?, pais?, adjunto_diploma?}

PROCESS:
1. Validar persona_id existe en tenant actual (RLS)
2. Validar nivel_educativo_id existe en NivelEducativo del tenant
3. Determinar en_curso:
   - IF fecha_grado is null OR fecha_grado > today() THEN en_curso = true
   - ELSE en_curso = false
4. IF adjunto_diploma provided:
   a. StorageService.validate_file(adjunto, content_type, ['application/pdf', 'image/jpeg', 'image/png'], max_size=10)
   b. key = StorageService.upload("expedientes", tenant_id, filename, content, content_type)
   c. adjunto_diploma_key = key
5. Crear FormacionAcademica entity
6. Persistir via FormacionRepository
7. AuditLogger.log("formacion_academica", id, INSERT, ...)

OUTPUT: FormacionAcademica
ERRORS:
- PersonaNotFound: persona_id no existe o no pertenece al tenant
- NivelEducativoNotFound: nivel_educativo_id invalido
- FileValidationError: tipo o tamano de archivo invalido
```

## BLM-2: Registrar Experiencia Laboral

```
INPUT: persona_id, ExperienciaLaboralDTO {cargo, entidad, funciones?, fecha_desde, fecha_hasta?, tipo}

PROCESS:
1. Validar persona_id existe en tenant actual
2. IF fecha_hasta is not null:
   a. Validar fecha_hasta > fecha_desde
3. Determinar es_actual:
   - IF fecha_hasta is null THEN es_actual = true ELSE es_actual = false
4. Crear ExperienciaLaboral entity
5. Persistir via ExperienciaRepository

OUTPUT: ExperienciaLaboral
ERRORS:
- PersonaNotFound
- ValidationError: fecha_hasta <= fecha_desde
```

## BLM-3: Calcular Meses de Experiencia Total

```
INPUT: persona_id, tipo_filtro? (PUBLICA | PRIVADA | INDEPENDIENTE | null)

PROCESS:
1. Obtener todas las experiencias de la persona (filtrar por tipo si se especifica)
2. Para cada experiencia:
   a. fin = fecha_hasta if not null else today()
   b. meses = (fin.year - fecha_desde.year) * 12 + (fin.month - fecha_desde.month)
3. Detectar solapamientos:
   a. Ordenar experiencias por fecha_desde ASC
   b. Merge intervals solapados (union de rangos)
   c. Recalcular meses sobre rangos mergeados
4. Retornar total de meses

OUTPUT: int (meses totales sin solapamiento)

NOTA: El merge de intervalos evita contar doble periodos donde
      la persona trabajo en dos lugares simultaneamente.
```

## BLM-4: Obtener Hoja de Vida Completa

```
INPUT: persona_id

PROCESS:
1. Obtener persona de M01
2. Obtener foto URL (si existe):
   a. key = "{tenant_id}/fotos/{persona_id}.*"
   b. IF exists: url = StorageService.generate_presigned_url(key)
3. Obtener formacion: FormacionRepository.listar(persona_id) ORDER BY fecha_grado DESC
4. Obtener experiencia: ExperienciaRepository.listar(persona_id) ORDER BY fecha_desde DESC
5. Obtener tarjeta: TarjetaProfesionalRepository.obtener(persona_id)
6. Obtener competencias: CompetenciaEmpleadoRepository.listar(persona_id)
7. Obtener certificaciones: CertificacionRepository.listar(persona_id)
8. Calcular totales:
   a. total_meses_experiencia = BLM-3(persona_id, null)
   b. total_meses_experiencia_publica = BLM-3(persona_id, PUBLICA)
   c. total_meses_experiencia_privada = BLM-3(persona_id, PRIVADA)
   d. nivel_educativo_maximo = max(formacion.nivel_educativo.orden) WHERE en_curso = false

OUTPUT: HojaVidaCompleta
```

## BLM-5: Generar PDF de Hoja de Vida

```
INPUT: persona_id

PROCESS:
1. hv = BLM-4(persona_id) -> HojaVidaCompleta
2. entidad = EntidadService.obtener_actual() -> logo, razon_social (Unit-G2S1, stub hasta entonces)
3. Generar PDF con ReportLab:
   a. Header: logo de entidad, titulo "HOJA DE VIDA", fecha de generacion
   b. Seccion 1: Datos personales (nombre, cedula, foto)
   c. Seccion 2: Formacion academica (tabla: titulo, institucion, nivel, fecha, estado)
   d. Seccion 3: Experiencia laboral (tabla: cargo, entidad, tipo, desde-hasta, meses)
   e. Seccion 4: Tarjeta profesional (si existe)
   f. Seccion 5: Competencias (tabla: nombre, tipo, nivel dominio)
   g. Seccion 6: Certificaciones (tabla: nombre, entidad, fecha, vigencia)
   h. Footer: total experiencia, nivel educativo maximo
4. Filename: "HV_{cedula}_{YYYYMMDD}.pdf"

OUTPUT: bytes (PDF content)
```

## BLM-6: Validar Cumplimiento de Requisitos del Cargo

```
INPUT: persona_id, cargo_id

PROCESS:
1. manual = ManualFuncionesService.obtener_vigente(cargo_id)
   - IF manual is null: return ResultadoCumplimiento(estado="requisitos_no_definidos", brechas=[], equivalencias=[])
2. requisitos = manual.requisitos  (nivel_educativo_minimo, areas_conocimiento, experiencia_minima_meses, tipo_experiencia)
3. hv = BLM-4(persona_id)

4. Evaluar educacion:
   a. nivel_requerido = requisitos.nivel_educativo_minimo (orden del NivelEducativo)
   b. nivel_actual = hv.nivel_educativo_maximo.orden (or 0 if null)
   c. cumple_educacion = nivel_actual >= nivel_requerido

5. Evaluar experiencia:
   a. meses_requeridos = requisitos.experiencia_minima_meses
   b. IF requisitos.tipo_experiencia is not null:
      - meses_actual = hv.total_meses_experiencia_{tipo}
   c. ELSE:
      - meses_actual = hv.total_meses_experiencia
   d. cumple_experiencia = meses_actual >= meses_requeridos

6. IF cumple_educacion AND cumple_experiencia:
   - estado = CUMPLE
7. ELIF NOT cumple_educacion AND NOT cumple_experiencia:
   - Intentar equivalencias (BLM-7)
8. ELSE:
   - estado = PARCIAL
   - Registrar brechas

9. Generar lista de brechas:
   - IF NOT cumple_educacion: brecha("educacion", requerido=nivel_req.nombre, actual=nivel_act.nombre)
   - IF NOT cumple_experiencia: brecha("experiencia", requerido=f"{meses_req} meses", actual=f"{meses_act} meses")

OUTPUT: ResultadoCumplimiento {estado, brechas, equivalencias_aplicadas}
```

## BLM-7: Aplicar Equivalencias

```
INPUT: persona_id, cargo_id, requisitos, hoja_vida

PROCESS:
1. equivalencias = ManualFuncionesService.obtener_equivalencias(manual_id)
2. IF equivalencias is empty: return None (no se aplican)
3. Para cada equivalencia:
   a. Evaluar si la persona cumple la condicion de la equivalencia
   b. Ej: "24 meses de experiencia publica equivale a nivel Tecnologo"
      - IF hv.total_meses_experiencia_publica >= 24:
        - nivel_efectivo = max(nivel_actual, Tecnologo.orden)
4. Re-evaluar cumplimiento con niveles/meses ajustados por equivalencias
5. IF cumple con equivalencias:
   - estado = CUMPLE
   - equivalencias_aplicadas = [lista de equivalencias usadas]
6. ELSE:
   - estado = PARCIAL o NO_CUMPLE

OUTPUT: ResultadoCumplimiento (con equivalencias marcadas)
```

## BLM-8: Subir Documento al Expediente

```
INPUT: vinculacion_id, SubirDocumentoDTO {tipo_documento, nombre, descripcion?, fecha_documento, archivo, content_type}

PROCESS:
1. Validar vinculacion_id existe en tenant actual
2. IF tipo_documento == OTRO AND descripcion is null:
   - raise ValidationError("Descripcion obligatoria para tipo 'Otro'")
3. StorageService.validate_file(archivo, content_type, ALLOWED_TYPES, MAX_SIZE_MB=10)
4. doc_id = uuid4()
5. extension = content_type_to_extension(content_type)
6. s3_key = f"{tenant_id}/expedientes/{vinculacion_id}/{doc_id}.{extension}"
7. StorageService.upload_with_key(s3_key, archivo, content_type)
8. Crear DocumentoExpediente entity con s3_key, tamano_bytes=len(archivo)
9. Persistir via DocumentoRepository
10. AuditLogger.log("expediente_digital", doc_id, INSERT, ...)

OUTPUT: DocumentoExpediente
ERRORS:
- VinculacionNotFound
- ValidationError: tipo/tamano invalido, descripcion faltante para OTRO
```

## BLM-9: Descargar Documento (URL Pre-firmada)

```
INPUT: documento_id

PROCESS:
1. doc = DocumentoRepository.obtener(documento_id) — RLS valida tenant
2. IF doc is null: raise NotFound
3. expiration = TenantConfig.presigned_url_expiration (default 3600)
4. url = StorageService.generate_presigned_url(doc.s3_key, expiration)

OUTPUT: str (pre-signed URL)
```

## BLM-10: Buscar Documentos en Expediente

```
INPUT: BusquedaDocumentoDTO {vinculacion_id?, query?, tipo_documento?, fecha_desde?, fecha_hasta?, page, page_size}

PROCESS:
1. Construir query base con RLS (tenant_id)
2. IF vinculacion_id: filtrar por vinculacion
3. IF query: ILIKE en nombre y descripcion
4. IF tipo_documento: filtrar por tipo
5. IF fecha_desde/fecha_hasta: filtrar por fecha_documento BETWEEN
6. ORDER BY fecha_documento DESC
7. Paginar: OFFSET (page-1)*page_size LIMIT page_size

OUTPUT: PaginatedResult[DocumentoExpediente] {items, total, page, page_size}
```

## BLM-11: Vincular Documento con Entidad

```
INPUT: documento_id, entidad_tipo, entidad_id

PROCESS:
1. Validar documento_id existe en tenant
2. Validar entidad_tipo in ALLOWED_ENTITY_TYPES
3. Verificar unicidad: no existe vinculacion con misma combinacion
4. Crear VinculacionDocumento
5. Persistir

OUTPUT: VinculacionDocumento
ERRORS:
- DocumentoNotFound
- DuplicateVinculacion
```

## BLM-12: Subir Foto de Empleado

```
INPUT: persona_id, foto_bytes, content_type

PROCESS:
1. Validar persona_id existe en tenant
2. Validar content_type in ['image/jpeg', 'image/png']
3. Validar len(foto_bytes) <= 5 * 1024 * 1024 (5MB)
4. extension = "jpg" if content_type == "image/jpeg" else "png"
5. key = f"{tenant_id}/fotos/{persona_id}.{extension}"
6. StorageService.upload_with_key(key, foto_bytes, content_type)
   - Sobreescribe foto anterior si existe (mismo key)

OUTPUT: str (pre-signed URL de la foto subida)
```

---

## Orchestration: ExpedienteIntegradoOrchestrator

```
INPUT: vinculacion_id, SubirDocumentoDTO, entidad_referencia? {entidad_tipo, entidad_id}

PROCESS:
1. doc = BLM-8(vinculacion_id, dto)  # upload + persist
2. IF entidad_referencia:
   a. BLM-11(doc.id, entidad_referencia.entidad_tipo, entidad_referencia.entidad_id)

OUTPUT: DocumentoExpediente (con vinculacion si aplica)
```
