"""M24 — Tests rojos para tenant context, audit logger shape y LLM stub."""
from __future__ import annotations

from uuid import uuid4

import pytest

from nomina.core.tenant.domain.tenant_context import TenantContext, TenantInfo
from nomina.core.audit.application.audit_logger import AuditLogger, AuditAction
from nomina.core.audit.domain.entities import AuditLog
from nomina.core.llm.infrastructure.noop_llm_client import NoOpLLMClient


# ---------------- TenantContext ----------------

def test_tenant_context_set_and_get():
    info = TenantInfo(
        tenant_id=uuid4(), user_id=uuid4(), rol="JEFE_NOMINA", mfa_verified=True
    )
    TenantContext.set(info)
    got = TenantContext.current()
    assert got == info
    TenantContext.reset()
    assert TenantContext.current() is None


def test_tenant_context_isolated_between_calls():
    info1 = TenantInfo(tenant_id=uuid4(), user_id=uuid4(), rol="ADMIN", mfa_verified=True)
    TenantContext.set(info1)
    assert TenantContext.current().rol == "ADMIN"
    TenantContext.reset()
    assert TenantContext.current() is None


# ---------------- AuditLogger metadata shape ----------------

class _InMemoryAuditRepo:
    def __init__(self):
        self.logs: list[AuditLog] = []

    async def insert(self, log: AuditLog):
        self.logs.append(log)


@pytest.mark.asyncio
async def test_audit_logger_requires_metadata_shape():
    repo = _InMemoryAuditRepo()
    logger = AuditLogger(repo)
    with pytest.raises(ValueError, match="request_id"):
        await logger.log(
            tabla="empresa",
            registro_id=uuid4(),
            accion=AuditAction.INSERT,
            usuario_id=uuid4(),
            tenant_id=uuid4(),
            valores_antes=None,
            valores_despues={"nit": "900123456"},
            metadata={},  # falta request_id, ip, user_agent
        )


@pytest.mark.asyncio
async def test_audit_logger_accepts_full_metadata():
    repo = _InMemoryAuditRepo()
    logger = AuditLogger(repo)
    await logger.log(
        tabla="empresa",
        registro_id=uuid4(),
        accion=AuditAction.INSERT,
        usuario_id=uuid4(),
        tenant_id=uuid4(),
        valores_antes=None,
        valores_despues={"nit": "900123456"},
        metadata={"request_id": "r1", "ip": "1.1.1.1", "user_agent": "test"},
    )
    assert len(repo.logs) == 1
    assert repo.logs[0].accion == AuditAction.INSERT


def test_audit_log_is_immutable_value_object():
    log = AuditLog(
        id=uuid4(),
        tenant_id=uuid4(),
        tabla_afectada="empresa",
        registro_id=uuid4(),
        accion=AuditAction.INSERT,
        usuario_id=uuid4(),
        valores_antes=None,
        valores_despues={"k": "v"},
        metadata={"request_id": "r", "ip": "1.1.1.1", "user_agent": "t"},
    )
    with pytest.raises(Exception):
        log.tabla_afectada = "otra"  # frozen dataclass


# ---------------- LLM stub (BR-LLM-01) ----------------

@pytest.mark.asyncio
async def test_noop_llm_client_raises_not_implemented():
    client = NoOpLLMClient()
    with pytest.raises(NotImplementedError, match="MVP"):
        await client.complete("hello", {})
