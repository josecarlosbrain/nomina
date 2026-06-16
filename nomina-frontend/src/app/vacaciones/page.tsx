"use client";

import { useEffect, useMemo, useState } from "react";
import { Plus, Pencil, Trash2, Save, X } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Button, Card, Input, SectionHeader, Badge, Select } from "@/components/ui";
import { api, ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Solicitud {
  id: string;
  vinculacion_id: string;
  fecha_inicio: string;
  fecha_fin: string;
  fecha_pago: string;
  dias_habiles: number;
  estado: string;
}
interface Persona {
  id: string;
  nombres: string;
  apellidos: string;
  cedula: string;
}
interface Vinculacion {
  id: string;
  persona_id: string;
  estado: string;
}
interface EmpleadoOption {
  value: string;
  label: string;
  search: string;
}

export default function VacacionesPage() {
  const { ready, user } = useAuth();
  const [vinc, setVinc] = useState("");
  const [solicitudes, setSolicitudes] = useState<Solicitud[]>([]);
  const [personas, setPersonas] = useState<Persona[]>([]);
  const [vinculaciones, setVinculaciones] = useState<Vinculacion[]>([]);
  const [busquedaEmpleado, setBusquedaEmpleado] = useState("");
  const [filtroTabla, setFiltroTabla] = useState("");
  const [filtroEstado, setFiltroEstado] = useState("");
  const [filtroDesde, setFiltroDesde] = useState("");
  const [filtroHasta, setFiltroHasta] = useState("");
  const [loadingSolicitudes, setLoadingSolicitudes] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editIni, setEditIni] = useState("");
  const [editFin, setEditFin] = useState("");
  const [editPago, setEditPago] = useState("");

  useEffect(() => {
    const loadEmpleados = async () => {
      try {
        const [ps, vs] = await Promise.all([
          api<Persona[]>("/api/v1/maestros/personas"),
          api<Vinculacion[]>("/api/v1/maestros/vinculaciones"),
        ]);
        setPersonas(ps);
        setVinculaciones(vs);
      } catch {
        // Si falla, el usuario aún puede digitar UUID manualmente
      }
    };
    loadEmpleados();
  }, []);

  const cargarSolicitudes = async () => {
    setError(null);
    setLoadingSolicitudes(true);
    try {
      const rows = await api<Solicitud[]>("/api/v1/vacaciones/solicitudes");
      setSolicitudes(rows);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error consultando vacaciones");
    } finally {
      setLoadingSolicitudes(false);
    }
  };

  useEffect(() => {
    cargarSolicitudes();
  }, []);

  const empleadosOptions = useMemo<EmpleadoOption[]>(() => {
    const personaById = new Map(personas.map((p) => [p.id, p]));
    const out: EmpleadoOption[] = [];
    const seen = new Set<string>();
    for (const v of vinculaciones) {
      if (v.estado !== "ACTIVA") continue;
      if (seen.has(v.id)) continue;
      const p = personaById.get(v.persona_id);
      if (!p) continue;
      const nombre = `${p.nombres} ${p.apellidos}`.trim();
      if (!nombre) continue;
      const doc = p.cedula ? ` · ${p.cedula}` : "";
      out.push({
        value: v.id,
        label: `${nombre}${doc}`,
        search: normalizarTexto(`${nombre} ${p.cedula ?? ""}`),
      });
      seen.add(v.id);
    }
    return out;
  }, [personas, vinculaciones]);

  const empleadosFiltrados = useMemo(() => {
    const q = normalizarTexto(busquedaEmpleado);
    if (!q) return empleadosOptions;
    return empleadosOptions.filter((e) => e.search.includes(q));
  }, [empleadosOptions, busquedaEmpleado]);

  const empleadoInfoByVinc = useMemo(() => {
    const personaById = new Map(personas.map((p) => [p.id, p]));
    const out = new Map<string, { nombre: string; cedula: string }>();
    for (const v of vinculaciones) {
      const p = personaById.get(v.persona_id);
      if (!p) continue;
      out.set(v.id, {
        nombre: `${p.nombres} ${p.apellidos}`.trim(),
        cedula: p.cedula ?? "",
      });
    }
    return out;
  }, [personas, vinculaciones]);

  const estadosOptions = useMemo(() => {
    const set = new Set(solicitudes.map((s) => s.estado).filter(Boolean));
    return Array.from(set).sort();
  }, [solicitudes]);

  const solicitudesFiltradas = useMemo(() => {
    const q = normalizarTexto(filtroTabla);
    return solicitudes.filter((s) => {
      const info = empleadoInfoByVinc.get(s.vinculacion_id);
      const textoEmpleado = normalizarTexto(`${info?.nombre ?? ""} ${info?.cedula ?? ""}`);
      const textoEstado = normalizarTexto(s.estado);
      const matchTexto =
        !q ||
        textoEmpleado.includes(q) ||
        textoEstado.includes(q) ||
        s.vinculacion_id.toLowerCase().includes(q);
      const matchEstado = !filtroEstado || s.estado === filtroEstado;
      const matchDesde = !filtroDesde || s.fecha_inicio >= filtroDesde;
      const matchHasta = !filtroHasta || s.fecha_fin <= filtroHasta;
      return matchTexto && matchEstado && matchDesde && matchHasta;
    });
  }, [solicitudes, empleadoInfoByVinc, filtroTabla, filtroEstado, filtroDesde, filtroHasta]);

  if (!ready || !user) return null;

  const crearSolicitud = async (
    ini: string,
    fin: string,
    fechaPago: string
  ) => {
    setError(null);
    try {
      const s = await api<Solicitud>("/api/v1/vacaciones/solicitudes", {
        method: "POST",
        json: {
          vinculacion_id: vinc,
          fecha_inicio: ini,
          fecha_fin: fin,
          fecha_pago: fechaPago,
        },
      });
      setSolicitudes((c) => [s, ...c]);
      await cargarSolicitudes();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error creando solicitud");
    }
  };

  const editar = (s: Solicitud) => {
    setEditingId(s.id);
    setEditIni(s.fecha_inicio);
    setEditFin(s.fecha_fin);
    setEditPago(s.fecha_pago);
  };

  const cancelarEdicion = () => {
    setEditingId(null);
    setEditIni("");
    setEditFin("");
    setEditPago("");
  };

  const guardarEdicion = async (id: string) => {
    setError(null);
    try {
      const s = await api<Solicitud>(`/api/v1/vacaciones/solicitudes/${id}`, {
        method: "PATCH",
        json: {
          fecha_inicio: editIni,
          fecha_fin: editFin,
          fecha_pago: editPago,
        },
      });
      setSolicitudes((c) => c.map((x) => (x.id === id ? s : x)));
      cancelarEdicion();
      await cargarSolicitudes();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error modificando solicitud");
    }
  };

  const borrar = async (id: string) => {
    setError(null);
    try {
      await api(`/api/v1/vacaciones/solicitudes/${id}`, { method: "DELETE" });
      setSolicitudes((c) => c.filter((x) => x.id !== id));
      if (editingId === id) cancelarEdicion();
      await cargarSolicitudes();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error borrando solicitud");
    }
  };

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Novedades · M08"
        title="Vacaciones"
        description="Registro de vacaciones con cálculo de días hábiles, consulta completa en tabla y filtros por empleado, estado y fechas."
      />

      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">{error}</div>
      )}

      <Card className="p-7 mb-8">
        <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">Empleado</div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <Input
            label=""
            placeholder="Buscar por nombre o cédula"
            value={busquedaEmpleado}
            onChange={(e) => setBusquedaEmpleado(e.target.value)}
          />
          <div className="flex-1">
            <Select
              label=""
              value={vinc}
              onChange={(e) => setVinc(e.target.value)}
              options={[
                {
                  value: "",
                  label: empleadosFiltrados.length
                    ? "Selecciona un empleado"
                    : "Sin resultados",
                },
                ...empleadosFiltrados.map(({ value, label }) => ({ value, label })),
              ]}
            />
          </div>
        </div>
      </Card>

      <Card className="p-7">
        <div className="flex items-center justify-between mb-5">
          <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold">Registro y consulta</div>
          <div className="flex items-center gap-2">
            <Badge tone="info">{solicitudesFiltradas.length}</Badge>
            <Button variant="secondary" size="sm" onClick={cargarSolicitudes} loading={loadingSolicitudes}>
              Recargar
            </Button>
          </div>
        </div>

        <NuevaSolicitudForm onSubmit={crearSolicitud} disabled={!vinc} />

        <div className="mt-6 grid grid-cols-1 md:grid-cols-4 gap-3">
          <Input
            label=""
            placeholder="Filtrar por empleado, cédula, estado"
            value={filtroTabla}
            onChange={(e) => setFiltroTabla(e.target.value)}
          />
          <Select
            label=""
            value={filtroEstado}
            onChange={(e) => setFiltroEstado(e.target.value)}
            options={[
              { value: "", label: "Todos los estados" },
              ...estadosOptions.map((e) => ({ value: e, label: e })),
            ]}
          />
          <Input label="" type="date" value={filtroDesde} onChange={(e) => setFiltroDesde(e.target.value)} />
          <Input label="" type="date" value={filtroHasta} onChange={(e) => setFiltroHasta(e.target.value)} />
        </div>

        <div className="mt-5 overflow-x-auto border border-cream-300">
          <table className="w-full text-sm">
            <thead className="bg-cream-100 text-ink-600">
              <tr>
                <th className="text-left px-3 py-2">Empleado</th>
                <th className="text-left px-3 py-2">Inicio</th>
                <th className="text-left px-3 py-2">Fin</th>
                <th className="text-left px-3 py-2">Pago</th>
                <th className="text-left px-3 py-2">Días</th>
                <th className="text-left px-3 py-2">Estado</th>
                <th className="text-left px-3 py-2">Acciones</th>
              </tr>
            </thead>
            <tbody>
              {solicitudesFiltradas.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-3 py-6 text-center text-ink-400">
                    Sin resultados para el filtro actual.
                  </td>
                </tr>
              ) : (
                solicitudesFiltradas.map((s) => {
                  const info = empleadoInfoByVinc.get(s.vinculacion_id);
                  const empleadoLabel = info
                    ? `${info.nombre}${info.cedula ? ` · ${info.cedula}` : ""}`
                    : s.vinculacion_id;
                  return (
                    <tr key={s.id} className="border-t border-cream-300">
                      <td className="px-3 py-2">{empleadoLabel}</td>
                      {editingId === s.id ? (
                        <>
                          <td className="px-3 py-2"><Input label="" type="date" value={editIni} onChange={(e) => setEditIni(e.target.value)} /></td>
                          <td className="px-3 py-2"><Input label="" type="date" value={editFin} onChange={(e) => setEditFin(e.target.value)} /></td>
                          <td className="px-3 py-2"><Input label="" type="date" value={editPago} onChange={(e) => setEditPago(e.target.value)} /></td>
                        </>
                      ) : (
                        <>
                          <td className="px-3 py-2">{s.fecha_inicio}</td>
                          <td className="px-3 py-2">{s.fecha_fin}</td>
                          <td className="px-3 py-2">{s.fecha_pago}</td>
                        </>
                      )}
                      <td className="px-3 py-2">{s.dias_habiles}</td>
                      <td className="px-3 py-2"><Badge tone={esBloqueada(s.estado) ? "danger" : "info"}>{s.estado}</Badge></td>
                      <td className="px-3 py-2">
                        <div className="flex items-center gap-2">
                          {editingId === s.id ? (
                            <>
                              <Button size="sm" variant="secondary" onClick={() => guardarEdicion(s.id)}>
                                <Save size={14} /> Guardar
                              </Button>
                              <Button size="sm" variant="ghost" onClick={cancelarEdicion}>
                                <X size={14} /> Cancelar
                              </Button>
                            </>
                          ) : (
                            <>
                              <Button size="sm" variant="secondary" onClick={() => editar(s)} disabled={esBloqueada(s.estado)}>
                                <Pencil size={14} /> Modificar
                              </Button>
                              <Button size="sm" variant="danger" onClick={() => borrar(s.id)} disabled={esBloqueada(s.estado)}>
                                <Trash2 size={14} /> Borrar
                              </Button>
                            </>
                          )}
                        </div>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </Card>
    </AppShell>
  );
}

function normalizarTexto(v: string): string {
  return v
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .trim();
}

function esBloqueada(estado: string): boolean {
  return estado === "LIQUIDADA" || estado === "PAGADA";
}

function NuevaSolicitudForm({
  onSubmit,
  disabled,
}: {
  onSubmit: (ini: string, fin: string, fechaPago: string) => void;
  disabled?: boolean;
}) {
  const [ini, setIni] = useState("");
  const [fin, setFin] = useState("");
  const [fechaPago, setFechaPago] = useState("");
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit(ini, fin, fechaPago);
      }}
      className="grid grid-cols-1 md:grid-cols-4 gap-3"
    >
      <Input label="Inicio" type="date" value={ini} onChange={(e) => setIni(e.target.value)} required />
      <Input label="Fin" type="date" value={fin} onChange={(e) => setFin(e.target.value)} required />
      <Input
        label="Fecha pago"
        type="date"
        value={fechaPago}
        onChange={(e) => setFechaPago(e.target.value)}
        required
      />
      <div className="flex items-end">
        <Button type="submit" className="w-full" disabled={disabled}>
          <Plus size={16} /> Solicitar
        </Button>
      </div>
    </form>
  );
}
