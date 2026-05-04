"""Hoja de Vida — SQLAlchemy async repositories."""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import (
    CertificacionEmpleado,
    CompetenciaEmpleado,
    ExperienciaLaboral,
    FormacionAcademica,
    Modalidad,
    NivelDominio,
    NivelEducativo,
    TarjetaProfesional,
    TipoExperiencia,
)
from .orm import (
    CertificacionEmpleadoModel,
    CompetenciaEmpleadoModel,
    ExperienciaLaboralModel,
    FormacionAcademicaModel,
    NivelEducativoModel,
    TarjetaProfesionalModel,
)


# ── NivelEducativo ─────────────────────────────────────────────────────

class NivelEducativoRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def listar(self, tenant_id: UUID) -> list[NivelEducativo]:
        q = select(NivelEducativoModel).where(
            NivelEducativoModel.tenant_id == tenant_id,
            NivelEducativoModel.activo.is_(True),
        ).order_by(NivelEducativoModel.orden)
        rows = (await self._s.execute(q)).scalars().all()
        return [_nivel_to_domain(r) for r in rows]

    async def get(self, id: UUID) -> Optional[NivelEducativo]:
        row = await self._s.get(NivelEducativoModel, id)
        return _nivel_to_domain(row) if row else None

    async def save(self, e: NivelEducativo) -> NivelEducativo:
        m = NivelEducativoModel(
            id=e.id, tenant_id=e.tenant_id, nombre=e.nombre,
            orden=e.orden, activo=e.activo,
        )
        self._s.add(m)
        await self._s.flush()
        return e

    async def update(self, e: NivelEducativo) -> NivelEducativo:
        row = await self._s.get(NivelEducativoModel, e.id)
        if row:
            row.nombre = e.nombre
            row.orden = e.orden
            row.activo = e.activo
            await self._s.flush()
        return e


def _nivel_to_domain(r: NivelEducativoModel) -> NivelEducativo:
    return NivelEducativo(id=r.id, tenant_id=r.tenant_id, nombre=r.nombre, orden=r.orden, activo=r.activo)


# ── Formacion ──────────────────────────────────────────────────────────

class FormacionRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def listar(self, persona_id: UUID) -> list[FormacionAcademica]:
        q = select(FormacionAcademicaModel).where(
            FormacionAcademicaModel.persona_id == persona_id,
        ).order_by(FormacionAcademicaModel.fecha_grado.desc().nullslast())
        rows = (await self._s.execute(q)).scalars().all()
        return [_formacion_to_domain(r) for r in rows]

    async def get(self, id: UUID) -> Optional[FormacionAcademica]:
        row = await self._s.get(FormacionAcademicaModel, id)
        return _formacion_to_domain(row) if row else None

    async def save(self, e: FormacionAcademica) -> FormacionAcademica:
        m = FormacionAcademicaModel(
            id=e.id, tenant_id=e.tenant_id, persona_id=e.persona_id,
            titulo=e.titulo, institucion=e.institucion, fecha_grado=e.fecha_grado,
            nivel_educativo_id=e.nivel_educativo_id, snies=e.snies,
            modalidad=e.modalidad.value if e.modalidad else None,
            duracion_semestres=e.duracion_semestres, pais=e.pais,
            adjunto_diploma_key=e.adjunto_diploma_key, en_curso=e.en_curso,
        )
        self._s.add(m)
        await self._s.flush()
        return e

    async def update(self, e: FormacionAcademica) -> FormacionAcademica:
        row = await self._s.get(FormacionAcademicaModel, e.id)
        if row:
            row.titulo = e.titulo
            row.institucion = e.institucion
            row.fecha_grado = e.fecha_grado
            row.nivel_educativo_id = e.nivel_educativo_id
            row.snies = e.snies
            row.modalidad = e.modalidad.value if e.modalidad else None
            row.duracion_semestres = e.duracion_semestres
            row.pais = e.pais
            row.adjunto_diploma_key = e.adjunto_diploma_key
            row.en_curso = e.en_curso
            await self._s.flush()
        return e

    async def delete(self, id: UUID) -> None:
        row = await self._s.get(FormacionAcademicaModel, id)
        if row:
            await self._s.delete(row)
            await self._s.flush()


