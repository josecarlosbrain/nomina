"""Router unificado de configuración: parametros, sindicatos, tipos_nomina, conceptos.

Expone CRUD sobre las 6 tablas de catálogos del sistema. Todas las operaciones
son tenant-scoped vía RLS Postgres + dependencia ``_get_tenant_id``.

Endpoints:
- /api/v1/config/parametros            (GET, POST)
- /api/v1/config/parametros/lookup     (GET ?codigo&fecha)
- /api/v1/config/sindicatos            (GET, POST)
- /api/v1/config/tipos-nomina          (GET, POST)
- /api/v1/config/conceptos             (GET, POST)
- /api/v1/config/conceptos/{id}        (GET)
- /api/v1/config/conceptos/{id}/formula (PATCH — registra version)
- /api/v1/config/conceptos/{id}/historial (GET)
- /api/v1/config/conceptos/validar-dsl (POST)
"""
from __future__ import annotations

from datetime import date as DateType
from decimal import Decimal
import re
from typing import Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ...modules.m01_maestros.infrastructure.entidad_repository import (
    EntidadRepository,
    TipoEntidad,
)
from ...modules.m01_maestros.infrastructure.parametro_repository import (
    ParametroRepository,
    SindicatoRepository,
)
from ...modules.m02_motor.domain.concepto import (
    Concepto,
    PRIORITY_RANGES,
    TipoConcepto,
)
from ...modules.m02_motor.domain.dsl import FormulaParseError, parse
from ...modules.m02_motor.domain.exceptions import (
    AutoReferenciaError,
    PriorityFueraDeRangoError,
)
from ...modules.m02_motor.infrastructure.concepto_repository import (
    ConceptoRepository,
)
from ...modules.m05_tipos_nomina.domain.tipo_nomina import TipoNomina
from ...modules.m05_tipos_nomina.infrastructure.tipo_nomina_repository import (
    TipoNominaRepository,
)


# ----- Dependencias -----


async def _get_session() -> AsyncSession:  # pragma: no cover — overridden
    raise NotImplementedError


async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    from ...core.tenant.domain.tenant_context import TenantContext

    ctx = TenantContext.current()
    if ctx is not None and ctx.tenant_id is not None:
        return ctx.tenant_id
    if x_tenant_id is None:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "X-Tenant-Id requerido")
    try:
        return UUID(x_tenant_id)
    except ValueError:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "X-Tenant-Id inválido")


async def _get_user_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    from ...core.tenant.domain.tenant_context import TenantContext

    ctx = TenantContext.current()
    if ctx is not None:
        return ctx.user_id
    return uuid4()  # fallback dev sin auth


# ----- Schemas -----


class ParametroIn(BaseModel):
    codigo: str = Field(..., description="Ej: SMLMV, UVT, AUX_TRANSPORTE")
    valor: float
    vigencia_desde: DateType
    vigencia_hasta: DateType | None = None
    documento_soporte: str = "manual"
    global_param: bool = Field(False, description="Si true, parámetro global (tenant_id NULL)")


class ParametroOut(BaseModel):
    id: UUID
    tenant_id: UUID | None
    codigo: str
    valor: float
    vigencia_desde: DateType
    vigencia_hasta: DateType | None
    documento_soporte: str


class SindicatoIn(BaseModel):
    codigo: str
    nombre: str
    convencion_vigente: bool = False


class SindicatoOut(BaseModel):
    id: UUID
    codigo: str
    nombre: str
    convencion_vigente: bool


class TipoNominaIn(BaseModel):
    nombre: str
    periodicidad: str  # MENSUAL | QUINCENAL
    quincena_descuentos: str = "SEGUNDA"  # PRIMERA | SEGUNDA | AMBAS


class TipoNominaOut(BaseModel):
    id: UUID
    codigo: str
    nombre: str
    periodicidad: str
    quincena_descuentos: str


_TIPO_NOMINA_CODE_RE = re.compile(r"^TN-(\d{4})$")


