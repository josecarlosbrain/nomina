"use client";

import { useEffect, useMemo, useState } from "react";
import { CreditCard, Search, X, CheckCircle, Clock, ChevronLeft, User, FileText } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, EmptyState, SectionHeader } from "@/components/ui";
import { api, ApiError, fmtCOP, fmtDate } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Persona { id: string; cedula: string; tipo_documento: string; nombres: string; apellidos: string; }
interface Vinculacion { id: string; persona_id: string; cargo_nombre?: string; }
interface Libranza {
  id: string; vinculacion_id: string; numero_operadora: string; operadora_nombre: string;
  tipo_cuota: string; valor_cuota: number; cuotas_totales: number; cuotas_pagadas: number;
  fecha_primera_cuota: string; periodicidad: string; estado: string; fecha_registro: string;
  codigo_runeol?: string; cuenta_bancaria?: string;
}
interface CuotaDetalle { numero: number; fecha_estimada: string; valor: number; estado: string; }
interface EstadoCuenta {
  libranza: Libranza;
  valor_total: number; total_pagado: number; saldo_pendiente: number;
  cuotas_totales: number; cuotas_pagadas: number; cuotas_pendientes: number;
  porcentaje_avance: number; cuotas: CuotaDetalle[];
}

type Paso = "empleado" | "libranza" | "detalle";

