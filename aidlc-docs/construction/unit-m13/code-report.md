# M13 — Seguridad Social y PILA: Code Report

**Estado**: ✅ Verde (23 tests M13 + 160 previos = **183 total**, 3.18 s)
**Fecha**: 2026-04-07
**Metodología**: TDD estricto

## Alcance

### Domain (`m13_pila/domain/tarifas.py`)
Constantes legales materializadas:
- Salud 12.5% = 4% empleado + 8.5% empleador.
- Pensión 16% = 4% empleado + 12% empleador.
- Parafiscales 9% = SENA 2% + ICBF 3% + CCF 4%.
- **LEGAL-09**: `TARIFA_SALUD_PENSIONADO = 0.12` (no 4%).
- **LEGAL-01**: `CAP_IBC_SMLMV = 25`, `PISO_IBC_SMLMV = 1`.
- **LEGAL-02**: `UMBRAL_PARAFISCAL_SMLMV = 10` (estricto `<`).

### Application
- `AportesService.calcular_aportes(ibc, ab, smlmv, arl_tarifa)`:
  - **LEGAL-01 defensa en profundidad**: `ibc_eff = min(max(ibc, piso), cap)`. Si un IBC manipulado sobrepasa 25×SMLMV o cae bajo 1×SMLMV, se corrige aquí antes de calcular.
  - **LEGAL-02**: SENA/ICBF en 0 si `ab < 10×SMLMV`; CCF siempre aplica.
  - Redondeo `ROUND_CEILING` al peso en cada aporte (reutiliza `m02.arithmetic.round_ceiling_peso`).
  - Rechazo de `float` vía `to_decimal`.
- `AportesService.calcular_aporte_salud_pensionado(mesada)` → **LEGAL-09** 12%.
- `PilaService.generar_planilla(periodo_id, tipo_planilla, empleados)` → `PlanillaPila` con `LineaPila` por empleado (`tipo_cotizante`, `novedad`, IBC, 8 conceptos de aporte) y `total_aportes()` consolidado.

### Infraestructura (migración `0008_m13_pila.py`)
Tablas `planilla_pila` (UNIQUE `(tenant,periodo,tipo)`, CHECKs de tipo/estado) y `linea_pila`, ambas con RLS forzado.

## Tests (`tests/unit/test_m13_pila.py`, 23)

| Grupo | Tests |
|---|---|
| Tarifas constantes | 7 (salud, pensión, parafiscales, pensionado 12%, cap 25, piso 1, umbral 10) |
| Aportes empleado estándar | 4 (salud emp/empr, pensión emp/empr) |
| **LEGAL-01 defensa en profundidad** | 2 (cap sobre IBC, piso bajo SMLMV) |
| **LEGAL-02 parafiscales** | 3 (exento <10, aplica ≥10, umbral estricto en 10) |
| ARL | 1 |
| Redondeo `ROUND_CEILING` | 1 |
| Rechazo float | 1 |
| **LEGAL-09** salud pensionado 12% | 1 |
| PILA | 3 (líneas por empleado, total consolidado, estructura de línea) |

## Decisiones LEGAL materializadas

| ID | Regla | Código | Test |
|---|---|---|---|
| LEGAL-01 | IBC ∈ [1, 25]×SMLMV | `AportesService` piso/cap | `test_ibc_capado_a_25_smlmv_LEGAL_01`, `test_ibc_piso_1_smlmv_LEGAL_01` |
| LEGAL-02 | Parafiscales SENA/ICBF exentos `AB < 10×SMLMV` (estricto) | `aplica_parafiscal = not (ab < 10×SMLMV)` | `test_parafiscales_*_LEGAL_02` |
| LEGAL-09 | Salud pensionado 12% | `TARIFA_SALUD_PENSIONADO = 0.12` | `test_aporte_salud_pensionado_12_pct_LEGAL_09` |

## Pendientes

1. Formato XML/archivo plano PILA según resolución MinSalud 2388/2016 (MVP entrega solo la estructura consolidada).
2. Tarifas ARL completas por nivel I–V y subtipos.
3. Integración con `M17` para alimentar `empleados` desde `ResultadoPreNomina.snapshots`.
4. Repos SQLAlchemy + endpoints REST `/pila/*`, `/aportes/*`.
5. Migración `0008` no ejecutada contra Postgres real.
6. Decreto CREE: exención salud 8.5% empleador para rentas 0 a tope (MVP aplica tarifa completa).

## Trazabilidad

- Sprint S3, unidad 8 de 13 en secuencia de regeneración.
- Cierra dependencia: M17 ya puede consumir `AportesService` en la siguiente iteración.
- Sigue: **M07 — Sustitución Pensional** (LEGAL-09 reutilizable, LEGAL-10 mesada 14).
