"""M24 — Tests rojos para reglas de auth (BR-AUTH-01..04).

Codifica password policy, account lockout, JWT claims y confirmation window.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from nomina.core.auth.domain.entities import ConfirmationToken, User
from nomina.core.auth.domain.exceptions import (
    AccountLockedError,
    ConfirmationTooFastError,
    InvalidCredentialsError,
    PasswordPolicyError,
)
from nomina.core.auth.domain.value_objects import JWTClaims, Role
from nomina.core.auth.application.password_policy import validate_password
from nomina.core.auth.application.confirmation_window_service import (
    ConfirmationWindowService,
)


# ---------------- BR-AUTH-01 password policy ----------------

@pytest.mark.parametrize("pwd", ["short", "password1234", "12345678abcd"])
def test_password_policy_rejects_weak(pwd):
    with pytest.raises(PasswordPolicyError):
        validate_password(pwd, breached_set={"password1234", "12345678abcd"})


def test_password_policy_accepts_strong():
    # 12+ chars, no en blacklist
    validate_password("Tr0ub4dor&3xx!", breached_set=set())


def test_password_policy_min_length_is_12():
    with pytest.raises(PasswordPolicyError, match="12"):
        validate_password("Ab1!Ab1!Ab1", breached_set=set())  # 11 chars


# ---------------- BR-AUTH-02 account lockout ----------------

def test_user_locks_after_5_failed_attempts():
    u = User.new(
        email="a@b.co", password_hash="$2b$12$x", nombre="A", rol=Role.JEFE_NOMINA, tenant_id=None
    )
    for _ in range(4):
        u.register_failed_login()
    assert u.locked_until is None
    u.register_failed_login()  # 5th
    assert u.locked_until is not None
    assert u.locked_until > datetime.now(timezone.utc) + timedelta(minutes=14)


def test_locked_user_raises_on_login_check():
    u = User.new(email="a@b.co", password_hash="$2b$12$x", nombre="A", rol=Role.JEFE_NOMINA, tenant_id=None)
    u.locked_until = datetime.now(timezone.utc) + timedelta(minutes=10)
    with pytest.raises(AccountLockedError):
        u.assert_can_login()


def test_successful_login_resets_failed_attempts():
    u = User.new(email="a@b.co", password_hash="$2b$12$x", nombre="A", rol=Role.JEFE_NOMINA, tenant_id=None)
    u.register_failed_login()
    u.register_failed_login()
    u.register_successful_login()
    assert u.failed_login_attempts == 0
    assert u.last_login_at is not None


# ---------------- BR-AUTH-03 JWT claims ----------------

def test_jwt_claims_for_super_admin_omits_tenant():
    claims = JWTClaims.build(
        user_id="11111111-1111-1111-1111-111111111111",
        tenant_id=None,
        rol=Role.SUPER_ADMIN,
        mfa_verified=False,
    )
    payload = claims.to_dict()
    assert "tenant_id" not in payload or payload["tenant_id"] is None
    assert payload["iss"] == "nomina-it"
    assert payload["aud"] == "nomina-api"
    assert payload["exp"] - payload["iat"] == 3600  # 1h


def test_jwt_claims_regular_user_has_tenant():
    claims = JWTClaims.build(
        user_id="22222222-2222-2222-2222-222222222222",
        tenant_id="33333333-3333-3333-3333-333333333333",
        rol=Role.JEFE_NOMINA,
        mfa_verified=True,
    )
    p = claims.to_dict()
    assert p["tenant_id"] == "33333333-3333-3333-3333-333333333333"
    assert p["mfa_verified"] is True
    assert p["rol"] == "JEFE_NOMINA"


# ---------------- BR-AUTH-04 + INV-CT-01 confirmation window ----------------

class _InMemoryTokenRepo:
    def __init__(self):
        self.store = {}

    def save(self, t):
        self.store[t.id] = t

    def find(self, tid):
        return self.store.get(tid)


def test_confirmation_token_below_5s_raises_429():
    repo = _InMemoryTokenRepo()
    svc = ConfirmationWindowService(repo)
    user_id = "u1"
    tid = svc.issue(user_id, operation="cierre_periodo")
    # Intento inmediato (<5s) → debe fallar
    with pytest.raises(ConfirmationTooFastError):
        svc.consume(tid, now=datetime.now(timezone.utc))


def test_confirmation_token_after_5s_succeeds():
    repo = _InMemoryTokenRepo()
    svc = ConfirmationWindowService(repo)
    tid = svc.issue("u1", "cierre_periodo")
    later = datetime.now(timezone.utc) + timedelta(seconds=6)
    svc.consume(tid, now=later)
    t = repo.find(tid)
    assert t.consumed_at is not None


def test_confirmation_token_cannot_be_consumed_twice():
    repo = _InMemoryTokenRepo()
    svc = ConfirmationWindowService(repo)
    tid = svc.issue("u1", "x")
    later = datetime.now(timezone.utc) + timedelta(seconds=6)
    svc.consume(tid, now=later)
    with pytest.raises(Exception):
        svc.consume(tid, now=later + timedelta(seconds=1))


def test_expired_confirmation_token_rejected():
    repo = _InMemoryTokenRepo()
    svc = ConfirmationWindowService(repo)
    tid = svc.issue("u1", "x")
    too_late = datetime.now(timezone.utc) + timedelta(minutes=6)
    with pytest.raises(Exception):
        svc.consume(tid, now=too_late)
