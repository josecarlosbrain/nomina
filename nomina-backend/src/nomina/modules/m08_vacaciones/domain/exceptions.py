"""M08 excepciones."""


class SaldoInsuficienteError(ValueError):
    """El empleado no tiene días suficientes en su saldo."""


class VacacionesPrescritasError(RuntimeError):
    """Vacaciones causadas hace más de 4 años → prescripción CST art. 27."""


class NoRegresionSaldoError(RuntimeError):
    """LEGAL-05: el recálculo no puede disminuir el saldo acumulado."""
