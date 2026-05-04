# M09 — Incapacidades: Code Report

**Estado**: ✅ Verde (16 tests M09 + 217 previos = **233 total**, 3.03 s)
**Fecha**: 2026-04-07
**Metodología**: TDD estricto

## Alcance

### Domain
- `incapacidad.py`:
  - `TipoIncapacidad`: ENFERMEDAD_GENERAL, ACCIDENTE_TRABAJO, ENFERMEDAD_LABORAL, LICENCIA_MATERNIDAD, LICENCIA_PATERNIDAD.
  - `OrigenPago`: EMPLEADOR, EPS, ARL, FONDO_PENSION.
  - `Incapacidad` dataclass con `__post_init__` que valida fechas, IBC > 0 y rechaza `float`. `dias()` inclusive.
- `exceptions.py`: `IncapacidadFechasInvalidasError`, `IbcInvalidoError`.

### Application — `IncapacidadService.liquidar(inc, smlmv)`
Tabla de tramos implementada como `TarifaDia(desde, hasta, tarifa, origen)`:

| Tipo | 1-2 | 3-90 | 91-180 | 181-540 |
|---|---|---|---|---|
| **EG** | EMPLEADOR 100% | EPS 66.67% (2/3) | EPS 50% | FONDO_PENSION 50% |
| **AT/EL** | ARL 100% todo el rango |
| **MAT/PAT** | EPS 100% todo el rango |

- Base diaria = `ibc_eff / 30`.
- **LEGAL-01 piso**: `ibc_eff = max(ibc, 1×SMLMV)`.
- **Redondeo `ROUND_CEILING`** al peso por cada tramo.
- **LEGAL-03**: `Incapacidad` NO tiene campo `aux_transporte`; el caller debe excluirlo del IBC (documentado y probado como sentinel de API).
- `a_segmento_historia(inc)` → `SegmentoHistoria` con `TipoSegmento.INCAPACIDAD` (integra con M04).

### Infraestructura — migración `0011_m09_incapacidades.py`
- Tabla `incapacidad` con CHECKs de fechas, IBC > 0, tipo válido, y **EXCLUDE gist** que impide solapamiento temporal por `(tenant, vinculacion)`.
- Tabla `tramo_liquidacion_incapacidad` con CHECKs de rango, tarifa ∈ (0,1] y origen válido.
- Ambas con RLS forzado.

## Tests (`tests/unit/test_m09_incapacidades.py`, 16)

| Grupo | Tests |
|---|---|
| Validación entidad | 4 (fechas invertidas, IBC 0, días inclusivo, rechazo float) |
| EG días 1-2 empleador 100% | 2 |
| EG días 3-90 EPS 66.67% | 1 |
| EG días 91-180 EPS 50% | 1 |
| EG días 181-540 Fondo 50% | 1 |
| AT/EL ARL 100% desde día 1 | 1 |
| Licencias MAT (126d) y PAT (14d) 100% | 2 |
| **LEGAL-01** piso 1×SMLMV | 1 |
| **LEGAL-03** sentinel API sin aux_transporte | 1 |
| Integración M04 | 1 |
| Redondeo CEILING | 1 |

## Decisiones LEGAL materializadas

| ID | Regla | Código | Test |
|---|---|---|---|
| LEGAL-01 | IBC ≥ 1×SMLMV | `ibc_eff = max(ibc, smlmv)` | `test_ibc_bajo_1_smlmv_se_sube_al_piso_LEGAL_01` |
| LEGAL-03 | Auxilio transporte no en IBC de incapacidad | entidad `Incapacidad` sin campo aux_transporte | `test_LEGAL_03_ibc_incapacidad_no_incluye_aux_transporte` |
| Dec. 2943/2013 | 1-2 días empleador 100% | franja `TarifaDia(1,2,1.0,EMPLEADOR)` | `test_eg_dias_1_y_2_pago_empleador_100_pct` |
| Dec. 780/2016 | 3-90 EPS 2/3, 91-180 EPS 1/2 | tabla EG | 2 tests |
| Ley 776/2002 | AT/EL ARL 100% desde día 1 | tabla AT | `test_AT_100_pct_desde_dia_1_ARL` |
| Ley 1822/2017 | Maternidad 126 días 100% | tabla MAT | `test_licencia_maternidad_126_dias_100_pct` |
| Ley 2114/2021 | Paternidad 14 días 100% | tabla PAT | `test_licencia_paternidad_14_dias_100_pct` |

## Pendientes

1. Día 541 en adelante: pensión de invalidez (fuera de MVP).
2. Incremento automático del IBC por ajustes del SMLMV mientras dura la incapacidad.
3. Repos SQLAlchemy + endpoints REST.
4. Integración con M17 para volcar `LiquidacionIncapacidad` como concepto DEVENGO en `PreNominaService`.
5. Certificado médico / soporte documental.
6. Migración `0011` no ejecutada contra Postgres real.

## Trazabilidad

- Unidad **11/13**. Cierra 2 de 3 unidades del Sprint S4.
- Sigue: **M22-min** Portal Empleado (LEGAL-07 POST_RETIREMENT_ACCESS).
