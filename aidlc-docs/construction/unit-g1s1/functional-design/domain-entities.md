# Domain Entities — Unit-G1S1: Hoja de Vida + Expediente + Storage

## Entity Relationship Overview

```
EmpleadoPersona (M01 existente)
  |
  +--< FormacionAcademica
  |     +--? adjunto_diploma (S3 key)
  |
  +--< ExperienciaLaboral
  |
  +--< TarjetaProfesional
  |
  +--< CompetenciaEmpleado
  |     +--- Competencia (catalogo, Unit-G1S4)
  |
  +--< CertificacionEmpleado
  |     +--? adjunto (S3 key)
  |
  +--? foto (S3 key)
  |
  Vinculacion (M01 existente)
    |
    +--< DocumentoExpediente
    |     +--- s3_key (S3 storage)
    |     +--< VinculacionDocumento (polimorfic link)
    |
    +--- Cargo (M01 existente)
          +--? ManualFunciones (Unit-G1S5, cross-ref)

NivelEducativo (catalogo configurable por tenant)

StorageFile (value object — no persistence propia)
```

---

## Entities

### FormacionAcademica
Registro de titulo academico de una persona.

| Campo | Tipo | Obligatorio | Descripcion |
|---|---|---|---|
| id | UUID | Si | PK |
| tenant_id | UUID | Si | RLS |
| persona_id | UUID FK | Si | Referencia a EmpleadoPersona |
| titulo | str(200) | Si | Nombre del titulo obtenido |
| institucion | str(200) | Si | Nombre de la institucion educativa |
| fecha_grado | date | No | Null si en curso |
| nivel_educativo_id | UUID FK | Si | Referencia a NivelEducativo |
| snies | str(20) | No | Codigo SNIES del programa |
| modalidad | enum | No | PRESENCIAL, VIRTUAL, DISTANCIA |
| duracion_semestres | int | No | Duracion del programa |
| pais | str(100) | No | Pais de la institucion (default: Colombia) |
| adjunto_diploma_key | str(500) | No | S3 object key del diploma |
| en_curso | bool | Si | Default: false. True si fecha_grado es null |
| created_at | datetime | Si | Auto |
| updated_at | datetime | Si | Auto |

**Invariantes:**
- Si `fecha_grado` es null, `en_curso` debe ser true
- Si `fecha_grado` es futuro, `en_curso` debe ser true
- `nivel_educativo_id` debe existir en catalogo del tenant

### ExperienciaLaboral
Registro de experiencia laboral de una persona.

| Campo | Tipo | Obligatorio | Descripcion |
|---|---|---|---|
| id | UUID | Si | PK |
| tenant_id | UUID | Si | RLS |
| persona_id | UUID FK | Si | Referencia a EmpleadoPersona |
| cargo | str(200) | Si | Cargo desempenado |
| entidad | str(200) | Si | Nombre de la entidad |
| funciones | text | No | Descripcion de funciones |
| fecha_desde | date | Si | Fecha de inicio |
| fecha_hasta | date | No | Null si es experiencia actual |
| tipo | enum | Si | PUBLICA, PRIVADA, INDEPENDIENTE |
| es_actual | bool | Si | Derivado: true si fecha_hasta is null |
| created_at | datetime | Si | Auto |
| updated_at | datetime | Si | Auto |

**Invariantes:**
- `fecha_hasta` > `fecha_desde` (si fecha_hasta no es null)
- Si `fecha_hasta` is null, `es_actual` = true

**Metodo calculado:**
- `meses_experiencia() -> int`: Si es_actual, calcula hasta hoy. Else, calcula diferencia en meses.

### TarjetaProfesional
Registro de tarjeta profesional de una persona.

| Campo | Tipo | Obligatorio | Descripcion |
|---|---|---|---|
| id | UUID | Si | PK |
| tenant_id | UUID | Si | RLS |
| persona_id | UUID FK | Si | Referencia a EmpleadoPersona |
| numero | str(50) | Si | Numero de tarjeta |
| entidad_expedidora | str(200) | Si | Entidad que la expide |
| fecha_expedicion | date | Si | Fecha de expedicion |
| vigencia_hasta | date | No | Null si es indefinida |
| created_at | datetime | Si | Auto |

**Invariantes:**
- `numero` unico por tenant (UNIQUE constraint tenant_id + numero)
- Si `vigencia_hasta` < hoy, estado derivado = "Vencida"

### CompetenciaEmpleado
Registro de competencia de un empleado (referencia al catalogo compartido).

| Campo | Tipo | Obligatorio | Descripcion |
|---|---|---|---|
| id | UUID | Si | PK |
| tenant_id | UUID | Si | RLS |
| persona_id | UUID FK | Si | Referencia a EmpleadoPersona |
| competencia_id | UUID FK | Si | Referencia a Competencia (catalogo Unit-G1S4) |
| nivel_dominio | enum | Si | BASICO, INTERMEDIO, AVANZADO, EXPERTO |
| certificacion_asociada_id | UUID FK | No | Referencia a CertificacionEmpleado |
| created_at | datetime | Si | Auto |

**Invariantes:**
- Combinacion unica: persona_id + competencia_id (un empleado no puede tener la misma competencia dos veces)

### CertificacionEmpleado
Registro de certificacion profesional de una persona.

| Campo | Tipo | Obligatorio | Descripcion |
|---|---|---|---|
| id | UUID | Si | PK |
| tenant_id | UUID | Si | RLS |
| persona_id | UUID FK | Si | Referencia a EmpleadoPersona |
| nombre | str(200) | Si | Nombre de la certificacion |
| entidad_certificadora | str(200) | Si | Entidad que certifica |
| fecha_obtencion | date | Si | Fecha en que se obtuvo |
| vigencia_hasta | date | No | Null si no expira |
| adjunto_key | str(500) | No | S3 object key del certificado |
| created_at | datetime | Si | Auto |

