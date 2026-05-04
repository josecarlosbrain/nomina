"""G1S1 — Hoja de Vida Integral + Expediente Digital.

Tables: nivel_educativo, formacion_academica, experiencia_laboral,
        tarjeta_profesional, competencia_empleado, certificacion_empleado,
        expediente_digital, vinculacion_documento.
RLS policies on all new tables.

Revision ID: 0023_g1s1_hoja_vida_expediente
Revises: 0022_m30_convenios
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

revision = "0023_g1s1_hoja_vida_expediente"
down_revision = "0022_m30_convenios"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── nivel_educativo ────────────────────────────────────────
    op.create_table(
        "nivel_educativo",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), sa.ForeignKey("empresa.id"), nullable=False),
        sa.Column("nombre", sa.String(100), nullable=False),
        sa.Column("orden", sa.Integer, nullable=False),
        sa.Column("activo", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("tenant_id", "nombre", name="uq_nivel_edu_nombre"),
        sa.UniqueConstraint("tenant_id", "orden", name="uq_nivel_edu_orden"),
    )

    # ── formacion_academica ────────────────────────────────────
    op.create_table(
        "formacion_academica",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("persona_id", UUID(as_uuid=True), sa.ForeignKey("empleado_persona.id"), nullable=False),
        sa.Column("titulo", sa.String(200), nullable=False),
        sa.Column("institucion", sa.String(200), nullable=False),
        sa.Column("fecha_grado", sa.Date, nullable=True),
        sa.Column("nivel_educativo_id", UUID(as_uuid=True), sa.ForeignKey("nivel_educativo.id"), nullable=False),
        sa.Column("snies", sa.String(20), nullable=True),
        sa.Column("modalidad", sa.String(20), nullable=True),
        sa.Column("duracion_semestres", sa.Integer, nullable=True),
        sa.Column("pais", sa.String(100), nullable=False, server_default="Colombia"),
        sa.Column("adjunto_diploma_key", sa.String(500), nullable=True),
        sa.Column("en_curso", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_formacion_persona", "formacion_academica", ["tenant_id", "persona_id"])

    # ── experiencia_laboral ────────────────────────────────────
    op.create_table(
        "experiencia_laboral",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("persona_id", UUID(as_uuid=True), sa.ForeignKey("empleado_persona.id"), nullable=False),
        sa.Column("cargo", sa.String(200), nullable=False),
        sa.Column("entidad", sa.String(200), nullable=False),
        sa.Column("funciones", sa.Text, nullable=True),
        sa.Column("fecha_desde", sa.Date, nullable=False),
        sa.Column("fecha_hasta", sa.Date, nullable=True),
        sa.Column("tipo", sa.String(20), nullable=False),
        sa.Column("es_actual", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.CheckConstraint("fecha_hasta IS NULL OR fecha_hasta > fecha_desde", name="ck_exp_fechas"),
    )
    op.create_index("ix_experiencia_persona", "experiencia_laboral", ["tenant_id", "persona_id"])

    # ── tarjeta_profesional ────────────────────────────────────
    op.create_table(
        "tarjeta_profesional",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("persona_id", UUID(as_uuid=True), sa.ForeignKey("empleado_persona.id"), nullable=False),
        sa.Column("numero", sa.String(50), nullable=False),
        sa.Column("entidad_expedidora", sa.String(200), nullable=False),
        sa.Column("fecha_expedicion", sa.Date, nullable=False),
        sa.Column("vigencia_hasta", sa.Date, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("tenant_id", "numero", name="uq_tarjeta_numero"),
    )
    op.create_index("ix_tarjeta_persona", "tarjeta_profesional", ["tenant_id", "persona_id"])

    # ── competencia_empleado ───────────────────────────────────
    op.create_table(
        "competencia_empleado",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("persona_id", UUID(as_uuid=True), sa.ForeignKey("empleado_persona.id"), nullable=False),
        sa.Column("competencia_id", UUID(as_uuid=True), nullable=False),
        sa.Column("nivel_dominio", sa.String(20), nullable=False),
        sa.Column("certificacion_asociada_id", UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("tenant_id", "persona_id", "competencia_id", name="uq_comp_persona"),
    )
    op.create_index("ix_comp_persona", "competencia_empleado", ["tenant_id", "persona_id"])

    # ── certificacion_empleado ─────────────────────────────────
    op.create_table(
        "certificacion_empleado",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("persona_id", UUID(as_uuid=True), sa.ForeignKey("empleado_persona.id"), nullable=False),
        sa.Column("nombre", sa.String(200), nullable=False),
        sa.Column("entidad_certificadora", sa.String(200), nullable=False),
        sa.Column("fecha_obtencion", sa.Date, nullable=False),
        sa.Column("vigencia_hasta", sa.Date, nullable=True),
        sa.Column("adjunto_key", sa.String(500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_cert_persona", "certificacion_empleado", ["tenant_id", "persona_id"])

    # ── expediente_digital ─────────────────────────────────────
    op.create_table(
        "expediente_digital",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", UUID(as_uuid=True), sa.ForeignKey("vinculacion.id"), nullable=False),
        sa.Column("tipo_documento", sa.String(30), nullable=False),
        sa.Column("nombre", sa.String(200), nullable=False),
        sa.Column("descripcion", sa.Text, nullable=True),
        sa.Column("fecha_documento", sa.Date, nullable=False),
        sa.Column("s3_key", sa.String(500), nullable=False),
        sa.Column("content_type", sa.String(100), nullable=False),
        sa.Column("tamano_bytes", sa.Integer, nullable=False),
        sa.Column("usuario_upload_id", UUID(as_uuid=True), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_exp_vinculacion", "expediente_digital", ["tenant_id", "vinculacion_id"])
    op.create_index("ix_exp_tipo", "expediente_digital", ["tenant_id", "tipo_documento"])
    op.create_index("ix_exp_fecha", "expediente_digital", ["tenant_id", "fecha_documento"])

    # ── vinculacion_documento ──────────────────────────────────
    op.create_table(
        "vinculacion_documento",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("documento_id", UUID(as_uuid=True), sa.ForeignKey("expediente_digital.id"), nullable=False),
        sa.Column("entidad_tipo", sa.String(50), nullable=False),
        sa.Column("entidad_id", UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("documento_id", "entidad_tipo", "entidad_id", name="uq_vinc_doc"),
    )
    op.create_index("ix_vinc_doc_doc", "vinculacion_documento", ["documento_id"])
    op.create_index("ix_vinc_doc_ent", "vinculacion_documento", ["entidad_tipo", "entidad_id"])

    # ── RLS policies ───────────────────────────────────────────
    _tables = [
        "nivel_educativo", "formacion_academica", "experiencia_laboral",
        "tarjeta_profesional", "competencia_empleado", "certificacion_empleado",
        "expediente_digital", "vinculacion_documento",
    ]
    for tbl in _tables:
        op.execute(f"ALTER TABLE {tbl} ENABLE ROW LEVEL SECURITY")
        op.execute(
            f"CREATE POLICY tenant_isolation_{tbl} ON {tbl} "
            f"USING (tenant_id = current_setting('app.current_tenant_id')::uuid)"
        )


def downgrade() -> None:
    _tables = [
        "vinculacion_documento", "expediente_digital",
        "certificacion_empleado", "competencia_empleado",
        "tarjeta_profesional", "experiencia_laboral",
        "formacion_academica", "nivel_educativo",
    ]
    for tbl in _tables:
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation_{tbl} ON {tbl}")
        op.drop_table(tbl)
