"""M22 — Excepciones del portal."""


class AccesoNoAutorizadoError(PermissionError):
    """El empleado intenta acceder a un recurso que no es suyo o fuera de su rol."""


class TenantMismatchError(PermissionError):
    """La sesión y el recurso pertenecen a distintos tenants (sentinel multi-tenant)."""


class AccesoExpiradoError(PermissionError):
    """LEGAL-07: ex-empleado excedió la ventana de 10 años post-retiro."""