**Invariantes:**
- Si `vigencia_hasta` < hoy, estado derivado = "Vencida"

### NivelEducativo
Catalogo configurable por tenant de niveles de formacion academica.

| Campo | Tipo | Obligatorio | Descripcion |
|---|---|---|---|
| id | UUID | Si | PK |
| tenant_id | UUID | Si | RLS |
| nombre | str(100) | Si | Ej: Bachiller, Tecnico, Tecnologo, Profesional... |
| orden | int | Si | Jerarquia (1=mas bajo, 7+=mas alto) |
| activo | bool | Si | Default: true |
| created_at | datetime | Si | Auto |

**Invariantes:**
- `nombre` unico por tenant
- `orden` unico por tenant
- Se pre-cargan 7 niveles estandar al crear tenant: Bachiller(1), Tecnico(2), Tecnologo(3), Profesional(4), Especializacion(5), Maestria(6), Doctorado(7)

### DocumentoExpediente
Documento digital del expediente de un empleado.

| Campo | Tipo | Obligatorio | Descripcion |
|---|---|---|---|
| id | UUID | Si | PK |
| tenant_id | UUID | Si | RLS |
| vinculacion_id | UUID FK | Si | Referencia a Vinculacion (M01) |
| tipo_documento | enum | Si | ACTA_POSESION, RESOLUCION, CERTIFICACION, SOPORTE_FORMACION, EVALUACION, ACTO_ADMINISTRATIVO, OTRO |
| nombre | str(200) | Si | Nombre descriptivo |
| descripcion | text | No | Descripcion adicional |
| fecha_documento | date | Si | Fecha del documento original |
| s3_key | str(500) | Si | Object key en S3 |
| content_type | str(100) | Si | MIME type (application/pdf, image/jpeg, image/png) |
| tamano_bytes | int | Si | Tamano del archivo |
| usuario_upload_id | UUID | Si | Usuario que subio el documento |
| created_at | datetime | Si | Auto |

**Invariantes:**
- `content_type` in ['application/pdf', 'image/jpeg', 'image/png']
- `tamano_bytes` <= 10 * 1024 * 1024 (10MB)
- Si `tipo_documento` == OTRO, `descripcion` es obligatorio

### VinculacionDocumento
Tabla de vinculacion polimorfic entre DocumentoExpediente y otras entidades.

| Campo | Tipo | Obligatorio | Descripcion |
|---|---|---|---|
| id | UUID | Si | PK |
| tenant_id | UUID | Si | RLS |
| documento_id | UUID FK | Si | Referencia a DocumentoExpediente |
| entidad_tipo | str(50) | Si | Tipo de entidad vinculada (situacion_admin, formacion, experiencia, etc.) |
| entidad_id | UUID | Si | ID de la entidad vinculada |
| created_at | datetime | Si | Auto |

**Invariantes:**
- Combinacion unica: documento_id + entidad_tipo + entidad_id

---

## Value Objects

### StorageFile
Resultado de una operacion de upload a S3.

```python
@dataclass(frozen=True)
class StorageFile:
    key: str           # S3 object key (tenant_id/prefix/filename)
    content_type: str  # MIME type
    size_bytes: int    # File size
```

### ResultadoCumplimiento
Resultado de validacion de cumplimiento de requisitos del cargo.

```python
@dataclass(frozen=True)
class ResultadoCumplimiento:
    estado: EstadoCumplimiento  # CUMPLE, PARCIAL, NO_CUMPLE
    brechas: list[BrechaCumplimiento]
    equivalencias_aplicadas: list[EquivalenciaAplicada]

@dataclass(frozen=True)
class BrechaCumplimiento:
    tipo: str  # "educacion" | "experiencia"
    requerido: str
    actual: str
    detalle: str

@dataclass(frozen=True)
class EquivalenciaAplicada:
    descripcion: str
    resultado: str
```

### HojaVidaCompleta
Agregado de toda la informacion de hoja de vida.

```python
@dataclass(frozen=True)
class HojaVidaCompleta:
    persona: EmpleadoPersona
    foto_url: str | None
    formacion: list[FormacionAcademica]
    experiencia: list[ExperienciaLaboral]
    tarjeta_profesional: TarjetaProfesional | None
    competencias: list[CompetenciaEmpleado]
    certificaciones: list[CertificacionEmpleado]
    total_meses_experiencia: int
    total_meses_experiencia_publica: int
    total_meses_experiencia_privada: int
    nivel_educativo_maximo: NivelEducativo | None
```

---

## Enums

```python
class Modalidad(str, Enum):
    PRESENCIAL = "presencial"
    VIRTUAL = "virtual"
    DISTANCIA = "distancia"

class TipoExperiencia(str, Enum):
    PUBLICA = "publica"
    PRIVADA = "privada"
    INDEPENDIENTE = "independiente"

class NivelDominio(str, Enum):
    BASICO = "basico"
    INTERMEDIO = "intermedio"
    AVANZADO = "avanzado"
    EXPERTO = "experto"

class TipoDocumento(str, Enum):
    ACTA_POSESION = "acta_posesion"
    RESOLUCION = "resolucion"
    CERTIFICACION = "certificacion"
    SOPORTE_FORMACION = "soporte_formacion"
    EVALUACION = "evaluacion"
    ACTO_ADMINISTRATIVO = "acto_administrativo"
    OTRO = "otro"

class EstadoCumplimiento(str, Enum):
    CUMPLE = "cumple"
    PARCIAL = "parcial"
    NO_CUMPLE = "no_cumple"
```
