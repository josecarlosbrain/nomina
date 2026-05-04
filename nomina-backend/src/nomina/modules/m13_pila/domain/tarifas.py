"""M13 — Tarifas y umbrales legales de aportes.

NOTA: Estas constantes son DEFAULTS/FALLBACK. Los valores reales se leen
de los conceptos parametrizados en la tabla `concepto` (editables desde UI).
Solo se usan cuando AportesService se invoca como fallback.

Constantes legales fijas (requieren reforma para cambiar):
- CAP_IBC_SMLMV = 25 (Acto Legislativo 01/2005)
- PISO_IBC_SMLMV = 1
- UMBRAL_PARAFISCAL_SMLMV = 10 (Ley 1607/2012)
"""
from decimal import Decimal

# Defaults — sobreescritos por conceptos en DB cuando existen
TARIFA_SALUD_EMPLEADO = Decimal("0.04")
TARIFA_SALUD_EMPLEADOR = Decimal("0.085")
TARIFA_PENSION_EMPLEADO = Decimal("0.04")
TARIFA_PENSION_EMPLEADOR = Decimal("0.12")
TARIFA_SENA = Decimal("0.02")
TARIFA_ICBF = Decimal("0.03")
TARIFA_CCF = Decimal("0.04")
TARIFA_SALUD_PENSIONADO = Decimal("0.12")

# Constantes legales fijas (no parametrizables — requieren reforma constitucional/legal)
CAP_IBC_SMLMV = 25
PISO_IBC_SMLMV = 1
UMBRAL_PARAFISCAL_SMLMV = 10
