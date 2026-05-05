"""FastAPI app factory.

Cablea todos los routers de los módulos sobre una `AsyncSession` provista por
el caller. Cada router expone su propio ``get_session_dependency`` que se
sobreescribe centralmente aquí.

Para producción real se monta encima ``TenantMiddleware`` (M24) que decodifica
el JWT y emite ``SET LOCAL app.tenant_id`` para activar Row-Level Security.
En este factory dejamos esa pieza inyectable para no acoplar tests al stack
de auth.
"""
from __future__ import annotations

from typing import AsyncIterator, Callable, Optional

from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from .modules.m01_maestros.api.router import (
    create_router as create_m01_router,
    get_session_dependency as m01_session_dep,
)
from .modules.m07_sustitucion.api.router import (
    create_router as create_m07_router,
    get_session_dependency as m07_session_dep,
)
from .modules.m08_vacaciones.api.router import (
    create_router as create_m08_router,
    get_session_dependency as m08_session_dep,
)
from .modules.m09_incapacidades.api.router import (
    create_router as create_m09_router,
    get_session_dependency as m09_session_dep,
)
from .modules.m12_liquidacion_definitiva.api.router import (
    create_router as create_m12_router,
    get_session_dependency as m12_session_dep,
)
from .modules.m13_pila.api.router import (
    create_router as create_m13_router,
    get_session_dependency as m13_session_dep,
)
from .modules.m17_periodo.api.router import (
    create_router as create_m17_router,
    get_session_dependency as m17_session_dep,
)
from .modules.m19_conciliacion.api.router import (
    create_router as create_m19_router,
    get_session_dependency as m19_session_dep,
)
from .modules.m20_mesada_dividida.api.router import (
    create_router as create_m20_router,
    get_session_dependency as m20_session_dep,
)
from .modules.m21_aumentos.api.router import (
    create_router as create_m21_router,
    get_session_dependency as m21_session_dep,
)
from .modules.m22_portal.api.router import (
    create_router as create_m22_router,
    get_session_dependency as m22_session_dep,
)
from .modules.m22_reportes.api.router import (
    create_router as create_m22r_router,
    get_session_dependency as m22r_session_dep,
)
from .modules.m26_dispersion.api.router import (
    create_router as create_m26_router,
    get_session_dependency as m26_session_dep,
)
from .modules.m27_presupuestal.api.router import (
    create_router as create_m27_router,
    get_session_dependency as m27_session_dep,
)
from .modules.m28_certificado_220.api.router import (
    create_router as create_m28_router,
    get_session_dependency as m28_session_dep,
)
from .modules.m29_deducciones_tributarias.api.router import (
    create_router as create_m29_router,
    get_session_dependency as m29_session_dep,
)
from .modules.m24_provisiones.api.router import (
    create_router as create_m24p_router,
    get_session_dependency as m24p_session_dep,
)
from .modules.m30_interfaz_contable.api.router import (
    create_router as create_m30_router,
    get_session_dependency as m30_session_dep,
)
from .modules.m31_documentos.api.router import (
    create_router as create_m31_router,
    get_session_dependency as m31_session_dep,
)
from .modules.m32_novedades.api.router import (
    create_router as create_m32_router,
    get_session_dependency as m32_session_dep,
)
from .modules.m33_tramites.api.router import (
    create_router as create_m33_router,
    get_session_dependency as m33_session_dep,
)
from .modules.talento_humano.hoja_vida.api.router import (
    create_router as create_hv_router,
    get_session_dependency as hv_session_dep,
)
from .modules.talento_humano.expediente.api.router import (
    create_router as create_exp_router,
    get_session_dependency as exp_session_dep,
)
from .modules.talento_humano.situaciones.api.router import (
    create_router as create_sit_router,
    get_session_dependency as sit_session_dep,
)
from .modules.talento_humano.seleccion.api.router import (
    create_router as create_sel_router,
    get_session_dependency as sel_session_dep,
)
from .modules.talento_humano.dotacion.api.router import (
    create_router as create_dot_router,
    get_session_dependency as dot_session_dep,
)
from .modules.evaluacion.competencias.api.router import (
    create_router as create_comp_router,
    get_session_dependency as comp_session_dep,
)
from .modules.evaluacion.desempeno.api.router import (
    create_router as create_eval_router,
    get_session_dependency as eval_session_dep,
)
from .modules.evaluacion.manuales.api.router import (
    create_router as create_man_router,
    get_session_dependency as man_session_dep,
)
from .modules.estructura.calendario.api.router import (
    create_router as create_cal_router,
    get_session_dependency as cal_session_dep,
)
from .modules.estructura.sedes.api.router import (
    create_router as create_sed_router,
    get_session_dependency as sed_session_dep,
)
from .modules.estructura.entidad.api.router import (
    create_router as create_ent_router,
    get_session_dependency as ent_session_dep,
)
from .modules.estructura.organigrama.api.router import (
    create_router as create_org_router,
    get_session_dependency as org_session_dep,
)
from .modules.estructura.planta_cargos.api.router import (
    create_router as create_pc_router,
    get_session_dependency as pc_session_dep,
)
from .modules.integraciones.workflow.api.router import (
    create_router as create_wf_router,
    get_session_dependency as wf_session_dep,
)
from .modules.integraciones.notificaciones.api.router import (
    create_router as create_notif_router,
    get_session_dependency as notif_session_dep,
)
from .modules.integraciones.reportes.api.router import (
    create_router as create_rep_router,
    get_session_dependency as rep_session_dep,
)


