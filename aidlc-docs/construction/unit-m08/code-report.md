# M08 — Vacaciones: Code Report

**Estado**: ✅ Verde (17 tests M08 + 200 previos = **217 total**, 2.87 s)
**Fecha**: 2026-04-07
**Metodología**: TDD estricto

## Alcance

### Domain
- `vacaciones.py`: `SaldoVacaciones`, `SolicitudVacaciones`, `EstadoSolicitud` (SOLICITADA/APROBADA/DISFRUTADA/CANCELADA).
- `exceptions.py`: `SaldoInsuficienteError`, `VacacionesPrescritasError`, `NoRegresionSaldoError`.

### Application — `VacacionesService`
- **`calcular_dias_causados`**: convención **días 360** (año comercial CST, 12×30) → `(y2-y1)*360 + (m2-m1)*30 + (d2-d1)`. Esto evita el sesgo de años bisiestos y es la regla estándar usada en liquidaciones laborales colombianas. `(días_360 × 15) / 360`.
- **`contar_dias_habiles(inicio, fin, festivos)`**: excluye sábados, domingos y festivos inyectables.
- **`crear_solicitud` / `aprobar`**: la aprobación verifica saldo, descuenta y marca APROBADA.
- **`actualizar_saldo_por_recalculo` (LEGAL-05)**: si `nuevo_total < saldo_actual` lanza `NoRegresionSaldoError`. Permite aumentar.
- **`verificar_prescripcion`** (CST art. 27): 4 años desde causación.
- **`liquidar_dinero`**: Decreto 1045 — conversión 15 hábiles ≈ 21 calendario (factor 1.4); `salario/30 × días_calendario`, `ROUND_CEILING` al peso; rechazo de `float`.

### Infraestructura — migración `0010_m08_vacaciones.py`
- `saldo_vacaciones` con UNIQUE `(tenant,vinculacion)` y `CHECK dias_disponibles >= 0`.
- `solicitud_vacaciones` con CHECK de fechas y de estado, **EXCLUDE gist** para impedir solapamiento de solicitudes no canceladas del mismo empleado.
- Función `tg_saldo_vac_no_regresion` stub para validación LEGAL-05 (enforcement fino en aplicación).
- Extensión `btree_gist`. RLS forzado en ambas tablas.

## Tests (`tests/unit/test_m08_vacaciones.py`, 17)

| Grupo | Tests |
|---|---|
| Constantes legales | 2 (15 días, 4 años prescripción) |
| Causación días 360 | 4 (año completo, medio año, dos años, fecha_corte < ingreso) |
| Días hábiles | 3 (excluye sáb/dom, festivos, 10 hábiles) |
| Solicitud y saldo | 2 (aprobar descuenta, saldo insuficiente) |
| **LEGAL-05** | 2 (recálculo no disminuye, sí puede aumentar) |
| Prescripción | 2 (prescriben >4 años, no prescriben <4) |
| Liquidación dinero | 2 (rango válido, rechazo float) |

## Decisiones LEGAL materializadas

| ID | Regla | Código | Test |
|---|---|---|---|
| LEGAL-05 | No regresión de saldos acumulados | `actualizar_saldo_por_recalculo` lanza `NoRegresionSaldoError` | `test_recalculo_no_puede_disminuir_saldo_acumulado_LEGAL_05` |
| CST art. 27 | Prescripción 4 años | `verificar_prescripcion` | `test_vacaciones_causadas_hace_mas_4_años_prescriben` |
| Días 360 | Año comercial CST para causación | `calcular_dias_causados` | `test_año_completo_causa_15_dias`, `test_dos_años_completos_causan_30_dias` |

## Pendientes

1. Bonificación por recreación y prima de vacaciones (Decreto 1045, conceptos separados) — pendiente para integración con M02.
2. Reintegro al saldo al cancelar una solicitud APROBADA.
3. Salario variable: promedio últimos 12 meses (hoy solo salario fijo).
4. Repos SQLAlchemy + endpoints REST.
5. Calendario de festivos colombianos como servicio (hoy inyectado).
6. Migración `0010` no ejecutada contra Postgres real.

## Trazabilidad

- Unidad **10/13**. Primera unidad del Sprint S4.
- Sigue: **M09 — Incapacidades** (reutiliza SegmentoHistoria de M04 con tipo INCAPACIDAD), luego **M22-min** y **M12**.
