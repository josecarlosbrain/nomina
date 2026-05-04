# Unit-M02 — Business Rules

## BR-M02-01: DSL — whitelist estricta de funciones
- Solo 5 funciones permitidas: `min`, `max`, `if`, `floor`, `ceiling`.
- No extensible desde configuración. Solo desde el código fuente con PR + tests.
- Cualquier identificador en posición de función call que no esté en la whitelist → `FormulaEvalError`.
- **Sin recursión**: el DSL no soporta funciones definidas por el usuario, por tanto recursión es imposible por diseño.
- **Sin loops**: el DSL no tiene `for`/`while`/`map`. Cada fórmula es una expresión pura.

## BR-M02-02: Aritmética y redondeo
- Precisión interna: `Decimal` con `getcontext().prec = 28` (suficiente para evitar overflow en cálculos masivos).
- Precisión intermedia: 6 decimales (`safe_divide` redondea con `ROUND_HALF_EVEN` para ratios).
- Precisión final: redondeo al peso con `ROUND_CEILING` (RNF-01).
- **Nunca** se usa `float` ni `round()` nativo. `to_decimal()` lanza `TypeError` si recibe un float.
- División por cero → `ZeroDivisionError`, abort del cálculo del concepto, snapshot del empleado marcado como ERROR pero no aborta todo el período.

## BR-M02-03: Detección de ciclos en parametrización
- Al **crear o actualizar** un concepto, el sistema ejecuta `topological_sort([*existentes_vigentes, nuevo])`.
- Si detecta ciclo → HTTP 422 + lista de conceptos involucrados en el ciclo.
- No permite persistir conceptos cíclicos.
- En **runtime** del cálculo, el orden topológico ya está pre-validado, por lo que el motor no necesita re-detectar.

## BR-M02-04: Idempotencia (RNF-03)
Garantizada por la combinación de:
1. Aritmética Decimal exacta (no float)
2. Orden topológico determinístico (Kahn con `priority` como tiebreaker)
3. `input_hash` en `LiquidacionEmpleado`: sha256 sobre `ContextoEvaluacion`
4. Test automatizado (TC-06): 3 ejecuciones consecutivas con mismos inputs → mismo `conceptos_calculados`

Si una segunda ejecución produce un `input_hash` distinto pero los datos del empleado no cambiaron, hay un bug. El sistema detecta esta condición y alerta.

## BR-M02-05: Inmutabilidad de fórmulas usadas en períodos cerrados
- Si un `Concepto` ya fue usado en un período con `estado=CERRADO`, sus campos `formula`, `priority`, `depends_on` se vuelven inmutables.
- Para cambiar la fórmula → crear NUEVA vigencia del mismo `concept_code` (con `vigencia_desde` posterior).
- La versión anterior queda en historial vía `FormulaVersion`.
- Esto garantiza que reliquidar un período cerrado siempre usa la fórmula correcta.

## BR-M02-06: Conceptos convencionales (M16 — post-MVP)
- En MVP: la lista de `convencion_valores` en `ContextoEvaluacion` es siempre vacía.
- Post-MVP (Fase 7): M16 inyecta valores convencionales por empleado según su afiliación sindical.
- Las fórmulas pueden referenciar `convencion_valor_<X>` desde el inicio (resolverá a 0 en MVP).

## BR-M02-07: Conceptos manuales (novedades)
- Una novedad ingresada por el usuario (M17) puede agregar valores al contexto:
  - `extras["BONO_PUNTUAL"] = 500000`
- Esto se hace a través de `ContextoCalculoEmpleado.extras`.
- El concepto en M02 referencia la variable: `formula = "extras_BONO_PUNTUAL"`.
- Validación: el concepto debe existir y declarar que acepta valor manual (`accepts_manual_value: bool`).

## BR-M02-08: Performance — paralelización
- Evaluación por empleado es **independiente**: no hay estado compartido entre empleados.
- El motor puede paralelizar a nivel de empleado (no de concepto, porque la dependencia es intra-empleado).
- Implementación MVP: serial (10K empleados < 5 min en mono-thread con Decimal).
- Si el target de 5 min no se cumple, plan de optimización:
  1. `multiprocessing.Pool` con N workers (no async porque CPU-bound)
  2. Batching: 100 empleados por worker
  3. Reuso del `_conceptos_ordenados` (calculado una vez)

## BR-M02-09: Manejo de errores aritméticos por empleado
- Si un empleado falla en el cálculo de un concepto:
  1. Su snapshot se marca como `ERROR_CALCULO`
  2. El error se loguea con detalle (vinculacion_id, concept_code, mensaje)
  3. El cálculo del período **continúa** con los demás empleados
  4. El snapshot del período tiene `errores: [...]` y NO permite el cierre hasta resolver
- Esto evita que un empleado problemático bloquee toda la nómina.

## BR-M02-10: ParametroNormativo cache
- Los parámetros normativos (SMLMV, UVT, etc.) se cachean en Redis con TTL de 24h.
- Key: `param:{tenant_id_or_global}:{codigo}:{vigencia_desde}`.
- Invalidación: cuando un parámetro nuevo se persiste → `redis.delete_pattern(f"param:{tenant_id}:*")`.
- Lookup priority del repository (tenant-specific > global) se respeta en la capa de caché.

## BR-M02-11: Validación de fórmula contra catálogo de variables
- `POST /conceptos/validar-formula` ejecuta:
  1. Tokenización (parser)
  2. Extracción de identificadores
  3. Validación de cada identificador contra:
     - Variables del sistema (lista cerrada definida en `ContextoEvaluacion`)
     - Conceptos vigentes en el tenant
     - Funciones de la whitelist
  4. Si hay un identificador desconocido → error 422 con sugerencias (Levenshtein)
- Esto previene fórmulas con typos que solo fallarían en runtime.

## BR-M02-12: Audit trail completo
Cada operación sobre `Concepto` y `FormulaVersion`:
- INSERT → AuditLogger.log con `valores_despues`
- UPDATE → con `valores_antes` + `valores_despues`
- Cambio de fórmula → además crea registro en `FormulaVersion` (append-only)
- Activación de versión nueva con cierre de versión anterior → 2 audit entries en misma transacción
