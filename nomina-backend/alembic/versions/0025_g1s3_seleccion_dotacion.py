"""G1S3 — Selección + Dotación.

Tables: convocatoria, postulante, criterio_evaluacion, evaluacion_postulante,
        articulo_dotacion, talla_empleado, proveedor_dotacion, orden_compra,
        linea_orden_compra, entrega_dotacion.
RLS on all tables.

Revision ID: 0025_g1s3_seleccion_dotacion
Revises: 0024_g1s2_situaciones_admin
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import ARRAY, UUID

revision = "0025_g1s3_seleccion_dotacion"
down_revision = "0024_g1s2_situaciones_admin"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── Selección ──────────────────────────────────────────────
    op.create_table("convocatoria",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("cargo_id", UUID(as_uuid=True), sa.ForeignKey("cargo.id"), nullable=False),
        sa.Column("dependencia_id", UUID(as_uuid=True), nullable=True),
        sa.Column("requisitos_texto", sa.Text, nullable=True),
        sa.Column("fecha_apertura", sa.Date, nullable=False),
        sa.Column("fecha_cierre", sa.Date, nullable=False),
        sa.Column("estado", sa.String(20), nullable=False, server_default="abierta"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_conv_tenant", "convocatoria", ["tenant_id"])
    op.create_index("ix_conv_estado", "convocatoria", ["tenant_id", "estado"])

    op.create_table("postulante",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("convocatoria_id", UUID(as_uuid=True), sa.ForeignKey("convocatoria.id"), nullable=False),
        sa.Column("cedula", sa.String(20), nullable=False),
        sa.Column("nombres", sa.String(120), nullable=False),
        sa.Column("apellidos", sa.String(120), nullable=False),
        sa.Column("email", sa.String(200), nullable=True),
        sa.Column("telefono", sa.String(30), nullable=True),
        sa.Column("es_interno", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("seleccionado", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("convocatoria_id", "cedula", name="uq_postulante_conv_cedula"),
    )
    op.create_index("ix_postulante_conv", "postulante", ["convocatoria_id"])

    op.create_table("criterio_evaluacion",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("convocatoria_id", UUID(as_uuid=True), sa.ForeignKey("convocatoria.id"), nullable=False),
        sa.Column("nombre", sa.String(200), nullable=False),
        sa.Column("peso_porcentual", sa.Numeric(5, 2), nullable=False),
        sa.Column("puntaje_maximo", sa.Numeric(5, 2), nullable=False),
    )
    op.create_index("ix_criterio_conv", "criterio_evaluacion", ["convocatoria_id"])

    op.create_table("evaluacion_postulante",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("postulante_id", UUID(as_uuid=True), sa.ForeignKey("postulante.id"), nullable=False),
        sa.Column("criterio_id", UUID(as_uuid=True), sa.ForeignKey("criterio_evaluacion.id"), nullable=False),
        sa.Column("puntaje", sa.Numeric(5, 2), nullable=False),
        sa.Column("observaciones", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("postulante_id", "criterio_id", name="uq_eval_post_crit"),
    )
    op.create_index("ix_eval_postulante", "evaluacion_postulante", ["postulante_id"])

    # ── Dotación ───────────────────────────────────────────────
    op.create_table("articulo_dotacion",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("nombre", sa.String(200), nullable=False),
        sa.Column("tipo", sa.String(20), nullable=False),
        sa.Column("tallas_disponibles", ARRAY(sa.String(10)), nullable=False),
        sa.Column("activo", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_art_dot_tenant", "articulo_dotacion", ["tenant_id"])

    op.create_table("talla_empleado",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", UUID(as_uuid=True), sa.ForeignKey("vinculacion.id"), nullable=False),
        sa.Column("tipo_prenda", sa.String(30), nullable=False),
        sa.Column("talla", sa.String(10), nullable=False),
        sa.Column("fecha_registro", sa.Date, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_talla_vinc", "talla_empleado", ["tenant_id", "vinculacion_id"])

    op.create_table("proveedor_dotacion",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("razon_social", sa.String(200), nullable=False),
        sa.Column("nit", sa.String(20), nullable=False),
        sa.Column("contacto_nombre", sa.String(120), nullable=True),
        sa.Column("contacto_telefono", sa.String(30), nullable=True),
        sa.Column("contacto_email", sa.String(200), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("tenant_id", "nit", name="uq_prov_nit"),
    )
    op.create_index("ix_prov_tenant", "proveedor_dotacion", ["tenant_id"])

    op.create_table("orden_compra",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("proveedor_id", UUID(as_uuid=True), sa.ForeignKey("proveedor_dotacion.id"), nullable=False),
        sa.Column("estado", sa.String(20), nullable=False, server_default="borrador"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_oc_tenant", "orden_compra", ["tenant_id"])

    op.create_table("linea_orden_compra",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("orden_id", UUID(as_uuid=True), sa.ForeignKey("orden_compra.id"), nullable=False),
        sa.Column("articulo_id", UUID(as_uuid=True), sa.ForeignKey("articulo_dotacion.id"), nullable=False),
        sa.Column("talla", sa.String(10), nullable=False),
        sa.Column("cantidad", sa.Integer, nullable=False),
        sa.Column("valor_unitario", sa.Numeric(12, 2), nullable=False),
    )
    op.create_index("ix_loc_orden", "linea_orden_compra", ["orden_id"])

    op.create_table("entrega_dotacion",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", UUID(as_uuid=True), sa.ForeignKey("vinculacion.id"), nullable=False),
        sa.Column("articulo_id", UUID(as_uuid=True), sa.ForeignKey("articulo_dotacion.id"), nullable=False),
        sa.Column("talla", sa.String(10), nullable=False),
        sa.Column("fecha_entrega", sa.Date, nullable=False),
        sa.Column("periodo_anual", sa.Integer, nullable=False),
        sa.Column("anio", sa.Integer, nullable=False),
        sa.Column("constancia_key", sa.String(500), nullable=True),
        sa.Column("rechazada", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("motivo_rechazo", sa.String(500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_entrega_vinc", "entrega_dotacion", ["tenant_id", "vinculacion_id"])
    op.create_index("ix_entrega_anio", "entrega_dotacion", ["tenant_id", "anio", "periodo_anual"])

    # ── RLS ────────────────────────────────────────────────────
    _tables = [
        "convocatoria", "postulante", "criterio_evaluacion", "evaluacion_postulante",
        "articulo_dotacion", "talla_empleado", "proveedor_dotacion",
        "orden_compra", "linea_orden_compra", "entrega_dotacion",
    ]
    for tbl in _tables:
        op.execute(f"ALTER TABLE {tbl} ENABLE ROW LEVEL SECURITY")
        op.execute(
            f"CREATE POLICY tenant_isolation_{tbl} ON {tbl} "
            f"USING (tenant_id = current_setting('app.current_tenant_id')::uuid)"
        )


def downgrade() -> None:
    _tables = [
        "entrega_dotacion", "linea_orden_compra", "orden_compra",
        "proveedor_dotacion", "talla_empleado", "articulo_dotacion",
        "evaluacion_postulante", "criterio_evaluacion", "postulante", "convocatoria",
    ]
    for tbl in _tables:
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation_{tbl} ON {tbl}")
        op.drop_table(tbl)
