"""M03 — EncargoService.

Regla crítica **in dubio pro operario**: cuando la asignación básica del cargo
titular y la del cargo en encargo son iguales, la liquidación toma el cargo
TITULAR (protección del vínculo contractual estable del trabajador).

El bug del código S2 deprecado devolvía el encargo (o resultado indeterminado)
en el empate, lo que en algunos escenarios eliminaba antigüedad/prima del cargo
titular durante la reliquidación.
"""
from __future__ import annotations

from datetime import date
from typing import Iterable
from uuid import uuid4

from ...m01_maestros.domain.entities import Cargo
from ...m04_historia.domain.historia import SegmentoHistoria, TipoSegmento
from ..domain.encargo import Encargo, EstadoEncargo
from ..domain.exceptions import EncargoSolapadoError


class EncargoService:
    # --- validación de solapamiento ---

    def validar_no_solapa(
        self,
        existentes: Iterable[Encargo],
        fecha_inicio: date,
        fecha_fin: date,
    ) -> None:
        """Rechaza si hay intersección con encargos VIGENTES o FINALIZADOS.
        Los REVOCADOS se ignoran porque jurídicamente no produjeron efectos."""
        for e in existentes:
            if e.estado == EstadoEncargo.REVOCADO:
                continue
            if e.fecha_inicio <= fecha_fin and fecha_inicio <= e.fecha_fin:
                raise EncargoSolapadoError(
                    f"Solapa con encargo {e.id} ({e.fecha_inicio}..{e.fecha_fin})"
                )

    # --- regla in dubio pro operario ---

    def cargo_efectivo_para_liquidacion(
        self,
        cargo_titular: Cargo,
        cargo_encargo: Cargo,
    ) -> Cargo:
        """Devuelve el cargo cuyo AB es mayor; en empate → TITULAR."""
        if cargo_encargo.asignacion_basica > cargo_titular.asignacion_basica:
            return cargo_encargo
        if cargo_titular.asignacion_basica > cargo_encargo.asignacion_basica:
            return cargo_titular
        # Empate: in dubio pro operario → TITULAR
        return cargo_titular

    # --- integración con M04 ---

    def a_segmento_historia(self, encargo: Encargo) -> SegmentoHistoria:
        return SegmentoHistoria(
            id=uuid4(),
            tenant_id=encargo.tenant_id,
            vinculacion_id=encargo.vinculacion_id,
            tipo=TipoSegmento.ENCARGO,
            fecha_inicio=encargo.fecha_inicio,
            fecha_fin=encargo.fecha_fin,
            observacion=f"Encargo {encargo.acto_administrativo}",
        )
