"""M24 — schema inicial: users, refresh_tokens, mfa_secrets, confirmation_tokens, audit_log particionado.

Incluye:
- RLS en todas las tablas con tenant_id
- audit_log particionado RANGE por timestamp (mensual)
- trigger append-only sobre audit_log
- política RLS también sobre audit_log
- partición inicial 2026-04
- rol postgres `nomina_app` sin permisos UPDATE/DELETE en audit_log

Revision ID: 0001_m24
"""
from alembic import op

revision = "0001_m24"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")

    # users
    op.execute("""
    CREATE TABLE users (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        tenant_id UUID,
        email VARCHAR(200) NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        nombre_completo VARCHAR(200) NOT NULL,
        rol VARCHAR(20) NOT NULL,
        activo BOOLEAN NOT NULL DEFAULT TRUE,
        failed_login_attempts INT NOT NULL DEFAULT 0,
        locked_until TIMESTAMPTZ,
        last_login_at TIMESTAMPTZ,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        CONSTRAINT uq_user_tenant_email UNIQUE (tenant_id, email)
    );
    CREATE INDEX idx_users_tenant ON users(tenant_id);
    """)

    op.execute("""
    CREATE TABLE refresh_tokens (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        token_hash VARCHAR(255) NOT NULL UNIQUE,
        expires_at TIMESTAMPTZ NOT NULL,
        revoked BOOLEAN NOT NULL DEFAULT FALSE,
        used_at TIMESTAMPTZ,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE INDEX idx_refresh_user ON refresh_tokens(user_id);
    """)

    op.execute("""
    CREATE TABLE mfa_secrets (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
        secret_encrypted BYTEA NOT NULL,
        verified BOOLEAN NOT NULL DEFAULT FALSE,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    """)

    op.execute("""
    CREATE TABLE confirmation_tokens (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        operation VARCHAR(100) NOT NULL,
        issued_at TIMESTAMPTZ NOT NULL,
        consumed_at TIMESTAMPTZ,
        expires_at TIMESTAMPTZ NOT NULL
    );
    """)

    # audit_log particionado
    op.execute("""
    CREATE TABLE audit_log (
        id UUID NOT NULL DEFAULT gen_random_uuid(),
        tenant_id UUID,
        tabla_afectada VARCHAR(100) NOT NULL,
        registro_id UUID NOT NULL,
        accion VARCHAR(20) NOT NULL,
        usuario_id UUID NOT NULL,
        valores_antes JSONB,
        valores_despues JSONB,
        metadata JSONB NOT NULL,
        timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        PRIMARY KEY (id, timestamp)
    ) PARTITION BY RANGE (timestamp);
    CREATE INDEX idx_audit_tenant_tabla_ts ON audit_log(tenant_id, tabla_afectada, timestamp);
    CREATE INDEX idx_audit_tenant_registro ON audit_log(tenant_id, registro_id);
    """)

    # Partición inicial mes vigente (2026-04)
    op.execute("""
    CREATE TABLE audit_log_2026_04 PARTITION OF audit_log
        FOR VALUES FROM ('2026-04-01') TO ('2026-05-01');
    CREATE TABLE audit_log_2026_05 PARTITION OF audit_log
        FOR VALUES FROM ('2026-05-01') TO ('2026-06-01');
    """)

    # Trigger append-only (BR-AUDIT-02)
    op.execute("""
    CREATE FUNCTION raise_audit_immutable() RETURNS trigger AS $$
    BEGIN
        RAISE EXCEPTION 'audit_log is append-only';
    END;
    $$ LANGUAGE plpgsql;

    CREATE TRIGGER audit_immutable
    BEFORE UPDATE OR DELETE ON audit_log
    FOR EACH ROW EXECUTE FUNCTION raise_audit_immutable();
    """)

    # RLS sobre todas las tablas con tenant_id
    for table in ("users",):
        op.execute(f"""
        ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
        ALTER TABLE {table} FORCE ROW LEVEL SECURITY;
        CREATE POLICY tenant_isolation_{table} ON {table}
            USING (tenant_id IS NULL OR tenant_id = current_setting('app.tenant_id', true)::uuid);
        """)
    op.execute("""
    ALTER TABLE audit_log ENABLE ROW LEVEL SECURITY;
    ALTER TABLE audit_log FORCE ROW LEVEL SECURITY;
    CREATE POLICY tenant_isolation_audit ON audit_log
        USING (tenant_id IS NULL OR tenant_id = current_setting('app.tenant_id', true)::uuid);
    """)

    # Rol nomina_app sin UPDATE/DELETE sobre audit_log
    op.execute("""
    DO $$
    BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='nomina_app') THEN
            CREATE ROLE nomina_app NOLOGIN;
        END IF;
    END $$;
    GRANT SELECT, INSERT ON audit_log TO nomina_app;
    """)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS audit_log CASCADE")
    op.execute("DROP FUNCTION IF EXISTS raise_audit_immutable() CASCADE")
    op.execute("DROP TABLE IF EXISTS confirmation_tokens CASCADE")
    op.execute("DROP TABLE IF EXISTS mfa_secrets CASCADE")
    op.execute("DROP TABLE IF EXISTS refresh_tokens CASCADE")
    op.execute("DROP TABLE IF EXISTS users CASCADE")
