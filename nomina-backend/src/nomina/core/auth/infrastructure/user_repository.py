"""SQLAlchemy async repositories para User y RefreshToken."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import User
from ..domain.value_objects import Role
from .orm_models import RefreshTokenModel, UserModel


def _to_user(row: UserModel) -> User:
    return User(
        id=row.id,
        tenant_id=row.tenant_id,
        email=row.email,
        password_hash=row.password_hash,
        nombre_completo=row.nombre_completo,
        rol=Role(row.rol),
        activo=row.activo,
        failed_login_attempts=row.failed_login_attempts,
        locked_until=row.locked_until,
        last_login_at=row.last_login_at,
    )


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._s = session

    async def get(self, user_id) -> Optional[User]:
        if isinstance(user_id, str):
            user_id = UUID(user_id)
        row = await self._s.get(UserModel, user_id)
        return _to_user(row) if row else None

    async def find_by_email(self, email: str) -> Optional[User]:
        # Puede haber más de una fila con el mismo email entre tenants.
        # Para login elegimos una fila activa de forma determinística:
        # primero usuario con tenant asociado y luego la más reciente.
        stmt = (
            select(UserModel)
            .where(UserModel.email == email, UserModel.activo.is_(True))
            .order_by(UserModel.tenant_id.is_(None), UserModel.created_at.desc())
            .limit(1)
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        return _to_user(row) if row else None

    async def save(self, user: User) -> None:
        row = await self._s.get(UserModel, user.id)
        if row is None:
            row = UserModel(
                id=user.id,
                tenant_id=user.tenant_id,
                email=user.email,
                password_hash=user.password_hash,
                nombre_completo=user.nombre_completo,
                rol=user.rol.value if hasattr(user.rol, "value") else user.rol,
                activo=user.activo,
                failed_login_attempts=user.failed_login_attempts,
                locked_until=user.locked_until,
                last_login_at=user.last_login_at,
            )
            self._s.add(row)
        else:
            row.password_hash = user.password_hash
            row.activo = user.activo
            row.failed_login_attempts = user.failed_login_attempts
            row.locked_until = user.locked_until
            row.last_login_at = user.last_login_at
        await self._s.flush()


@dataclass
class RefreshTokenRow:
    id: UUID
    user_id: UUID
    token_hash: str
    expires_at: datetime
    revoked: bool
    used_at: Optional[datetime]


class RefreshTokenRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._s = session

    async def save(self, *, user_id, token_hash: str, expires_at: datetime) -> UUID:
        from uuid import uuid4

        if isinstance(user_id, str):
            user_id = UUID(user_id)
        row = RefreshTokenModel(
            id=uuid4(),
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self._s.add(row)
        await self._s.flush()
        return row.id

    async def find_by_hash(self, token_hash: str) -> Optional[RefreshTokenRow]:
        stmt = select(RefreshTokenModel).where(RefreshTokenModel.token_hash == token_hash)
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        if row is None:
            return None
        return RefreshTokenRow(
            id=row.id,
            user_id=row.user_id,
            token_hash=row.token_hash,
            expires_at=row.expires_at,
            revoked=row.revoked,
            used_at=row.used_at,
        )

    async def mark_used(self, token_id) -> None:
        from datetime import timezone

        row = await self._s.get(RefreshTokenModel, token_id)
        if row is None:
            return
        row.used_at = datetime.now(timezone.utc)
        await self._s.flush()

    async def revoke_all_for_user(self, user_id) -> None:
        if isinstance(user_id, str):
            user_id = UUID(user_id)
        stmt = select(RefreshTokenModel).where(
            RefreshTokenModel.user_id == user_id,
            RefreshTokenModel.revoked.is_(False),
        )
        res = await self._s.execute(stmt)
        for row in res.scalars().all():
            row.revoked = True
        await self._s.flush()
