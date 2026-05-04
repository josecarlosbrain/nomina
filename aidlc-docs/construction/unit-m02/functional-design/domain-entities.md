# Unit-M02 — Domain Entities

## Aggregate: Concepto (root)

### Entity: Concepto
| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| tenant_id | UUID | FK empresa, RLS |
| concept_code | str(50) | Unique per tenant + vigencia |
| concept_name | str(100) | |
| tipo | enum TipoConcepto | DEVENGO_SALARIAL \| DEVENGO_NO_SALARIAL \| HORA_EXTRA \| DEDUCCION_OBLIGATORIA \| DEDUCCION_AUTORIZADA \| PRESTACION \| EMBARGO \| LIBRANZA \| NETO |
| formula | str(2000) | DSL string, validada por parser |
| depends_on | list[str] | Lista de concept_codes referenciados |
| priority | int | 0-1000, según rangos por tipo |
| rounding_rule | enum | CEILING_PESO \| NONE |
| is_salary_factor | bool | ¿Constituye salario? |
| enters_ibc | bool | ¿Entra en IBC SS? |
| enters_parafiscal_base | bool | |
| is_taxable | bool | |
| legal_basis | str(200) | Norma de respaldo |
| vigencia_desde | date | |
| vigencia_hasta | date \| null | |
| applies_to_nomina_types | list[str] | Códigos de TipoNomina (M05) |

**Invariantes**:
- INV-CON-01: `priority` debe estar en el rango del `tipo`:
  - DEVENGO_SALARIAL: 100-199
  - DEVENGO_NO_SALARIAL: 200-299
  - HORA_EXTRA: 300-399
  - PRESTACION: 400-499
  - DEDUCCION_OBLIGATORIA: 600-699
  - DEDUCCION_AUTORIZADA: 700-799
  - EMBARGO: 800-899
  - NETO: 1000
- INV-CON-02: `concept_code` no puede aparecer en `depends_on` (no auto-referencia)
- INV-CON-03: `vigencia_hasta > vigencia_desde` si presente
- INV-CON-04: `formula` debe pasar la validación del parser DSL antes de persistir
- INV-CON-05: Todos los identificadores en `depends_on` deben existir como Concepto vigente o variable de sistema
- INV-CON-06: Una vez vigente y usado en un cierre de período, el concepto es **inmutable** — para cambiarlo se crea nueva versión

### Entity: FormulaVersion (auditable trail)
| Field | Type |
|---|---|
| id | UUID PK |
| concepto_id | UUID FK |
| version_number | int (autoincrement por concepto) |
| formula_anterior | str |
| formula_nueva | str |
| usuario_id | UUID |
| acto_soporte | str(200) |
| created_at | datetime |

**Invariante**:
- INV-FV-01: APPEND-ONLY. Toda modificación de fórmula crea nueva versión, nunca sobreescribe.

### Entity: ConceptoAplicabilidad (relación N:M con TipoNomina)
| Field | Type |
|---|---|
| concepto_id | UUID FK PK |
| tipo_nomina_id | UUID FK PK |
| aplica_desde | date |
| aplica_hasta | date \| null |

**Invariante**:
- INV-CA-01: Un concepto solo aplica a tipos de nómina explícitamente declarados (no aplica por defecto a todos)

## Aggregate: ParametroNormativo

Ya definido en `unit-m01/functional-design/domain-entities.md`. Re-referenciado aquí porque M02 lo consume:
- `Concepto.formula` puede referenciar `SMLMV`, `UVT`, `AUX_TRANSPORTE` etc.
- El `ParametroNormativoRepository.obtener_vigente()` se invoca durante construcción del contexto de cálculo.

## Aggregate: EvaluacionSnapshot (snapshot inmutable de cálculo)

