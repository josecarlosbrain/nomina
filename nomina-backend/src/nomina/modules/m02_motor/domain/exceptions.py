"""M02 — Excepciones de dominio."""
from __future__ import annotations


class M02Error(Exception):
    pass


class CicloDetectadoError(M02Error):
    def __init__(self, conceptos):
        super().__init__(f"Ciclo detectado entre conceptos: {sorted(conceptos)}")
        self.conceptos = list(conceptos)


class ConceptoInmutableError(M02Error):
    pass


class PriorityFueraDeRangoError(M02Error):
    pass


class AutoReferenciaError(M02Error):
    pass