export default function EstadoCuentaPage() {
  const { ready, user } = useAuth();

  const [personas, setPersonas] = useState<Persona[]>([]);
  const [vinculaciones, setVinculaciones] = useState<Vinculacion[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busqueda, setBusqueda] = useState("");

  // Paso actual
  const [paso, setPaso] = useState<Paso>("empleado");

  // Selecciones
  const [selectedPersona, setSelectedPersona] = useState<Persona | null>(null);
  const [libranzasEmpleado, setLibranzasEmpleado] = useState<Libranza[]>([]);
  const [loadingLibranzas, setLoadingLibranzas] = useState(false);
  const [selectedLibranza, setSelectedLibranza] = useState<Libranza | null>(null);
  const [estadoCuenta, setEstadoCuenta] = useState<EstadoCuenta | null>(null);
  const [loadingEC, setLoadingEC] = useState(false);

  // Cargar personas y vinculaciones
  useEffect(() => {
    if (!ready || !user) return;
    (async () => {
      try {
        const [ps, vs] = await Promise.all([
          api<Persona[]>("/api/v1/maestros/personas?limit=500"),
          api<Vinculacion[]>("/api/v1/maestros/vinculaciones"),
        ]);
        setPersonas(ps);
        setVinculaciones(vs);
      } catch (e) { setError(e instanceof ApiError ? e.message : "Error cargando datos"); }
      finally { setLoading(false); }
    })();
  }, [ready, user]);

  // Filtrar personas
  const personasFiltradas = useMemo(() => {
    if (!busqueda.trim()) return personas;
    const q = busqueda.toLowerCase();
    return personas.filter((p) =>
      p.cedula.includes(q) ||
      p.nombres.toLowerCase().includes(q) ||
      p.apellidos.toLowerCase().includes(q)
    );
  }, [personas, busqueda]);

  if (!ready || !user) return null;

  // Seleccionar empleado → cargar sus libranzas
  const seleccionarEmpleado = async (persona: Persona) => {
    setSelectedPersona(persona);
    setLoadingLibranzas(true);
    setError(null);
    try {
      // Buscar vinculaciones de esta persona
      const vincs = vinculaciones.filter((v) => v.persona_id === persona.id);
      if (vincs.length === 0) {
        setLibranzasEmpleado([]);
        setPaso("libranza");
        return;
      }
      // Cargar libranzas de todas las vinculaciones
      const allLibranzas: Libranza[] = [];
      for (const v of vincs) {
        const ls = await api<Libranza[]>(`/api/v1/libranzas?vinculacion_id=${v.id}`);
        allLibranzas.push(...ls);
      }
      setLibranzasEmpleado(allLibranzas);
      setPaso("libranza");
    } catch (e) { setError(e instanceof ApiError ? e.message : "Error cargando libranzas"); }
    finally { setLoadingLibranzas(false); }
  };

  // Seleccionar libranza → cargar estado de cuenta
  const seleccionarLibranza = async (libranza: Libranza) => {
    setSelectedLibranza(libranza);
    setLoadingEC(true);
    setError(null);
    try {
      const ec = await api<EstadoCuenta>(`/api/v1/libranzas/${libranza.id}/estado-cuenta`);
      setEstadoCuenta(ec);
      setPaso("detalle");
    } catch (e) { setError(e instanceof ApiError ? e.message : "Error cargando estado de cuenta"); }
    finally { setLoadingEC(false); }
  };

  // Volver
  const volver = () => {
    if (paso === "detalle") { setPaso("libranza"); setEstadoCuenta(null); setSelectedLibranza(null); }
    else if (paso === "libranza") { setPaso("empleado"); setLibranzasEmpleado([]); setSelectedPersona(null); }
  };

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Libranzas"
        title={<>Estado de<br /><span className="italic text-terracotta-600">cuenta</span></>}
        description="Consulta el estado de cuenta de libranzas por empleado."
      />
      {error && <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">{error}</div>}

      {/* Breadcrumb */}
      {paso !== "empleado" && (
        <div className="flex items-center gap-2 mb-6 text-sm">
          <button onClick={() => { setPaso("empleado"); setSelectedPersona(null); setLibranzasEmpleado([]); setEstadoCuenta(null); }}
            className="text-terracotta-600 hover:underline">Empleados</button>
          {selectedPersona && (
            <>
              <span className="text-ink-400">/</span>
              <button onClick={() => { if (paso === "detalle") volver(); }}
                className={paso === "detalle" ? "text-terracotta-600 hover:underline" : "text-ink-700"}>
                {selectedPersona.nombres} {selectedPersona.apellidos}
              </button>
            </>
          )}
          {selectedLibranza && paso === "detalle" && (
            <>
              <span className="text-ink-400">/</span>
              <span className="text-ink-700">{selectedLibranza.operadora_nombre}</span>
            </>
          )}
        </div>
      )}

      {/* ===== PASO 1: Seleccionar empleado ===== */}
      {paso === "empleado" && (
        <>
          <div className="flex items-center gap-3 mb-4">
            <div className="w-8 h-8 bg-ink-900 text-cream-50 flex items-center justify-center font-mono text-sm font-bold">1</div>
            <div className="text-[11px] uppercase tracking-[0.18em] text-ink-500 font-semibold">Seleccionar empleado</div>
          </div>

          {/* Buscador */}
          <div className="relative mb-5 max-w-lg">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-400" />
            <input type="text" value={busqueda} onChange={(e) => setBusqueda(e.target.value)}
              placeholder="Buscar por cedula o nombre..."
              className="w-full bg-cream-50 border border-cream-300 pl-10 pr-10 py-2.5 text-ink-900 placeholder-ink-400 outline-none focus:border-ink-900 text-sm" />
            {busqueda && <button onClick={() => setBusqueda("")} className="absolute right-3 top-1/2 -translate-y-1/2 text-ink-400"><X size={14} /></button>}
          </div>

          {loading ? <div className="h-32 skeleton" /> : personasFiltradas.length === 0 ? (
            <EmptyState title="Sin resultados" description="No se encontraron empleados." />
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
              {personasFiltradas.slice(0, 30).map((p) => (
                <button key={p.id} onClick={() => seleccionarEmpleado(p)}
                  className="text-left p-5 border-2 border-cream-300 bg-cream-50 hover:border-ink-900 transition-all">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-ink-100 flex items-center justify-center">
                      <User size={18} className="text-ink-500" />
                    </div>
                    <div>
                      <div className="font-display text-lg text-ink-900 leading-tight">{p.nombres} {p.apellidos}</div>
                      <div className="text-[10px] text-ink-400 font-mono mt-0.5">{p.tipo_documento} {p.cedula}</div>
                    </div>
                  </div>
                </button>
              ))}
            </div>
          )}
          {personasFiltradas.length > 30 && (
            <div className="text-[11px] text-ink-400 font-mono mt-3">Mostrando 30 de {personasFiltradas.length} — usa el buscador para filtrar</div>
          )}
        </>
      )}

      {/* ===== PASO 2: Seleccionar libranza ===== */}
      {paso === "libranza" && selectedPersona && (
        <>
          <div className="flex items-center gap-3 mb-4">
            <button onClick={volver} className="w-8 h-8 border border-cream-300 flex items-center justify-center hover:bg-cream-100">
              <ChevronLeft size={16} className="text-ink-500" />
            </button>
            <div className="w-8 h-8 bg-ink-900 text-cream-50 flex items-center justify-center font-mono text-sm font-bold">2</div>
            <div className="text-[11px] uppercase tracking-[0.18em] text-ink-500 font-semibold">
              Libranzas de {selectedPersona.nombres} {selectedPersona.apellidos}
            </div>
          </div>

          {loadingLibranzas ? <div className="h-32 skeleton" /> : libranzasEmpleado.length === 0 ? (
            <EmptyState title="Sin libranzas" description={`${selectedPersona.nombres} no tiene libranzas registradas.`} />
          ) : (
            <div className="space-y-3">
              {libranzasEmpleado.map((l) => {
                const progreso = l.cuotas_totales > 0 ? Math.round((l.cuotas_pagadas / l.cuotas_totales) * 100) : 0;
                return (
                  <button key={l.id} onClick={() => seleccionarLibranza(l)}
                    className="w-full text-left">
                    <Card className="p-6 hover:shadow-lift transition-all border-2 border-transparent hover:border-ink-900">
                      <div className="flex items-start justify-between mb-3">
                        <div className="flex items-start gap-4">
                          <div className="w-11 h-11 bg-ink-900 text-cream-50 flex items-center justify-center">
                            <CreditCard size={18} />
                          </div>
                          <div>
                            <Badge tone={l.estado === "ACTIVA" ? "info" : l.estado === "CUMPLIDA" ? "success" : "warn"} className="mb-1">{l.estado}</Badge>
                            <div className="font-display text-xl text-ink-900">{l.operadora_nombre}</div>
                            <div className="text-[11px] text-ink-400 font-mono mt-0.5">Nro. {l.numero_operadora}</div>
                          </div>
                        </div>
                        <div className="text-right">
                          <div className="font-display text-2xl text-ink-900 num">{fmtCOP(l.valor_cuota)}</div>
                          <div className="text-xs text-ink-500">/cuota · {l.periodicidad}</div>
                        </div>
                      </div>
                      <div className="mt-3">
                        <div className="flex items-center justify-between mb-1.5">
                          <span className="text-[10px] text-ink-500 font-mono">{l.cuotas_pagadas} / {l.cuotas_totales} cuotas</span>
                          <span className="text-[10px] text-ink-500 font-mono">{progreso}%</span>
                        </div>
                        <div className="h-2 bg-cream-200 overflow-hidden">
                          <div className="h-full bg-jade-500 transition-all" style={{ width: `${progreso}%` }} />
                        </div>
                      </div>
                    </Card>
                  </button>
                );
              })}
            </div>
          )}
        </>
      )}

      {/* ===== PASO 3: Estado de cuenta ===== */}
      {paso === "detalle" && selectedPersona && selectedLibranza && (
        <>
          <div className="flex items-center gap-3 mb-6">
            <button onClick={volver} className="w-8 h-8 border border-cream-300 flex items-center justify-center hover:bg-cream-100">
              <ChevronLeft size={16} className="text-ink-500" />
            </button>
            <div className="w-8 h-8 bg-terracotta-600 text-cream-50 flex items-center justify-center font-mono text-sm font-bold">
              <FileText size={16} />
            </div>
            <div className="text-[11px] uppercase tracking-[0.18em] text-terracotta-600 font-semibold">Estado de cuenta</div>
          </div>

          {loadingEC ? <div className="h-64 skeleton" /> : estadoCuenta && (
            <>
              {/* Encabezado */}
              <Card className="p-7 mb-6">
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <div className="text-[10px] uppercase tracking-[0.14em] text-ink-400 font-semibold mb-1">Empleado</div>
                    <div className="font-display text-2xl text-ink-900">{selectedPersona.nombres} {selectedPersona.apellidos}</div>
                    <div className="text-sm text-ink-500 font-mono">{selectedPersona.tipo_documento} {selectedPersona.cedula}</div>
                  </div>
                  <div className="text-right">
                    <div className="text-[10px] uppercase tracking-[0.14em] text-ink-400 font-semibold mb-1">Operadora</div>
                    <div className="font-display text-xl text-ink-900">{selectedLibranza.operadora_nombre}</div>
                    <div className="text-sm text-ink-500 font-mono">Nro. {selectedLibranza.numero_operadora}</div>
                  </div>
                </div>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
                  <div><span className="text-ink-400">Tipo cuota:</span> <span className="font-medium">{selectedLibranza.tipo_cuota}</span></div>
                  <div><span className="text-ink-400">Periodicidad:</span> <span className="font-medium">{selectedLibranza.periodicidad}</span></div>
                  <div><span className="text-ink-400">Primera cuota:</span> <span className="font-medium">{fmtDate(selectedLibranza.fecha_primera_cuota)}</span></div>
                  <div><span className="text-ink-400">Estado:</span> <Badge tone={selectedLibranza.estado === "ACTIVA" ? "info" : selectedLibranza.estado === "CUMPLIDA" ? "success" : "warn"}>{selectedLibranza.estado}</Badge></div>
                </div>
              </Card>

              {/* KPIs */}
              <div className="grid grid-cols-2 md:grid-cols-4 gap-px bg-cream-300 border border-cream-300 mb-6">
                <div className="bg-cream-50 p-5">
                  <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-1">Valor total</div>
                  <div className="font-display text-2xl text-ink-900 num">{fmtCOP(estadoCuenta.valor_total)}</div>
                  <div className="text-[10px] text-ink-400 font-mono mt-1">{estadoCuenta.cuotas_totales} cuotas x {fmtCOP(selectedLibranza.valor_cuota)}</div>
                </div>
                <div className="bg-cream-50 p-5">
                  <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-1">Total pagado</div>
                  <div className="font-display text-2xl text-jade-600 num">{fmtCOP(estadoCuenta.total_pagado)}</div>
                  <div className="text-[10px] text-ink-400 font-mono mt-1">{estadoCuenta.cuotas_pagadas} cuotas pagadas</div>
                </div>
                <div className="bg-cream-50 p-5">
                  <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-1">Saldo pendiente</div>
                  <div className="font-display text-2xl text-terracotta-600 num">{fmtCOP(estadoCuenta.saldo_pendiente)}</div>
                  <div className="text-[10px] text-ink-400 font-mono mt-1">{estadoCuenta.cuotas_pendientes} cuotas restantes</div>
                </div>
                <div className="bg-cream-50 p-5">
                  <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-1">Avance</div>
                  <div className="font-display text-2xl text-ink-900">{estadoCuenta.porcentaje_avance}%</div>
                  <div className="mt-2 h-2 bg-cream-200 overflow-hidden">
                    <div className="h-full bg-jade-500 transition-all" style={{ width: `${estadoCuenta.porcentaje_avance}%` }} />
                  </div>
                </div>
              </div>

              {/* Tabla de cuotas */}
              <Card className="overflow-hidden">
                <div className="px-5 py-3 bg-cream-100 rule-bottom flex items-center justify-between">
                  <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold">Cronograma de cuotas</div>
                  <div className="text-[11px] text-ink-400 font-mono">
                    {estadoCuenta.cuotas_pagadas} pagadas · {estadoCuenta.cuotas_pendientes} pendientes
                  </div>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead className="bg-cream-100 rule-bottom">
                      <tr className="text-left text-[10px] uppercase tracking-[0.14em] text-ink-500">
                        <th className="px-5 py-3 font-semibold w-16">#</th>
                        <th className="px-5 py-3 font-semibold">Fecha estimada</th>
                        <th className="px-5 py-3 font-semibold text-right">Valor</th>
                        <th className="px-5 py-3 font-semibold text-right">Acumulado</th>
                        <th className="px-5 py-3 font-semibold text-center">Estado</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-cream-200">
                      {estadoCuenta.cuotas.map((c) => {
                        const acumulado = c.numero * c.valor;
                        return (
                          <tr key={c.numero} className={c.estado === "PAGADA" ? "bg-jade-50/30" : ""}>
                            <td className="px-5 py-2.5 text-sm font-mono text-ink-500">{c.numero}</td>
                            <td className="px-5 py-2.5 text-sm text-ink-700">{fmtDate(c.fecha_estimada)}</td>
                            <td className="px-5 py-2.5 text-sm font-mono text-ink-900 text-right num">{fmtCOP(c.valor)}</td>
                            <td className="px-5 py-2.5 text-sm font-mono text-ink-500 text-right num">{fmtCOP(acumulado)}</td>
                            <td className="px-5 py-2.5 text-center">
                              {c.estado === "PAGADA" ? (
                                <span className="inline-flex items-center gap-1 text-[10px] text-jade-600 font-semibold">
                                  <CheckCircle size={12} /> Pagada
                                </span>
                              ) : (
                                <span className="inline-flex items-center gap-1 text-[10px] text-ink-400 font-semibold">
                                  <Clock size={12} /> Pendiente
                                </span>
                              )}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                    <tfoot>
                      <tr className="bg-cream-100 rule-top">
                        <td colSpan={2} className="px-5 py-3 text-sm text-ink-500 font-mono">{estadoCuenta.cuotas_totales} cuotas</td>
                        <td className="px-5 py-3 text-right font-mono text-sm font-semibold text-ink-900 num">{fmtCOP(estadoCuenta.valor_total)}</td>
                        <td className="px-5 py-3" />
                        <td className="px-5 py-3 text-center">
                          <Badge tone="success">{estadoCuenta.cuotas_pagadas} pagadas</Badge>
                        </td>
                      </tr>
                    </tfoot>
                  </table>
                </div>
              </Card>
            </>
          )}
        </>
      )}
    </AppShell>
  );
}