### Entity: LiquidacionEmpleado (snapshot por empleado/período)
| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| tenant_id | UUID | RLS |
| periodo_id | UUID | FK |
| vinculacion_id | UUID | FK |
| snapshot_version | int | Incremental por (periodo, vinculacion) |
| estado | enum | PRELIQUIDADO \| APROBADO \| CERRADO |
| conceptos_calculados | jsonb | Snapshot completo: [{code, name, valor, base, formula_hash}] |
| total_devengos | Decimal(15,6) | |
| total_deducciones | Decimal(15,6) | |
| neto | Decimal(15,6) | |
| input_hash | str(64) | sha256 de los inputs (para idempotencia) |
| ejecutado_por | UUID | usuario_id |
| ejecutado_at | datetime | |

**Invariantes**:
- INV-LIQ-01: Una vez `estado=APROBADO` o `CERRADO`, el snapshot es **inmutable** (RNF-02)
- INV-LIQ-02: `(periodo_id, vinculacion_id, snapshot_version)` es UNIQUE
- INV-LIQ-03: Re-ejecutar con mismos `input_hash` debe producir el mismo `conceptos_calculados`, `total_*` y `neto` (idempotencia / RNF-03)
- INV-LIQ-04: Los snapshots de un período se particionan por mes en base a `ejecutado_at` para performance

## Aggregate: ContextoEvaluacion (in-memory, no persistente)

Es un value object construido en runtime para cada empleado. No tiene tabla.

```python
@dataclass(frozen=True)
class ContextoEvaluacion:
    # Identificación
    vinculacion_id: UUID
    periodo_id: UUID
    fecha_corte: date

    # Variables del sistema (inputs determinísticos)
    AB: Decimal
    dias_laborados: int
    dias_periodo: int
    SMLMV: Decimal
    UVT: Decimal
    AUX_TRANSPORTE: Decimal

    # Acumuladores históricos (calculados externamente, inyectados)
    factor_promedio_6m: Decimal
    factor_promedio_12m: Decimal

    # Novedades del período (inputs del usuario)
    horas_extras_diurnas: Decimal
    horas_extras_nocturnas: Decimal
    horas_extras_dominicales_diurnas: Decimal
    horas_extras_dominicales_nocturnas: Decimal

    # Conceptos convencionales activos para este empleado
    convencion_valores: dict[str, Decimal]  # {'PRIMA_EXTRA_SEMESTRAL': 500000, ...}

    # Salario integral flag
    es_salario_integral: bool

    def to_variables(self) -> dict[str, Decimal]:
        """Aplana el contexto a un dict para el evaluator."""
        ...

    def hash(self) -> str:
        """sha256 determinístico para idempotencia (INV-LIQ-03)."""
        ...
```

**Estratificación clara**:
1. **Identificación** — IDs de la operación
2. **Variables sistema** — Resueltas desde parámetros normativos vigentes
3. **Acumuladores históricos** — Calculados externamente (M04 historia, M21 promedios)
4. **Novedades del período** — Inputs operativos del usuario
5. **Convencionales** — Valores específicos del empleado (M16 post-MVP, vacío en MVP)

## Catálogo cerrado de funciones del DSL

| Función | Aridad | Descripción |
|---|---|---|
| `min(a, b)` | 2 | Mínimo |
| `max(a, b)` | 2 | Máximo |
| `if(cond, then, else)` | 3 | Condicional (cond != 0 → then) |
| `floor(x)` | 1 | Piso al peso |
| `ceiling(x)` | 1 | Techo al peso |

**Whitelist estricta**: cualquier identificador que no sea variable conocida ni función del catálogo es rechazado en parsing. Sin extensibilidad desde fuera del código fuente.

## Errores aritméticos del DSL

| Error | Política |
|---|---|
| División por cero | `safe_divide` lanza `ZeroDivisionError`, abort de la fórmula con mensaje al usuario |
| Overflow Decimal (precisión 28) | Lanza `decimal.Overflow`, abort |
| Underflow | Resultado redondeado a `0.000001` |
| Variable desconocida | `FormulaEvalError` con lista de variables disponibles |
| Función desconocida | `FormulaEvalError` con whitelist permitida |
| Sintaxis inválida | `FormulaParseError` con posición del token |