def _formacion_to_domain(r: FormacionAcademicaModel) -> FormacionAcademica:
    return FormacionAcademica(
        id=r.id, tenant_id=r.tenant_id, persona_id=r.persona_id,
        titulo=r.titulo, institucion=r.institucion, fecha_grado=r.fecha_grado,
        nivel_educativo_id=r.nivel_educativo_id, snies=r.snies,
        modalidad=Modalidad(r.modalidad) if r.modalidad else None,
        duracion_semestres=r.duracion_semestres, pais=r.pais,
        adjunto_diploma_key=r.adjunto_diploma_key, en_curso=r.en_curso,
    )


# ── Experiencia ────────────────────────────────────────────────────────

class ExperienciaRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def listar(self, persona_id: UUID, tipo: Optional[TipoExperiencia] = None) -> list[ExperienciaLaboral]:
        q = select(ExperienciaLaboralModel).where(
            ExperienciaLaboralModel.persona_id == persona_id,
        )
        if tipo:
            q = q.where(ExperienciaLaboralModel.tipo == tipo.value)
        q = q.order_by(ExperienciaLaboralModel.fecha_desde.desc())
        rows = (await self._s.execute(q)).scalars().all()
        return [_exp_to_domain(r) for r in rows]

    async def get(self, id: UUID) -> Optional[ExperienciaLaboral]:
        row = await self._s.get(ExperienciaLaboralModel, id)
        return _exp_to_domain(row) if row else None

    async def save(self, e: ExperienciaLaboral) -> ExperienciaLaboral:
        m = ExperienciaLaboralModel(
            id=e.id, tenant_id=e.tenant_id, persona_id=e.persona_id,
            cargo=e.cargo, entidad=e.entidad, funciones=e.funciones,
            fecha_desde=e.fecha_desde, fecha_hasta=e.fecha_hasta,
            tipo=e.tipo.value, es_actual=e.es_actual,
        )
        self._s.add(m)
        await self._s.flush()
        return e

    async def update(self, e: ExperienciaLaboral) -> ExperienciaLaboral:
        row = await self._s.get(ExperienciaLaboralModel, e.id)
        if row:
            row.cargo = e.cargo
            row.entidad = e.entidad
            row.funciones = e.funciones
            row.fecha_desde = e.fecha_desde
            row.fecha_hasta = e.fecha_hasta
            row.tipo = e.tipo.value
            row.es_actual = e.es_actual
            await self._s.flush()
        return e

    async def delete(self, id: UUID) -> None:
        row = await self._s.get(ExperienciaLaboralModel, id)
        if row:
            await self._s.delete(row)
            await self._s.flush()


def _exp_to_domain(r: ExperienciaLaboralModel) -> ExperienciaLaboral:
    return ExperienciaLaboral(
        id=r.id, tenant_id=r.tenant_id, persona_id=r.persona_id,
        cargo=r.cargo, entidad=r.entidad, funciones=r.funciones,
        fecha_desde=r.fecha_desde, fecha_hasta=r.fecha_hasta,
        tipo=TipoExperiencia(r.tipo), es_actual=r.es_actual,
    )


# ── Tarjeta Profesional ───────────────────────────────────────────────

class TarjetaRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def obtener(self, persona_id: UUID) -> Optional[TarjetaProfesional]:
        q = select(TarjetaProfesionalModel).where(
            TarjetaProfesionalModel.persona_id == persona_id,
        )
        row = (await self._s.execute(q)).scalars().first()
        return _tarjeta_to_domain(row) if row else None

    async def save(self, e: TarjetaProfesional) -> TarjetaProfesional:
        m = TarjetaProfesionalModel(
            id=e.id, tenant_id=e.tenant_id, persona_id=e.persona_id,
            numero=e.numero, entidad_expedidora=e.entidad_expedidora,
            fecha_expedicion=e.fecha_expedicion, vigencia_hasta=e.vigencia_hasta,
        )
        self._s.add(m)
        await self._s.flush()
        return e

    async def update(self, e: TarjetaProfesional) -> TarjetaProfesional:
        row = await self._s.get(TarjetaProfesionalModel, e.id)
        if row:
            row.numero = e.numero
            row.entidad_expedidora = e.entidad_expedidora
            row.fecha_expedicion = e.fecha_expedicion
            row.vigencia_hasta = e.vigencia_hasta
            await self._s.flush()
        return e


