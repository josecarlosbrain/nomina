# M05 — Tipos de Nómina: Code Report

**Estado**: ✅ Verde (13 tests M05 + 12 M03 + 18 M04 + 36 M02 + 28 M01 + 38 M24 = 145 total, 3.27 s)
**Fecha**: 2026-04-07
**Metodología**: TDD estricto

## Alcance entregado

### Domain (`src/nomina/modules/m05_tipos_nomina/domain/`)
- `tipo_nomina.py`:
  - `TipoNominaCodigo` enum cerrado: EMPLEADO_PUBLICO, TRABAJADOR_OFICIAL, PENSIONADO, APRENDIZ_SENA, SUPERNUMERARIO.
  - `RegimenPensional`: RPM, RAIS, REGIMEN_ESPECIAL.
  - `TipoNomina` dataclass validado en `__post_init__` (rechaza códigos fuera del catálogo y periodicidades distintas a MENSUAL/QUINCENAL).
  - `Pensionado` dataclass (vinculacion_id, regimen, fecha_reconocimiento, mesada).
- `exceptions.py`: `TipoNominaInvalidError`, `MesadaCatorceNoAplicaError`.

### Application (`.../application/tipo_nomina_service.py`)
- **`calcular_aporte_salud_pensionado(mesada)` → LEGAL-09**: aplica 12% (Art. 204 Ley 100). Antes: S2 usaba 4% de activo (bug crítico cerrado).
- **`aplica_mesada_catorce(pensionado, smlmv)` → LEGAL-10**: devuelve True **solo si**:
  1. `regimen == RPM`
  2. `fecha_reconocimiento <= 2011-07-31` (AL 01/2005 art. 1 transitorio)
  3. `mesada <= 3 × SMLMV` (si se pasa `smlmv`)
- `calcular_mesada_catorce(...)` lanza `MesadaCatorceNoAplicaError` si no corresponde.
- **`calcular_aportes_aprendiz_sena(apoyo, tarifa_arl)` → LEGAL-11**: retorna `ResumenAportes` con salud=0, pension=0, ARL calculada (default riesgo I 0.522%), y **warning LEGAL-DEBT-01** en el campo `warnings`.
- `calcular_aportes_empleado_publico(ibc)`: 4% salud + 4% pensión (régimen de activo).
- `catalogo_mvp()` devuelve los 3 tipos de nómina implementados en el MVP.

### Infrastructure (`infrastructure/orm_models.py`)
- `TipoNominaModel` con unique (tenant_id, codigo).
- `PensionadoModel` con FK a `vinculacion` (1:1).

### Migración Alembic `0006_m05_tipos_nomina.py`
- `tipo_nomina` con CHECK `codigo IN (...)` y `periodicidad IN ('MENSUAL','QUINCENAL')`.
- `pensionado` con CHECK `regimen IN ('RPM','RAIS','REGIMEN_ESPECIAL')` y `mesada > 0`.
- RLS forzado en ambas + GRANTs.

## Tests

| Archivo | Tests | Cobertura |
|---|---|---|
| `tests/unit/test_m05_tipos_nomina.py` | 13 | Catálogo MVP, código desconocido, **LEGAL-09 salud 12% pensionado** (2 tests), **LEGAL-10 mesada 14** (RPM pre-2011 ✓, RPM post-julio-2011 ✗, RAIS ✗, cálculo monto, rechaza si no aplica, tope 3×SMLMV), **LEGAL-11 aprendiz SENA** (sin aportes + warning LEGAL-DEBT-01, ARL riesgo I), empleado público 4%+4% |

**Suite global**: **145/145 verde en 3.27 s**.

## Decisiones LEGAL aplicadas

| ID | Regla | Implementación | Test sentinel |
|---|---|---|---|
| **LEGAL-09** | Pensionados 12% salud (Art. 204 Ley 100) | `calcular_aporte_salud_pensionado` | `test_pensionado_aporte_salud_es_12_pct_sobre_mesada_LEGAL_09` |
| **LEGAL-10** | Mesada 14 solo RPM pre-2011-07-31 y ≤ 3×SMLMV (AL 01/2005 art. 1 transitorio) | `aplica_mesada_catorce` con 3 condiciones AND | `test_mesada_14_*_LEGAL_10` (×4) |
| **LEGAL-11** | Aprendices SENA MVP simplificado (solo ARL) + warning LEGAL-DEBT-01 | `calcular_aportes_aprendiz_sena` retorna `ResumenAportes.warnings` con el debt ID | `test_aprendiz_sena_sin_aportes_devuelve_warning_LEGAL_11` |

## Bugs cerrados respecto a S2 deprecated

| Bug | Antes | Ahora |
|---|---|---|
| Salud pensionado | 4% (tarifa de activo) | **12%** (Art. 204 Ley 100) |
| Mesada 14 | Aplicada a todos los pensionados | **Solo RPM pre-2011 y ≤ 3 SMLMV** |
| Aprendices SENA | Tratamiento incorrecto sin soporte legal claro | **Simplificado sin aportes + warning explícito LEGAL-DEBT-01** |

## Pendientes / deuda explícita

1. **LEGAL-DEBT-01**: aprendices SENA MVP — fase lectiva vs contractual completa pendiente. Base legal: Ley 789/2002 art. 30, Decreto 933/2003.
2. Repos concretos + endpoints REST `/tipos-nomina/*`, `/pensionados/*`.
3. Migración `0006` no ejecutada contra Postgres real.
4. Tests RLS runtime M05.
5. Integración con M02 engine: conceptos específicos por tipo de nómina vía `applies_to_nomina_types` (ya soportado en M02, falta seed de conceptos pensionado).
6. Tarifas ARL diferentes a riesgo I deben resolverse vía `ParametroNormativo` (LEGAL-08, ya habilitado en M01).

## Trazabilidad

- Decisiones en `aidlc-docs/audit-consolidado.md` LEGAL-09/10/11 y Fase 2 Bloque C punto 7.
- Plan regeneración: marcar M05 como ✅ verde, cerrando los 3 errores legales críticos del S2 deprecated.
