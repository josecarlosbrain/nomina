"""Tests — Hoja de Vida domain entities + business logic."""
from __future__ import annotations

from datetime import date
from uuid import uuid4

import pytest

from nomina.modules.talento_humano.hoja_vida.domain.entities import (
    CertificacionEmpleado,
    ExperienciaLaboral,
    FormacionAcademica,
    TarjetaProfesional,
    TipoExperiencia,
    calcular_meses_sin_solapamiento,
)


# ── FormacionAcademica ─────────────────────────────────────────────────

class TestFormacionAcademica:
    def test_en_curso_cuando_fecha_grado_null(self):
        f = FormacionAcademica(
            id=uuid4(), tenant_id=uuid4(), persona_id=uuid4(),
            titulo="Ing Sistemas", institucion="UNAL",
            nivel_educativo_id=uuid4(), fecha_grado=None,
        )
        assert f.en_curso is True

    def test_no_en_curso_cuando_fecha_grado_pasada(self):
        f = FormacionAcademica(
            id=uuid4(), tenant_id=uuid4(), persona_id=uuid4(),
            titulo="Ing Sistemas", institucion="UNAL",
            nivel_educativo_id=uuid4(), fecha_grado=date(2020, 6, 15),
        )
        assert f.en_curso is False

    def test_en_curso_cuando_fecha_grado_futura(self):
        f = FormacionAcademica(
            id=uuid4(), tenant_id=uuid4(), persona_id=uuid4(),
            titulo="Maestría IA", institucion="UNAL",
            nivel_educativo_id=uuid4(), fecha_grado=date(2099, 12, 31),
        )
        assert f.en_curso is True


# ── ExperienciaLaboral ─────────────────────────────────────────────────

class TestExperienciaLaboral:
    def test_es_actual_cuando_fecha_hasta_null(self):
        e = ExperienciaLaboral(
            id=uuid4(), tenant_id=uuid4(), persona_id=uuid4(),
            cargo="Dev", entidad="Corp", tipo=TipoExperiencia.PRIVADA,
            fecha_desde=date(2020, 1, 1),
        )
        assert e.es_actual is True

    def test_no_actual_cuando_fecha_hasta_set(self):
        e = ExperienciaLaboral(
            id=uuid4(), tenant_id=uuid4(), persona_id=uuid4(),
            cargo="Dev", entidad="Corp", tipo=TipoExperiencia.PRIVADA,
            fecha_desde=date(2020, 1, 1), fecha_hasta=date(2022, 6, 30),
        )
        assert e.es_actual is False

    def test_error_fecha_hasta_antes_fecha_desde(self):
        with pytest.raises(ValueError, match="posterior"):
            ExperienciaLaboral(
                id=uuid4(), tenant_id=uuid4(), persona_id=uuid4(),
                cargo="Dev", entidad="Corp", tipo=TipoExperiencia.PRIVADA,
                fecha_desde=date(2022, 6, 30), fecha_hasta=date(2020, 1, 1),
            )

    def test_meses_experiencia(self):
        e = ExperienciaLaboral(
            id=uuid4(), tenant_id=uuid4(), persona_id=uuid4(),
            cargo="Dev", entidad="Corp", tipo=TipoExperiencia.PRIVADA,
            fecha_desde=date(2020, 1, 1), fecha_hasta=date(2022, 7, 1),
        )
        assert e.meses_experiencia() == 30


# ── Calculo Meses Sin Solapamiento ─────────────────────────────────────

class TestCalcularMesesSinSolapamiento:
    def _exp(self, desde: tuple, hasta: tuple | None = None, tipo=TipoExperiencia.PRIVADA):
        return ExperienciaLaboral(
            id=uuid4(), tenant_id=uuid4(), persona_id=uuid4(),
            cargo="X", entidad="Y", tipo=tipo,
            fecha_desde=date(*desde),
            fecha_hasta=date(*hasta) if hasta else None,
        )

    def test_sin_experiencias(self):
        assert calcular_meses_sin_solapamiento([]) == 0

    def test_una_experiencia(self):
        exps = [self._exp((2020, 1, 1), (2022, 1, 1))]
        assert calcular_meses_sin_solapamiento(exps) == 24

    def test_experiencias_no_solapadas(self):
        exps = [
            self._exp((2018, 1, 1), (2019, 1, 1)),
            self._exp((2020, 1, 1), (2022, 1, 1)),
        ]
        assert calcular_meses_sin_solapamiento(exps) == 36  # 12 + 24

    def test_experiencias_solapadas(self):
        exps = [
            self._exp((2020, 1, 1), (2022, 1, 1)),
            self._exp((2021, 1, 1), (2023, 1, 1)),
        ]
        # Merged: 2020-01 to 2023-01 = 36 meses
        assert calcular_meses_sin_solapamiento(exps) == 36

    def test_experiencias_completamente_contenidas(self):
        exps = [
            self._exp((2019, 1, 1), (2023, 1, 1)),
            self._exp((2020, 6, 1), (2021, 6, 1)),
        ]
        # Merged: 2019-01 to 2023-01 = 48 meses
        assert calcular_meses_sin_solapamiento(exps) == 48

    def test_multiples_solapamientos(self):
        exps = [
            self._exp((2018, 1, 1), (2019, 6, 1)),
            self._exp((2019, 3, 1), (2020, 6, 1)),
            self._exp((2020, 3, 1), (2021, 1, 1)),
        ]
        # Merged: 2018-01 to 2021-01 = 36 meses
        assert calcular_meses_sin_solapamiento(exps) == 36


# ── TarjetaProfesional ─────────────────────────────────────────────────

class TestTarjetaProfesional:
    def test_no_vencida_sin_vigencia(self):
        t = TarjetaProfesional(
            id=uuid4(), tenant_id=uuid4(), persona_id=uuid4(),
            numero="12345", entidad_expedidora="CPIC",
            fecha_expedicion=date(2020, 1, 1),
        )
        assert t.vencida is False

    def test_vencida(self):
        t = TarjetaProfesional(
            id=uuid4(), tenant_id=uuid4(), persona_id=uuid4(),
            numero="12345", entidad_expedidora="CPIC",
            fecha_expedicion=date(2020, 1, 1),
            vigencia_hasta=date(2021, 1, 1),
        )
        assert t.vencida is True


# ── CertificacionEmpleado ──────────────────────────────────────────────

class TestCertificacionEmpleado:
    def test_no_vencida_sin_vigencia(self):
        c = CertificacionEmpleado(
            id=uuid4(), tenant_id=uuid4(), persona_id=uuid4(),
            nombre="AWS SA", entidad_certificadora="AWS",
            fecha_obtencion=date(2023, 1, 1),
        )
        assert c.vencida is False

    def test_vencida(self):
        c = CertificacionEmpleado(
            id=uuid4(), tenant_id=uuid4(), persona_id=uuid4(),
            nombre="AWS SA", entidad_certificadora="AWS",
            fecha_obtencion=date(2020, 1, 1),
            vigencia_hasta=date(2022, 1, 1),
        )
        assert c.vencida is True
