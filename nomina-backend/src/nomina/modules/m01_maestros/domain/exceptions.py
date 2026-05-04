"""M01 — Excepciones de dominio."""
from __future__ import annotations


class M01Error(Exception):
    pass


class CedulaInvalidError(M01Error):
    pass


class CargoVigenciaInvalidError(M01Error):
    pass


class TransicionEstadoInvalidError(M01Error):
    pass


class FechaRetiroInvalidError(M01Error):
    pass


class ParametroOverrideInvalidError(M01Error):
    pass


class PersonaDuplicadaError(M01Error):
    def __init__(self, mensaje: str, persona_id=None):
        super().__init__(mensaje)
        self.persona_id = persona_id


class VinculacionActivaExistenteError(M01Error):
    pass


class CargoNoVigenteError(M01Error):
    pass
