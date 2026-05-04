"""M24 — Tests para infra: JWT, password hasher, TOTP, rate limiter, HIBP."""
from __future__ import annotations

import pytest

from nomina.core.auth.domain.value_objects import JWTClaims, Role
from nomina.core.auth.infrastructure.hibp_client import HIBPClient
from nomina.core.auth.infrastructure.jwt_provider import JWTProvider, generate_keypair
from nomina.core.auth.infrastructure.password_hasher import hash_password, verify_password
from nomina.core.auth.infrastructure.rate_limiter import InMemoryRateLimiter
from nomina.core.auth.infrastructure.totp_provider import TOTPProvider


def test_password_hasher_roundtrip():
    h = hash_password("Tr0ub4dor&3xx!")
    assert h.startswith("$2b$12$") or h.startswith("$2a$12$")
    assert verify_password("Tr0ub4dor&3xx!", h)
    assert not verify_password("wrong", h)


def test_jwt_provider_encode_decode_roundtrip():
    priv, pub = generate_keypair()
    p = JWTProvider(priv, pub)
    claims = JWTClaims.build(
        user_id="u1", tenant_id="t1", rol=Role.JEFE_NOMINA, mfa_verified=True
    )
    token = p.encode(claims)
    decoded = p.decode(token)
    assert decoded["sub"] == "u1"
    assert decoded["tenant_id"] == "t1"
    assert decoded["rol"] == "JEFE_NOMINA"
    assert decoded["iss"] == "nomina-it"
    assert decoded["aud"] == "nomina-api"


def test_jwt_provider_super_admin_no_tenant():
    priv, pub = generate_keypair()
    p = JWTProvider(priv, pub)
    claims = JWTClaims.build(
        user_id="su", tenant_id=None, rol=Role.SUPER_ADMIN, mfa_verified=True
    )
    token = p.encode(claims)
    decoded = p.decode(token)
    assert "tenant_id" not in decoded or decoded.get("tenant_id") is None


def test_totp_verify_current_code():
    provider = TOTPProvider()
    secret = TOTPProvider.generate_secret()
    code = provider.now(secret)
    assert provider.verify(secret, code)
    assert not provider.verify(secret, "000000")


def test_rate_limiter_allows_then_blocks():
    rl = InMemoryRateLimiter(max_hits=3, window_seconds=10)
    assert rl.hit("ip:1")
    assert rl.hit("ip:1")
    assert rl.hit("ip:1")
    assert not rl.hit("ip:1")
    # Otra IP no se ve afectada
    assert rl.hit("ip:2")


def test_hibp_client_blocks_known_breached():
    c = HIBPClient()
    assert c.is_breached("password1234")
    assert not c.is_breached("Tr0ub4dor&3xx!")
