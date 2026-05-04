"""M17 excepciones de dominio."""


class PeriodoFechaInvalidaError(ValueError):
    """fecha_fin < fecha_inicio."""


class PeriodoEstadoInvalidoError(RuntimeError):
    """Transición de estado no permitida en la máquina de estados del período."""


class PeriodoTraslapeError(ValueError):
    """Ya existe un período que se traslapa con el rango de fechas dado."""
