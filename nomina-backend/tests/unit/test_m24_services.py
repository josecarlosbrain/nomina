"""M24 — Tests para AuthService, MFAService, TokenManager, SuperAdminAuditWrapper."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID, uuid4

import pytest

from nomina.core.auth.application.auth_service import AuthService
from nomina.core.auth.application.mfa_service import MFAService
from nomina.core.auth.application.super_admin_audit_wrapper import SuperAdminAuditWrapper
from nomina.core.auth.application.token_manager import TokenManager, TokenReuseDetected
from nomina.core.auth.domain.entities import User
from nomina.core.auth.domain.exceptions import AccountLockedError, InvalidCredentialsError
from nomina.core.auth.domain.value_objects import Role
from nomina.core.auth.infrastructure.jwt_provider import JWTProvider, generate_keypair
from nomina.core.auth.infrastructure.password_hasher import hash_password
from nomina.core.auth.infrastructure.rate_limiter import InMemoryRateLimiter
from nomina.core.auth.infrastructure.totp_provider import TOTPProvider
from nomina.core.audit.application.audit_logger import AuditLogger
from nomina.core.audit.domain.entities import AuditAction
from nomina.core.tenant.domain.tenant_context import TenantContext, TenantInfo


# ---------------- AuthService.login ----------------

class _UserRepo:
    def __init__(self, user):
        self.user = user
        self.saved = []

    async def find_by_email(self, email):
        return self.user if self.user and self.user.email == email else None

    async def save(self, user):
        self.saved.append(user)


class _RefreshRepo:
    def __init__(self):
        self.saved = []
        self.records = []

    async def save(self, *, user_id, token_hash, expires_at):
        rec = SimpleNamespace(
            id=uuid4(), user_id=user_id, token_hash=token_hash,
            expires_at=expires_at, revoked=False, used_at=None,
        )
        self.records.append(rec)

    async def find_by_hash(self, token_hash):
        for r in self.records:
            if r.token_hash == token_hash:
                return r
        return None

    async def mark_used(self, token_id):
        for r in self.records:
            if r.id == token_id:
                r.used_at = datetime.now(timezone.utc)

    async def revoke_all_for_user(self, user_id):
        for r in self.records:
            if r.user_id == user_id:
                r.revoked = True


def _build_user(rol=Role.JEFE_NOMINA, password="Tr0ub4dor&3xx!"):
    return User(
        id=uuid4(),
        tenant_id=uuid4(),
        email="jefe@empresa.gov.co",
        password_hash=hash_password(password),
        nombre_completo="Jefe",
        rol=rol,
    )


@pytest.mark.asyncio
async def test_auth_service_login_success_returns_token_pair():
    user = _build_user()
    user_repo = _UserRepo(user)
    refresh_repo = _RefreshRepo()
    priv, pub = generate_keypair()
    jwt_p = JWTProvider(priv, pub)
    audit = AuditLogger(repo=AsyncMock())
    svc = AuthService(user_repo, refresh_repo, jwt_p, InMemoryRateLimiter(), audit)

    pair = await svc.login(
        email=user.email, password="Tr0ub4dor&3xx!",
        ip="1.2.3.4", user_agent="ua", request_id="r",
    )
    assert pair.access_token
    assert pair.refresh_token
    decoded = jwt_p.decode(pair.access_token)
    assert decoded["sub"] == str(user.id)
    assert decoded["mfa_verified"] is False
    assert len(refresh_repo.records) == 1
    assert user.failed_login_attempts == 0


@pytest.mark.asyncio
async def test_auth_service_login_wrong_password_increments_attempts():
    user = _build_user()
    user_repo = _UserRepo(user)
    svc = AuthService(
        user_repo, _RefreshRepo(),
        JWTProvider(*generate_keypair()),
        InMemoryRateLimiter(),
        AuditLogger(repo=AsyncMock()),
    )
    with pytest.raises(InvalidCredentialsError):
        await svc.login(
            email=user.email, password="wrong",
            ip="1.2.3.4", user_agent="ua", request_id="r",
        )
    assert user.failed_login_attempts == 1


@pytest.mark.asyncio
async def test_auth_service_locked_user_cannot_login():
    user = _build_user()
    user.locked_until = datetime.now(timezone.utc) + timedelta(minutes=10)
    svc = AuthService(
        _UserRepo(user), _RefreshRepo(),
        JWTProvider(*generate_keypair()),
        InMemoryRateLimiter(),
        AuditLogger(repo=AsyncMock()),
    )
    with pytest.raises(AccountLockedError):
        await svc.login(
            email=user.email, password="Tr0ub4dor&3xx!",
            ip="1.2.3.4", user_agent="ua", request_id="r",
        )


@pytest.mark.asyncio
async def test_auth_service_rate_limited():
    user = _build_user()
    rl = InMemoryRateLimiter(max_hits=2, window_seconds=60)
    svc = AuthService(
        _UserRepo(user), _RefreshRepo(),
        JWTProvider(*generate_keypair()),
        rl,
        AuditLogger(repo=AsyncMock()),
    )
    await svc.login(email=user.email, password="Tr0ub4dor&3xx!",
                    ip="1.2.3.4", user_agent="ua", request_id="r")
    await svc.login(email=user.email, password="Tr0ub4dor&3xx!",
                    ip="1.2.3.4", user_agent="ua", request_id="r")
    with pytest.raises(InvalidCredentialsError, match="rate"):
        await svc.login(email=user.email, password="Tr0ub4dor&3xx!",
                        ip="1.2.3.4", user_agent="ua", request_id="r")


# ---------------- MFAService ----------------

@pytest.mark.asyncio
async def test_mfa_service_verifies_valid_totp():
    secret = TOTPProvider.generate_secret()
    mfa_repo = AsyncMock()
    mfa_repo.get_secret.return_value = secret
    jwt_p = JWTProvider(*generate_keypair())
    svc = MFAService(mfa_repo, jwt_p, TOTPProvider())
    code = TOTPProvider().now(secret)
    token = await svc.verify("u1", "t1", Role.JEFE_NOMINA, code)
    assert token
    decoded = jwt_p.decode(token)
    assert decoded["mfa_verified"] is True


@pytest.mark.asyncio
async def test_mfa_service_rejects_bad_code():
    secret = TOTPProvider.generate_secret()
    mfa_repo = AsyncMock()
    mfa_repo.get_secret.return_value = secret
    svc = MFAService(mfa_repo, JWTProvider(*generate_keypair()), TOTPProvider())
    with pytest.raises(InvalidCredentialsError):
        await svc.verify("u1", "t1", Role.JEFE_NOMINA, "000000")


# ---------------- TokenManager rotation ----------------

@pytest.mark.asyncio
async def test_token_manager_rotates_and_marks_used():
    repo = _RefreshRepo()
    user_id = uuid4()
    raw = "abc123"
    import hashlib
    await repo.save(user_id=user_id, token_hash=hashlib.sha256(raw.encode()).hexdigest(),
                    expires_at=datetime.now(timezone.utc) + timedelta(days=7))
    tm = TokenManager(repo)
    new = await tm.rotate(raw, user_id)
    assert new
    assert repo.records[0].used_at is not None


@pytest.mark.asyncio
async def test_token_manager_detects_reuse_and_revokes_all():
    repo = _RefreshRepo()
    user_id = uuid4()
    raw = "abc123"
    import hashlib
    await repo.save(user_id=user_id, token_hash=hashlib.sha256(raw.encode()).hexdigest(),
                    expires_at=datetime.now(timezone.utc) + timedelta(days=7))
    tm = TokenManager(repo)
    await tm.rotate(raw, user_id)  # primer uso
    with pytest.raises(TokenReuseDetected):
        await tm.rotate(raw, user_id)  # reuso → revoca todo
    assert all(r.revoked for r in repo.records)


# ---------------- SuperAdminAuditWrapper ----------------

@pytest.mark.asyncio
async def test_super_admin_wrapper_logs_critical_bypass():
    repo = AsyncMock()
    logger = AuditLogger(repo)
    wrapper = SuperAdminAuditWrapper(logger)
    TenantContext.set(
        TenantInfo(tenant_id=None, user_id=uuid4(), rol="SUPER_ADMIN", mfa_verified=True)
    )
    fake_session = AsyncMock()
    await wrapper.execute(fake_session, "SELECT 1", request_id="r", ip="1.1.1.1", user_agent="ua")
    repo.insert.assert_awaited_once()
    log = repo.insert.await_args.args[0]
    assert log.audit_action_metadata if False else log.metadata["event"] == "SUPER_ADMIN_RLS_BYPASS"
    assert log.metadata["severity"] == "CRITICAL"
    TenantContext.reset()


@pytest.mark.asyncio
async def test_super_admin_wrapper_does_not_log_for_regular_user():
    repo = AsyncMock()
    logger = AuditLogger(repo)
    wrapper = SuperAdminAuditWrapper(logger)
    TenantContext.set(
        TenantInfo(tenant_id=uuid4(), user_id=uuid4(), rol="JEFE_NOMINA", mfa_verified=True)
    )
    fake_session = AsyncMock()
    await wrapper.execute(fake_session, "SELECT 1", request_id="r", ip="1.1.1.1", user_agent="ua")
    repo.insert.assert_not_called()
    TenantContext.reset()
