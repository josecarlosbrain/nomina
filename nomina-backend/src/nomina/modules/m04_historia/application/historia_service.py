"""M04 — HistoriaLaboralService.

**FIX BUG**: el algoritmo previo devolvía el ÚLTIMO bloque continuo encontrado.
Ahora devuelve el bloque con MAYOR cantidad de días. En empate, se prefiere el
más reciente (criterio "in dubio pro operario": el bloque más cercano al presente
suele ser más beneficioso al calcular prestaciones).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Optional

from ..domain.historia import HistoriaLaboral, SegmentoHistoria, TipoSegmento


@dataclass(frozen=True)
class BloqueContinuo:
    inicio: date
    fin: date
    dias: int


class HistoriaLaboralService:
    # --- utilidades ---

    def gap_dias(self, a: SegmentoHistoria, b: SegmentoHistoria) -> int:
        """Número de días de hueco entre `a.fecha_fin` y `b.fecha_inicio`.
        31-ene → 1-feb = 0 (contiguos). 31-ene → 2-feb = 1. 10-ene → 21-ene = 10.
        """
        if a.fecha_fin is None:
            return 0  # segmento vigente, no puede haber gap a la derecha
        return (b.fecha_inicio - a.fecha_fin).days - 1

    def _son_continuos(self, a: SegmentoHistoria, b: SegmentoHistoria) -> bool:
        return self.gap_dias(a, b) == 0

    # --- algoritmo principal ---

    def bloque_continuo_mas_largo(
        self,
        historia: HistoriaLaboral,
        hasta_fecha: date,
    ) -> Optional[BloqueContinuo]:
        """Devuelve el bloque continuo de mayor duración (en días).

        Un bloque continuo = secuencia maximal de segmentos computables
        (LABORADO/VACACIONES/INCAPACIDAD/LIC_REM/ENCARGO) donde cada par
        consecutivo no tiene gap. Licencias no remuneradas interrumpen.
        En empate, se prefiere el más reciente.
        """
        segs = historia.segmentos
        if not segs:
            return None

        bloques: list[BloqueContinuo] = []
        current: list[SegmentoHistoria] = []

        def flush():
            if not current:
                return
            inicio = current[0].fecha_inicio
            fin = current[-1].efectiva_fin(hasta_fecha)
            total = sum(s.dias(hasta_fecha) for s in current)
            bloques.append(BloqueContinuo(inicio=inicio, fin=fin, dias=total))

        for s in segs:
            if not s.es_computable():
                flush()
                current = []
                continue
            if not current:
                current = [s]
                continue
            prev = current[-1]
            if self._son_continuos(prev, s):
                current.append(s)
            else:
                flush()
                current = [s]
        flush()

        if not bloques:
            return None

        # Mayor `dias`, desempate por `inicio` más reciente (in dubio pro operario)
        bloques.sort(key=lambda b: (b.dias, b.inicio), reverse=True)
        return bloques[0]

    def dias_computables_totales(
        self, historia: HistoriaLaboral, hasta_fecha: date
    ) -> int:
        return sum(
            s.dias(hasta_fecha)
            for s in historia.segmentos
            if s.es_computable()
        )
