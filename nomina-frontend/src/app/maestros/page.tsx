"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { Plus, ArrowUpRight, Search, X } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, EmptyState, Input, Select, SectionHeader } from "@/components/ui";
import { api, ApiError, fmtDate } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Persona {
  id: string;
  cedula: string;
  tipo_documento: string;
  nombres: string;
  apellidos: string;
  fecha_nacimiento: string;
  genero: string;
  email: string | null;
  telefono: string | null;
  ciudad_residencia: string | null;
  estado_civil: string | null;
  nivel_educativo: string | null;
  profesion: string | null;
  discapacidad: boolean;
}

interface Vinculacion {
  id: string;
  persona_id: string;
  cargo_id: string;
  tipo_nomina_id: string;
  estado: string;
  centro_costo: string | null;
  sede: string | null;
  tipo_contrato: string;
}

interface Cargo {
  id: string;
  codigo: string;
  denominacion: string;
}

interface TipoNomina {
  id: string;
  codigo: string;
  nombre: string;
  periodicidad: string;
}

interface EmpleadoEnriquecido extends Persona {
  vinculacion: Vinculacion | null;
  cargo_nombre: string | null;
  nomina_nombre: string | null;
  nomina_id: string | null;
  centro: string | null;
}

const ESTADO_TONE: Record<string, "neutral" | "info" | "warn" | "success" | "danger"> = {
  BORRADOR: "neutral", ACTIVA: "success", EN_ENCARGO: "info", SUSPENDIDA: "warn",
  EN_LICENCIA_NR: "warn", EN_LIQUIDACION: "danger", RETIRADA: "danger",
};

