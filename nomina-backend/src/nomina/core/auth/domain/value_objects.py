from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class Role(str, Enum):
    SUPER_ADMIN = "SUPER_ADMIN"
    ADMIN = "ADMIN"
    JEFE_NOMINA = "JEFE_NOMINA"
    AUXILIAR = "AUXILIAR"
    AUDITOR = "AUDITOR"
    DIRECTIVO = "DIRECTIVO"
    AUTORIZADOR = "AUTORIZADOR"
    EMPLEADO = "EMPLEADO"


@dataclass(frozen=True)
class JWTClaims:
    sub: str
    rol: Role
    mfa_verified: bool
    iat: int
    exp: int
    iss: str = "nomina-it"
    aud: str = "nomina-api"
    tenant_id: str | None = None

    @classmethod
    def build(
        cls,
        user_id: str,
        tenant_id: str | None,
        rol: Role,
        mfa_verified: bool,
        now: datetime | None = None,
        ttl_seconds: int = 3600,
    ) -> "JWTClaims":
        now = now or datetime.now(timezone.utc)
        iat = int(now.timestamp())
        return cls(
            sub=user_id,
            tenant_id=tenant_id,
            rol=rol,
            mfa_verified=mfa_verified,
            iat=iat,
            exp=iat + ttl_seconds,
        )

    def to_dict(self) -> dict[str, Any]:
        d = {
            "sub": self.sub,
            "rol": self.rol.value,
            "mfa_verified": self.mfa_verified,
            "iat": self.iat,
            "exp": self.exp,
            "iss": self.iss,
            "aud": self.aud,
        }
        if self.rol != Role.SUPER_ADMIN:
            d["tenant_id"] = self.tenant_id
        return d
