"""Router consolidado para módulos administrativos: calendario, sedes, entidad,
estructura organizacional, grados salariales, talento humano, evaluación, manuales."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4


def _d(s: str | None) -> date | None:
    """Convierte string fecha a date para asyncpg."""
    if not s: return None
    return datetime.strptime(s, "%Y-%m-%d").date() if isinstance(s, str) else s

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def _get_session() -> AsyncSession:
    raise NotImplementedError

async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    from ...core.tenant.domain.tenant_context import TenantContext
    ctx = TenantContext.current()
    if ctx and ctx.tenant_id: return ctx.tenant_id
    if x_tenant_id is None: raise HTTPException(422, "X-Tenant-Id requerido")
    return UUID(x_tenant_id)

TID = "00000000-0000-0000-0000-000000000001"

def create_router() -> APIRouter:
    router = APIRouter(tags=["administracion general"])

    # ===== CALENDARIO FESTIVOS =====
    @router.get("/calendario-festivos")
    async def listar_festivos(anio: int = 2026, session: AsyncSession = Depends(_get_session)):
        rows = (await session.execute(text("SELECT id,fecha,nombre,tipo,anio FROM calendario_festivo WHERE anio=:a ORDER BY fecha"), {"a": anio})).all()
        return [{"id":r[0],"fecha":r[1].isoformat(),"nombre":r[2],"tipo":r[3],"anio":r[4]} for r in rows]

    @router.post("/calendario-festivos", status_code=201)
    async def crear_festivo(fecha: str, nombre: str, tipo: str = "NACIONAL", anio: int = 2026, session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        fid = uuid4()
        await session.execute(text("INSERT INTO calendario_festivo(id,tenant_id,fecha,nombre,tipo,anio) VALUES(:id,:tid,:f,:n,:t,:a) ON CONFLICT DO NOTHING"), {"id":str(fid),"tid":str(tenant_id),"f":__import__("datetime").datetime.strptime(fecha,"%Y-%m-%d").date() if isinstance(fecha,str) else fecha,"n":nombre,"t":tipo,"a":anio})
        await session.commit()
        return {"id":str(fid),"fecha":fecha,"nombre":nombre,"tipo":tipo}

    @router.delete("/calendario-festivos/{festivo_id}", status_code=204)
    async def eliminar_festivo(festivo_id: UUID, session: AsyncSession = Depends(_get_session)):
        await session.execute(text("DELETE FROM calendario_festivo WHERE id=:id"), {"id":str(festivo_id)})
        await session.commit()

    # ===== SEDES =====
    @router.get("/sedes")
    async def listar_sedes(session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        rows = (await session.execute(text("SELECT id,nombre,tipo,direccion,ciudad,telefono,activa FROM sede WHERE tenant_id=:tid ORDER BY nombre"), {"tid":str(tenant_id)})).all()
        return [{"id":r[0],"nombre":r[1],"tipo":r[2],"direccion":r[3],"ciudad":r[4],"telefono":r[5],"activa":r[6]} for r in rows]

    @router.post("/sedes", status_code=201)
    async def crear_sede(nombre: str, tipo: str = "ADMINISTRATIVA", direccion: str = "", ciudad: str = "", session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        sid = uuid4()
        await session.execute(text("INSERT INTO sede(id,tenant_id,nombre,tipo,direccion,ciudad) VALUES(:id,:tid,:n,:t,:d,:c)"), {"id":str(sid),"tid":str(tenant_id),"n":nombre,"t":tipo,"d":direccion,"c":ciudad})
        await session.commit()
        return {"id":str(sid),"nombre":nombre}

    # ===== ENTIDAD =====
    @router.get("/entidad")
    async def obtener_entidad(session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        r = (await session.execute(text("SELECT nit,razon_social,representante_legal,direccion,ciudad,telefono,email,web FROM entidad WHERE tenant_id=:tid"), {"tid":str(tenant_id)})).first()
        if not r: return {}
        return {"nit":r[0],"razon_social":r[1],"representante_legal":r[2],"direccion":r[3],"ciudad":r[4],"telefono":r[5],"email":r[6],"web":r[7]}

    @router.put("/entidad")
    async def guardar_entidad(nit: str, razon_social: str, representante_legal: str = "", direccion: str = "", ciudad: str = "", telefono: str = "", email: str = "", session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        await session.execute(text("INSERT INTO entidad(id,tenant_id,nit,razon_social,representante_legal,direccion,ciudad,telefono,email) VALUES(:id,:tid,:nit,:rs,:rl,:d,:c,:t,:e) ON CONFLICT(tenant_id) DO UPDATE SET nit=:nit,razon_social=:rs,representante_legal=:rl,direccion=:d,ciudad=:c,telefono=:t,email=:e"),
            {"id":str(uuid4()),"tid":str(tenant_id),"nit":nit,"rs":razon_social,"rl":representante_legal,"d":direccion,"c":ciudad,"t":telefono,"e":email})
        await session.commit()
        return {"ok":True}

    # ===== ESTRUCTURA ORGANIZACIONAL =====
    @router.get("/dependencias")
    async def listar_dependencias(session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        rows = (await session.execute(text("SELECT id,parent_id,nombre,codigo,sigla,nivel,tipo,estado,orden FROM dependencia WHERE tenant_id=:tid ORDER BY orden,nombre"), {"tid":str(tenant_id)})).all()
        return [{"id":r[0],"parent_id":r[1],"nombre":r[2],"codigo":r[3],"sigla":r[4],"nivel":r[5],"tipo":r[6],"estado":r[7],"orden":r[8]} for r in rows]

    @router.post("/dependencias", status_code=201)
    async def crear_dependencia(nombre: str, codigo: str, nivel: str = "OPERATIVO", tipo: str = "DIRECCION", parent_id: str | None = None, session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        did = uuid4()
        await session.execute(text("INSERT INTO dependencia(id,tenant_id,parent_id,nombre,codigo,nivel,tipo) VALUES(:id,:tid,:pid,:n,:c,:ni,:t)"),
            {"id":str(did),"tid":str(tenant_id),"pid":parent_id,"n":nombre,"c":codigo,"ni":nivel,"t":tipo})
        await session.commit()
        return {"id":str(did),"nombre":nombre}

    @router.get("/dependencias/arbol")
    async def arbol_dependencias(session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        """Retorna organigrama como árbol jerárquico."""
        rows = (await session.execute(text("SELECT id,parent_id,nombre,codigo,nivel,tipo,estado FROM dependencia WHERE tenant_id=:tid ORDER BY orden"), {"tid":str(tenant_id)})).all()
        deps = [{"id":str(r[0]),"parent_id":str(r[1]) if r[1] else None,"nombre":r[2],"codigo":r[3],"nivel":r[4],"tipo":r[5],"estado":r[6],"children":[]} for r in rows]
        by_id = {d["id"]: d for d in deps}
        roots = []
        for d in deps:
            if d["parent_id"] and d["parent_id"] in by_id:
                by_id[d["parent_id"]]["children"].append(d)
            else:
                roots.append(d)
        return roots

    # ===== GRADOS SALARIALES =====
    @router.get("/grados-salariales")
    async def listar_grados(session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        rows = (await session.execute(text("SELECT id,nivel,grado,denominacion,asignacion_basica,vigencia_desde FROM grado_salarial WHERE tenant_id=:tid ORDER BY nivel,grado"), {"tid":str(tenant_id)})).all()
        return [{"id":r[0],"nivel":r[1],"grado":r[2],"denominacion":r[3],"asignacion_basica":float(r[4]),"vigencia_desde":r[5].isoformat()} for r in rows]

    @router.post("/grados-salariales", status_code=201)
    async def crear_grado(nivel: str, grado: int, asignacion_basica: float, denominacion: str = "", session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        gid = uuid4()
        await session.execute(text("INSERT INTO grado_salarial(id,tenant_id,nivel,grado,denominacion,asignacion_basica) VALUES(:id,:tid,:n,:g,:d,:ab)"),
            {"id":str(gid),"tid":str(tenant_id),"n":nivel,"g":grado,"d":denominacion,"ab":str(asignacion_basica)})
        await session.commit()
        return {"id":str(gid)}

    # ===== CLASIFICACIÓN EMPLEOS =====
    @router.get("/clasificaciones-empleo")
    async def listar_clasificaciones(session: AsyncSession = Depends(_get_session)):
        rows = (await session.execute(text("SELECT id,codigo,nombre,naturaleza FROM clasificacion_empleo ORDER BY codigo"))).all()
        return [{"id":r[0],"codigo":r[1],"nombre":r[2],"naturaleza":r[3]} for r in rows]

    # ===== TALENTO HUMANO: Formación académica =====
    @router.get("/talento/formacion/{persona_id}")
    async def listar_formacion(persona_id: UUID, session: AsyncSession = Depends(_get_session)):
        rows = (await session.execute(text("SELECT id,titulo,institucion,nivel,fecha_grado FROM formacion_academica WHERE persona_id=:pid ORDER BY fecha_grado DESC"), {"pid":str(persona_id)})).all()
        return [{"id":r[0],"titulo":r[1],"institucion":r[2],"nivel":r[3],"fecha_grado":r[4].isoformat() if r[4] else None} for r in rows]

    @router.post("/talento/formacion/{persona_id}", status_code=201)
    async def agregar_formacion(persona_id: UUID, titulo: str, institucion: str, nivel: str, fecha_grado: str | None = None, session: AsyncSession = Depends(_get_session)):
        fid = uuid4()
        await session.execute(text("INSERT INTO formacion_academica(id,persona_id,titulo,institucion,nivel,fecha_grado) VALUES(:id,:pid,:t,:i,:n,:fg)"),
            {"id":str(fid),"pid":str(persona_id),"t":titulo,"i":institucion,"n":nivel,"fg":_d(fecha_grado)})
        await session.commit()
        return {"id":str(fid)}

    # ===== TALENTO HUMANO: Experiencia laboral =====
    @router.get("/talento/experiencia/{persona_id}")
    async def listar_experiencia(persona_id: UUID, session: AsyncSession = Depends(_get_session)):
        rows = (await session.execute(text("SELECT id,cargo,entidad,sector,fecha_inicio,fecha_fin FROM experiencia_laboral WHERE persona_id=:pid ORDER BY fecha_inicio DESC"), {"pid":str(persona_id)})).all()
        return [{"id":r[0],"cargo":r[1],"entidad":r[2],"sector":r[3],"fecha_inicio":r[4].isoformat(),"fecha_fin":r[5].isoformat() if r[5] else None} for r in rows]

    @router.post("/talento/experiencia/{persona_id}", status_code=201)
    async def agregar_experiencia(persona_id: UUID, cargo: str, entidad: str, fecha_inicio: str, sector: str = "PUBLICO", fecha_fin: str | None = None, session: AsyncSession = Depends(_get_session)):
        eid = uuid4()
        await session.execute(text("INSERT INTO experiencia_laboral(id,persona_id,cargo,entidad,sector,fecha_inicio,fecha_fin) VALUES(:id,:pid,:c,:e,:s,:fi,:ff)"),
            {"id":str(eid),"pid":str(persona_id),"c":cargo,"e":entidad,"s":sector,"fi":_d(fecha_inicio),"ff":_d(fecha_fin)})
        await session.commit()
        return {"id":str(eid)}

    # ===== SITUACIONES ADMINISTRATIVAS =====
    @router.get("/situaciones-administrativas/{vinculacion_id}")
    async def listar_situaciones(vinculacion_id: UUID, session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        rows = (await session.execute(text("SELECT id,tipo,fecha_inicio,fecha_fin,acto_administrativo,numero_acto,estado FROM situacion_administrativa WHERE tenant_id=:tid AND vinculacion_id=:vid ORDER BY fecha_inicio DESC"),
            {"tid":str(tenant_id),"vid":str(vinculacion_id)})).all()
        return [{"id":r[0],"tipo":r[1],"fecha_inicio":r[2].isoformat(),"fecha_fin":r[3].isoformat() if r[3] else None,"acto_administrativo":r[4],"numero_acto":r[5],"estado":r[6]} for r in rows]

    @router.post("/situaciones-administrativas", status_code=201)
    async def crear_situacion(vinculacion_id: str, tipo: str, fecha_inicio: str, fecha_fin: str | None = None, acto_administrativo: str = "", numero_acto: str = "", session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        sid = uuid4()
        await session.execute(text("INSERT INTO situacion_administrativa(id,tenant_id,vinculacion_id,tipo,fecha_inicio,fecha_fin,acto_administrativo,numero_acto) VALUES(:id,:tid,:vid,:t,:fi,:ff,:aa,:na)"),
            {"id":str(sid),"tid":str(tenant_id),"vid":vinculacion_id,"t":tipo,"fi":_d(fecha_inicio),"ff":_d(fecha_fin),"aa":acto_administrativo,"na":numero_acto})
        await session.commit()
        return {"id":str(sid)}

    # ===== EXPEDIENTE DIGITAL =====
    @router.get("/expediente/{vinculacion_id}")
    async def listar_expediente(vinculacion_id: UUID, session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        rows = (await session.execute(text("SELECT id,tipo_documento,nombre,url,fecha_documento FROM expediente_digital WHERE tenant_id=:tid AND vinculacion_id=:vid ORDER BY fecha_documento DESC"),
            {"tid":str(tenant_id),"vid":str(vinculacion_id)})).all()
        return [{"id":r[0],"tipo_documento":r[1],"nombre":r[2],"url":r[3],"fecha_documento":r[4].isoformat() if r[4] else None} for r in rows]

    # ===== EVALUACIÓN DE DESEMPEÑO =====
    @router.get("/evaluacion/periodos")
    async def listar_periodos_eval(session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        rows = (await session.execute(text("SELECT id,nombre,fecha_inicio,fecha_fin,estado FROM periodo_evaluacion WHERE tenant_id=:tid ORDER BY fecha_inicio DESC"), {"tid":str(tenant_id)})).all()
        return [{"id":r[0],"nombre":r[1],"fecha_inicio":r[2].isoformat(),"fecha_fin":r[3].isoformat(),"estado":r[4]} for r in rows]

    @router.post("/evaluacion/periodos", status_code=201)
    async def crear_periodo_eval(nombre: str, fecha_inicio: str, fecha_fin: str, session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        pid = uuid4()
        await session.execute(text("INSERT INTO periodo_evaluacion(id,tenant_id,nombre,fecha_inicio,fecha_fin) VALUES(:id,:tid,:n,:fi,:ff)"),
            {"id":str(pid),"tid":str(tenant_id),"n":nombre,"fi":_d(fecha_inicio),"ff":_d(fecha_fin)})
        await session.commit()
        return {"id":str(pid)}

    @router.get("/evaluacion/calificaciones/{periodo_id}")
    async def listar_calificaciones(periodo_id: UUID, session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        rows = (await session.execute(text("SELECT c.id,c.vinculacion_id,c.puntaje_total,c.nivel,c.estado,c.fecha_calificacion FROM calificacion_desempeno c WHERE c.tenant_id=:tid AND c.periodo_evaluacion_id=:pid ORDER BY c.puntaje_total DESC"),
            {"tid":str(tenant_id),"pid":str(periodo_id)})).all()
        return [{"id":r[0],"vinculacion_id":r[1],"puntaje_total":float(r[2]) if r[2] else None,"nivel":r[3],"estado":r[4],"fecha_calificacion":r[5].isoformat() if r[5] else None} for r in rows]

    @router.post("/evaluacion/calificaciones", status_code=201)
    async def crear_calificacion(periodo_evaluacion_id: str, vinculacion_id: str, puntaje_total: float = 0, nivel: str = "PENDIENTE", session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        cid = uuid4()
        await session.execute(text("INSERT INTO calificacion_desempeno(id,tenant_id,periodo_evaluacion_id,vinculacion_id,puntaje_total,nivel) VALUES(:id,:tid,:pid,:vid,:pt,:n) ON CONFLICT DO NOTHING"),
            {"id":str(cid),"tid":str(tenant_id),"pid":periodo_evaluacion_id,"vid":vinculacion_id,"pt":str(puntaje_total),"n":nivel})
        await session.commit()
        return {"id":str(cid)}

    # ===== MANUALES DE FUNCIONES =====
    @router.get("/manuales-funciones/{cargo_id}")
    async def obtener_manual(cargo_id: UUID, session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        r = (await session.execute(text("SELECT id,version,proposito,funciones_esenciales,conocimientos,requisitos_estudio,requisitos_experiencia,competencias_comunes,acto_administrativo,vigencia_desde FROM manual_funciones WHERE tenant_id=:tid AND cargo_id=:cid AND estado='VIGENTE' ORDER BY version DESC LIMIT 1"),
            {"tid":str(tenant_id),"cid":str(cargo_id)})).first()
        if not r: return {}
        return {"id":r[0],"version":r[1],"proposito":r[2],"funciones_esenciales":r[3],"conocimientos":r[4],"requisitos_estudio":r[5],"requisitos_experiencia":r[6],"competencias_comunes":r[7],"acto_administrativo":r[8],"vigencia_desde":r[9].isoformat() if r[9] else None}

    @router.post("/manuales-funciones", status_code=201)
    async def crear_manual(cargo_id: str, proposito: str, vigencia_desde: str, acto_administrativo: str = "", session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        # Obtener siguiente versión
        r = (await session.execute(text("SELECT COALESCE(MAX(version),0)+1 FROM manual_funciones WHERE tenant_id=:tid AND cargo_id=:cid"), {"tid":str(tenant_id),"cid":cargo_id})).scalar()
        mid = uuid4()
        await session.execute(text("INSERT INTO manual_funciones(id,tenant_id,cargo_id,version,proposito,acto_administrativo,vigencia_desde) VALUES(:id,:tid,:cid,:v,:p,:aa,:vd)"),
            {"id":str(mid),"tid":str(tenant_id),"cid":cargo_id,"v":r,"p":proposito,"aa":acto_administrativo,"vd":_d(vigencia_desde)})
        await session.commit()
        return {"id":str(mid),"version":r}

    # ===== PROGRAMAS BIENESTAR =====
    @router.get("/bienestar/programas")
    async def listar_programas(session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        rows = (await session.execute(text("SELECT id,nombre,tipo,descripcion,fecha_inicio,fecha_fin,estado FROM programa_bienestar WHERE tenant_id=:tid ORDER BY fecha_inicio DESC"), {"tid":str(tenant_id)})).all()
        return [{"id":r[0],"nombre":r[1],"tipo":r[2],"descripcion":r[3],"fecha_inicio":r[4].isoformat() if r[4] else None,"fecha_fin":r[5].isoformat() if r[5] else None,"estado":r[6]} for r in rows]

    # ===== DOTACIÓN =====
    @router.get("/dotacion/{vinculacion_id}")
    async def listar_dotacion(vinculacion_id: UUID, session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        rows = (await session.execute(text("SELECT id,periodo,anio,fecha_entrega,items FROM dotacion WHERE tenant_id=:tid AND vinculacion_id=:vid ORDER BY anio DESC,periodo"), {"tid":str(tenant_id),"vid":str(vinculacion_id)})).all()
        return [{"id":r[0],"periodo":r[1],"anio":r[2],"fecha_entrega":r[3].isoformat(),"items":r[4]} for r in rows]

    # ===== NOTIFICACIONES =====
    @router.get("/notificaciones")
    async def listar_notificaciones(leidas: bool = False, session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        q = "SELECT id,tipo,titulo,mensaje,leida,url,created_at FROM notificacion WHERE tenant_id=:tid"
        if not leidas: q += " AND leida=false"
        q += " ORDER BY created_at DESC LIMIT 50"
        rows = (await session.execute(text(q), {"tid":str(tenant_id)})).all()
        return [{"id":r[0],"tipo":r[1],"titulo":r[2],"mensaje":r[3],"leida":r[4],"url":r[5],"created_at":r[6].isoformat()} for r in rows]

    @router.post("/notificaciones/{notif_id}/leer")
    async def marcar_leida(notif_id: UUID, session: AsyncSession = Depends(_get_session)):
        await session.execute(text("UPDATE notificacion SET leida=true WHERE id=:id"), {"id":str(notif_id)})
        await session.commit()
        return {"ok":True}

    @router.post("/notificaciones", status_code=201)
    async def crear_notificacion(titulo: str, mensaje: str, tipo: str = "INFO", usuario_id: str | None = None, session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        nid = uuid4()
        await session.execute(text("INSERT INTO notificacion(id,tenant_id,usuario_id,tipo,titulo,mensaje) VALUES(:id,:tid,:uid,:t,:ti,:m)"),
            {"id":str(nid),"tid":str(tenant_id),"uid":usuario_id,"t":tipo,"ti":titulo,"m":mensaje})
        await session.commit()
        return {"id":str(nid)}

    # ===== EXPORTACIÓN SIGEP =====
    @router.post("/exportacion-sigep")
    async def exportar_sigep(session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        """Genera exportación de estructura y planta para SIGEP II."""
        tid = str(tenant_id)
        # Dependencias
        deps = (await session.execute(text("SELECT codigo,nombre,nivel,tipo,estado FROM dependencia WHERE tenant_id=:tid"), {"tid":tid})).all()
        # Empleados con cargo
        emps = (await session.execute(text("""
            SELECT p.cedula, p.tipo_documento, p.nombres, p.apellidos,
                   v.fecha_ingreso, v.salario_base, v.estado, c.denominacion
            FROM vinculacion v
            JOIN empleado_persona p ON p.id = v.persona_id
            LEFT JOIN cargo c ON c.id = v.cargo_id
            WHERE v.tenant_id = :tid AND v.estado IN ('ACTIVO','ACTIVA')
        """), {"tid":tid})).all()

        data = {
            "fecha_generacion": date.today().isoformat(),
            "dependencias": [{"codigo":d[0],"nombre":d[1],"nivel":d[2],"tipo":d[3],"estado":d[4]} for d in deps],
            "funcionarios": [{"cedula":e[0],"tipo_doc":e[1],"nombres":e[2],"apellidos":e[3],
                "fecha_ingreso":e[4].isoformat() if e[4] else None,"salario":float(e[5]) if e[5] else 0,
                "estado":e[6],"cargo":e[7]} for e in emps],
            "total_funcionarios": len(emps),
            "total_dependencias": len(deps),
        }

        eid = uuid4()
        await session.execute(text("INSERT INTO exportacion_sigep(id,tenant_id,tipo,datos) VALUES(:id,:tid,'PLANTA_PERSONAL',:d)"),
            {"id":str(eid),"tid":tid,"d":str(data).replace("'",'"')})
        await session.commit()
        return data

    # ===== REPORTES CONSOLIDADOS =====
    @router.get("/reportes/costo-nomina-dependencia")
    async def costo_por_dependencia(session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        """Costo de nómina agrupado por dependencia/centro de costo."""
        rows = (await session.execute(text("""
            SELECT COALESCE(d.nombre, 'Sin dependencia') as dependencia,
                   COUNT(v.id) as empleados,
                   COALESCE(SUM(v.salario_base), 0) as costo_mensual
            FROM vinculacion v
            LEFT JOIN cargo c ON c.id = v.cargo_id
            LEFT JOIN dependencia d ON d.id = c.dependencia_id
            WHERE v.tenant_id = :tid AND v.estado IN ('ACTIVO','ACTIVA')
            GROUP BY d.nombre
            ORDER BY costo_mensual DESC
        """), {"tid":str(tenant_id)})).all()
        return [{"dependencia":r[0],"empleados":r[1],"costo_mensual":float(r[2])} for r in rows]

    @router.get("/reportes/distribucion-niveles")
    async def distribucion_niveles(session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        """Distribución de empleados por nivel jerárquico."""
        rows = (await session.execute(text("""
            SELECT COALESCE(d.nivel, 'SIN_NIVEL') as nivel, COUNT(v.id) as empleados
            FROM vinculacion v
            LEFT JOIN cargo c ON c.id = v.cargo_id
            LEFT JOIN dependencia d ON d.id = c.dependencia_id
            WHERE v.tenant_id = :tid AND v.estado IN ('ACTIVO','ACTIVA')
            GROUP BY d.nivel ORDER BY empleados DESC
        """), {"tid":str(tenant_id)})).all()
        return [{"nivel":r[0],"empleados":r[1]} for r in rows]

    @router.get("/reportes/resumen-planta")
    async def resumen_planta(session: AsyncSession = Depends(_get_session), tenant_id: UUID = Depends(_get_tenant_id)):
        """Resumen de planta de personal."""
        tid = str(tenant_id)
        total = (await session.execute(text("SELECT count(*) FROM vinculacion WHERE tenant_id=:tid AND estado IN ('ACTIVO','ACTIVA')"), {"tid":tid})).scalar() or 0
        costo = (await session.execute(text("SELECT COALESCE(SUM(salario_base),0) FROM vinculacion WHERE tenant_id=:tid AND estado IN ('ACTIVO','ACTIVA')"), {"tid":tid})).scalar() or 0
        deps = (await session.execute(text("SELECT count(*) FROM dependencia WHERE tenant_id=:tid AND estado='ACTIVA'"), {"tid":tid})).scalar() or 0
        cargos = (await session.execute(text("SELECT count(*) FROM cargo WHERE tenant_id=:tid"), {"tid":tid})).scalar() or 0
        return {
            "total_funcionarios": total,
            "costo_mensual_planta": float(costo),
            "total_dependencias": deps,
            "total_cargos": cargos,
            "promedio_salario": float(costo / total) if total > 0 else 0,
        }

    return router


get_session_dependency = _get_session