export default function MaestrosPage() {
  const { ready, user } = useAuth();
  const [personas, setPersonas] = useState<Persona[]>([]);
  const [vinculaciones, setVinculaciones] = useState<Vinculacion[]>([]);
  const [cargos, setCargos] = useState<Cargo[]>([]);
  const [tiposNomina, setTiposNomina] = useState<TipoNomina[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  // Filtros
  const [busqueda, setBusqueda] = useState("");
  const [filtroNomina, setFiltroNomina] = useState("ALL");
  const [filtroEstado, setFiltroEstado] = useState("ALL");

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const [ps, vs, cs, ts] = await Promise.all([
        api<Persona[]>("/api/v1/maestros/personas"),
        api<Vinculacion[]>("/api/v1/maestros/vinculaciones"),
        api<Cargo[]>("/api/v1/maestros/cargos"),
        api<TipoNomina[]>("/api/v1/config/tipos-nomina"),
      ]);
      setPersonas(ps);
      setVinculaciones(vs);
      setCargos(cs);
      setTiposNomina(ts);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando datos");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (ready && user) load();
  }, [ready, user]);

  // Enriquecer personas con datos de vinculación activa
  const empleados: EmpleadoEnriquecido[] = useMemo(() => {
    return personas.map((p) => {
      const vinc = vinculaciones.find((v) => v.persona_id === p.id && v.estado !== "RETIRADA") ??
                   vinculaciones.find((v) => v.persona_id === p.id) ?? null;
      const cargo = vinc ? cargos.find((c) => c.id === vinc.cargo_id) : null;
      const nomina = vinc ? tiposNomina.find((t) => t.id === vinc.tipo_nomina_id) : null;
      return {
        ...p,
        vinculacion: vinc,
        cargo_nombre: cargo?.denominacion ?? null,
        nomina_nombre: nomina?.nombre ?? null,
        nomina_id: vinc?.tipo_nomina_id ?? null,
        centro: vinc?.centro_costo ?? null,
      };
    });
  }, [personas, vinculaciones, cargos, tiposNomina]);

  // Aplicar filtros
  const filtrados = useMemo(() => {
    let result = empleados;

    if (busqueda.trim()) {
      const q = busqueda.toLowerCase().trim();
      result = result.filter((e) =>
        e.cedula.includes(q) ||
        e.nombres.toLowerCase().includes(q) ||
        e.apellidos.toLowerCase().includes(q) ||
        (e.email ?? "").toLowerCase().includes(q) ||
        (e.cargo_nombre ?? "").toLowerCase().includes(q) ||
        (e.centro ?? "").toLowerCase().includes(q) ||
        (e.ciudad_residencia ?? "").toLowerCase().includes(q) ||
        (e.profesion ?? "").toLowerCase().includes(q)
      );
    }

    if (filtroNomina !== "ALL") {
      result = result.filter((e) => e.nomina_id === filtroNomina);
    }

    if (filtroEstado !== "ALL") {
      result = result.filter((e) => e.vinculacion?.estado === filtroEstado);
    }

    return result;
  }, [empleados, busqueda, filtroNomina, filtroEstado]);

  const hayFiltros = busqueda || filtroNomina !== "ALL" || filtroEstado !== "ALL";

  if (!ready || !user) return null;

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Operación · M01"
        title="Maestro de empleados"
        description={`${personas.length} empleado(s) registrados. Busca por identificación, nombre, cargo, centro de costo o ciudad.`}
        action={
          <Button onClick={() => setShowForm((s) => !s)}>
            <Plus size={16} /> Nueva persona
          </Button>
        }
      />

      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}

      {showForm && <PersonaForm onCreated={() => { setShowForm(false); load(); }} onCancel={() => setShowForm(false)} setError={setError} />}

      {/* Barra de búsqueda + filtros */}
      <div className="flex flex-col md:flex-row gap-4 mb-6">
        <div className="flex-1 relative">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-400" />
          <input
            type="text"
            value={busqueda}
            onChange={(e) => setBusqueda(e.target.value)}
            placeholder="Buscar por cédula, nombre, cargo, centro de costo, ciudad…"
            className="w-full bg-cream-50 border border-cream-300 pl-10 pr-10 py-2.5 text-ink-900 placeholder-ink-400 outline-none focus:border-ink-900 focus:bg-white transition-colors text-sm"
          />
          {busqueda && (
            <button onClick={() => setBusqueda("")} className="absolute right-3 top-1/2 -translate-y-1/2 text-ink-400 hover:text-ink-900">
              <X size={14} />
            </button>
          )}
        </div>
        <Select
          label=""
          value={filtroNomina}
          onChange={(e) => setFiltroNomina(e.target.value)}
          options={[
            { value: "ALL", label: "Todas las nóminas" },
            ...tiposNomina.map((t) => ({ value: t.id, label: t.nombre })),
          ]}
        />
        <Select
          label=""
          value={filtroEstado}
          onChange={(e) => setFiltroEstado(e.target.value)}
          options={[
            { value: "ALL", label: "Todos los estados" },
            { value: "ACTIVA", label: "Activa" },
            { value: "BORRADOR", label: "Borrador" },
            { value: "SUSPENDIDA", label: "Suspendida" },
            { value: "EN_LIQUIDACION", label: "En liquidación" },
            { value: "RETIRADA", label: "Retirada" },
          ]}
        />
      </div>

      {/* Conteo filtrado */}
      {hayFiltros && (
        <div className="flex items-center gap-3 mb-4">
          <span className="text-[11px] text-ink-500 font-mono">{filtrados.length} de {empleados.length} resultados</span>
          <button
            onClick={() => { setBusqueda(""); setFiltroNomina("ALL"); setFiltroEstado("ALL"); }}
            className="text-[11px] text-terracotta-600 underline"
          >
            Limpiar filtros
          </button>
        </div>
      )}

      {loading ? (
        <div className="h-32 skeleton" />
      ) : filtrados.length === 0 ? (
        <EmptyState
          title={hayFiltros ? "Sin resultados" : "Sin empleados registrados"}
          description={hayFiltros ? "Intenta con otros criterios de búsqueda." : "Crea el primer empleado del tenant."}
        />
      ) : (
        <Card className="overflow-hidden">
          <table className="w-full">
            <thead className="bg-cream-100 rule-bottom">
              <tr className="text-left text-[10px] uppercase tracking-[0.14em] text-ink-500">
                <th className="px-5 py-3 font-semibold">Empleado</th>
                <th className="px-5 py-3 font-semibold">Identificación</th>
                <th className="px-5 py-3 font-semibold">Cargo</th>
                <th className="px-5 py-3 font-semibold">Nómina</th>
                <th className="px-5 py-3 font-semibold">Centro costo</th>
                <th className="px-5 py-3 font-semibold text-right">Estado</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-cream-300">
              {filtrados.map((e) => (
                <tr key={e.id} className="hover:bg-cream-100/50 transition-colors group">
                  <td className="px-5 py-4">
                    <Link href={`/maestros/${e.id}`} className="flex items-center gap-3">
                      <div className="w-9 h-9 rounded-full bg-ink-900 text-cream-50 flex items-center justify-center font-display text-sm">
                        {e.nombres.charAt(0)}{e.apellidos.charAt(0)}
                      </div>
                      <div>
                        <div className="text-sm text-ink-900 font-medium group-hover:text-terracotta-600 transition-colors">
                          {e.nombres} {e.apellidos}
                        </div>
                        {e.ciudad_residencia && (
                          <div className="text-[10px] text-ink-400">{e.ciudad_residencia}</div>
                        )}
                      </div>
                      <ArrowUpRight size={14} className="text-ink-400 opacity-0 group-hover:opacity-100 transition-opacity" />
                    </Link>
                  </td>
                  <td className="px-5 py-4">
                    <div className="font-mono text-sm text-ink-700">{e.tipo_documento} {e.cedula}</div>
                  </td>
                  <td className="px-5 py-4">
                    <div className="text-sm text-ink-900">{e.cargo_nombre ?? <span className="italic text-ink-400">—</span>}</div>
                  </td>
                  <td className="px-5 py-4">
                    <div className="text-sm text-ink-700">{e.nomina_nombre ?? <span className="italic text-ink-400">—</span>}</div>
                  </td>
                  <td className="px-5 py-4">
                    <div className="font-mono text-xs text-ink-500">{e.centro ?? "—"}</div>
                  </td>
                  <td className="px-5 py-4 text-right">
                    {e.vinculacion ? (
                      <Badge tone={ESTADO_TONE[e.vinculacion.estado] ?? "neutral"}>
                        {e.vinculacion.estado.replace("_", " ")}
                      </Badge>
                    ) : (
                      <Badge tone="neutral">Sin vinc.</Badge>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
    </AppShell>
  );
}

function PersonaForm({
  onCreated,
  onCancel,
  setError,
}: {
  onCreated: (p: Persona) => void;
  onCancel: () => void;
  setError: (e: string | null) => void;
}) {
  const [body, setBody] = useState({
    cedula: "",
    tipo_documento: "CC",
    nombres: "",
    apellidos: "",
    fecha_nacimiento: "",
    genero: "M",
    email: "",
    telefono: "",
    direccion: "",
    ciudad_residencia: "",
    estado_civil: "",
    nivel_educativo: "",
    profesion: "",
    discapacidad: false,
    foto_url: "",
  });

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    const payload = Object.fromEntries(
      Object.entries(body).map(([k, v]) => {
        if (typeof v === "string" && v === "" && k !== "cedula" && k !== "nombres" && k !== "apellidos" && k !== "fecha_nacimiento") {
          return [k, null];
        }
        return [k, v];
      })
    );
    try {
      const p = await api<Persona>("/api/v1/maestros/personas", { method: "POST", json: payload });
      onCreated(p);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Error creando persona");
    }
  };

  return (
    <Card className="mb-8 p-7">
      <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">Nueva persona</div>
      <form onSubmit={submit} className="space-y-6">
        <div>
          <div className="text-[10px] uppercase tracking-[0.16em] text-ink-500 font-semibold mb-3">Identificación</div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            <Select label="Tipo documento" value={body.tipo_documento} onChange={(e) => setBody({ ...body, tipo_documento: e.target.value })} options={[{ value: "CC", label: "Cédula ciudadanía" }, { value: "CE", label: "Cédula extranjería" }, { value: "PA", label: "Pasaporte" }, { value: "TI", label: "Tarjeta identidad" }]} />
            <Input label="Cédula" value={body.cedula} onChange={(e) => setBody({ ...body, cedula: e.target.value })} required />
            <Select label="Género" value={body.genero} onChange={(e) => setBody({ ...body, genero: e.target.value })} options={[{ value: "M", label: "Masculino" }, { value: "F", label: "Femenino" }, { value: "O", label: "Otro" }]} />
            <Input label="Nombres" value={body.nombres} onChange={(e) => setBody({ ...body, nombres: e.target.value })} required />
            <Input label="Apellidos" value={body.apellidos} onChange={(e) => setBody({ ...body, apellidos: e.target.value })} required />
            <Input label="Fecha nacimiento" type="date" value={body.fecha_nacimiento} onChange={(e) => setBody({ ...body, fecha_nacimiento: e.target.value })} required />
          </div>
        </div>
        <div>
          <div className="text-[10px] uppercase tracking-[0.16em] text-ink-500 font-semibold mb-3">Contacto (opcional)</div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            <Input label="Email" type="email" value={body.email} onChange={(e) => setBody({ ...body, email: e.target.value })} />
            <Input label="Teléfono" value={body.telefono} onChange={(e) => setBody({ ...body, telefono: e.target.value })} />
            <Input label="Ciudad" value={body.ciudad_residencia} onChange={(e) => setBody({ ...body, ciudad_residencia: e.target.value })} />
          </div>
        </div>
        <div>
          <div className="text-[10px] uppercase tracking-[0.16em] text-ink-500 font-semibold mb-3">Demografía (opcional)</div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            <Select label="Estado civil" value={body.estado_civil} onChange={(e) => setBody({ ...body, estado_civil: e.target.value })} options={[{ value: "", label: "—" }, { value: "SOLTERO", label: "Soltero/a" }, { value: "CASADO", label: "Casado/a" }, { value: "UNION_LIBRE", label: "Unión libre" }, { value: "SEPARADO", label: "Separado/a" }, { value: "DIVORCIADO", label: "Divorciado/a" }, { value: "VIUDO", label: "Viudo/a" }]} />
            <Select label="Nivel educativo" value={body.nivel_educativo} onChange={(e) => setBody({ ...body, nivel_educativo: e.target.value })} options={[{ value: "", label: "—" }, { value: "PRIMARIA", label: "Primaria" }, { value: "BACHILLER", label: "Bachiller" }, { value: "TECNICO", label: "Técnico" }, { value: "TECNOLOGO", label: "Tecnólogo" }, { value: "PREGRADO", label: "Pregrado" }, { value: "ESPECIALIZACION", label: "Especialización" }, { value: "MAESTRIA", label: "Maestría" }, { value: "DOCTORADO", label: "Doctorado" }]} />
            <Input label="Profesión" value={body.profesion} onChange={(e) => setBody({ ...body, profesion: e.target.value })} />
          </div>
        </div>
        <div className="flex gap-3 pt-2 rule-top">
          <div className="pt-5 flex gap-3">
            <Button type="submit">Crear persona</Button>
            <Button type="button" variant="ghost" onClick={onCancel}>Cancelar</Button>
          </div>
        </div>
      </form>
    </Card>
  );
}
