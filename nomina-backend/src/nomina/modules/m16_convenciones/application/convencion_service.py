"""M16 — Servicio de cobertura y validación pacto vs convención."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from uuid import UUID

from ..domain.convencion import (
    AcuerdoColectivo,
    AfiliacionSindical,
    ConceptoConvencional,
    EstadoAcuerdo,
    PactoExcedeConvencionError,
    PoblacionEmpleados,
    TipoAcuerdo,
)


class ConvencionService:
    def es_beneficiario(
        self,
        vinculacion_id: UUID,
        acuerdo: AcuerdoColectivo,
        afiliaciones: list[AfiliacionSindical],
        poblacion: PoblacionEmpleados,
        fecha: date,
    ) -> bool:
        """RF-16.5/16.6: determina si el empleado es beneficiario."""
        if acuerdo.estado not in (EstadoAcuerdo.VIGENTE, EstadoAcuerdo.ULTRAACTIVO):
            return False

        # Extensión automática por sindicato mayoritario
        if acuerdo.tipo == TipoAcuerdo.CONVENCION_EXTENSION:
            return True
        if (
            acuerdo.tipo == TipoAcuerdo.CONVENCION
            and acuerdo.sindicato_id is not None
            and poblacion.es_mayoritario(acuerdo.sindicato_id)
        ):
            return True

        # Afiliación directa al sindicato del acuerdo
        if acuerdo.sindicato_id is not None:
            for a in afiliaciones:
                if (
                    a.vinculacion_id == vinculacion_id
                    and a.sindicato_id == acuerdo.sindicato_id
                    and a.vigente_en(fecha)
                ):
                    return True
        return False

    def validar_pacto_vs_convencion(
        self,
        concepto_pacto: ConceptoConvencional,
        concepto_convencion_equivalente: ConceptoConvencional,
        valor_pacto: Decimal,
        valor_convencion: Decimal,
    ) -> None:
        """Circular MinTrabajo 078/2022: pacto no puede igualar/superar convención."""
        if valor_pacto >= valor_convencion:
            raise PactoExcedeConvencionError(
                f"Pacto {valor_pacto} >= Convención {valor_convencion} para concepto "
                f"{concepto_pacto.codigo}"
            )

    def cuota_sindical_extension(
        self,
        vinculacion_id: UUID,
        acuerdo: AcuerdoColectivo,
        afiliaciones: list[AfiliacionSindical],
        poblacion: PoblacionEmpleados,
        cuota_ordinaria: Decimal,
        fecha: date,
    ) -> Decimal:
        """RF-16.7: cuota sindical obligatoria para beneficiarios por extensión no afiliados."""
        if acuerdo.sindicato_id is None:
            return Decimal("0")
        if not poblacion.es_mayoritario(acuerdo.sindicato_id):
            return Decimal("0")
        afiliado = any(
            a.vinculacion_id == vinculacion_id
            and a.sindicato_id == acuerdo.sindicato_id
            and a.vigente_en(fecha)
            for a in afiliaciones
        )
        if afiliado:
            return Decimal("0")  # ya paga como afiliado
        return cuota_ordinaria
