"""Parametrización completa del empleado.

Añade todos los campos críticos a vinculacion y empleado_persona, y crea
3 tablas nuevas: beneficiario_familiar, concepto_empleado, documento_empleado.

Revision ID: 0017_empleado_full
Revises: 0016_entidades
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import NUMERIC, UUID

revision = "0017_empleado_full"
down_revision = "0016_entidades"
branch_labels = None
depends_on = None

TF = "tenant_id::text = current_setting('app.tenant_id', true)"


def upgrade() -> None:
    # ----- empleado_persona: contacto y demografía -----
    op.add_column("empleado_persona", sa.Column("email", sa.String(200), nullable=True))
    op.add_column("empleado_persona", sa.Column("telefono", sa.String(30), nullable=True))
    op.add_column("empleado_persona", sa.Column("direccion", sa.String(255), nullable=True))
    op.add_column("empleado_persona", sa.Column("ciudad_residencia", sa.String(100), nullable=True))
    op.add_column("empleado_persona", sa.Column("estado_civil", sa.String(20), nullable=True))
    op.add_column("empleado_persona", sa.Column("nivel_educativo", sa.String(30), nullable=True))
    op.add_column("empleado_persona", sa.Column("profesion", sa.String(100), nullable=True))
    op.add_column("empleado_persona", sa.Column("discapacidad", sa.Boolean, nullable=False, server_default=sa.false()))
    op.add_column("empleado_persona", sa.Column("foto_url", sa.String(500), nullable=True))

    # ----- vinculacion: contrato + entidades + jornada + costos -----
    op.add_column(
        "vinculacion",
        sa.Column("tipo_contrato", sa.String(20), nullable=False, server_default="INDEFINIDO"),
    )
    op.add_column("vinculacion", sa.Column("fecha_fin_contrato", sa.Date, nullable=True))
    op.add_column(
        "vinculacion",
        sa.Column("salario_integral", sa.Boolean, nullable=False, server_default=sa.false()),
    )
    op.add_column("vinculacion", sa.Column("salario_base", NUMERIC(15, 2), nullable=True))

    # Códigos de entidades SS (referencia al catálogo entidad_seguridad_social.codigo)
    op.add_column("vinculacion", sa.Column("arl_codigo", sa.String(20), nullable=True))
    op.add_column("vinculacion", sa.Column("ccf_codigo", sa.String(20), nullable=True))
    op.add_column("vinculacion", sa.Column("fondo_cesantias_codigo", sa.String(20), nullable=True))

    op.add_column(
        "vinculacion",
        sa.Column("tipo_jornada", sa.String(20), nullable=False, server_default="TIEMPO_COMPLETO"),
    )
    op.add_column(
        "vinculacion",
        sa.Column("horas_semanales", sa.Integer, nullable=False, server_default="44"),
    )
    op.add_column("vinculacion", sa.Column("centro_costo", sa.String(40), nullable=True))
    op.add_column("vinculacion", sa.Column("sede", sa.String(100), nullable=True))
    op.add_column(
        "vinculacion",
        sa.Column("auxilio_transporte_aplica", sa.Boolean, nullable=False, server_default=sa.true()),
    )
    op.add_column("vinculacion", sa.Column("fecha_antiguedad_reconocida", sa.Date, nullable=True))
    op.add_column("vinculacion", sa.Column("sindicato_id", UUID(as_uuid=True), nullable=True))
    op.add_column("vinculacion", sa.Column("jefe_vinculacion_id", UUID(as_uuid=True), nullable=True))

    # CHECK constraints
    op.create_check_constraint(
        "ck_vinc_tipo_contrato",
        "vinculacion",
        "tipo_contrato IN ('INDEFINIDO','FIJO','OBRA','APRENDIZAJE','PRESTACION_SERVICIOS','PROVISIONAL')",
    )
    op.create_check_constraint(
        "ck_vinc_tipo_jornada",
        "vinculacion",
        "tipo_jornada IN ('TIEMPO_COMPLETO','MEDIO_TIEMPO','POR_HORAS','TURNOS')",
    )
    op.create_check_constraint(
        "ck_vinc_horas_semanales",
        "vinculacion",
        "horas_semanales > 0 AND horas_semanales <= 60",
    )

    # ----- beneficiario_familiar -----
    op.create_table(
        "beneficiario_familiar",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column(
            "vinculacion_id",
            UUID(as_uuid=True),
            sa.ForeignKey("vinculacion.id"),
            nullable=False,
        ),
        sa.Column("tipo", sa.String(20), nullable=False),  # CONYUGE/HIJO/PADRE/MADRE/HERMANO
        sa.Column("nombres", sa.String(200), nullable=False),
        sa.Column("documento", sa.String(20), nullable=True),
        sa.Column("fecha_nacimiento", sa.Date, nullable=True),
        sa.Column("genero", sa.String(5), nullable=True),
        sa.Column("convive", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column("dependencia_economica", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column("aplica_subsidio_ccf", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("aplica_eps", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("aplica_sustitucion_pensional", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "tipo IN ('CONYUGE','COMPANERO_PERMANENTE','HIJO','PADRE','MADRE','HERMANO')",
            name="ck_benef_tipo",
        ),
    )
    op.create_index("ix_benef_vinc", "beneficiario_familiar", ["tenant_id", "vinculacion_id"])
    op.execute("ALTER TABLE beneficiario_familiar ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE beneficiario_familiar FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY benef_iso ON beneficiario_familiar USING ({TF}) WITH CHECK ({TF})"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE, DELETE ON beneficiario_familiar TO nomina_app")

    # ----- concepto_empleado -----
    op.create_table(
        "concepto_empleado",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column(
            "vinculacion_id",
            UUID(as_uuid=True),
            sa.ForeignKey("vinculacion.id"),
            nullable=False,
        ),
        sa.Column("concept_code", sa.String(40), nullable=False),
        sa.Column("valor", NUMERIC(18, 2), nullable=False),
        sa.Column("vigencia_desde", sa.Date, nullable=False),
        sa.Column("vigencia_hasta", sa.Date, nullable=True),
        sa.Column("recurrente", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column("nota", sa.String(255), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index("ix_conc_emp_vinc", "concepto_empleado", ["tenant_id", "vinculacion_id"])
    op.execute("ALTER TABLE concepto_empleado ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE concepto_empleado FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY conc_emp_iso ON concepto_empleado USING ({TF}) WITH CHECK ({TF})"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE, DELETE ON concepto_empleado TO nomina_app")

    # ----- documento_empleado -----
    op.create_table(
        "documento_empleado",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column(
            "vinculacion_id",
            UUID(as_uuid=True),
            sa.ForeignKey("vinculacion.id"),
            nullable=False,
        ),
        sa.Column("tipo", sa.String(40), nullable=False),  # CONTRATO/HOJA_VIDA/CC/AFILIACION_EPS/etc
        sa.Column("nombre", sa.String(255), nullable=False),
        sa.Column("url", sa.String(1000), nullable=False),
        sa.Column("hash_sha256", sa.String(64), nullable=True),
        sa.Column("size_bytes", sa.BigInteger, nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index("ix_doc_emp_vinc", "documento_empleado", ["tenant_id", "vinculacion_id"])
    op.execute("ALTER TABLE documento_empleado ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE documento_empleado FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY doc_emp_iso ON documento_empleado USING ({TF}) WITH CHECK ({TF})"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE, DELETE ON documento_empleado TO nomina_app")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS documento_empleado CASCADE")
    op.execute("DROP TABLE IF EXISTS concepto_empleado CASCADE")
    op.execute("DROP TABLE IF EXISTS beneficiario_familiar CASCADE")

    op.drop_constraint("ck_vinc_horas_semanales", "vinculacion")
    op.drop_constraint("ck_vinc_tipo_jornada", "vinculacion")
    op.drop_constraint("ck_vinc_tipo_contrato", "vinculacion")
    for col in (
        "jefe_vinculacion_id",
        "sindicato_id",
        "fecha_antiguedad_reconocida",
        "auxilio_transporte_aplica",
        "sede",
        "centro_costo",
        "horas_semanales",
        "tipo_jornada",
        "fondo_cesantias_codigo",
        "ccf_codigo",
        "arl_codigo",
        "salario_base",
        "salario_integral",
        "fecha_fin_contrato",
        "tipo_contrato",
    ):
        op.drop_column("vinculacion", col)
    for col in (
        "foto_url",
        "discapacidad",
        "profesion",
        "nivel_educativo",
        "estado_civil",
        "ciudad_residencia",
        "direccion",
        "telefono",
        "email",
    ):
        op.drop_column("empleado_persona", col)
