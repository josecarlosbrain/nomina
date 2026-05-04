"""M13 — ValidadorPilaService: genera archivo plano PILA para operador SOI/Mi Planilla.

Resolución 2388/2016, Resolución 5858/2016.
Formato de archivo plano con 3 tipos de registro:
  - Tipo 01 (Encabezado): datos del aportante (1 registro, 130 chars).
  - Tipo 02 (Detalle):    datos por empleado   (N registros, 350 chars).
  - Tipo 03 (Pie):        totales              (1 registro, opcional).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from .pila_service import LineaPila, PlanillaPila


# ---------------------------------------------------------------------------
# Estructuras de entrada
# ---------------------------------------------------------------------------

@dataclass
class DatosAportante:
    razon_social: str
    nit: str
    dv: str
    tipo_planilla: str = "E"


@dataclass
class EmpleadoInfo:
    vinculacion_id: str
    tipo_documento: str          # CC, CE, PA, etc.
    documento: str
    apellido1: str
    apellido2: str
    nombre1: str
    nombre2: str
    novedad_ing: bool = False
    novedad_ret: bool = False
    dias_salud: int = 30
    dias_pension: int = 30
    codigo_afp: str = ""
    codigo_eps: str = ""
    codigo_arl: str = ""
    codigo_ccf: str = ""


# ---------------------------------------------------------------------------
# Servicio
# ---------------------------------------------------------------------------

class ValidadorPilaService:
    """Genera el archivo plano PILA (texto de ancho fijo) listo para carga
    en el operador de información SOI / Mi Planilla."""

    # -- helpers de formato ------------------------------------------------

    @staticmethod
    def _fmt_num(val: int | Decimal, width: int) -> str:
        """Formatea un valor numérico a *width* dígitos, relleno con ceros a
        la izquierda. Trunca decimales (redondeo al peso)."""
        if isinstance(val, Decimal):
            val = int(val.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        return str(max(val, 0)).zfill(width)[:width]

    @staticmethod
    def _fmt_str(val: str, width: int) -> str:
        """Formatea un valor de texto a *width* caracteres, relleno con
        espacios a la derecha y convertido a mayúsculas."""
        return val.upper().ljust(width)[:width]

    # -- Tipo 1: encabezado ------------------------------------------------

    def _tipo1(
        self,
        aportante: DatosAportante,
        planilla: PlanillaPila,
        fecha_pago: date,
        numero_planilla: str,
        total_empleados: int,
    ) -> str:
        """Registro tipo 01 — Encabezado del aportante (130 caracteres)."""
        buf: list[str] = []

        # pos 1-2: tipo registro
        buf.append("01")
        # pos 3: modalidad planilla (1 = planilla única)
        buf.append("1")
        # pos 4-5: secuencia
        buf.append("01")
        # pos 6-15: razón social aportante (10 chars)
        buf.append(self._fmt_str(aportante.razon_social, 10))
        # pos 16: tipo documento aportante (N = NIT)
        buf.append("N")
        # pos 17-33: NIT aportante (17 chars, ceros a la izquierda)
        buf.append(self._fmt_num(int(aportante.nit), 17))
        # pos 34: dígito de verificación
        buf.append(aportante.dv[:1])
        # pos 35: tipo planilla
        buf.append(aportante.tipo_planilla[:1])
        # pos 36-41: período AAAAMM
        periodo_str = str(planilla.periodo_id)[:6]  # se espera que venga formateado
        # Si el periodo_id es UUID, derivamos del fecha_pago
        try:
            int(periodo_str)
        except (ValueError, TypeError):
            periodo_str = fecha_pago.strftime("%Y%m")
        buf.append(periodo_str.ljust(6)[:6])
        # pos 42-51: fecha de pago AAAA-MM-DD
        buf.append(fecha_pago.strftime("%Y-%m-%d"))
        # pos 52-56: número de planilla (5 chars)
        buf.append(numero_planilla.zfill(5)[:5])
        # pos 57-61: total empleados (5 chars, ceros a la izquierda)
        buf.append(self._fmt_num(total_empleados, 5))
        # pos 62-130: reservado (69 espacios)
        buf.append(" " * 69)

        line = "".join(buf)
        assert len(line) == 130, f"Tipo1 debe tener 130 chars, tiene {len(line)}"
        return line

    # -- Tipo 2: detalle por empleado --------------------------------------

    def _tipo2(
        self,
        secuencia: int,
        empleado: EmpleadoInfo,
        linea: LineaPila,
    ) -> str:
        """Registro tipo 02 — Línea de detalle por empleado (350 caracteres)."""
        buf: list[str] = []

        # pos 1-2: tipo registro
        buf.append("02")
        # pos 3-4: secuencia
        buf.append(self._fmt_num(secuencia, 2))
        # pos 5-6: tipo cotizante
        buf.append(self._fmt_str(linea.tipo_cotizante, 2))
        # pos 7-8: subtipo cotizante
        buf.append("00")
        # pos 9: extranjero
        buf.append("N")
        # pos 10: colombiano residente en el exterior
        buf.append("X")
        # pos 11-12: tipo documento
        buf.append(self._fmt_str(empleado.tipo_documento, 2))
        # pos 13-28: número documento (16 chars)
        buf.append(self._fmt_str(empleado.documento, 16))
        # pos 29-48: primer apellido (20 chars)
        buf.append(self._fmt_str(empleado.apellido1, 20))
        # pos 49-68: segundo apellido (20 chars)
        buf.append(self._fmt_str(empleado.apellido2, 20))
        # pos 69-88: primer nombre (20 chars)
        buf.append(self._fmt_str(empleado.nombre1, 20))
        # pos 89-108: segundo nombre (20 chars)
        buf.append(self._fmt_str(empleado.nombre2, 20))
        # pos 109: novedad ingreso
        buf.append("X" if empleado.novedad_ing else " ")
        # pos 110: novedad retiro
        buf.append("X" if empleado.novedad_ret else " ")
        # pos 111: novedad TDA (traslado desde otra AFP)
        buf.append(" ")
        # pos 112: novedad TAA (traslado a otra AFP)
        buf.append(" ")
        # pos 113: novedad VSP (variación permanente salario)
        buf.append(" ")
        # pos 114: novedades (SLN, LMA, etc.)
        buf.append(" ")
        # pos 115-117: días cotizados salud (3 dígitos)
        buf.append(self._fmt_num(empleado.dias_salud, 3))
        # pos 118-120: días cotizados pensión (3 dígitos)
        buf.append(self._fmt_num(empleado.dias_pension, 3))
        # pos 121-129: IBC salud (9 dígitos)
        buf.append(self._fmt_num(linea.ibc, 9))
        # pos 130-138: IBC pensión (9 dígitos)
        buf.append(self._fmt_num(linea.ibc, 9))
        # pos 139-147: IBC ARL (9 dígitos)
        buf.append(self._fmt_num(linea.ibc, 9))
        # pos 148-156: tarifa salud (9 chars) — "001250" + espacios
        buf.append("001250   ")
        # pos 157-165: aporte salud empleado (9 dígitos)
        buf.append(self._fmt_num(linea.salud_empleado, 9))
        # pos 166-174: aporte salud empleador (9 dígitos)
        buf.append(self._fmt_num(linea.salud_empleador, 9))
        # pos 175-183: tarifa pensión (9 chars) — "001600" + espacios
        buf.append("001600   ")
        # pos 184-192: aporte pensión empleado (9 dígitos)
        buf.append(self._fmt_num(linea.pension_empleado, 9))
        # pos 193-201: aporte pensión empleador (9 dígitos)
        buf.append(self._fmt_num(linea.pension_empleador, 9))
        # pos 202-207: código ARL (6 chars)
        buf.append(self._fmt_str(empleado.codigo_arl, 6))
        # pos 208-216: tarifa ARL (9 dígitos — porcentaje * 100000)
        # Se calcula desde la línea: arl / ibc * 100000 si ibc > 0
        if linea.ibc > 0:
            tarifa_arl = int((linea.arl / linea.ibc) * 100000)
        else:
            tarifa_arl = 0
        buf.append(self._fmt_num(tarifa_arl, 9))
        # pos 217-225: centro de trabajo
        buf.append("000000001")
        # pos 226-234: aporte ARL (9 dígitos)
        buf.append(self._fmt_num(linea.arl, 9))
        # pos 235-240: código CCF (6 chars)
        buf.append(self._fmt_str(empleado.codigo_ccf, 6))
        # pos 241-249: aporte CCF (9 dígitos)
        buf.append(self._fmt_num(linea.ccf, 9))
        # pos 250-258: aporte SENA (9 dígitos)
        buf.append(self._fmt_num(linea.sena, 9))
        # pos 259-267: aporte ICBF (9 dígitos)
        buf.append(self._fmt_num(linea.icbf, 9))
        # pos 268-276: aporte ESAP (9 dígitos, ceros)
        buf.append(self._fmt_num(0, 9))
        # pos 277-285: aporte MEN (9 dígitos, ceros)
        buf.append(self._fmt_num(0, 9))
        # pos 286-294: total aportes (9 dígitos)
        buf.append(self._fmt_num(linea.total(), 9))
        # pos 295-300: código AFP entidad (6 chars)
        buf.append(self._fmt_str(empleado.codigo_afp, 6))
        # pos 301-306: código EPS entidad (6 chars)
        buf.append(self._fmt_str(empleado.codigo_eps, 6))
        # pos 307-312: código ARL entidad (6 chars)
        buf.append(self._fmt_str(empleado.codigo_arl, 6))
        # pos 313-318: código CCF entidad (6 chars)
        buf.append(self._fmt_str(empleado.codigo_ccf, 6))
        # pos 319-350: reservado (32 espacios)
        buf.append(" " * 32)

        line = "".join(buf)
        assert len(line) == 350, f"Tipo2 debe tener 350 chars, tiene {len(line)}"
        return line

    # -- Generación completa -----------------------------------------------

    def generar_archivo(
        self,
        aportante: DatosAportante,
        planilla: PlanillaPila,
        empleados_info: list[EmpleadoInfo],
        fecha_pago: date,
        numero_planilla: str = "00001",
    ) -> str:
        """Genera el archivo plano PILA completo (encabezado + líneas de detalle).

        Parameters
        ----------
        aportante:
            Datos del aportante (razón social, NIT, DV, tipo planilla).
        planilla:
            Planilla PILA con las líneas de aportes calculados.
        empleados_info:
            Lista de información personal de cada empleado, en el mismo
            orden que ``planilla.lineas``.
        fecha_pago:
            Fecha de pago de la planilla.
        numero_planilla:
            Número secuencial de planilla (default "00001").

        Returns
        -------
        str
            Contenido completo del archivo plano, con líneas separadas
            por ``\\n``.
        """
        # Construir índice de empleados por vinculacion_id
        emp_map: dict[str, EmpleadoInfo] = {
            e.vinculacion_id: e for e in empleados_info
        }

        lines: list[str] = []

        # Tipo 1 — encabezado
        lines.append(
            self._tipo1(
                aportante=aportante,
                planilla=planilla,
                fecha_pago=fecha_pago,
                numero_planilla=numero_planilla,
                total_empleados=len(planilla.lineas),
            )
        )

        # Tipo 2 — detalle por empleado
        for seq, linea in enumerate(planilla.lineas, start=1):
            emp = emp_map.get(linea.vinculacion_id)
            if emp is None:
                # Fallback: crear registro mínimo con datos de la línea
                emp = EmpleadoInfo(
                    vinculacion_id=linea.vinculacion_id,
                    tipo_documento="CC",
                    documento=linea.documento,
                    apellido1="",
                    apellido2="",
                    nombre1="",
                    nombre2="",
                )
            lines.append(self._tipo2(secuencia=seq, empleado=emp, linea=linea))

        return "\n".join(lines)
