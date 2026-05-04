"""M01 — Tests de servicios: PersonaService, CargoService, VinculacionService, ParametroRepo lookup."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID, uuid4

import pytest

from nomina.modules.m01_maestros.application.persona_service import PersonaService
from nomina.modules.m01_maestros.application.cargo_service import CargoService
from nomina.modules.m01_maestros.application.vinculacion_service import VinculacionService
from nomina.modules.m01_maestros.application.parametro_lookup import ParametroLookup
from nomina.modules.m01_maestros.application.smlmv_checker import SMLMVChecker
from nomina.modules.m01_maestros.domain.entities import (
    Cargo,
    EmpleadoPersona,
    NivelCargo,
    ParametroNormativo,
    RegimenPensional,
    TipoDocumento,
    Vinculacion,
    VinculacionEstado,
)
from nomina.modules.m01_maestros.domain.exceptions import (
    PersonaDuplicadaError,
    VinculacionActivaExistenteError,
    CargoNoVigenteError,
    CargoVigenciaInvalidError,
)


# ---------------- Repos fake ----------------

class _PersonaRepo:
    def __init__(self):
        self.store: dict[str, EmpleadoPersona] = {}

    async def find_by_cedula(self, cedula):
        return self.store.get(cedula)

    async def save(self, p):
        self.store[p.cedula] = p


class _CargoRepo:
    def __init__(self):
        self.store: list[Cargo] = []

    async def find_vigente(self, tenant_id, codigo, fecha):
        for c in self.store:
            if c.tenant_id == tenant_id and c.codigo == codigo:
                if c.vigencia_desde <= fecha and (c.vigencia_hasta is None or fecha < c.vigencia_hasta):
                    return c
        return None

    async def find_by_id(self, cargo_id):
        for c in self.store:
            if c.id == cargo_id:
                return c
        return None

    async def save(self, c):
        if c not in self.store:
            self.store.append(c)

    async def list_vigentes_tenant(self, tenant_id):
        return [c for c in self.store if c.tenant_id == tenant_id and c.vigencia_hasta is None]


class _VinculacionRepo:
    def __init__(self):
        self.store: list[Vinculacion] = []

    async def find_activa_by_persona(self, tenant_id, persona_id):
        for v in self.store:
            if v.tenant_id == tenant_id and v.persona_id == persona_id and v.estado.es_activa():
                return v
        return None

    async def save(self, v):
        if v not in self.store:
            self.store.append(v)


class _ParamRepo:
    def __init__(self):
        self.store: list[ParametroNormativo] = []

    async def find(self, codigo, fecha, tenant_id):
        # tenant first, then global
        tenant_hits = [p for p in self.store if p.codigo == codigo and p.tenant_id == tenant_id
                       and p.vigencia_desde <= fecha and (p.vigencia_hasta is None or fecha < p.vigencia_hasta)]
        if tenant_hits:
            return tenant_hits[0]
        global_hits = [p for p in self.store if p.codigo == codigo and p.tenant_id is None
                       and p.vigencia_desde <= fecha and (p.vigencia_hasta is None or fecha < p.vigencia_hasta)]
        return global_hits[0] if global_hits else None

    async def save(self, p):
        self.store.append(p)


# ---------------- PersonaService BR-M01-02 ----------------

@pytest.mark.asyncio
async def test_persona_service_crea_nueva():
    repo = _PersonaRepo()
    svc = PersonaService(repo)
    p = await svc.crear(cedula="12345678", tipo_doc=TipoDocumento.CC, nombres="Juan",
                         apellidos="Perez", fecha_nacimiento=date(1990, 5, 1), genero="M")
    assert p.id
    assert repo.store["12345678"] is p


@pytest.mark.asyncio
async def test_persona_service_rechaza_duplicada_con_historial():
    repo = _PersonaRepo()
    svc = PersonaService(repo)
    await svc.crear(cedula="12345678", tipo_doc=TipoDocumento.CC, nombres="Juan",
                    apellidos="Perez", fecha_nacimiento=date(1990, 5, 1), genero="M")
    with pytest.raises(PersonaDuplicadaError) as exc:
        await svc.crear(cedula="12345678", tipo_doc=TipoDocumento.CC, nombres="Juan",
                        apellidos="Perez", fecha_nacimiento=date(1990, 5, 1), genero="M")
    assert "historial" in str(exc.value).lower() or exc.value.persona_id is not None


# ---------------- CargoService: nueva vigencia cierra anterior (BR-M01-03) ----------------

@pytest.mark.asyncio
async def test_cargo_service_nueva_vigencia_cierra_anterior():
    tenant_id = uuid4()
    repo = _CargoRepo()
    vigente = Cargo(
        id=uuid4(), tenant_id=tenant_id, codigo="PROF01",
        denominacion="x", nivel=NivelCargo.PROFESIONAL, grado_salarial="11",
        asignacion_basica=Decimal("1500000"), clase_riesgo_arl="I",
        vigencia_desde=date(2026, 1, 1), vigencia_hasta=None,
    )
    await repo.save(vigente)
    svc = CargoService(repo)
    nuevo = await svc.nueva_vigencia(
        tenant_id=tenant_id, codigo="PROF01",
        nueva_ab=Decimal("1700000"),
        vigencia_desde=date(2026, 7, 1),
    )
    assert nuevo.vigencia_desde == date(2026, 7, 1)
    assert vigente.vigencia_hasta == date(2026, 7, 1)
    assert nuevo.asignacion_basica == Decimal("1700000")


@pytest.mark.asyncio
async def test_cargo_service_nueva_vigencia_fecha_anterior_rechazada():
    tenant_id = uuid4()
    repo = _CargoRepo()
    await repo.save(Cargo(
        id=uuid4(), tenant_id=tenant_id, codigo="PROF01",
        denominacion="x", nivel=NivelCargo.PROFESIONAL, grado_salarial="11",
        asignacion_basica=Decimal("1500000"), clase_riesgo_arl="I",
        vigencia_desde=date(2026, 1, 1), vigencia_hasta=None,
    ))
    svc = CargoService(repo)
    with pytest.raises(CargoVigenciaInvalidError):
        await svc.nueva_vigencia(
            tenant_id=tenant_id, codigo="PROF01",
            nueva_ab=Decimal("1700000"),
            vigencia_desde=date(2025, 12, 1),
        )


# ---------------- VinculacionService ----------------

@pytest.mark.asyncio
async def test_vinculacion_service_crea_y_activa():
    tenant_id = uuid4()
    persona_id = uuid4()
    cargo_repo = _CargoRepo()
    cargo = Cargo(
        id=uuid4(), tenant_id=tenant_id, codigo="PROF01",
        denominacion="x", nivel=NivelCargo.PROFESIONAL, grado_salarial="11",
        asignacion_basica=Decimal("1500000"), clase_riesgo_arl="I",
        vigencia_desde=date(2026, 1, 1), vigencia_hasta=None,
    )
    await cargo_repo.save(cargo)
    param_repo = _ParamRepo()
    await param_repo.save(ParametroNormativo(
        id=uuid4(), tenant_id=None, codigo="SMLMV",
        valor=Decimal("1500000"), vigencia_desde=date(2026, 1, 1),
        vigencia_hasta=None, documento_soporte="D",
    ))
    vin_repo = _VinculacionRepo()
    svc = VinculacionService(vin_repo, cargo_repo, ParametroLookup(param_repo))

    v = await svc.crear(
        tenant_id=tenant_id, persona_id=persona_id, cargo_codigo="PROF01",
        tipo_nomina_id=uuid4(), fecha_ingreso=date(2026, 2, 1),
        regimen_pensional=RegimenPensional.RAIS, afp_codigo="PORVENIR",
        eps_codigo="SURA", cuenta_bancaria="1234567890", banco_codigo="051",
    )
    assert v.estado == VinculacionEstado.ACTIVA


@pytest.mark.asyncio
async def test_vinculacion_service_rechaza_si_existe_activa():
    tenant_id = uuid4()
    persona_id = uuid4()
    cargo_repo = _CargoRepo()
    await cargo_repo.save(Cargo(
        id=uuid4(), tenant_id=tenant_id, codigo="PROF01",
        denominacion="x", nivel=NivelCargo.PROFESIONAL, grado_salarial="11",
        asignacion_basica=Decimal("1500000"), clase_riesgo_arl="I",
        vigencia_desde=date(2026, 1, 1), vigencia_hasta=None,
    ))
    param_repo = _ParamRepo()
    await param_repo.save(ParametroNormativo(
        id=uuid4(), tenant_id=None, codigo="SMLMV", valor=Decimal("1500000"),
        vigencia_desde=date(2026, 1, 1), vigencia_hasta=None, documento_soporte="D",
    ))
    vin_repo = _VinculacionRepo()
    svc = VinculacionService(vin_repo, cargo_repo, ParametroLookup(param_repo))
    await svc.crear(
        tenant_id=tenant_id, persona_id=persona_id, cargo_codigo="PROF01",
        tipo_nomina_id=uuid4(), fecha_ingreso=date(2026, 2, 1),
        regimen_pensional=RegimenPensional.RAIS, afp_codigo="PORVENIR",
        eps_codigo="SURA", cuenta_bancaria="1234567890", banco_codigo="051",
    )
    with pytest.raises(VinculacionActivaExistenteError):
        await svc.crear(
            tenant_id=tenant_id, persona_id=persona_id, cargo_codigo="PROF01",
            tipo_nomina_id=uuid4(), fecha_ingreso=date(2026, 3, 1),
            regimen_pensional=RegimenPensional.RAIS, afp_codigo="PORVENIR",
            eps_codigo="SURA", cuenta_bancaria="1234567890", banco_codigo="051",
        )


@pytest.mark.asyncio
async def test_vinculacion_service_rechaza_cargo_ab_menor_smlmv():
    tenant_id = uuid4()
    cargo_repo = _CargoRepo()
    await cargo_repo.save(Cargo(
        id=uuid4(), tenant_id=tenant_id, codigo="PROF01",
        denominacion="x", nivel=NivelCargo.PROFESIONAL, grado_salarial="11",
        asignacion_basica=Decimal("1200000"), clase_riesgo_arl="I",
        vigencia_desde=date(2026, 1, 1), vigencia_hasta=None,
    ))
    param_repo = _ParamRepo()
    await param_repo.save(ParametroNormativo(
        id=uuid4(), tenant_id=None, codigo="SMLMV", valor=Decimal("1500000"),
        vigencia_desde=date(2026, 1, 1), vigencia_hasta=None, documento_soporte="D",
    ))
    svc = VinculacionService(_VinculacionRepo(), cargo_repo, ParametroLookup(param_repo))
    with pytest.raises(CargoVigenciaInvalidError, match="SMLMV"):
        await svc.crear(
            tenant_id=tenant_id, persona_id=uuid4(), cargo_codigo="PROF01",
            tipo_nomina_id=uuid4(), fecha_ingreso=date(2026, 2, 1),
            regimen_pensional=RegimenPensional.RAIS, afp_codigo="PORVENIR",
            eps_codigo="SURA", cuenta_bancaria="1234567890", banco_codigo="051",
        )


@pytest.mark.asyncio
async def test_vinculacion_service_rechaza_cargo_no_vigente_en_fecha():
    tenant_id = uuid4()
    cargo_repo = _CargoRepo()
    await cargo_repo.save(Cargo(
        id=uuid4(), tenant_id=tenant_id, codigo="PROF01",
        denominacion="x", nivel=NivelCargo.PROFESIONAL, grado_salarial="11",
        asignacion_basica=Decimal("1500000"), clase_riesgo_arl="I",
        vigencia_desde=date(2027, 1, 1), vigencia_hasta=None,
    ))
    param_repo = _ParamRepo()
    await param_repo.save(ParametroNormativo(
        id=uuid4(), tenant_id=None, codigo="SMLMV", valor=Decimal("1500000"),
        vigencia_desde=date(2026, 1, 1), vigencia_hasta=None, documento_soporte="D",
    ))
    svc = VinculacionService(_VinculacionRepo(), cargo_repo, ParametroLookup(param_repo))
    with pytest.raises(CargoNoVigenteError):
        await svc.crear(
            tenant_id=tenant_id, persona_id=uuid4(), cargo_codigo="PROF01",
            tipo_nomina_id=uuid4(), fecha_ingreso=date(2026, 2, 1),
            regimen_pensional=RegimenPensional.RAIS, afp_codigo="PORVENIR",
            eps_codigo="SURA", cuenta_bancaria="1234567890", banco_codigo="051",
        )


# ---------------- ParametroLookup BR-M01-05 + LEGAL-04 ----------------

@pytest.mark.asyncio
async def test_parametro_lookup_tenant_override_prioriza_sobre_global():
    tenant_id = uuid4()
    repo = _ParamRepo()
    await repo.save(ParametroNormativo(
        id=uuid4(), tenant_id=None, codigo="SMLMV", valor=Decimal("1500000"),
        vigencia_desde=date(2026, 1, 1), vigencia_hasta=None, documento_soporte="D",
    ))
    await repo.save(ParametroNormativo(
        id=uuid4(), tenant_id=tenant_id, codigo="SMLMV", valor=Decimal("1600000"),
        vigencia_desde=date(2026, 1, 1), vigencia_hasta=None, documento_soporte="DO",
    ))
    lookup = ParametroLookup(repo)
    val = await lookup.obtener_valor("SMLMV", date(2026, 3, 1), tenant_id)
    assert val == Decimal("1600000")


@pytest.mark.asyncio
async def test_parametro_lookup_usa_global_si_no_hay_override():
    tenant_id = uuid4()
    repo = _ParamRepo()
    await repo.save(ParametroNormativo(
        id=uuid4(), tenant_id=None, codigo="SMLMV", valor=Decimal("1500000"),
        vigencia_desde=date(2026, 1, 1), vigencia_hasta=None, documento_soporte="D",
    ))
    val = await ParametroLookup(repo).obtener_valor("SMLMV", date(2026, 3, 1), tenant_id)
    assert val == Decimal("1500000")


# ---------------- BR-M01-01 / LEGAL-05 SMLMV checker ----------------

@pytest.mark.asyncio
async def test_smlmv_checker_detecta_cargos_bajo_nuevo_smlmv():
    tenant_id = uuid4()
    cargo_repo = _CargoRepo()
    c_bajo = Cargo(
        id=uuid4(), tenant_id=tenant_id, codigo="A",
        denominacion="x", nivel=NivelCargo.ASISTENCIAL, grado_salarial="01",
        asignacion_basica=Decimal("1400000"), clase_riesgo_arl="I",
        vigencia_desde=date(2025, 1, 1), vigencia_hasta=None,
    )
    c_ok = Cargo(
        id=uuid4(), tenant_id=tenant_id, codigo="B",
        denominacion="y", nivel=NivelCargo.PROFESIONAL, grado_salarial="11",
        asignacion_basica=Decimal("2000000"), clase_riesgo_arl="I",
        vigencia_desde=date(2025, 1, 1), vigencia_hasta=None,
    )
    await cargo_repo.save(c_bajo)
    await cargo_repo.save(c_ok)
    checker = SMLMVChecker(cargo_repo)
    alertas = await checker.cargos_bajo_smlmv(tenant_id, Decimal("1500000"))
    # No modifica nada (LEGAL-05: solo alerta)
    assert c_bajo.asignacion_basica == Decimal("1400000")
    assert len(alertas) == 1
    assert alertas[0].codigo == "A"
