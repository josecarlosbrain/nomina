"""M30 -- Servicio de generacion de asientos contables desde liquidacion de nomina."""
from __future__ import annotations

import io
import csv
from datetime import date
from decimal import Decimal
from uuid import UUID, uuid4

from ...m02_motor.domain.arithmetic import round_ceiling_peso, to_decimal

from ..domain.asiento import (
    AsientoContable,
    CONCEPTOS_DEDUCCION,
    CONCEPTOS_GASTO,
    CONCEPTO_A_PUC,
    CUENTAS_NOMINA,
    EstadoAsiento,
    InterfazContableError,
    LineaAsiento,
    TipoAsiento,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_ZERO = Decimal("0")


def _cuenta_puc(clave: str) -> str:
    """Devuelve el codigo PUC para una clave del mapeo CUENTAS_NOMINA."""
    codigo = CUENTAS_NOMINA.get(clave)
    if codigo is None:
        raise InterfazContableError(f"Clave PUC no encontrada: {clave}")
    return codigo


def _safe_decimal(val) -> Decimal:
    """Convierte un valor a Decimal de forma segura (acepta float de JSON)."""
    if isinstance(val, Decimal):
        return val
    if isinstance(val, (int, str)):
        return to_decimal(val)
    if isinstance(val, float):
        # Los valores vienen de JSON (conceptos_calculados) como float
        return Decimal(str(val))
    return _ZERO


# ---------------------------------------------------------------------------
# Servicio principal
# ---------------------------------------------------------------------------

class InterfazContableService:
    """Genera asientos contables (partida doble) a partir de datos de liquidacion."""

    # ------------------------------------------------------------------
    # Asiento de nomina
    # ------------------------------------------------------------------

    def generar_asiento_nomina(
        self,
        tenant_id: UUID,
        periodo_id: UUID,
        fecha: date,
        liquidaciones: list[dict],
    ) -> AsientoContable:
        """Genera asiento contable de nomina desde liquidaciones.

        Cada liquidacion dict debe contener:
            - vinculacion_id: str/UUID
            - centro_costo: str
            - tercero_doc: str (cedula)
            - neto: Decimal/float
            - conceptos_calculados: list[dict] con {code, valor, rol?}
        """
        asiento = AsientoContable(
            id=uuid4(),
            tenant_id=tenant_id,
            periodo_id=periodo_id,
            tipo=TipoAsiento.NOMINA,
            fecha=fecha,
            descripcion=f"Asiento de nomina periodo {periodo_id}",
        )

        for liq in liquidaciones:
            centro_costo = liq.get("centro_costo", "0000")
            tercero_doc = liq.get("tercero_doc", "")
            neto = _safe_decimal(liq.get("neto", 0))
            conceptos = liq.get("conceptos_calculados", [])

            # --- Debitos: conceptos de gasto ---
            for concepto in conceptos:
                code = concepto.get("code", "")
                valor = _safe_decimal(concepto.get("valor", 0))
                if valor <= _ZERO:
                    continue
                if code not in CONCEPTOS_GASTO:
                    continue

                clave_puc = CONCEPTO_A_PUC.get(code)
                if clave_puc is None:
                    continue
                cuenta_codigo = _cuenta_puc(clave_puc)

                asiento.lineas.append(LineaAsiento(
                    cuenta=cuenta_codigo,
                    centro_costo=centro_costo,
                    tercero_doc=tercero_doc,
                    concepto=code,
                    debito=round_ceiling_peso(valor),
                    credito=_ZERO,
                ))

            # --- Creditos: deducciones al empleado ---
            for concepto in conceptos:
                code = concepto.get("code", "")
                valor = _safe_decimal(concepto.get("valor", 0))
                if code not in CONCEPTOS_DEDUCCION:
                    continue
                # Las deducciones pueden tener valor negativo; usamos abs
                valor_abs = abs(valor)
                if valor_abs <= _ZERO:
                    continue

                clave_puc = CONCEPTO_A_PUC.get(code)
                if clave_puc is None:
                    continue
                cuenta_codigo = _cuenta_puc(clave_puc)

                asiento.lineas.append(LineaAsiento(
                    cuenta=cuenta_codigo,
                    centro_costo=centro_costo,
                    tercero_doc=tercero_doc,
                    concepto=code,
                    debito=_ZERO,
                    credito=round_ceiling_peso(valor_abs),
                ))

            # --- Credito: nomina por pagar (neto) ---
            if neto > _ZERO:
                asiento.lineas.append(LineaAsiento(
                    cuenta=_cuenta_puc("NOMINA_POR_PAGAR"),
                    centro_costo=centro_costo,
                    tercero_doc=tercero_doc,
                    concepto="NOMINA_POR_PAGAR",
                    debito=_ZERO,
                    credito=round_ceiling_peso(neto),
                ))

        if not asiento.lineas:
            raise InterfazContableError("No se generaron lineas de asiento para nomina")

        return asiento

    # ------------------------------------------------------------------
    # Asiento de seguridad social (aportes empleador)
    # ------------------------------------------------------------------

    def generar_asiento_seguridad_social(
        self,
        tenant_id: UUID,
        periodo_id: UUID,
        fecha: date,
        aportes: list[dict],
    ) -> AsientoContable:
        """Genera asiento de seguridad social (aportes empleador).

        Cada aporte dict debe contener:
            - centro_costo: str
            - tercero_doc: str
            - salud_empleador: Decimal/float
            - pension_empleador: Decimal/float
            - arl: Decimal/float
        """
        asiento = AsientoContable(
            id=uuid4(),
            tenant_id=tenant_id,
            periodo_id=periodo_id,
            tipo=TipoAsiento.SEGURIDAD_SOCIAL,
            fecha=fecha,
            descripcion=f"Asiento seguridad social periodo {periodo_id}",
        )

        _SS_MAPPING: list[tuple[str, str]] = [
            # (campo en dict aporte, clave gasto debito)
            ("salud_empleador", "SALUD_EMPLEADOR"),
            ("pension_empleador", "PENSION_EMPLEADOR"),
            ("arl", "ARL"),
        ]

        # Cuentas de gasto correspondientes (debito)
        _GASTO_SS: dict[str, str] = {
            "SALUD_EMPLEADOR": "510568",  # Gasto aportes EPS empleador
            "PENSION_EMPLEADOR": "510570",  # Gasto aportes pension empleador
            "ARL": "510572",  # Gasto ARL empleador
        }

        for aporte in aportes:
            centro_costo = aporte.get("centro_costo", "0000")
            tercero_doc = aporte.get("tercero_doc", "")

            for campo, clave_ss in _SS_MAPPING:
                valor = _safe_decimal(aporte.get(campo, 0))
                if valor <= _ZERO:
                    continue

                valor_redondeado = round_ceiling_peso(valor)

                # Debito: gasto de SS
                asiento.lineas.append(LineaAsiento(
                    cuenta=_GASTO_SS[clave_ss],
                    centro_costo=centro_costo,
                    tercero_doc=tercero_doc,
                    concepto=f"GASTO_{clave_ss}",
                    debito=valor_redondeado,
                    credito=_ZERO,
                ))

                # Credito: pasivo SS por pagar
                asiento.lineas.append(LineaAsiento(
                    cuenta=_cuenta_puc(clave_ss),
                    centro_costo=centro_costo,
                    tercero_doc=tercero_doc,
                    concepto=clave_ss,
                    debito=_ZERO,
                    credito=valor_redondeado,
                ))

        if not asiento.lineas:
            raise InterfazContableError("No se generaron lineas de asiento para seguridad social")

        return asiento

    # ------------------------------------------------------------------
    # Asiento de parafiscales
    # ------------------------------------------------------------------

    def generar_asiento_parafiscales(
        self,
        tenant_id: UUID,
        periodo_id: UUID,
        fecha: date,
        aportes: list[dict],
    ) -> AsientoContable:
        """Genera asiento de parafiscales (SENA, ICBF, CCF).

        Cada aporte dict debe contener:
            - centro_costo: str
            - tercero_doc: str
            - sena: Decimal/float
            - icbf: Decimal/float
            - ccf: Decimal/float
        """
        asiento = AsientoContable(
            id=uuid4(),
            tenant_id=tenant_id,
            periodo_id=periodo_id,
            tipo=TipoAsiento.PARAFISCALES,
            fecha=fecha,
            descripcion=f"Asiento parafiscales periodo {periodo_id}",
        )

        _PARAFISCAL_MAPPING: list[tuple[str, str]] = [
            ("sena", "SENA"),
            ("icbf", "ICBF"),
            ("ccf", "CCF"),
        ]

        # Cuentas de gasto parafiscal (debito)
        _GASTO_PARA: dict[str, str] = {
            "SENA": "510575",
            "ICBF": "510578",
            "CCF": "510581",
        }

        for aporte in aportes:
            centro_costo = aporte.get("centro_costo", "0000")
            tercero_doc = aporte.get("tercero_doc", "")

            for campo, clave_para in _PARAFISCAL_MAPPING:
                valor = _safe_decimal(aporte.get(campo, 0))
                if valor <= _ZERO:
                    continue

                valor_redondeado = round_ceiling_peso(valor)

                # Debito: gasto parafiscal
                asiento.lineas.append(LineaAsiento(
                    cuenta=_GASTO_PARA[clave_para],
                    centro_costo=centro_costo,
                    tercero_doc=tercero_doc,
                    concepto=f"GASTO_{clave_para}",
                    debito=valor_redondeado,
                    credito=_ZERO,
                ))

                # Credito: pasivo parafiscal por pagar
                asiento.lineas.append(LineaAsiento(
                    cuenta=_cuenta_puc(clave_para),
                    centro_costo=centro_costo,
                    tercero_doc=tercero_doc,
                    concepto=clave_para,
                    debito=_ZERO,
                    credito=valor_redondeado,
                ))

        if not asiento.lineas:
            raise InterfazContableError("No se generaron lineas de asiento para parafiscales")

        return asiento

    # ------------------------------------------------------------------
    # Asiento de provisiones
    # ------------------------------------------------------------------

    def generar_asiento_provisiones(
        self,
        tenant_id: UUID,
        periodo_id: UUID,
        fecha: date,
        provisiones: list[dict],
    ) -> AsientoContable:
        """Genera asiento de provisiones de prestaciones sociales.

        Cada provision dict debe contener:
            - centro_costo: str
            - tercero_doc: str
            - cesantias: Decimal/float
            - intereses_cesantias: Decimal/float
            - prima: Decimal/float
            - vacaciones: Decimal/float
        """
        asiento = AsientoContable(
            id=uuid4(),
            tenant_id=tenant_id,
            periodo_id=periodo_id,
            tipo=TipoAsiento.PROVISIONES,
            fecha=fecha,
            descripcion=f"Asiento provisiones periodo {periodo_id}",
        )

        _PROV_MAPPING: list[tuple[str, str, str]] = [
            # (campo, clave gasto debito, clave provision credito)
            ("cesantias", "CESANTIAS", "PROV_CESANTIAS"),
            ("intereses_cesantias", "INTERESES_CESANTIAS", "PROV_INTERESES"),
            ("prima", "PRIMA_SERVICIOS", "PROV_PRIMA"),
            ("vacaciones", "VACACIONES", "PROV_VACACIONES"),
        ]

        for prov in provisiones:
            centro_costo = prov.get("centro_costo", "0000")
            tercero_doc = prov.get("tercero_doc", "")

            for campo, clave_gasto, clave_prov in _PROV_MAPPING:
                valor = _safe_decimal(prov.get(campo, 0))
                if valor <= _ZERO:
                    continue

                valor_redondeado = round_ceiling_peso(valor)

                # Debito: gasto prestacion social
                asiento.lineas.append(LineaAsiento(
                    cuenta=_cuenta_puc(clave_gasto),
                    centro_costo=centro_costo,
                    tercero_doc=tercero_doc,
                    concepto=f"GASTO_{clave_gasto}",
                    debito=valor_redondeado,
                    credito=_ZERO,
                ))

                # Credito: provision por pagar
                asiento.lineas.append(LineaAsiento(
                    cuenta=_cuenta_puc(clave_prov),
                    centro_costo=centro_costo,
                    tercero_doc=tercero_doc,
                    concepto=clave_prov,
                    debito=_ZERO,
                    credito=valor_redondeado,
                ))

        if not asiento.lineas:
            raise InterfazContableError("No se generaron lineas de asiento para provisiones")

        return asiento

    # ------------------------------------------------------------------
    # Exportacion CSV
    # ------------------------------------------------------------------

    def serializar_csv(self, asiento: AsientoContable) -> str:
        """Exporta un asiento a formato CSV delimitado por pipe.

        Formato: cuenta|centro_costo|tercero|concepto|debito|credito
        """
        output = io.StringIO()
        writer = csv.writer(output, delimiter="|", lineterminator="\n")

        # Encabezado
        writer.writerow(["cuenta", "centro_costo", "tercero", "concepto", "debito", "credito"])

        for linea in asiento.lineas:
            writer.writerow([
                linea.cuenta,
                linea.centro_costo,
                linea.tercero_doc,
                linea.concepto,
                str(linea.debito),
                str(linea.credito),
            ])

        # Linea de totales
        writer.writerow([
            "TOTALES", "", "", "",
            str(asiento.total_debitos()),
            str(asiento.total_creditos()),
        ])

        return output.getvalue()