def _next_tipo_nomina_codigo(existentes: list[TipoNomina]) -> str:
    max_n = 0
    for t in existentes:
        m = _TIPO_NOMINA_CODE_RE.match(t.codigo)
        if m:
            max_n = max(max_n, int(m.group(1)))
    return f"TN-{max_n + 1:04d}"


class ConceptoIn(BaseModel):
    concept_code: str
    concept_name: str
    tipo: TipoConcepto
    formula: str
    depends_on: list[str] = []
    priority: int
    rounding_rule: str = "CEILING"
    is_salary_factor: bool = True
    enters_ibc: bool = True
    enters_parafiscal_base: bool = True
    is_taxable: bool = True
    legal_basis: str = "manual"
    vigencia_desde: DateType
    vigencia_hasta: DateType | None = None
    applies_to_nomina_types: list[str] = []


class ConceptoOut(BaseModel):
    id: UUID
    concept_code: str
    concept_name: str
    tipo: TipoConcepto
    formula: str
    depends_on: list[str]
    priority: int
    rounding_rule: str
    is_salary_factor: bool
    enters_ibc: bool
    enters_parafiscal_base: bool
    is_taxable: bool
    legal_basis: str
    vigencia_desde: DateType
    vigencia_hasta: DateType | None
    grupo: str = "OTROS"
    applies_to_nomina_types: list[str]


def _concepto_out(c: Concepto) -> ConceptoOut:
    return ConceptoOut(
        id=c.id,
        concept_code=c.concept_code,
        concept_name=c.concept_name,
        tipo=c.tipo,
        formula=c.formula,
        depends_on=c.depends_on,
        priority=c.priority,
        rounding_rule=c.rounding_rule,
        is_salary_factor=c.is_salary_factor,
        enters_ibc=c.enters_ibc,
        enters_parafiscal_base=c.enters_parafiscal_base,
        is_taxable=c.is_taxable,
        legal_basis=c.legal_basis,
        vigencia_desde=c.vigencia_desde,
        vigencia_hasta=c.vigencia_hasta,
        applies_to_nomina_types=c.applies_to_nomina_types,
        grupo=getattr(c, "grupo", "OTROS"),
    )


class ValidarDSLIn(BaseModel):
    formula: str


class ValidarDSLOut(BaseModel):
    valido: bool
    error: str | None = None


class HistorialFormulaOut(BaseModel):
    version_number: int
    formula_anterior: str | None
    formula_nueva: str
    usuario_id: UUID
    acto_soporte: str
    created_at: str


class PatchFormulaIn(BaseModel):
    nueva_formula: str
    acto_soporte: str = "actualización manual"


class PriorityRangesOut(BaseModel):
    ranges: dict[str, list[int]]


class AplicabilidadIn(BaseModel):
    concepto_id: UUID
    tipo_nomina_id: UUID
    aplica_desde: DateType
    aplica_hasta: DateType | None = None


class AplicabilidadOut(BaseModel):
    concepto_id: UUID
    tipo_nomina_id: UUID
    aplica_desde: DateType
    aplica_hasta: DateType | None


class ConceptoPorNominaOut(BaseModel):
    concepto_id: UUID
    concept_code: str
    concept_name: str
    tipo: str
    formula: str
    priority: int
    aplica_desde: DateType
    aplica_hasta: DateType | None


class EntidadIn(BaseModel):
    tipo: TipoEntidad
    codigo: str
    nombre: str
    nit: str | None = None
    regimen: str | None = Field(None, description="RAIS / RPM (solo AFP)")
    clase_riesgo: str | None = Field(None, description="I..V (solo ARL)")
    tarifa: float | None = Field(None, description="Tarifa específica (ARL/CCF)")
    activa: bool = True


class EntidadOut(BaseModel):
    id: UUID
    tipo: TipoEntidad
    codigo: str
    nombre: str
    nit: str | None
    regimen: str | None
    clase_riesgo: str | None
    tarifa: float | None
    activa: bool


# ----- Router factory -----


