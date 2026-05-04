"""M09 excepciones."""


class IncapacidadFechasInvalidasError(ValueError):
    """fecha_fin < fecha_inicio."""


class IbcInvalidoError(ValueError):
    """IBC <= 0 o tipo no válido."""
