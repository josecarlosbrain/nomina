# Business Rules — Unit-G1S1: Hoja de Vida + Expediente + Storage

## BR-HV: Hoja de Vida

### BR-HV-01: Formacion en curso
- Si `fecha_grado` es null O `fecha_grado` > hoy, la formacion se marca como `en_curso = true`
- Formacion en curso NO cuenta para validacion de cumplimiento de requisitos del cargo
- Formacion en curso SI aparece en la hoja de vida con indicador visual

### BR-HV-02: Calculo de meses de experiencia
- Para experiencia con `fecha_hasta` != null: meses = diferencia en meses entre fecha_desde y fecha_hasta
- Para experiencia con `fecha_hasta` == null (actual): meses = diferencia en meses entre fecha_desde y hoy
- Experiencias solapadas en el tiempo NO suman doble — se calcula el rango total cubierto
- El calculo usa meses de 30 dias (estandar colombiano)

### BR-HV-03: Meses de experiencia por tipo
- `total_meses_experiencia`: suma de todas las experiencias (publica + privada + independiente)
- `total_meses_experiencia_publica`: solo experiencias tipo PUBLICA
- `total_meses_experiencia_privada`: solo experiencias tipo PRIVADA
- Experiencia INDEPENDIENTE cuenta en total pero NO en publica ni privada

### BR-HV-04: Nivel educativo maximo
- Se determina el nivel educativo mas alto (mayor `orden`) entre todas las formaciones completadas (no en curso) de la persona
- Si no tiene formacion completada, `nivel_educativo_maximo` es null

### BR-HV-05: Tarjeta profesional unica
- Una persona solo puede tener UNA tarjeta profesional activa (numero unico por tenant)
- Si la tarjeta tiene `vigencia_hasta` < hoy, se marca como "Vencida" (estado derivado, no campo)
- Tarjeta vencida genera alerta visual pero no bloquea operaciones

### BR-HV-06: Competencia unica por persona
- Una persona no puede tener registrada la misma competencia dos veces (unique: persona_id + competencia_id)
- El nivel de dominio se puede actualizar
- La certificacion asociada es opcional y referencia a CertificacionEmpleado

### BR-HV-07: Certificacion con vigencia
- Si `vigencia_hasta` is not null AND `vigencia_hasta` < hoy, la certificacion se muestra con indicador "Vencida"
- Certificaciones vencidas SI aparecen en la hoja de vida pero con marcador visual

### BR-HV-08: Validacion de cumplimiento de requisitos
- Cross-reference entre hoja de vida del empleado y requisitos del cargo (ManualFunciones, Unit-G1S5)
- Si el cargo no tiene ManualFunciones con requisitos definidos, resultado = "Requisitos no definidos" (no es error)
- Comparacion de educacion: nivel_educativo_maximo del empleado >= nivel_requerido (por orden)
- Comparacion de experiencia: total_meses >= meses_requeridos (por tipo si aplica)
- Si cumplimiento directo es parcial, se aplican equivalencias configuradas

### BR-HV-09: Equivalencias configurables
- Cada tenant configura su propia tabla de equivalencias en el ManualFunciones (Unit-G1S5)
- Formato: "X meses de experiencia tipo Y equivalen a nivel educativo Z"
- Las equivalencias se aplican solo cuando el cumplimiento directo es parcial o no cumple
- Si un empleado cumple por equivalencia, el resultado es CUMPLE pero se marca con indicador "Por equivalencia"
- Sin equivalencias configuradas, no se aplican y resultado es el cumplimiento directo

### BR-HV-10: Foto del empleado
- Formatos aceptados: JPEG, PNG
- Tamano maximo: 5MB (diferente al 10MB de documentos generales)
- Se almacena en S3 bajo prefijo `/fotos/`
- Object key: `{tenant_id}/fotos/{persona_id}.{ext}`
- Si se sube nueva foto, se sobreescribe la anterior (mismo key)

---

## BR-EXP: Expediente Digital

### BR-EXP-01: Tipos de archivo permitidos
- `application/pdf`
- `image/jpeg`
- `image/png`
- Otros tipos son rechazados con error descriptivo

### BR-EXP-02: Tamano maximo
- 10MB por archivo
- Archivos mayores se rechazan antes del upload a S3

### BR-EXP-03: Object key en S3
- Formato: `{tenant_id}/expedientes/{vinculacion_id}/{uuid_documento}.{ext}`
- El UUID del documento se genera al crear, no es el nombre original del archivo
- Esto previene colisiones y caracteres especiales

### BR-EXP-04: URLs pre-firmadas
- Expiracion default: 3600 segundos (1 hora)
- Configurable por tenant (minimo 300s, maximo 86400s)
- URL expirada retorna HTTP 403 de S3

### BR-EXP-05: Tipo "Otro" requiere descripcion
- Si `tipo_documento` == OTRO, el campo `descripcion` es obligatorio
- Para otros tipos, `descripcion` es opcional

### BR-EXP-06: Vinculacion con entidades
- Un documento puede estar vinculado a multiples entidades (N:M via VinculacionDocumento)
- Tipos de entidad soportados: `situacion_admin`, `formacion`, `experiencia`, `certificacion`
- La vinculacion es referencial (no FK en DB, por flexibilidad polimorfic)
- Eliminar la entidad vinculada NO elimina el documento ni la vinculacion (soft reference)

### BR-EXP-07: Busqueda
- Busqueda por texto en campos `nombre` y `descripcion` (ILIKE)
- Filtros combinables: tipo_documento, rango de fechas (fecha_documento), vinculacion_id
- Resultados paginados, ordenados por fecha_documento DESC por defecto
- Sin resultados: retorna lista vacia (no error)

---

## BR-STG: Storage (S3)

### BR-STG-01: Estructura de bucket
- Un solo bucket por ambiente (dev, prod)
- Prefijos por tipo: `/fotos/`, `/expedientes/`, `/evidencias/`, `/constancias/`, `/logos/`
- Object key siempre incluye tenant_id como primer segmento

### BR-STG-02: Validacion pre-upload
- Validar content_type contra lista de tipos permitidos (por contexto)
- Validar tamano contra maximo permitido (por contexto)
- Rechazar con ValidationError antes de intentar upload a S3

### BR-STG-03: Aislamiento por tenant
- Object keys siempre prefijados con tenant_id
- S3 bucket policy restringe acceso por IAM role
- URLs pre-firmadas se generan solo si el usuario tiene acceso al tenant (validado por RLS)

### BR-STG-04: Eliminacion
- Al eliminar un DocumentoExpediente, se elimina el objeto de S3 tambien
- Eliminacion es soft-delete en la tabla (campo deleted_at) + eliminacion real en S3
- El audit log registra la eliminacion con el usuario que la ejecuto
