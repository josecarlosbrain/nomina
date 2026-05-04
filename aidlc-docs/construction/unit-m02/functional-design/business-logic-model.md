# Unit-M02 — Motor de Conceptos: Business Logic

## DSL de Fórmulas

### Sintaxis soportada
```
formula      := expression
expression   := term (('+' | '-') term)*
term         := factor (('*' | '/') factor)*
factor       := NUMBER | IDENT | '(' expression ')' | function_call | unary
unary        := '-' factor | '+' factor
function_call := IDENT '(' arg_list ')'
arg_list     := expression (',' expression)*
```

### Operadores
- Aritméticos: `+`, `-`, `*`, `/` (todos sobre `Decimal`)
- Funciones: `min(a, b)`, `max(a, b)`, `if(cond, then, else)`, `floor(x)`, `ceiling(x)`

### Variables del sistema (PRD §B.3.2)
- `AB` — Asignación básica del cargo vigente
- `dias_laborados`, `dias_periodo`
- `IBC_salud`, `IBC_pension`, `IBC_arl`, `IBC_parafiscales`
- `SMLMV`, `UVT`, `AUX_TRANSPORTE`
- `horas_extras_diurnas`, `horas_extras_nocturnas`, etc.
- `factor_promedio_6m`, `factor_promedio_12m`
- `convencion_valor_<X>` — valores de conceptos convencionales activos

## Algoritmo de evaluación topológica

```
evaluar_periodo(periodo_id):
  1. cargar conceptos vigentes en el periodo
  2. cargar empleados activos del periodo
  3. construir grafo de dependencias
  4. detectar ciclos -> abort si existe
  5. orden_topologico = topological_sort(grafo)
  6. for empleado in empleados_activos:
       contexto = build_contexto(empleado, periodo)
       resultados = {}
       for concepto in orden_topologico:
         if concepto.aplica_a(empleado):
           valor = evaluator.eval(concepto.formula, contexto, resultados)
           valor = round_ceiling_peso(valor)
           resultados[concepto.codigo] = valor
       persistir_snapshot(empleado, resultados)
```

## Reglas críticas (de §13 requirements)

| Test | Regla |
|---|---|
| TC-01 | Salario mínimo exacto produce IBC = SMLMV |
| TC-02 | Salario > 25 SMLMV → IBC capped a 25 SMLMV |
| TC-03 | Salario integral → IBC = 70% del integral |
| TC-04 | 15 días trabajados → salario proporcional |
| TC-05 | Redondeo CEILING al peso (siempre hacia arriba) |
| TC-06 | Idempotencia: 3 ejecuciones = mismo resultado |
| TC-07 | Exoneración parafiscal si salario < 10 SMLMV (estricto, no ≤) |
| TC-08 | Aux transporte si salario < 2 SMLMV (estricto, no ≤) |
