"use client";

import { Fragment, useEffect, useMemo, useState } from "react";
import { Search, X, Palmtree, ChevronDown, ChevronUp, AlertTriangle } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Card, EmptyState, SectionHeader } from "@/components/ui";
import { api, ApiError, fmtDate } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Solicitud {
  id: string; vinculacion_id: string; fecha_inicio: string; fecha_fin: string;
  fecha_pago: string; dias_habiles: number; estado: string;
}

interface EmpleadoVacaciones {
  vinculacion_id: string; documento: string; nombres: string; apellidos: string;
  fecha_ingreso: string | null; dias_causados: number; dias_disfrutados: number;
  dias_pendientes: number; dias_anticipados: number; saldo_actual: number;
  solicitudes: Solicitud[];
}

export default function LibroVacacionesPage() {
  const { ready, user } = useAuth();
  const [data, setData] = useState<EmpleadoVacaciones[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busqueda, setBusqueda] = useState("");
  const [expandido, setExpandido] = useState<string | null>(null);

  useEffect(() => {
    if (!ready || !user) return;
    (async () => {
      try {
        const r = await api<EmpleadoVacaciones[]>("/api/v1/vacaciones/libro");
        setData(r);
      } catch (e) { setError(e instanceof ApiError ? e.message : "Error cargando libro"); }
      finally { setLoading(false); }
    })();
  }, [ready, user]);

  const filtered = useMemo(() => {
    if (!busqueda.trim()) return data;
    const q = busqueda.toLowerCase();
    return data.filter((e) =>
      e.documento.includes(q) ||
      e.nombres.toLowerCase().includes(q) ||
      e.apellidos.toLowerCase().includes(q)
    );
  }, [data, busqueda]);

  // Totales
  const totales = useMemo(() => ({
    causados: filtered.reduce((a, e) => a + Number(e.dias_causados), 0),
    disfrutados: filtered.reduce((a, e) => a + Number(e.dias_disfrutados), 0),
    pendientes: filtered.reduce((a, e) => a + Number(e.dias_pendientes), 0),
    anticipados: filtered.reduce((a, e) => a + Number(e.dias_anticipados), 0),
  }), [filtered]);

  if (!ready || !user) return null;

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Vacaciones"
        title={<>Libro de<br /><span className="italic text-terracotta-600">vacaciones</span></>}
        description="Control consolidado de dias causados, disfrutados, pendientes y anticipados por empleado."
      />
      {error && <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">{error}</div>}

      {/* KPIs */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-px bg-cream-300 border border-cream-300 mb-6">
        <div className="bg-cream-50 p-5">
          <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-1">Total causados</div>
          <div className="font-display text-2xl text-ink-900 num">{totales.causados.toFixed(1)}</div>
          <div className="text-[10px] text-ink-400 mt-0.5">dias</div>
        </div>
        <div className="bg-cream-50 p-5">
          <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-1">Total disfrutados</div>
          <div className="font-display text-2xl text-jade-600 num">{totales.disfrutados}</div>
          <div className="text-[10px] text-ink-400 mt-0.5">dias</div>
        </div>
        <div className="bg-cream-50 p-5">
          <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-1">Total pendientes</div>
          <div className="font-display text-2xl text-terracotta-600 num">{totales.pendientes.toFixed(1)}</div>
          <div className="text-[10px] text-ink-400 mt-0.5">dias</div>
        </div>
        <div className="bg-cream-50 p-5">
          <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-1">Total anticipados</div>
          <div className="font-display text-2xl text-amber-600 num">{totales.anticipados.toFixed(1)}</div>
          <div className="text-[10px] text-ink-400 mt-0.5">dias</div>
        </div>
      </div>

      {/* Buscador */}
      <div className="relative mb-5 max-w-lg">
        <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-400" />
        <input type="text" value={busqueda} onChange={(e) => setBusqueda(e.target.value)}
          placeholder="Buscar por cedula o nombre..."
          className="w-full bg-cream-50 border border-cream-300 pl-10 pr-10 py-2.5 text-ink-900 placeholder-ink-400 outline-none focus:border-ink-900 text-sm" />
        {busqueda && <button onClick={() => setBusqueda("")} className="absolute right-3 top-1/2 -translate-y-1/2 text-ink-400"><X size={14} /></button>}
      </div>

      {loading ? <div className="h-64 skeleton" /> : filtered.length === 0 ? (
        <EmptyState title="Sin datos" description="No se encontraron empleados activos." />
      ) : (
        <Card className="overflow-hidden">
          <div className="px-5 py-3 bg-cream-100 rule-bottom flex items-center justify-between">
            <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold">
              Libro de vacaciones
            </div>
            <div className="text-[11px] text-ink-400 font-mono">
              {filtered.length} empleados
            </div>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-cream-100 rule-bottom">
                <tr className="text-left text-[10px] uppercase tracking-[0.14em] text-ink-500">
                  <th className="px-5 py-3 font-semibold">Empleado</th>
                  <th className="px-5 py-3 font-semibold">Ingreso</th>
                  <th className="px-5 py-3 font-semibold text-right">Causados</th>
                  <th className="px-5 py-3 font-semibold text-right">Disfrutados</th>
                  <th className="px-5 py-3 font-semibold text-right">Pendientes</th>
                  <th className="px-5 py-3 font-semibold text-right">Anticipados</th>
                  <th className="px-5 py-3 font-semibold text-right">Saldo</th>
                  <th className="px-5 py-3 w-10"></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-cream-200">
                {filtered.map((emp) => (
                  <Fragment key={emp.vinculacion_id}>
                    <tr className="hover:bg-cream-100/50 transition-colors">
                      <td className="px-5 py-3">
                        <div className="text-sm text-ink-900 font-medium">{emp.nombres} {emp.apellidos}</div>
                        <div className="text-[10px] text-ink-400 font-mono">CC {emp.documento}</div>
                      </td>
                      <td className="px-5 py-3 text-sm text-ink-700">
                        {emp.fecha_ingreso ? fmtDate(emp.fecha_ingreso) : "—"}
                      </td>
                      <td className="px-5 py-3 text-right font-mono text-sm text-ink-900 num">{emp.dias_causados}</td>
                      <td className="px-5 py-3 text-right font-mono text-sm text-jade-600 num">{emp.dias_disfrutados}</td>
                      <td className="px-5 py-3 text-right font-mono text-sm text-terracotta-600 num">{emp.dias_pendientes}</td>
                      <td className="px-5 py-3 text-right font-mono text-sm num">
                        {emp.dias_anticipados > 0 ? (
                          <span className="text-amber-600 flex items-center justify-end gap-1">
                            <AlertTriangle size={12} /> {emp.dias_anticipados}
                          </span>
                        ) : <span className="text-ink-400">0</span>}
                      </td>
                      <td className="px-5 py-3 text-right font-mono text-sm font-semibold text-ink-900 num">{emp.saldo_actual}</td>
                      <td className="px-5 py-3 text-right">
                        {emp.solicitudes.length > 0 && (
                          <button onClick={() => setExpandido(expandido === emp.vinculacion_id ? null : emp.vinculacion_id)}
                            className="text-ink-400 hover:text-ink-900">
                            {expandido === emp.vinculacion_id ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                          </button>
                        )}
                      </td>
                    </tr>
                    {expandido === emp.vinculacion_id && emp.solicitudes.length > 0 && (
                      <tr>
                        <td colSpan={8} className="px-5 py-4 bg-cream-100">
                          <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-3">
                            Historial de solicitudes
                          </div>
                          <div className="space-y-2">
                            {emp.solicitudes.map((s) => (
                              <div key={s.id} className="flex items-center justify-between p-3 bg-cream-50 border border-cream-300">
                                <div className="flex items-center gap-3">
                                  <Palmtree size={14} className="text-jade-500" />
                                  <div>
                                    <div className="text-sm text-ink-900">
                                      {fmtDate(s.fecha_inicio)} → {fmtDate(s.fecha_fin)}
                                    </div>
                                    <div className="text-[10px] text-ink-400 font-mono">
                                      Pago: {fmtDate(s.fecha_pago)}
                                    </div>
                                  </div>
                                </div>
                                <div className="flex items-center gap-3">
                                  <span className="font-mono text-sm text-ink-900 font-semibold">{s.dias_habiles} dias</span>
                                  <Badge tone={s.estado === "DISFRUTADA" ? "success" : s.estado === "APROBADA" ? "info" : "warn"}>
                                    {s.estado}
                                  </Badge>
                                </div>
                              </div>
                            ))}
                          </div>
                        </td>
                      </tr>
                    )}
                  </Fragment>
                ))}
              </tbody>
              <tfoot>
                <tr className="bg-cream-100 rule-top text-sm font-mono">
                  <td colSpan={2} className="px-5 py-3 text-ink-500">{filtered.length} empleados</td>
                  <td className="px-5 py-3 text-right text-ink-900 font-semibold num">{totales.causados.toFixed(1)}</td>
                  <td className="px-5 py-3 text-right text-jade-600 font-semibold num">{totales.disfrutados}</td>
                  <td className="px-5 py-3 text-right text-terracotta-600 font-semibold num">{totales.pendientes.toFixed(1)}</td>
                  <td className="px-5 py-3 text-right text-amber-600 font-semibold num">{totales.anticipados.toFixed(1)}</td>
                  <td className="px-5 py-3" />
                  <td className="px-5 py-3" />
                </tr>
              </tfoot>
            </table>
          </div>
        </Card>
      )}
    </AppShell>
  );
}
