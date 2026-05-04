"""M01 maestros: empleado_persona, cargo, vinculacion, parametro_normativo, sindicato, historia_cargo.

Incluye RLS por tenant_id (excepto parametro_normativo donde se permite global tenant_id IS NULL).
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB, UUID

revision = "0002_m01"
down_revision = "0001_m24"
branch_labels = None
depends_on = None


TENANT_FILTER = "tenant_id::text = current_setting('app.tenant_id', true)"
TENANT_OR_GLOBAL = (
    "tenant_id IS NULL OR tenant_id::text = current_setting('app.tenant_id', true)"
)


def _enable_rls(table: str, expr: str = TENANT_FILTER) -> None:
    op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
    op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY {table}_tenant_isolation ON {table} "
        f"USING ({expr}) WITH CHECK ({expr})"
    )


def upgrade() -> None:
    # ---------- empleado_persona ----------
    op.create_table(
        "empleado_persona",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("cedula", sa.String(20), nullable=False),
        sa.Column("tipo_documento", sa.String(15), nullable=False),
        sa.Column("nombres", sa.String(120), nullable=False),
        sa.Column("apellidos", sa.String(120), nullable=False),
        sa.Column("fecha_nacimiento", sa.Date, nullable=False),
        sa.Column("genero", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("tenant_id", "cedula", name="uq_persona_tenant_cedula"),
    )
    op.create_index("ix_persona_tenant", "empleado_persona", ["tenant_id"])
    _enable_rls("empleado_persona")

    # ---------- cargo ----------
    op.create_table(
        "cargo",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("codigo", sa.String(40), nullable=False),
        sa.Column("denominacion", sa.String(200), nullable=False),
        sa.Column("nivel", sa.String(20), nullable=False),
        sa.Column("grado_salarial", sa.String(10), nullable=False),
        sa.Column("asignacion_basica", sa.Numeric(15, 2), nullable=False),
        sa.Column("clase_riesgo_arl", sa.String(5), nullable=False),
        sa.Column("vigencia_desde", sa.Date, nullable=False),
        sa.Column("vigencia_hasta", sa.Date, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("asignacion_basica > 0", name="ck_cargo_ab_positiva"),
        sa.CheckConstraint(
            "vigencia_hasta IS NULL OR vigencia_hasta > vigencia_desde",
            name="ck_cargo_vigencia_orden",
        ),
    )
    op.create_index("ix_cargo_tenant_codigo", "cargo", ["tenant_id", "codigo"])
    op.create_index("ix_cargo_vigencia", "cargo", ["tenant_id", "codigo", "vigencia_desde"])
    _enable_rls("cargo")

    # ---------- vinculacion ----------
    op.create_table(
        "vinculacion",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("persona_id", UUID(as_uuid=True), sa.ForeignKey("empleado_persona.id"), nullable=False),
        sa.Column("cargo_id", UUID(as_uuid=True), sa.ForeignKey("cargo.id"), nullable=False),
        sa.Column("tipo_nomina_id", UUID(as_uuid=True), nullable=False),
        sa.Column("fecha_ingreso", sa.Date, nullable=False),
        sa.Column("fecha_retiro", sa.Date, nullable=True),
        sa.Column("motivo_retiro", sa.String(200), nullable=True),
        sa.Column("estado", sa.String(20), nullable=False),
        sa.Column("regimen_pensional", sa.String(10), nullable=False),
        sa.Column("afp_codigo", sa.String(10), nullable=False),
        sa.Column("eps_codigo", sa.String(10), nullable=False),
        sa.Column("cuenta_bancaria", sa.String(30), nullable=False),
        sa.Column("banco_codigo", sa.String(10), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint(
            "fecha_retiro IS NULL OR fecha_retiro >= fecha_ingreso",
            name="ck_vinc_fechas",
        ),
    )
    op.create_index("ix_vinc_tenant_persona", "vinculacion", ["tenant_id", "persona_id"])
    op.create_index("ix_vinc_tenant_estado", "vinculacion", ["tenant_id", "estado"])
    # Una sola vinculación activa por persona (parcial)
    op.execute(
        "CREATE UNIQUE INDEX uq_vinc_persona_activa ON vinculacion(tenant_id, persona_id) "
        "WHERE estado IN ('ACTIVA','EN_ENCARGO','SUSPENDIDA','EN_LICENCIA_NR')"
    )
    _enable_rls("vinculacion")

    # ---------- parametro_normativo ----------
    op.create_table(
        "parametro_normativo",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=True),
        sa.Column("codigo", sa.String(40), nullable=False),
        sa.Column("valor", sa.Numeric(18, 4), nullable=False),
        sa.Column("vigencia_desde", sa.Date, nullable=False),
        sa.Column("vigencia_hasta", sa.Date, nullable=True),
        sa.Column("documento_soporte", sa.String(255), nullable=False),
        sa.Column("metadata", JSONB, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_param_codigo_fecha", "parametro_normativo", ["codigo", "vigencia_desde"])
    op.create_index("ix_param_tenant_codigo", "parametro_normativo", ["tenant_id", "codigo"])
    _enable_rls("parametro_normativo", expr=TENANT_OR_GLOBAL)

    # ---------- sindicato ----------
    op.create_table(
        "sindicato",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("codigo", sa.String(40), nullable=False),
        sa.Column("nombre", sa.String(200), nullable=False),
        sa.Column("convencion_vigente", sa.Boolean, server_default=sa.text("false"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("tenant_id", "codigo", name="uq_sind_tenant_codigo"),
    )
    _enable_rls("sindicato")

    # ---------- historia_cargo (append-only via trigger) ----------
    op.create_table(
        "historia_cargo",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", UUID(as_uuid=True), sa.ForeignKey("vinculacion.id"), nullable=False),
        sa.Column("cargo_id", UUID(as_uuid=True), sa.ForeignKey("cargo.id"), nullable=False),
        sa.Column("desde", sa.Date, nullable=False),
        sa.Column("hasta", sa.Date, nullable=True),
        sa.Column("motivo", sa.String(200), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_histcargo_vinc", "historia_cargo", ["tenant_id", "vinculacion_id"])
    op.execute(
        """
        CREATE OR REPLACE FUNCTION raise_historia_cargo_immutable() RETURNS trigger AS $$
        BEGIN
            RAISE EXCEPTION 'historia_cargo es append-only';
        END;
        $$ LANGUAGE plpgsql;
        """
    )
    op.execute(
        "CREATE TRIGGER historia_cargo_no_mutate BEFORE UPDATE OR DELETE ON historia_cargo "
        "FOR EACH ROW EXECUTE FUNCTION raise_historia_cargo_immutable()"
    )
    _enable_rls("historia_cargo")

    # Permisos al rol nomina_app sobre tablas mutables
    op.execute(
        "GRANT SELECT, INSERT, UPDATE ON empleado_persona, cargo, vinculacion, "
        "parametro_normativo, sindicato TO nomina_app"
    )
    op.execute("GRANT SELECT, INSERT ON historia_cargo TO nomina_app")


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS historia_cargo_no_mutate ON historia_cargo")
    op.execute("DROP FUNCTION IF EXISTS raise_historia_cargo_immutable()")
    for t in ("historia_cargo", "sindicato", "parametro_normativo", "vinculacion", "cargo", "empleado_persona"):
        op.execute(f"DROP TABLE IF EXISTS {t} CASCADE")
