"""MFAService — verificación TOTP y emisión de JWT con mfa_verified=true."""
from __future__ import annotations

from ..domain.exceptions import InvalidCredentialsError
from ..domain.value_objects import JWTClaims, Role


class MFAService:
    def __init__(self, mfa_repo, jwt_provider, totp_provider) -> None:
        self.mfa_repo = mfa_repo
        self.jwt_provider = jwt_provider
        self.totp_provider = totp_provider

    async def verify(self, user_id: str, tenant_id: str | None, rol: Role, totp_code: str) -> str:
        secret = await self.mfa_repo.get_secret(user_id)
        if secret is None:
            raise InvalidCredentialsError("MFA not configured")
        if not self.totp_provider.verify(secret, totp_code):
            raise InvalidCredentialsError("invalid TOTP")
        claims = JWTClaims.build(
            user_id=user_id, tenant_id=tenant_id, rol=rol, mfa_verified=True
        )
        return self.jwt_provider.encode(claims)
