"""SuperAdminAuditWrapper — addendum A4. Marca CRITICAL cualquier query de SUPER_ADMIN."""
from __future__ import annotations

import hashlib
from uuid import uuid4

from ...audit.application.audit_logger import AuditLogger
from ...audit.domain.entities import AuditAction
from ...tenant.domain.tenant_context import TenantContext


class SuperAdminAuditWrapper:
    def __init__(self, audit_logger: AuditLogger) -> None:
        self.audit_logger = audit_logger

    async def execute(self, session, query, *, request_id: str, ip: str, user_agent: str):
        info = TenantContext.current()
        if info and info.rol == "SUPER_ADMIN":
            await self.audit_logger.log(
                tabla="<sentinel_bypass>",
                registro_id=uuid4(),
                accion=AuditAction.QUERY,
                usuario_id=info.user_id,
                tenant_id=None,
                valores_antes=None,
                valores_despues=None,
                metadata={
                    "request_id": request_id,
                    "ip": ip,
                    "user_agent": user_agent,
                    "event": "SUPER_ADMIN_RLS_BYPASS",
                    "severity": "CRITICAL",
                    "query_hash": hashlib.sha256(str(query).encode()).hexdigest(),
                    "justification_required": True,
                },
            )
        return await session.execute(query)
