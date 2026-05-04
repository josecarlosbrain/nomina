# M07 — Sustitución Pensional: Code Report

**Estado**: ✅ Verde (17 tests M07 + 183 previos = **200 total**, 3.01 s)
**Fecha**: 2026-04-07
**Metodología**: TDD estricto

## Alcance

### Domain
- `domain/beneficiario.py`: `Beneficiario` (id, nombre, tipo, fecha_nacimiento, convivencia_anios, tiempo_convivencia_dias, estudiando, invalidez) con `edad()` ajustada a mes/día. `TipoBeneficiario` con CONYUGE, COMPANERO_PERMANENTE, HIJO, PADRE, HERMANO_INVALIDO.
- `domain/exceptions.py`: `BeneficiarioNoElegibleError`, `SustitucionSinBeneficiariosError`.

### Application — `SustitucionService`
- **Elegibilidad (ley 100/93 art. 47 mod. ley 797/2003)**:
  - Cónyuge/compañero(a): convivencia ≥ 5 años si causante era pensionado.
  - Hijo < 18: elegible.
  - Hijo 18–25: elegible solo si estudiando.
  - Hijo inválido: sin límite de edad.
- **Reparto**:
  - Un solo beneficiario → 100%.
  - Grupo cónyuges/compañero(a) + otros → 50/50 entre los dos grupos (art. 47).
  - Concurrencia cónyuge + compañero(a) → proporcional a `tiempo_convivencia_dias` (**Sent. C-1035/2008**).
  - **Sentinel de residuo**: al final ajusta la diferencia al último beneficiario para que `Σ asignaciones == mesada` exactamente (sin pérdida por redondeo).
- **LEGAL-09**: `calcular_aporte_salud(asignacion)` aplica 12% (importado de `m13.domain.tarifas.TARIFA_SALUD_PENSIONADO`).
- **LEGAL-10**: `aplica_mesada_14(regimen, fecha_reconocimiento, mesada, smlmv)` → True solo si `regimen=="RPM"` ∧ `fecha_reconocimiento <= 2011-07-31` ∧ `mesada <= 3×SMLMV`.

### Infraestructura — migración `0009_m07_sustitucion.py`
Tablas `beneficiario_sustitucion` (CHECK de tipo válido) y `asignacion_sustitucion` (CHECKs `proporcion ∈ (0,1]` y `monto >= 0`). Ambas con RLS forzado.

## Tests (`tests/unit/test_m07_sustitucion.py`, 17)

| Grupo | Tests |
|---|---|
| Elegibilidad | 7 (5 años convivencia, hijos menores/mayores/estudiante/inválido/>25) |
| Reparto | 5 (único, 50/50, suma exacta sin residuo, concurrencia C-1035/08, sin elegibles) |
| **LEGAL-09** salud 12% sobre asignación | 1 |
| **LEGAL-10** mesada 14 | 4 (RPM pre-2011 elegible, post-2011 no, >3×SMLMV no, RAIS no) |

## Decisiones LEGAL reutilizadas/materializadas

| ID | Regla | Código | Test |
|---|---|---|---|
| LEGAL-09 | 12% salud a mesada sustituida | `calcular_aporte_salud` importa `TARIFA_SALUD_PENSIONADO` | `test_aporte_salud_12_pct_sobre_mesada_sustituida_LEGAL_09` |
| LEGAL-10 | Mesada 14 solo RPM pre-2011-07-31 y ≤3×SMLMV | `aplica_mesada_14` | 4 tests |
| Sent. C-1035/08 | Concurrencia proporcional a convivencia | `_repartir_conyuges` | `test_concurrencia_conyuge_companero_proporcional_a_convivencia` |
| Sentinel residuo | `Σ asignaciones == mesada` | ajuste final al último | `test_reparto_suma_exactamente_a_mesada` |

## Pendientes

1. Padres/hermanos inválidos: validación de dependencia económica (hoy se confía en el flag de entrada).
2. Cambios de estado de beneficiarios (pérdida de derecho por mayoría de edad, matrimonio, etc.) → eventos.
3. Repos SQLAlchemy + endpoints REST `/sustitucion/*`, `/beneficiarios/*`.
4. Migración `0009` no ejecutada contra Postgres real.
5. Integración con M17 para incluir asignaciones en `PreNominaService`.

## Trazabilidad

- Unidad **9/13**. Cierra Sprint S3 (M13 + M07 consumen tarifas comunes).
- Sigue Sprint S4: **M08 — Vacaciones**, **M09 — Incapacidades**, **M22-min — Portal Empleado**.
