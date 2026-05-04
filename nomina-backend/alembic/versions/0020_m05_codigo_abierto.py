"""M05 tipos nómina: permitir códigos automáticos del sistema."""
from __future__ import annotations

from alembic import op

revision = "0020_m05_codigo_abierto"
down_revision = "0019_m08_fecha_pago_vacaciones"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint("ck_tipo_nomina_codigo", "tipo_nomina", type_="check")


def downgrade() -> None:
    op.create_check_constraint(
        "ck_tipo_nomina_codigo",
        "tipo_nomina",
        "codigo IN ('EMPLEADO_PUBLICO','TRABAJADOR_OFICIAL','PENSIONADO','APRENDIZ_SENA','SUPERNUMERARIO')",
    )
