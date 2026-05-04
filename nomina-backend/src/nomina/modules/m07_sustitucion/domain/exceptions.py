"""M07 excepciones."""


class BeneficiarioNoElegibleError(ValueError):
    """Beneficiario no cumple requisitos de ley 100/93 art. 47."""


class SustitucionSinBeneficiariosError(RuntimeError):
    """No hay beneficiarios elegibles para sustitución pensional."""
