# M12 — Liquidación Definitiva + Nómina Electrónica DIAN: Code Report

**Estado**: ✅ Verde (17 tests M12 + 246 previos = **263 total**, 3.06 s)
**Fecha**: 2026-04-07
**Metodología**: TDD estricto
**Sprint**: S5 — unidad final de la regeneración

## Alcance

### Domain
- `liquidacion_definitiva.py`: `CausalRetiro` (RENUNCIA, DESPIDO_JUSTO, DESPIDO_INJUSTO, MUTUO_ACUERDO, PENSION, FIN_CONTRATO).
- `exceptions.py`: `LiquidacionDefinitivaInvalidaError`.

### Application — `DefinitivaService.calcular(...)`
Fórmulas (convención **días 360** CST):
- **Cesantías** = `base × dias / 360` (CST art. 249).
- **Intereses cesantías** = `cesantias × 12% × dias / 360` (Ley 50/1990 art. 99).
- **Prima de servicios** = `base × dias / 360` (CST art. 306).
- **Vacaciones proporcionales** = `base × dias / 720` (15 días hábiles/año CST art. 186).
- **Indemnización moratoria** (CST art. 65) = `(base/30) × dias_mora_pago`, **solo** si `causal in {DESPIDO_INJUSTO, DESPIDO_JUSTO}` y `dias_mora_pago > 0`. No automática por causal.
- `total = cesantías + intereses + prima + vacaciones + indemnización`.

**LEGAL-12 (in dubio pro operario)**:
- `base = max(salario_base_ultimo, salario_promedio_anual)` → siempre el más favorable al trabajador.
- `ROUND_CEILING` al peso en cada concepto (tarifa `m02.arithmetic.round_ceiling_peso`).

Rechazo de `float` vía `to_decimal`.

### Application — `DianXmlService` (LEGAL-06)
Resolución DIAN 000013/2021 (nómina electrónica).
- **CUNE** = `sha256(nit|numero|empleado_doc|total|fecha_bogota)` determinístico; hex de 64 caracteres. Consecutivos distintos producen CUNE distintos.
- **Fecha en zona America/Bogota**: `datetime.now(tz=UTC-5)` serializada en ISO 8601 con offset `-05:00`.
- **Numeración consecutiva**: `{prefijo}{consecutivo}` (p.ej. `NE1`, `NE2`).
- XML lógico MVP con `NominaIndividual`, `Empleador/NIT`, `Trabajador/NumeroDocumento`, `Numero`, `CUNE`, `FechaGen`, `Devengados` (Cesantias, InteresesCesantias, Prima, Vacaciones, IndemnizacionMoratoria), `Total`. La integración UBL oficial DIAN queda como deuda.

### Infraestructura — migración `0013_m12_definitiva.py`
- `liquidacion_definitiva` con CHECKs de fechas, causal y estado; 7 columnas numéricas para conceptos.
- `dian_nomina_electronica` con `UNIQUE (tenant_id, numero)` (consecutivo por tenant) y `UNIQUE (cune)` global.
- **Trigger `tg_dian_inmutable`**: una vez `estado_dian ∈ {ACEPTADA, PAGADA}` rechaza UPDATE y DELETE (LEGAL-06 requiere inmutabilidad tras aceptación DIAN).
- RLS forzado en ambas tablas.

## Tests (`tests/unit/test_m12_liquidacion_definitiva.py`, 17)

| Grupo | Tests |
|---|---|
| Validaciones | 2 (fechas invertidas, rechazo float) |
| Cesantías | 2 (año completo, medio año) |
| **LEGAL-12 in dubio pro operario** | 2 (promedio > último, último > promedio) |
| Intereses cesantías | 2 (año completo 12%, proporcional medio año) |
| Prima de servicios | 1 |
| Vacaciones proporcionales | 1 |
| Indemnización moratoria | 2 (no automática en renuncia, sí en despido injusto) |
| Total suma conceptos | 1 |
| **LEGAL-06 DIAN** | 4 (CUNE, consecutivo por tenant, XML con campos obligatorios, fecha Bogotá -05:00) |

## Decisiones LEGAL materializadas

| ID | Regla | Código | Test |
|---|---|---|---|
| LEGAL-06 | CUNE sha256 + fecha Bogotá + consecutivo por tenant + inmutabilidad tras aceptada | `DianXmlService._calcular_cune`, `BOGOTA_TZ`, trigger DB `tg_dian_inmutable` | 4 tests |
| LEGAL-12 | In dubio pro operario: `base = max(ultimo, promedio)` + `ROUND_CEILING` | `DefinitivaService.calcular` | 2 tests |
| CST art. 65 | Indemnización moratoria NO automática | guarda por causal y `dias_mora_pago` | 2 tests |
| Días 360 CST | Año comercial para liquidaciones | `_dias_360` | varios |
| Ley 50/1990 art. 99 | Intereses cesantías 12% anual | `TARIFA_INTERESES_CESANTIAS = 0.12` | 2 tests |

## Pendientes

1. **Integración UBL oficial DIAN**: esquemas XSD, firma XAdES-BES, envío al servicio de validación previa, manejo de respuestas (ACEPTADA/RECHAZADA), almacenamiento del ZIP AdjuntoElectronico, reintentos.
2. Retención en la fuente por ingresos laborales (art. 383 ET) sobre la liquidación.
3. Consolidación con M04 (historia laboral) y M17 (últimos períodos) para alimentar automáticamente `salario_promedio_anual`.
4. Paz y salvo de cartera/aportes antes de APROBAR.
5. Liquidación con pagos parciales y cuentas por cobrar.
6. Repos SQLAlchemy + endpoints REST `/liquidacion-definitiva/*`, `/dian/*`.
7. Migración `0013` no ejecutada contra Postgres real.

## Cierre de regeneración

**Unidades completadas (13/13)**:
| Sprint | Unidad | Tests |
|---|---|---|
| S1 | M24 Infra + Tenant/Audit/LLM | 22 |
| S2 | M01 Maestros | 28 |
| S2 | M02 Motor de Conceptos | 36 |
| S2 | M04 Historia Laboral | 18 |
| S2 | M03 Encargos | 12 |
| S2 | M05 Tipos de Nómina | 13 |
| S2 | M17 Período y Pre-nómina | 15 |
| S3 | M13 Seguridad Social y PILA | 23 |
| S3 | M07 Sustitución Pensional | 17 |
| S4 | M08 Vacaciones | 17 |
| S4 | M09 Incapacidades | 16 |
| S4 | M22-min Portal Empleado | 13 |
| S5 | **M12 Liquidación Definitiva + DIAN** | **17** |
| **TOTAL** | | **263** |

**Suite completa**: **263 tests verdes en ~3 s**, TDD estricto en cada unidad.

**Decisiones LEGAL-01…LEGAL-12 + CRIT-01/02/03** todas materializadas en código con tests sentinel y, donde aplica, refuerzo a nivel de base de datos (triggers, CHECKs, EXCLUDE gist, RLS).

## Trazabilidad

- Unidad **13/13**. Cierra Sprint S5 y finaliza la regeneración completa del backend.
- Deuda consolidada: repositorios SQLAlchemy concretos, routers FastAPI, ejecución real de migraciones contra Postgres, tests RLS runtime, adaptadores externos (DIAN UBL, PILA archivo plano, Redis).