def create_router() -> APIRouter:
    router = APIRouter(prefix="/config", tags=["configuración"])

    # ===== Parametros =====

    @router.get("/parametros", response_model=list[ParametroOut])
    async def listar_parametros(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = ParametroRepository(session, tenant_id)
        items = await repo.list_all()
        return [
            ParametroOut(
                id=p.id,
                tenant_id=p.tenant_id,
                codigo=p.codigo,
                valor=float(p.valor),
                vigencia_desde=p.vigencia_desde,
                vigencia_hasta=p.vigencia_hasta,
                documento_soporte=p.documento_soporte,
            )
            for p in items
        ]

    @router.post(
        "/parametros",
        response_model=ParametroOut,
        status_code=status.HTTP_201_CREATED,
    )
    async def crear_parametro(
        body: ParametroIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = ParametroRepository(session, tenant_id)
        p = await repo.add(
            codigo=body.codigo,
            valor=Decimal(str(body.valor)),
            vigencia_desde=body.vigencia_desde,
            vigencia_hasta=body.vigencia_hasta,
            documento_soporte=body.documento_soporte,
            global_param=body.global_param,
        )
        await session.commit()
        return ParametroOut(
            id=p.id,
            tenant_id=p.tenant_id,
            codigo=p.codigo,
            valor=float(p.valor),
            vigencia_desde=p.vigencia_desde,
            vigencia_hasta=p.vigencia_hasta,
            documento_soporte=p.documento_soporte,
        )

    @router.get("/parametros/historial/{codigo}", response_model=list[ParametroOut])
    async def historial_parametro(
        codigo: str,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = ParametroRepository(session, tenant_id)
        items = await repo.list_by_codigo(codigo)
        return [
            ParametroOut(
                id=p.id,
                tenant_id=p.tenant_id,
                codigo=p.codigo,
                valor=float(p.valor),
                vigencia_desde=p.vigencia_desde,
                vigencia_hasta=p.vigencia_hasta,
                documento_soporte=p.documento_soporte,
            )
            for p in items
        ]

    @router.post(
        "/parametros/nueva-version",
        response_model=ParametroOut,
        status_code=status.HTTP_201_CREATED,
    )
    async def nueva_version_parametro(
        body: ParametroIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        """Crea una nueva versión vigente y cierra la anterior automáticamente.

        El cierre solo afecta a la versión abierta cuya ``vigencia_desde``
        sea anterior a la nueva ``vigencia_desde``. Si no hay anterior, simplemente
        se inserta la nueva.
        """
        repo = ParametroRepository(session, tenant_id)
        await repo.cerrar_vigencia(body.codigo, body.vigencia_desde, body.global_param)
        nuevo = await repo.add(
            codigo=body.codigo,
            valor=Decimal(str(body.valor)),
            vigencia_desde=body.vigencia_desde,
            vigencia_hasta=body.vigencia_hasta,
            documento_soporte=body.documento_soporte,
            global_param=body.global_param,
        )
        await session.commit()
        return ParametroOut(
            id=nuevo.id,
            tenant_id=nuevo.tenant_id,
            codigo=nuevo.codigo,
            valor=float(nuevo.valor),
            vigencia_desde=nuevo.vigencia_desde,
            vigencia_hasta=nuevo.vigencia_hasta,
            documento_soporte=nuevo.documento_soporte,
        )

    @router.get("/parametros/lookup", response_model=ParametroOut)
    async def lookup_parametro(
        codigo: str,
        fecha: DateType,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = ParametroRepository(session, tenant_id)
        p = await repo.lookup_vigente(codigo, fecha)
        if p is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "parámetro no vigente")
        return ParametroOut(
            id=p.id,
            tenant_id=p.tenant_id,
            codigo=p.codigo,
            valor=float(p.valor),
            vigencia_desde=p.vigencia_desde,
            vigencia_hasta=p.vigencia_hasta,
            documento_soporte=p.documento_soporte,
        )

    # ===== Sindicatos =====

    @router.get("/sindicatos", response_model=list[SindicatoOut])
    async def listar_sindicatos(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = SindicatoRepository(session, tenant_id)
        return [SindicatoOut(**s) for s in await repo.list_all()]

    @router.post(
        "/sindicatos",
        response_model=SindicatoOut,
        status_code=status.HTTP_201_CREATED,
    )
    async def crear_sindicato(
        body: SindicatoIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = SindicatoRepository(session, tenant_id)
        s = await repo.add(body.codigo, body.nombre, body.convencion_vigente)
        await session.commit()
        return SindicatoOut(**s)

    # ===== Tipos de nómina =====

    @router.get("/tipos-nomina", response_model=list[TipoNominaOut])
    async def listar_tipos(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = TipoNominaRepository(session, tenant_id)
        items = await repo.list_all()
        return [
            TipoNominaOut(
                id=t.id,
                codigo=t.codigo,
                nombre=t.nombre,
                periodicidad=t.periodicidad,
                quincena_descuentos=t.quincena_descuentos,
            )
            for t in items
        ]

    @router.post(
        "/tipos-nomina",
        response_model=TipoNominaOut,
        status_code=status.HTTP_201_CREATED,
    )
    async def crear_tipo(
        body: TipoNominaIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = TipoNominaRepository(session, tenant_id)
        existentes = await repo.list_all()
        codigo = _next_tipo_nomina_codigo(existentes)
        try:
            t = TipoNomina(
                id=uuid4(),
                tenant_id=tenant_id,
                codigo=codigo,
                nombre=body.nombre,
                periodicidad=body.periodicidad,
                quincena_descuentos=body.quincena_descuentos,
            )
        except Exception as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))
        try:
            await repo.add(t)
            await session.commit()
        except IntegrityError:
            await session.rollback()
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                "conflicto creando tipo de nómina; intenta nuevamente",
            )
        return TipoNominaOut(
            id=t.id,
            codigo=t.codigo,
            nombre=t.nombre,
            periodicidad=t.periodicidad,
            quincena_descuentos=t.quincena_descuentos,
        )

    # ===== Conceptos =====

    @router.get("/conceptos/priority-ranges", response_model=PriorityRangesOut)
    async def get_ranges():
        return PriorityRangesOut(
            ranges={k.value: list(v) for k, v in PRIORITY_RANGES.items()}
        )

    @router.get("/conceptos/variables-disponibles")
    async def variables_disponibles(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        """Retorna todas las variables disponibles para usar en fórmulas de conceptos."""
        # Variables del contexto (siempre disponibles)
        vars_contexto = [
            {"nombre": "AB", "descripcion": "Asignacion basica (salario base mensual)", "tipo": "PARAMETRO"},
            {"nombre": "dias_laborados", "descripcion": "Dias efectivamente trabajados en el periodo", "tipo": "PARAMETRO"},
            {"nombre": "dias_periodo", "descripcion": "Dias totales del periodo (30 mensual, 15 quincenal)", "tipo": "PARAMETRO"},
            {"nombre": "SMLMV", "descripcion": "Salario minimo legal mensual vigente", "tipo": "PARAMETRO"},
            {"nombre": "UVT", "descripcion": "Unidad de valor tributario vigente", "tipo": "PARAMETRO"},
            {"nombre": "AUX_TRANSPORTE", "descripcion": "Valor auxilio de transporte (0 si no aplica)", "tipo": "PARAMETRO"},
            {"nombre": "IBC", "descripcion": "Ingreso base de cotizacion (pre-calculado)", "tipo": "PARAMETRO"},
            {"nombre": "RETENCION_CALCULADA", "descripcion": "Retencion en la fuente (pre-calculada)", "tipo": "PARAMETRO"},
            {"nombre": "es_salario_integral", "descripcion": "1 si es salario integral, 0 si no", "tipo": "PARAMETRO"},
            {"nombre": "horas_extras_diurnas", "descripcion": "Numero de horas extras diurnas del periodo", "tipo": "NOVEDAD"},
            {"nombre": "horas_extras_nocturnas", "descripcion": "Numero de horas extras nocturnas del periodo", "tipo": "NOVEDAD"},
            {"nombre": "horas_extras_dominicales_diurnas", "descripcion": "Horas extras dominicales/festivas diurnas", "tipo": "NOVEDAD"},
            {"nombre": "horas_extras_dominicales_nocturnas", "descripcion": "Horas extras dominicales/festivas nocturnas", "tipo": "NOVEDAD"},
            {"nombre": "factor_promedio_6m", "descripcion": "Factor promedio salarial ultimos 6 meses", "tipo": "PARAMETRO"},
            {"nombre": "factor_promedio_12m", "descripcion": "Factor promedio salarial ultimos 12 meses", "tipo": "PARAMETRO"},
        ]

        # Funciones disponibles en el DSL
        funciones = [
            {"nombre": "min(a, b)", "descripcion": "Retorna el menor de dos valores"},
            {"nombre": "max(a, b)", "descripcion": "Retorna el mayor de dos valores"},
            {"nombre": "if(cond, si, no)", "descripcion": "Si cond != 0 retorna 'si', sino retorna 'no'"},
            {"nombre": "floor(x)", "descripcion": "Redondea hacia abajo al peso"},
            {"nombre": "ceiling(x)", "descripcion": "Redondea hacia arriba al peso"},
        ]

        # Operadores de comparacion
        operadores = [
            {"nombre": "<", "descripcion": "Menor que (retorna 1 o 0)"},
            {"nombre": ">", "descripcion": "Mayor que (retorna 1 o 0)"},
            {"nombre": "<=", "descripcion": "Menor o igual (retorna 1 o 0)"},
            {"nombre": ">=", "descripcion": "Mayor o igual (retorna 1 o 0)"},
            {"nombre": "==", "descripcion": "Igual (retorna 1 o 0)"},
            {"nombre": "!=", "descripcion": "Diferente (retorna 1 o 0)"},
        ]

        # Conceptos existentes (pueden ser usados como variables dependientes)
        repo = ConceptoRepository(session, tenant_id)
        conceptos_existentes = await repo.list_all()
        vars_conceptos = [
            {"nombre": c.concept_code, "descripcion": f"{c.concept_name} ({c.tipo.value})", "tipo": "CONCEPTO"}
            for c in conceptos_existentes
        ]

        # Ejemplos de formulas
        ejemplos = [
            {"formula": "AB * dias_laborados / dias_periodo", "descripcion": "Sueldo proporcional a dias trabajados"},
            {"formula": "ceiling(IBC * 0.04)", "descripcion": "4% del IBC redondeado al peso"},
            {"formula": "if(AB < SMLMV * 2, AUX_TRANSPORTE, 0)", "descripcion": "Auxilio solo si gana menos de 2 SMLMV"},
            {"formula": "ceiling(AB / 240 * 1.25 * horas_extras_diurnas)", "descripcion": "Horas extras diurnas al 25%"},
            {"formula": "if(IBC / SMLMV >= 4, ceiling(IBC * 0.01), 0)", "descripcion": "FSP 1% si IBC >= 4 SMLMV"},
        ]

        return {
            "variables_contexto": vars_contexto,
            "variables_conceptos": vars_conceptos,
            "funciones": funciones,
            "operadores": operadores,
            "ejemplos": ejemplos,
        }

    @router.post("/conceptos/validar-dsl", response_model=ValidarDSLOut)
    async def validar_dsl(body: ValidarDSLIn):
        try:
            parse(body.formula)
            return ValidarDSLOut(valido=True)
        except FormulaParseError as exc:
            return ValidarDSLOut(valido=False, error=str(exc))

    @router.get("/conceptos", response_model=list[ConceptoOut])
    async def listar_conceptos(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = ConceptoRepository(session, tenant_id)
        return [_concepto_out(c) for c in await repo.list_all()]

    @router.post(
        "/conceptos",
        response_model=ConceptoOut,
        status_code=status.HTTP_201_CREATED,
    )
    async def crear_concepto(
        body: ConceptoIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        # Validar DSL
        try:
            parse(body.formula)
        except FormulaParseError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, f"DSL inválido: {exc}")

        try:
            c = Concepto(
                id=uuid4(),
                tenant_id=tenant_id,
                concept_code=body.concept_code,
                concept_name=body.concept_name,
                tipo=body.tipo,
                formula=body.formula,
                depends_on=body.depends_on,
                priority=body.priority,
                rounding_rule=body.rounding_rule,
                is_salary_factor=body.is_salary_factor,
                enters_ibc=body.enters_ibc,
                enters_parafiscal_base=body.enters_parafiscal_base,
                is_taxable=body.is_taxable,
                legal_basis=body.legal_basis,
                vigencia_desde=body.vigencia_desde,
                vigencia_hasta=body.vigencia_hasta,
                applies_to_nomina_types=body.applies_to_nomina_types,
            )
        except (PriorityFueraDeRangoError, AutoReferenciaError) as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))

        repo = ConceptoRepository(session, tenant_id)
        await repo.add(c)
        await session.commit()
        return _concepto_out(c)

    @router.get("/conceptos/{concepto_id}", response_model=ConceptoOut)
    async def obtener_concepto(
        concepto_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = ConceptoRepository(session, tenant_id)
        c = await repo.get(concepto_id)
        if c is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "concepto no encontrado")
        return _concepto_out(c)

    @router.patch("/conceptos/{concepto_id}/formula", response_model=ConceptoOut)
    async def actualizar_formula(
        concepto_id: UUID,
        body: PatchFormulaIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
        user_id: UUID = Depends(_get_user_id),
    ):
        try:
            parse(body.nueva_formula)
        except FormulaParseError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, f"DSL inválido: {exc}")

        repo = ConceptoRepository(session, tenant_id)
        c = await repo.get(concepto_id)
        if c is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "concepto no encontrado")
        updated = await repo.update_formula(c, body.nueva_formula, user_id, body.acto_soporte)
        await session.commit()
        return _concepto_out(updated)

    @router.get(
        "/conceptos/{concepto_id}/historial",
        response_model=list[HistorialFormulaOut],
    )
    async def historial(
        concepto_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = ConceptoRepository(session, tenant_id)
        rows = await repo.historial_formulas(concepto_id)
        return [
            HistorialFormulaOut(
                version_number=r.version_number,
                formula_anterior=r.formula_anterior,
                formula_nueva=r.formula_nueva,
                usuario_id=r.usuario_id,
                acto_soporte=r.acto_soporte,
                created_at=r.created_at.isoformat(),
            )
            for r in rows
        ]

    # ===== Entidades de seguridad social =====

    @router.get("/entidades-ss", response_model=list[EntidadOut])
    async def listar_entidades(
        tipo: TipoEntidad | None = None,
        solo_activas: bool = False,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = EntidadRepository(session, tenant_id)
        rows = await repo.list_all(tipo=tipo, solo_activas=solo_activas)
        return [
            EntidadOut(
                id=r.id,
                tipo=TipoEntidad(r.tipo),
                codigo=r.codigo,
                nombre=r.nombre,
                nit=r.nit,
                regimen=r.regimen,
                clase_riesgo=r.clase_riesgo,
                tarifa=float(r.tarifa) if r.tarifa is not None else None,
                activa=r.activa,
            )
            for r in rows
        ]

    @router.post(
        "/entidades-ss",
        response_model=EntidadOut,
        status_code=status.HTTP_201_CREATED,
    )
    async def crear_entidad(
        body: EntidadIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = EntidadRepository(session, tenant_id)
        try:
            row = await repo.add(
                tipo=body.tipo,
                codigo=body.codigo,
                nombre=body.nombre,
                nit=body.nit,
                regimen=body.regimen,
                clase_riesgo=body.clase_riesgo,
                tarifa=Decimal(str(body.tarifa)) if body.tarifa is not None else None,
                activa=body.activa,
            )
        except Exception as exc:
            raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
        await session.commit()
        return EntidadOut(
            id=row.id,
            tipo=TipoEntidad(row.tipo),
            codigo=row.codigo,
            nombre=row.nombre,
            nit=row.nit,
            regimen=row.regimen,
            clase_riesgo=row.clase_riesgo,
            tarifa=float(row.tarifa) if row.tarifa is not None else None,
            activa=row.activa,
        )

    @router.post("/entidades-ss/{ent_id}/toggle", response_model=EntidadOut)
    async def toggle_entidad(
        ent_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = EntidadRepository(session, tenant_id)
        row = await repo.toggle_activa(ent_id)
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "entidad no encontrada")
        await session.commit()
        return EntidadOut(
            id=row.id,
            tipo=TipoEntidad(row.tipo),
            codigo=row.codigo,
            nombre=row.nombre,
            nit=row.nit,
            regimen=row.regimen,
            clase_riesgo=row.clase_riesgo,
            tarifa=float(row.tarifa) if row.tarifa is not None else None,
            activa=row.activa,
        )

    # ===== Aplicabilidad concepto ↔ tipo nómina =====

    from ...modules.m02_motor.infrastructure.concepto_repository import (
        ConceptoAplicabilidadRepository,
    )

    @router.get(
        "/tipos-nomina/{tipo_nomina_id}/conceptos",
        response_model=list[ConceptoPorNominaOut],
    )
    async def conceptos_por_tipo_nomina(
        tipo_nomina_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        """Lista todos los conceptos que aplican a un tipo de nómina."""
        ap_repo = ConceptoAplicabilidadRepository(session, tenant_id)
        c_repo = ConceptoRepository(session, tenant_id)
        from sqlalchemy import select as _sel
        from ...modules.m02_motor.infrastructure.orm_models import (
            ConceptoAplicabilidadModel as CAM,
            ConceptoModel as CM,
        )
        stmt = (
            _sel(CAM, CM)
            .join(CM, CAM.concepto_id == CM.id)
            .where(
                CAM.tenant_id == tenant_id,
                CAM.tipo_nomina_id == tipo_nomina_id,
            )
            .order_by(CM.priority)
        )
        res = await session.execute(stmt)
        return [
            ConceptoPorNominaOut(
                concepto_id=cam.concepto_id,
                concept_code=cm.concept_code,
                concept_name=cm.concept_name,
                tipo=cm.tipo,
                formula=cm.formula,
                priority=cm.priority,
                aplica_desde=cam.aplica_desde,
                aplica_hasta=cam.aplica_hasta,
            )
            for cam, cm in res.all()
        ]

    @router.post(
        "/tipos-nomina/{tipo_nomina_id}/conceptos",
        response_model=AplicabilidadOut,
        status_code=status.HTTP_201_CREATED,
    )
    async def asociar_concepto_a_nomina(
        tipo_nomina_id: UUID,
        body: AplicabilidadIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        ap_repo = ConceptoAplicabilidadRepository(session, tenant_id)
        await ap_repo.add(
            concepto_id=body.concepto_id,
            tipo_nomina_id=tipo_nomina_id,
            aplica_desde=body.aplica_desde,
            aplica_hasta=body.aplica_hasta,
        )
        await session.commit()
        return AplicabilidadOut(
            concepto_id=body.concepto_id,
            tipo_nomina_id=tipo_nomina_id,
            aplica_desde=body.aplica_desde,
            aplica_hasta=body.aplica_hasta,
        )

    @router.delete(
        "/tipos-nomina/{tipo_nomina_id}/conceptos/{concepto_id}",
        status_code=status.HTTP_204_NO_CONTENT,
    )
    async def desasociar_concepto(
        tipo_nomina_id: UUID,
        concepto_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        from sqlalchemy import delete as _del
        from ...modules.m02_motor.infrastructure.orm_models import ConceptoAplicabilidadModel as CAM
        await session.execute(
            _del(CAM).where(
                CAM.concepto_id == concepto_id,
                CAM.tipo_nomina_id == tipo_nomina_id,
                CAM.tenant_id == tenant_id,
            )
        )
        await session.commit()
        return None

    return router


get_session_dependency = _get_session
