# Unit-M01 — Domain Entities

## Aggregate: Persona (root)

### Entity: EmpleadoPersona
| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| cedula | str(20) | Unique global, índice |
| tipo_doc | enum | CC \| CE \| TI \| PASAPORTE \| PEP |
| nombres | str(100) | Required |
| apellidos | str(100) | Required |
| fecha_nacimiento | date | Required |
| genero | enum | M \| F \| OTRO |
| created_at | datetime | UTC |

**Invariantes**:
- INV-PER-01: `cedula` única globalmente (no por tenant — la persona física es una sola)
- INV-PER-02: Una persona NUNCA se elimina, solo sus vinculaciones se cierran
- INV-PER-03: La búsqueda por cédula es obligatoria antes de crear (recuperación de historial)

## Aggregate: Vinculacion

### Entity: Vinculacion
| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| tenant_id | UUID | FK empresa, RLS |
| persona_id | UUID | FK empleado_persona |
| cargo_id | UUID | FK cargo |
| tipo_nomina_id | UUID | FK tipo_nomina (M05) |
| fecha_ingreso | date | Required |
| fecha_retiro | date \| null | null = activa |
| motivo_retiro | str \| null | |
| estado | enum | BORRADOR \| ACTIVA \| EN_ENCARGO \| SUSPENDIDA \| EN_LICENCIA_NR \| EN_LIQUIDACION \| RETIRADA |
| regimen_pensional | enum | RPM \| RAIS \| TRANSICION |
| afp_codigo | str(20) | |
| eps_codigo | str(20) | |
| sindicato_id | UUID \| null | FK |
| cuenta_bancaria | str(30) | |
| banco_codigo | str(10) | |

**Invariantes**:
- INV-VIN-01: Una persona puede tener múltiples vinculaciones a lo largo del tiempo, pero solo UNA activa por tenant (excepto reingreso)
- INV-VIN-02: `fecha_retiro >= fecha_ingreso`
- INV-VIN-03: Reingreso requiere que la vinculación anterior esté en estado RETIRADA con liquidación completada

## Aggregate: Cargo

### Entity: Cargo
| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| tenant_id | UUID | FK, RLS |
| codigo | str(20) | Unique per tenant + vigencia |
| denominacion | str(100) | Required |
| nivel | enum | DIRECTIVO \| ASESOR \| EJECUTIVO \| PROFESIONAL \| TECNICO \| ASISTENCIAL |
| grado_salarial | str(10) | |
| asignacion_basica | Decimal(15,6) | > 0, ≥ SMLMV vigente |
| clase_riesgo_arl | enum | I \| II \| III \| IV \| V |
| vigencia_desde | date | Required |
| vigencia_hasta | date \| null | null = vigente actual |

**Invariantes**:
- INV-CAR-01: `asignacion_basica` debe ser >= SMLMV vigente en `vigencia_desde`
- INV-CAR-02: Vigencias no se solapan para mismo (codigo, tenant)
- INV-CAR-03: Una vez cerrada (vigencia_hasta != null), no se modifica (inmutable)

## Aggregate: ParametroNormativo

### Entity: ParametroNormativo
| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| tenant_id | UUID \| null | null = global I&T |
| codigo | str(50) | SMLMV, UVT, AUX_TRANSPORTE, etc. |
| valor | Decimal(15,6) | |
| vigencia_desde | date | |
| vigencia_hasta | date \| null | |
| documento_soporte | str | Decreto, ley, resolución |

**Invariantes**:
- INV-PAR-01: Un parámetro puede ser global (tenant_id=null) o por tenant (override)
- INV-PAR-02: Lookup priority: tenant-specific > global
- INV-PAR-03: Vigencias no se solapan para mismo (codigo, tenant_id)
