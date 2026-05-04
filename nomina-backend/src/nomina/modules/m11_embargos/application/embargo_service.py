"""M11 — Servicio de aplicación de embargos sobre una nómina.

Implementa el algoritmo de prelación RF-11.1:
  1. SS obligatorios ya descontados antes (responsabilidad del motor M02)
  2. Alimentos menores
  3. Alimentos otros
  4. Cooperativas (CST art. 156)
  5. Ordinarios (20% del excedente sobre SMLMV — art. 154/155 CST)

Topes PRD §4.10:
- A/B/C: 50% del salario total (incluido SMLMV)
- D (ordinario): 20% del excedente sobre SMLMV; INEMBARGABLE por debajo del SMLMV
- Para prestaciones sociales: A/B/C aplican 50%, D es INEMBARGABLE.

Retorna un plan de descuento ordenado con el monto aplicado a cada embargo,
respetando los topes legales y la disponibilidad del salario.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable

from ...m02_motor.domain.arithmetic import round_ceiling_peso, to_decimal
from ..domain.embargo import CategoriaEmbargo, Embargo, EstadoEmbargo


# Defaults — sobreescritos desde parametro_normativo si se inyectan
TOPE_ALIMENTOS_Y_COOP = Decimal("0.50")
TOPE_ORDINARIO = Decimal("0.20")


def set_embargo_params(tope_alimentos: Decimal | None = None, tope_ordinario: Decimal | None = None) -> None:
    global TOPE_ALIMENTOS_Y_COOP, TOPE_ORDINARIO
    if tope_alimentos is not None:
        TOPE_ALIMENTOS_Y_COOP = tope_alimentos
    if tope_ordinario is not None:
        TOPE_ORDINARIO = tope_ordinario


@dataclass
class DescuentoEmbargo:
    embargo_id: object
    categoria: CategoriaEmbargo
    cuenta_judicial: str
    monto_aplicado: Decimal
    motivo_tope: str = ""  # "" si se pagó completo; "TOPE_SALARIO" / "TOPE_CATEGORIA" / "AGOTADO"


@dataclass
class PlanEmbargos:
    salario_base: Decimal
    smlmv: Decimal
    es_prestacion: bool
    descuentos: list[DescuentoEmbargo]
    total_descontado: Decimal
    disponible_final: Decimal


class CierreBloqueadoPorAlimentosError(RuntimeError):
    """RF-11.3: bloqueo de cierre si hay alimentos ACTIVOS sin procesar."""


class EmbargoService:
    """Aplicación de embargos con prelación legal colombiana."""

    def calcular_plan(
        self,
        salario: Decimal | float | int,
        smlmv: Decimal | float | int,
        embargos: Iterable[Embargo],
        *,
        es_prestacion: bool = False,
    ) -> PlanEmbargos:
        sal = to_decimal(salario)
        smlmv_d = to_decimal(smlmv)

        # Solo ACTIVOS entran al plan
        activos = [e for e in embargos if e.estado == EstadoEmbargo.ACTIVO]
        # Orden estable por prelación y luego por fecha auto (FIFO)
        activos.sort(key=lambda e: (e.categoria.prelacion, e.auto.fecha_auto))

        descuentos: list[DescuentoEmbargo] = []
        disponible = sal

        # Tope por categoría A/B/C = 50% salario total
        tope_alimentos_coop = round_ceiling_peso(sal * TOPE_ALIMENTOS_Y_COOP)

        # Tope categoría D (ordinario) = 20% excedente sobre SMLMV
        excedente = max(Decimal("0"), sal - smlmv_d)
        tope_ordinario = round_ceiling_peso(excedente * TOPE_ORDINARIO)

        # Contadores por "cubeta" de tope
        consumido_alim_coop = Decimal("0")
        consumido_ordinario = Decimal("0")

        for e in activos:
            if disponible <= Decimal("0"):
                descuentos.append(
                    DescuentoEmbargo(
                        embargo_id=e.id,
                        categoria=e.categoria,
                        cuenta_judicial=e.cuenta_judicial,
                        monto_aplicado=Decimal("0"),
                        motivo_tope="SALARIO_AGOTADO",
                    )
                )
                continue

            # Determinar tope disponible por categoría
            if e.categoria in (
                CategoriaEmbargo.ALIMENTOS_MENORES,
                CategoriaEmbargo.ALIMENTOS_OTROS,
                CategoriaEmbargo.COOPERATIVAS,
            ):
                tope_cat = tope_alimentos_coop
                consumido = consumido_alim_coop
            else:  # ORDINARIO
                if es_prestacion:
                    # Inembargable para prestaciones (PRD tabla §4.10)
                    descuentos.append(
                        DescuentoEmbargo(
                            embargo_id=e.id,
                            categoria=e.categoria,
                            cuenta_judicial=e.cuenta_judicial,
                            monto_aplicado=Decimal("0"),
                            motivo_tope="INEMBARGABLE_PRESTACION",
                        )
                    )
                    continue
                tope_cat = tope_ordinario
                consumido = consumido_ordinario

            margen_cat = max(Decimal("0"), tope_cat - consumido)
            if margen_cat <= Decimal("0"):
                descuentos.append(
                    DescuentoEmbargo(
                        embargo_id=e.id,
                        categoria=e.categoria,
                        cuenta_judicial=e.cuenta_judicial,
                        monto_aplicado=Decimal("0"),
                        motivo_tope="TOPE_CATEGORIA",
                    )
                )
                continue

            # Cuota solicitada por el embargo
            if e.cuota_mensual_fija is not None:
                solicitado = e.cuota_mensual_fija
            else:
                solicitado = margen_cat  # pensión alimentaria sin tope propio → hasta tope

            # Respetar saldo pendiente si tiene monto_total
            saldo = e.saldo_pendiente()
            if e.monto_total > Decimal("0"):
                solicitado = min(solicitado, saldo)

            aplicable = min(solicitado, margen_cat, disponible)
            aplicable = round_ceiling_peso(aplicable)
            # Ajuste: si aplicable > disponible tras redondeo
            if aplicable > disponible:
                aplicable = disponible

            motivo = ""
            if aplicable == Decimal("0"):
                motivo = "SIN_SALDO"
            elif aplicable < solicitado:
                motivo = "TOPE_CATEGORIA" if aplicable >= disponible else "SALARIO_AGOTADO"

            descuentos.append(
                DescuentoEmbargo(
                    embargo_id=e.id,
                    categoria=e.categoria,
                    cuenta_judicial=e.cuenta_judicial,
                    monto_aplicado=aplicable,
                    motivo_tope=motivo,
                )
            )

            disponible -= aplicable
            if e.categoria == CategoriaEmbargo.ORDINARIO:
                consumido_ordinario += aplicable
            else:
                consumido_alim_coop += aplicable

        total = sum((d.monto_aplicado for d in descuentos), start=Decimal("0"))
        return PlanEmbargos(
            salario_base=sal,
            smlmv=smlmv_d,
            es_prestacion=es_prestacion,
            descuentos=descuentos,
            total_descontado=total,
            disponible_final=sal - total,
        )

    def verificar_cierre_nomina(self, embargos: Iterable[Embargo]) -> None:
        """RF-11.3: no se puede cerrar nómina si hay alimentos ACTIVOS 'sin procesar'.

        'Sin procesar' se interpreta como embargo ACTIVO pero aún en estado REGISTRADO
        (no activado). Los ACTIVOS válidos están incluidos en el plan.
        """
        pendientes = [
            e
            for e in embargos
            if e.categoria.es_alimentos
            and e.estado == EstadoEmbargo.REGISTRADO
            and e.auto.fecha_notificacion is not None
        ]
        if pendientes:
            raise CierreBloqueadoPorAlimentosError(
                f"{len(pendientes)} embargo(s) de alimentos notificados sin activar"
            )