_API_PREFIX = "/api/v1"

_ROUTER_FACTORIES = (
    (create_m01_router, m01_session_dep),
    (create_m17_router, m17_session_dep),
    (create_m13_router, m13_session_dep),
    (create_m07_router, m07_session_dep),
    (create_m08_router, m08_session_dep),
    (create_m09_router, m09_session_dep),
    (create_m22_router, m22_session_dep),
    (create_m12_router, m12_session_dep),
    (create_m19_router, m19_session_dep),
    (create_m20_router, m20_session_dep),
    (create_m21_router, m21_session_dep),
    (create_m22r_router, m22r_session_dep),
    (create_m26_router, m26_session_dep),
    (create_m27_router, m27_session_dep),
    (create_m28_router, m28_session_dep),
    (create_m29_router, m29_session_dep),
    (create_m24p_router, m24p_session_dep),
    (create_m30_router, m30_session_dep),
    (create_m31_router, m31_session_dep),
    (create_m32_router, m32_session_dep),
    (create_m33_router, m33_session_dep),
    (create_hv_router, hv_session_dep),
    (create_exp_router, exp_session_dep),
    (create_sit_router, sit_session_dep),
    (create_sel_router, sel_session_dep),
    (create_dot_router, dot_session_dep),
    (create_comp_router, comp_session_dep),
    (create_eval_router, eval_session_dep),
    (create_man_router, man_session_dep),
    (create_cal_router, cal_session_dep),
    (create_sed_router, sed_session_dep),
    (create_ent_router, ent_session_dep),
    (create_org_router, org_session_dep),
    (create_pc_router, pc_session_dep),
    (create_wf_router, wf_session_dep),
    (create_notif_router, notif_session_dep),
    (create_rep_router, rep_session_dep),
)


def create_app(
    session_factory: async_sessionmaker[AsyncSession],
    *,
    on_session: Optional[Callable[[AsyncSession], "AsyncIterator"]] = None,
) -> FastAPI:
    """Construye la app FastAPI con todos los routers cableados a session_factory.

    ``on_session`` es un hook opcional invocado por petición justo después de
    abrir la sesión y antes de yield-arla al endpoint. Sirve para emitir
    ``SET LOCAL app.tenant_id`` cuando se quiere RLS sin montar TenantMiddleware
    (útil en tests). Recibe la sesión y debe ser un async generator.
    """
    app = FastAPI(title="Nomina Colombia API", version="0.1.0")

    async def _default_session() -> AsyncIterator[AsyncSession]:
        async with session_factory() as s:
            yield s

    async def _hooked_session() -> AsyncIterator[AsyncSession]:
        async with session_factory() as s:
            if on_session is not None:
                async for x in on_session(s):
                    yield x
            else:
                yield s

    session_dep = _hooked_session if on_session is not None else _default_session

    for create_router, dep in _ROUTER_FACTORIES:
        router = create_router()
        app.include_router(router, prefix=_API_PREFIX)
        app.dependency_overrides[dep] = session_dep

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok"}

    return app
