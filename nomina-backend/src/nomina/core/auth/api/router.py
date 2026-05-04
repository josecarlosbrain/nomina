"""Router /auth — login y refresh.

Stack productivo: AuthService + TokenManager con repos SQLAlchemy reales.
JWTProvider/RateLimiter/AuditLogger se inyectan en el factory para que
testing y producción usen las mismas instancias.
"""
from __future__ import annotations

import hashlib
from typing import Callable

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.auth_service import AuthService, TokenPair
from ..application.token_manager import TokenManager, TokenReuseDetected
from ..domain.exceptions import (
    AccountLockedError,
    InvalidCredentialsError,
)
from ..infrastructure.user_repository import (
    RefreshTokenRepository,
    UserRepository,
)


class LoginIn(BaseModel):
    email: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshIn(BaseModel):
    refresh_token: str


async def _get_session() -> AsyncSession:  # pragma: no cover — overridden
    raise NotImplementedError


def create_router(
    *,
    jwt_provider,
    rate_limiter,
    audit_logger,
) -> APIRouter:
    router = APIRouter(prefix="/auth", tags=["auth"])

    @router.post("/login", response_model=TokenOut)
    async def login(
        body: LoginIn,
        request: Request,
        session: AsyncSession = Depends(_get_session),
    ) -> TokenOut:
        user_repo = UserRepository(session)
        refresh_repo = RefreshTokenRepository(session)
        svc = AuthService(
            user_repo=user_repo,
            refresh_repo=refresh_repo,
            jwt_provider=jwt_provider,
            rate_limiter=rate_limiter,
            audit_logger=audit_logger,
        )
        try:
            pair: TokenPair = await svc.login(
                email=body.email,
                password=body.password,
                ip=request.client.host if request.client else "0.0.0.0",
                user_agent=request.headers.get("user-agent", ""),
                request_id=request.headers.get("x-request-id", ""),
            )
        except AccountLockedError as exc:
            raise HTTPException(status.HTTP_423_LOCKED, str(exc))
        except InvalidCredentialsError as exc:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(exc))
        await session.commit()
        return TokenOut(access_token=pair.access_token, refresh_token=pair.refresh_token)

    @router.post("/refresh", response_model=TokenOut)
    async def refresh(
        body: RefreshIn,
        session: AsyncSession = Depends(_get_session),
    ) -> TokenOut:
        refresh_repo = RefreshTokenRepository(session)
        # Necesitamos saber el user_id para emitir el access_token; lo obtenemos
        # buscando el token actual antes de rotarlo.
        token_hash = hashlib.sha256(body.refresh_token.encode()).hexdigest()
        existing = await refresh_repo.find_by_hash(token_hash)
        if existing is None:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid refresh token")
        user_repo = UserRepository(session)
        user = await user_repo.get(existing.user_id)
        if user is None or not user.activo:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "user inactive")

        tm = TokenManager(refresh_repo=refresh_repo)
        try:
            new_raw = await tm.rotate(body.refresh_token, user.id)
        except TokenReuseDetected as exc:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(exc))

        from ..domain.value_objects import JWTClaims

        claims = JWTClaims.build(
            user_id=str(user.id),
            tenant_id=str(user.tenant_id) if user.tenant_id else None,
            rol=user.rol,
            mfa_verified=False,
        )
        access_token = jwt_provider.encode(claims)
        await session.commit()
        return TokenOut(access_token=access_token, refresh_token=new_raw)

    return router


get_session_dependency = _get_session
