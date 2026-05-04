# M04 — Historia Laboral: Code Report

**Estado**: ✅ Verde (18 tests M04 + 36 M02 + 28 M01 + 38 M24 = 120 total, 2.95 s)
**Fecha**: 2026-04-07
**Metodología**: TDD estricto (rojo → verde)
**Nota**: Dossier original en S2 deprecated; este código se reconstruyó a partir del audit-consolidado y del plan de regeneración.

## Alcance entregado

### Domain (`src/nomina/modules/m04_historia/domain/`)
- `historia.py`:
  - `TipoSegmento` (LABORADO, VACACIONES, INCAPACIDAD, LICENCIA_REMUNERADA, LICENCIA_NO_REMUNERADA, SUSPENSION, ENCARGO).
  - `COMPUTABLES = {LABORADO, VACACIONES, INCAPACIDAD, LIC_REM, ENCARGO}` — definen continuidad y tiempo de servicio.
  - `SegmentoHistoria` con:
    - `dias(hasta_fecha)` **inclusivo** (`(fin - inicio).days + 1`). 1-ene → 31-ene = **31 días** (fix del cálculo previo).
    - Segmento vigente (`fecha_fin=None`) cierra en `hasta_fecha`.
    - Validación `fecha_fin >= fecha_inicio`.
  - `HistoriaLaboral` ordena cronológicamente y rechaza solapamientos (`SegmentosSolapadosError`).
- `exceptions.py`: `M04Error`, `SegmentosSolapadosError`.

### Application (`.../application/historia_service.py`)
- `HistoriaLaboralService.gap_dias(a, b)` — número de días de hueco: contiguos (31-ene → 1-feb) → 0; (31-ene → 2-feb) → 1.
- **`bloque_continuo_mas_largo(historia, hasta_fecha)`** — **FIX DEL BUG**:
  - Construye todos los bloques contiguos de segmentos computables (las licencias no remuneradas y suspensiones rompen la cadena).
  - Devuelve el bloque con **mayor cantidad de días**, no el último.
  - Empate → prefiere el más reciente (criterio "in dubio pro operario").
- `dias_computables_totales(historia, hasta_fecha)` — suma días de segmentos computables (sin LIC_NO_REM).

### Infrastructure (`infrastructure/orm_models.py`)
- `SegmentoHistoriaModel` con FK a `vinculacion`, índices por `(tenant_id, vinculacion_id, fecha_inicio)`.

### Migración Alembic `0004_m04_historia.py`
- `CREATE EXTENSION btree_gist`.
- Tabla `segmento_historia` con CHECK `fecha_fin >= fecha_inicio`.
- **Constraint de exclusión**: `EXCLUDE USING gist (tenant_id WITH =, vinculacion_id WITH =, daterange(fecha_inicio, COALESCE(fecha_fin,'infinity'), '[]') WITH &&)` — garantiza a nivel de base de datos que dos segmentos de la misma persona/tenant nunca se solapen.
- RLS forzado + GRANTs.

## Tests

| Archivo | Tests | Cobertura |
|---|---|---|
| `tests/unit/test_m04_historia.py` | 18 | `dias()` inclusivo (1 día, enero completo, vigente), solapamiento, orden cronológico, gap (0, 1, varios), **bloque continuo único**, **segmentos pegados**, **FIX: elige más largo no último**, varios bloques con gaps, empate → más reciente, **LIC_NO_REMUNERADA rompe continuidad**, VACACIONES+INCAPACIDAD preservan continuidad, segmento vigente cierra en fecha_corte, `dias_computables_totales` |

**Suite global**: **120/120 verde en 2.95 s**.

## Bug corregido (trazabilidad)

> Del audit-consolidado punto 9: "M04 con algoritmo de bloque continuo más largo (no último), `dias()+1`, gap correcto."

| Aspecto | Antes (deprecated S2) | Ahora |
|---|---|---|
| Selección de bloque | "último bloque continuo" encontrado | bloque con **máximo días** |
| `dias()` | `(fin - inicio).days` (off-by-one) | `(fin - inicio).days + 1` (inclusivo) |
| `gap_dias` | no existía / mezclado con `days` directo | `(b.inicio - a.fin).days - 1`, contiguos = 0 |
| Empate | indeterminado | **más reciente** (in dubio pro operario) |
| Solapamiento | no validado | excepción en dominio + constraint GIST en DB |

Test sentinel del fix: `test_bloque_continuo_elige_el_MAS_LARGO_no_el_ultimo_FIX_BUG` — bloque A (91 días) antes de bloque B (10 días). El algoritmo previo devolvía B; el actual devuelve A.

## Pendientes / deuda explícita

1. Repos concretos SQLAlchemy y endpoints REST `/historia/*`.
2. Migración `0004` no ejecutada contra Postgres real (sandbox sin DB; la cláusula `daterange(... , 'infinity'::date, '[]')` requiere validación en PG real).
3. Tests RLS runtime M04.
4. Integración con M03 (encargos) — los encargos alimentan segmentos con `tipo=ENCARGO`.
5. Integración con M08/M09 (vacaciones/incapacidades) — crearán segmentos como side-effect de las novedades.

## Trazabilidad

- Bug referenciado en `aidlc-docs/audit-consolidado.md` §S2 deprecated y Fase 2 Bloque C punto 9.
- Plan regeneración: marcar M04 como ✅ verde con bug "bloque más largo" cerrado.
