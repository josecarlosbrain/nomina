"""PyJWT RS256 wrapper. Las llaves se cargan al startup desde Secrets Manager
en producción; en tests se generan ephemeral con `generate_keypair`."""
from __future__ import annotations

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from ..domain.value_objects import JWTClaims


def generate_keypair() -> tuple[str, str]:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()
    public_pem = (
        key.public_key()
        .public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
        .decode()
    )
    return private_pem, public_pem


class JWTProvider:
    def __init__(self, private_key: str, public_key: str) -> None:
        self.private_key = private_key
        self.public_key = public_key

    def encode(self, claims: JWTClaims) -> str:
        return jwt.encode(claims.to_dict(), self.private_key, algorithm="RS256")

    def decode(self, token: str) -> dict:
        return jwt.decode(
            token,
            self.public_key,
            algorithms=["RS256"],
            audience="nomina-api",
            issuer="nomina-it",
        )