def _tarjeta_to_domain(r: TarjetaProfesionalModel) -> TarjetaProfesional:
    return TarjetaProfesional(
        id=r.id, tenant_id=r.tenant_id, persona_id=r.persona_id,
        numero=r.numero, entidad_expedidora=r.entidad_expedidora,
        fecha_expedicion=r.fecha_expedicion, vigencia_hasta=r.vigencia_hasta,
    )


# ── Competencia Empleado ───────────────────────────────────────────────

class CompetenciaEmpleadoRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def listar(self, persona_id: UUID) -> list[CompetenciaEmpleado]:
        q = select(CompetenciaEmpleadoModel).where(
            CompetenciaEmpleadoModel.persona_id == persona_id,
        )
        rows = (await self._s.execute(q)).scalars().all()
        return [_comp_to_domain(r) for r in rows]

    async def save(self, e: CompetenciaEmpleado) -> CompetenciaEmpleado:
        m = CompetenciaEmpleadoModel(
            id=e.id, tenant_id=e.tenant_id, persona_id=e.persona_id,
            competencia_id=e.competencia_id, nivel_dominio=e.nivel_dominio.value,
            certificacion_asociada_id=e.certificacion_asociada_id,
        )
        self._s.add(m)
        await self._s.flush()
        return e

    async def update(self, e: CompetenciaEmpleado) -> CompetenciaEmpleado:
        row = await self._s.get(CompetenciaEmpleadoModel, e.id)
        if row:
            row.nivel_dominio = e.nivel_dominio.value
            row.certificacion_asociada_id = e.certificacion_asociada_id
            await self._s.flush()
        return e


def _comp_to_domain(r: CompetenciaEmpleadoModel) -> CompetenciaEmpleado:
    return CompetenciaEmpleado(
        id=r.id, tenant_id=r.tenant_id, persona_id=r.persona_id,
        competencia_id=r.competencia_id, nivel_dominio=NivelDominio(r.nivel_dominio),
        certificacion_asociada_id=r.certificacion_asociada_id,
    )


# ── Certificacion ─────────────────────────────────────────────────────

class CertificacionRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def listar(self, persona_id: UUID) -> list[CertificacionEmpleado]:
        q = select(CertificacionEmpleadoModel).where(
            CertificacionEmpleadoModel.persona_id == persona_id,
        ).order_by(CertificacionEmpleadoModel.fecha_obtencion.desc())
        rows = (await self._s.execute(q)).scalars().all()
        return [_cert_to_domain(r) for r in rows]

    async def save(self, e: CertificacionEmpleado) -> CertificacionEmpleado:
        m = CertificacionEmpleadoModel(
            id=e.id, tenant_id=e.tenant_id, persona_id=e.persona_id,
            nombre=e.nombre, entidad_certificadora=e.entidad_certificadora,
            fecha_obtencion=e.fecha_obtencion, vigencia_hasta=e.vigencia_hasta,
            adjunto_key=e.adjunto_key,
        )
        self._s.add(m)
        await self._s.flush()
        return e


def _cert_to_domain(r: CertificacionEmpleadoModel) -> CertificacionEmpleado:
    return CertificacionEmpleado(
        id=r.id, tenant_id=r.tenant_id, persona_id=r.persona_id,
        nombre=r.nombre, entidad_certificadora=r.entidad_certificadora,
        fecha_obtencion=r.fecha_obtencion, vigencia_hasta=r.vigencia_hasta,
        adjunto_key=r.adjunto_key,
    )
