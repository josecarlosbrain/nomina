"""Agrega índices faltantes para performance en tablas multi-tenant.

Cubre: pensionado, periodo, planilla_pila, linea_pila, beneficiario_sustitucion,
liquidacion_definitiva, dian_nomina_electronica, embargo, libranza, historia_salario.
"""
from __future__ import annotations

from alembic import op

revision = "0021_add_missing_indexes"
down_revision = "0020_m05_codigo_abierto"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # M05 — pensionado
    op.create_index("ix_pensionado_tenant_vinculacion", "pensionado", ["tenant_id", "vinculacion_id"])

    # M17 — periodo
    op.create_index("ix_periodo_tenant_estado", "periodo", ["tenant_id", "estado"])
    op.create_index("ix_periodo_tenant_tipo_nomina", "periodo", ["tenant_id", "tipo_nomina_id"])

    # M13 — PILA
    op.create_index("ix_planilla_pila_tenant_periodo", "planilla_pila", ["tenant_id", "periodo_id"])
    op.create_index("ix_linea_pila_planilla", "linea_pila", ["planilla_id"])
    op.create_index("ix_linea_pila_tenant", "linea_pila", ["tenant_id"])

    # M07 — sustitución pensional
    op.create_index("ix_beneficiario_sustitucion_tenant_pensionado", "beneficiario_sustitucion", ["tenant_id", "pensionado_id"])

    # M12 — liquidación definitiva + DIAN
    op.create_index("ix_liquidacion_definitiva_tenant_vinc", "liquidacion_definitiva", ["tenant_id", "vinculacion_id"])
    op.create_index("ix_dian_nomina_electronica_tenant", "dian_nomina_electronica", ["tenant_id", "liquidacion_id"])

    # M11 — embargos
    op.create_index("ix_embargo_tenant_vinculacion", "embargo", ["tenant_id", "vinculacion_id"])

    # M10 — libranzas
    op.create_index("ix_libranza_tenant_vinculacion", "libranza", ["tenant_id", "vinculacion_id"])

    # Historia salario
    op.create_index("ix_historia_salario_tenant_vinc_created", "historia_salario", ["tenant_id", "vinculacion_id", "created_at"])


def downgrade() -> None:
    op.drop_index("ix_historia_salario_tenant_vinc_created", "historia_salario")
    op.drop_index("ix_libranza_tenant_vinculacion", "libranza")
    op.drop_index("ix_embargo_tenant_vinculacion", "embargo")
    op.drop_index("ix_dian_nomina_electronica_tenant", "dian_nomina_electronica")
    op.drop_index("ix_liquidacion_definitiva_tenant_vinc", "liquidacion_definitiva")
    op.drop_index("ix_beneficiario_sustitucion_tenant_pensionado", "beneficiario_sustitucion")
    op.drop_index("ix_linea_pila_tenant", "linea_pila")
    op.drop_index("ix_linea_pila_planilla", "linea_pila")
    op.drop_index("ix_planilla_pila_tenant_periodo", "planilla_pila")
    op.drop_index("ix_periodo_tenant_tipo_nomina", "periodo")
    op.drop_index("ix_periodo_tenant_estado", "periodo")
    op.drop_index("ix_pensionado_tenant_vinculacion", "pensionado")
