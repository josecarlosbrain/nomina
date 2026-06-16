"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  Search,
  X,
  FileText,
  Printer,
  ChevronLeft,
  ChevronRight,
  Users,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import {
  Badge,
  Button,
  Card,
  EmptyState,
  Select,
  SectionHeader,
} from "@/components/ui";
import { api, ApiError, fmtCOP, fmtDate } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface TipoNomina {
  id: string;
  codigo: string;
  nombre: string;
  periodicidad: string;
}
interface Periodo {
  id: string;
  tipo_nomina_id: string;
  tipo: string;
  fecha_inicio: string;
  fecha_fin: string;
  estado: string;
}
interface ComprobanteResumen {
  vinculacion_id: string;
  cedula: string;
  nombres: string;
  apellidos: string;
  cargo: string;
  salario_base: number;
  total_devengos: number;
  total_deducciones: number;
  neto: number;
}
interface ConceptoLine {
  code: string;
  valor: number;
  cantidad: number;
}
interface ComprobanteDetalle {
  comprobante_numero: number;
  periodo: { id: string; fecha_inicio: string; fecha_fin: string };
  empleado: {
    vinculacion_id: string;
    cedula: string;
    tipo_documento: string;
    nombres: string;
    apellidos: string;
    cargo: string;
    salario_base: number;
  };
  ingresos: ConceptoLine[];
  deducciones: ConceptoLine[];
  total_ingresos: number;
  total_deducciones: number;
  neto_a_pagar: number;
}

const CONCEPT_LABELS: Record<string, string> = {
  SUELDO: "Sueldo",
  AUX_TRANSPORTE: "Auxilio de transporte",
  HORA_EXTRA_DIURNA: "Horas extras diurnas",
  HORA_EXTRA_NOCTURNA: "Horas extras nocturnas",
  HORA_EXTRA_DOM_DIURNA: "H.E. dominical diurna",
  HORA_EXTRA_DOM_NOCTURNA: "H.E. dominical nocturna",
  PRIMA_SERVICIOS: "Prima de servicios",
  BONIFICACION: "Bonificación",
  COMISION: "Comisión",
  APORTE_SALUD_EMP: "Fondo de salud",
  APORTE_PENSION_EMP: "Fondo de pensión",
  FONDO_SOLIDARIDAD: "Fondo de solidaridad pensional",
  RETEFUENTE: "Retención en la fuente",
  LIBRANZA: "Libranza",
  EMBARGO: "Embargo",
  SINDICATO: "Cuota sindicato",
  AFC: "Ahorro AFC",
  FVP: "Fondo voluntario pensión",
};

export default function ComprobantesPage() {
  const { ready, user } = useAuth();
  const [periodos, setPeriodos] = useState<Periodo[]>([]);
  const [tipos, setTipos] = useState<TipoNomina[]>([]);
  const [selectedPeriodo, setSelectedPeriodo] = useState<string>("");
  const [comprobantes, setComprobantes] = useState<ComprobanteResumen[]>([]);
  const [detalle, setDetalle] = useState<ComprobanteDetalle | null>(null);
  const [loading, setLoading] = useState(false);
  const [loadingDetalle, setLoadingDetalle] = useState(false);
  const [busqueda, setBusqueda] = useState("");
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const [ps, ts] = await Promise.all([
        api<Periodo[]>("/api/v1/periodos?estado=APROBADO,CERRADO"),
        api<TipoNomina[]>("/api/v1/config/tipos-nomina"),
      ]);
      setPeriodos(ps);
      setTipos(ts);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando datos");
    }
  }, []);

  useEffect(() => {
    if (ready && user) load();
  }, [ready, user, load]);

  const loadComprobantes = useCallback(async (periodoId: string) => {
    if (!periodoId) return;
    setLoading(true);
    setError(null);
    setDetalle(null);
    try {
      const res = await api<ComprobanteResumen[]>(
        `/api/v1/periodos/${periodoId}/comprobantes`
      );
      setComprobantes(res);
    } catch (e) {
      setError(
        e instanceof ApiError ? e.message : "Error cargando comprobantes"
      );
      setComprobantes([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (selectedPeriodo) loadComprobantes(selectedPeriodo);
  }, [selectedPeriodo, loadComprobantes]);

  const verComprobante = async (vincId: string) => {
    setLoadingDetalle(true);
    try {
      const res = await api<ComprobanteDetalle>(
        `/api/v1/periodos/${selectedPeriodo}/comprobante/${vincId}`
      );
      setDetalle(res);
    } catch (e) {
      setError(
        e instanceof ApiError ? e.message : "Error cargando comprobante"
      );
    } finally {
      setLoadingDetalle(false);
    }
  };

  const tipoMap = useMemo(() => {
    const m: Record<string, TipoNomina> = {};
    for (const t of tipos) m[t.id] = t;
    return m;
  }, [tipos]);

  const filtered = useMemo(() => {
    if (!busqueda.trim()) return comprobantes;
    const q = busqueda.toLowerCase();
    return comprobantes.filter(
      (c) =>
        c.cedula.includes(q) ||
        c.nombres.toLowerCase().includes(q) ||
        c.apellidos.toLowerCase().includes(q)
    );
  }, [comprobantes, busqueda]);

  if (!ready || !user) return null;

  return (
    <AppShell>
      {detalle ? (
        <ComprobanteView
          data={detalle}
          onBack={() => setDetalle(null)}
          // navigation
          comprobantes={filtered}
          onNavigate={verComprobante}
        />
      ) : (
        <>
          <SectionHeader
            eyebrow="Cierre"
            title="Comprobantes de nómina"
            description="Comprobantes de pago por empleado. Solo disponibles para nóminas aprobadas o cerradas."
          />

          {error && (
            <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
              {error}
            </div>
          )}

          {/* Selector de período */}
          <div className="mb-8">
            <Select
              label="Período de nómina"
              value={selectedPeriodo}
              onChange={(e) => setSelectedPeriodo(e.target.value)}
              options={[
                { value: "", label: "— Seleccionar período —" },
                ...periodos.map((p) => ({
                  value: p.id,
                  label: `${fmtDate(p.fecha_inicio)} → ${fmtDate(p.fecha_fin)} · ${tipoMap[p.tipo_nomina_id]?.nombre ?? p.tipo} · ${p.estado}`,
                })),
              ]}
            />
          </div>

          {selectedPeriodo && (
            <>
              {/* Búsqueda */}
              {comprobantes.length > 0 && (
                <div className="flex items-center gap-4 mb-6">
                  <div className="relative flex-1 max-w-md">
                    <Search
                      size={16}
                      className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-400"
                    />
                    <input
                      type="text"
                      value={busqueda}
                      onChange={(e) => setBusqueda(e.target.value)}
                      placeholder="Buscar por cédula o nombre…"
                      className="w-full bg-cream-50 border border-cream-300 pl-10 pr-10 py-2.5 text-ink-900 placeholder-ink-400 outline-none focus:border-ink-900 text-sm"
                    />
                    {busqueda && (
                      <button
                        onClick={() => setBusqueda("")}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-ink-400"
                      >
                        <X size={14} />
                      </button>
                    )}
                  </div>
                  <div className="flex items-center gap-2 text-[11px] text-ink-400 font-mono">
                    <Users size={14} />
                    {filtered.length} empleados
                  </div>
                </div>
              )}

              {loading ? (
                <div className="space-y-3">
                  {[1, 2, 3].map((i) => (
                    <div key={i} className="skeleton h-14 rounded" />
                  ))}
                </div>
              ) : comprobantes.length === 0 ? (
                <EmptyState
                  title="Sin comprobantes"
                  description="Este período no tiene liquidaciones aprobadas."
                />
              ) : (
                <Card className="overflow-hidden">
                  <table className="w-full">
                    <thead className="bg-cream-100 rule-bottom">
                      <tr className="text-left text-[10px] uppercase tracking-[0.14em] text-ink-500">
                        <th className="px-5 py-3 font-semibold">Empleado</th>
                        <th className="px-5 py-3 font-semibold">Cargo</th>
                        <th className="px-5 py-3 font-semibold text-right">
                          Salario
                        </th>
                        <th className="px-5 py-3 font-semibold text-right">
                          Devengos
                        </th>
                        <th className="px-5 py-3 font-semibold text-right">
                          Deducciones
                        </th>
                        <th className="px-5 py-3 font-semibold text-right">
                          Neto
                        </th>
                        <th className="px-5 py-3"></th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-cream-300">
                      {filtered.map((c) => (
                        <tr
                          key={c.vinculacion_id}
                          className="hover:bg-cream-100/50 transition-colors"
                        >
                          <td className="px-5 py-3">
                            <div className="text-sm text-ink-900 font-medium">
                              {c.apellidos}, {c.nombres}
                            </div>
                            <div className="text-[10px] text-ink-400 font-mono">
                              CC {c.cedula}
                            </div>
                          </td>
                          <td className="px-5 py-3 text-xs text-ink-500">
                            {c.cargo}
                          </td>
                          <td className="px-5 py-3 text-right font-mono text-sm text-ink-700 num">
                            {fmtCOP(c.salario_base)}
                          </td>
                          <td className="px-5 py-3 text-right font-mono text-sm text-jade-600 num">
                            {fmtCOP(c.total_devengos)}
                          </td>
                          <td className="px-5 py-3 text-right font-mono text-sm text-terracotta-600 num">
                            {fmtCOP(c.total_deducciones)}
                          </td>
                          <td className="px-5 py-3 text-right font-mono text-sm font-semibold text-ink-900 num">
                            {fmtCOP(c.neto)}
                          </td>
                          <td className="px-5 py-3 text-right">
                            <Button
                              size="sm"
                              variant="ghost"
                              onClick={() => verComprobante(c.vinculacion_id)}
                              loading={loadingDetalle}
                            >
                              <FileText size={14} /> Ver
                            </Button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  <div className="px-5 py-3 bg-cream-100 rule-top flex justify-between text-sm font-mono">
                    <span className="text-ink-500">
                      {filtered.length} comprobantes
                    </span>
                    <div className="flex gap-8">
                      <span className="text-jade-600 num">
                        {fmtCOP(
                          filtered.reduce((a, c) => a + c.total_devengos, 0)
                        )}
                      </span>
                      <span className="text-terracotta-600 num">
                        {fmtCOP(
                          filtered.reduce(
                            (a, c) => a + c.total_deducciones,
                            0
                          )
                        )}
                      </span>
                      <span className="text-ink-900 font-semibold num">
                        {fmtCOP(filtered.reduce((a, c) => a + c.neto, 0))}
                      </span>
                    </div>
                  </div>
                </Card>
              )}
            </>
          )}
        </>
      )}
    </AppShell>
  );
}

/* ========== Comprobante View (matches PDF layout) ========== */

function ComprobanteView({
  data,
  onBack,
  comprobantes,
  onNavigate,
}: {
  data: ComprobanteDetalle;
  onBack: () => void;
  comprobantes: ComprobanteResumen[];
  onNavigate: (vincId: string) => void;
}) {
  const printRef = useRef<HTMLDivElement>(null);
  const currentIdx = comprobantes.findIndex(
    (c) => c.vinculacion_id === data.empleado.vinculacion_id
  );

  const handlePrint = () => {
    if (!printRef.current) return;
    const win = window.open("", "_blank");
    if (!win) return;
    win.document.write(`
      <html><head><title>Comprobante de Nómina - ${data.empleado.nombres} ${data.empleado.apellidos}</title>
      <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Helvetica Neue', Arial, sans-serif; font-size: 12px; color: #1A1410; padding: 40px; }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 8px 12px; text-align: left; }
        .header { text-align: center; font-size: 18px; font-weight: 600; margin-bottom: 30px; border-bottom: 2px solid #1A1410; padding-bottom: 15px; }
        .info-grid { display: flex; justify-content: space-between; margin-bottom: 25px; }
        .info-block { text-align: right; }
        .info-block div { margin-bottom: 3px; }
        .info-label { color: #6B5A4D; }
        .info-value { font-weight: 600; }
        .section-header { background: #f5f0e8; font-weight: 700; text-transform: uppercase; font-size: 10px; letter-spacing: 0.1em; }
        .concept-table { border: 1px solid #d9cfc0; margin-bottom: 20px; }
        .concept-table th { background: #f5f0e8; border-bottom: 1px solid #d9cfc0; font-size: 10px; text-transform: uppercase; letter-spacing: 0.05em; }
        .concept-table td { border-bottom: 1px solid #ebe3d2; }
        .text-right { text-align: right; }
        .total-row { font-weight: 700; background: #f5f0e8; }
        .neto-row { font-weight: 700; font-size: 16px; background: #1A1410; color: white; }
        .footer { margin-top: 30px; font-size: 10px; color: #8C7B6D; text-align: center; }
        @media print { body { padding: 20px; } }
      </style></head><body>
      ${printRef.current.innerHTML}
      </body></html>
    `);
    win.document.close();
    win.print();
  };

  const e = data.empleado;
  const p = data.periodo;
  const maxRows = Math.max(data.ingresos.length, data.deducciones.length);

  return (
    <div>
      {/* Toolbar */}
      <div className="flex items-center justify-between mb-6">
        <button
          onClick={onBack}
          className="flex items-center gap-2 text-sm text-ink-500 hover:text-ink-900 transition-colors"
        >
          <ChevronLeft size={16} /> Volver a listado
        </button>
        <div className="flex items-center gap-3">
          {currentIdx > 0 && (
            <Button
              size="sm"
              variant="ghost"
              onClick={() =>
                onNavigate(comprobantes[currentIdx - 1].vinculacion_id)
              }
            >
              <ChevronLeft size={14} /> Anterior
            </Button>
          )}
          <span className="text-[11px] text-ink-400 font-mono">
            {currentIdx + 1} / {comprobantes.length}
          </span>
          {currentIdx < comprobantes.length - 1 && (
            <Button
              size="sm"
              variant="ghost"
              onClick={() =>
                onNavigate(comprobantes[currentIdx + 1].vinculacion_id)
              }
            >
              Siguiente <ChevronRight size={14} />
            </Button>
          )}
          <Button size="sm" variant="secondary" onClick={handlePrint}>
            <Printer size={14} /> Imprimir
          </Button>
        </div>
      </div>

      {/* Comprobante */}
      <Card className="max-w-4xl mx-auto">
        <div ref={printRef} className="p-10">
          {/* Header */}
          <div className="text-center rule-bottom pb-5 mb-6">
            <h1 className="font-display text-2xl text-ink-900 tracking-tightest">
              Comprobante de Nómina
            </h1>
          </div>

          {/* Info */}
          <div className="flex justify-between mb-8">
            <div>
              <div className="font-display text-lg text-ink-900 tracking-tight">
                I&T Barranquilla
              </div>
              <div className="text-[11px] text-ink-400 mt-1">
                Sistema de liquidación de nómina
              </div>
            </div>
            <div className="text-right text-sm">
              <div className="text-ink-500">
                Periodo de Pago:{" "}
                <span className="text-ink-900 font-semibold">
                  {p.fecha_inicio} - {p.fecha_fin}
                </span>
              </div>
              <div className="text-ink-500">
                Comprobante Número:
                <span className="text-ink-900 font-semibold">
                  {data.comprobante_numero}
                </span>
              </div>
              <div className="mt-3 text-ink-500">
                Nombre:{" "}
                <span className="text-ink-900 font-semibold uppercase">
                  {e.nombres} {e.apellidos}
                </span>
              </div>
              <div className="text-ink-500">
                Identificación:{" "}
                <span className="text-ink-900 font-semibold">
                  {e.tipo_documento} {e.cedula}
                </span>
              </div>
              <div className="text-ink-500">
                Cargo:{" "}
                <span className="text-ink-900 font-semibold uppercase">
                  {e.cargo}
                </span>
              </div>
              <div className="text-ink-500">
                Salario básico:{" "}
                <span className="text-ink-900 font-semibold">
                  {fmtCOP(e.salario_base)}
                </span>
              </div>
            </div>
          </div>

          {/* Neto a pagar highlight */}
          <div className="flex items-center justify-between bg-ink-900 text-cream-50 px-6 py-4 mb-8">
            <span className="text-sm uppercase tracking-[0.14em] font-semibold">
              Neto a pagar
            </span>
            <span className="font-display text-3xl tracking-tightest num">
              {fmtCOP(data.neto_a_pagar)}
            </span>
          </div>

          {/* Ingresos y Deducciones side by side */}
          <div className="border border-cream-300">
            <table className="w-full">
              <thead>
                <tr className="bg-cream-200">
                  <th
                    colSpan={3}
                    className="px-4 py-2.5 text-left text-[10px] uppercase tracking-[0.18em] font-bold text-ink-700 border-r border-cream-300"
                  >
                    Ingresos
                  </th>
                  <th
                    colSpan={3}
                    className="px-4 py-2.5 text-left text-[10px] uppercase tracking-[0.18em] font-bold text-ink-700"
                  >
                    Deducciones
                  </th>
                </tr>
                <tr className="bg-cream-100 text-[10px] uppercase tracking-[0.12em] text-ink-500">
                  <th className="px-4 py-2 text-left font-semibold">
                    Concepto
                  </th>
                  <th className="px-4 py-2 text-right font-semibold">Cant.</th>
                  <th className="px-4 py-2 text-right font-semibold border-r border-cream-300">
                    Valor
                  </th>
                  <th className="px-4 py-2 text-left font-semibold">
                    Concepto
                  </th>
                  <th className="px-4 py-2 text-right font-semibold">Cant.</th>
                  <th className="px-4 py-2 text-right font-semibold">Valor</th>
                </tr>
              </thead>
              <tbody>
                {Array.from({ length: maxRows }).map((_, i) => {
                  const ing = data.ingresos[i];
                  const ded = data.deducciones[i];
                  return (
                    <tr
                      key={i}
                      className="border-t border-cream-200 text-sm"
                    >
                      <td className="px-4 py-2 text-ink-700">
                        {ing
                          ? CONCEPT_LABELS[ing.code] || ing.code
                          : ""}
                      </td>
                      <td className="px-4 py-2 text-right text-ink-500 font-mono text-xs">
                        {ing ? (ing.cantidad > 0 ? ing.cantidad.toFixed(2) : "") : ""}
                      </td>
                      <td className="px-4 py-2 text-right font-mono text-ink-900 num border-r border-cream-300">
                        {ing ? fmtCOP(ing.valor) : ""}
                      </td>
                      <td className="px-4 py-2 text-ink-700">
                        {ded
                          ? CONCEPT_LABELS[ded.code] || ded.code
                          : ""}
                      </td>
                      <td className="px-4 py-2 text-right text-ink-500 font-mono text-xs">
                        {ded ? (ded.cantidad > 0 ? ded.cantidad.toFixed(2) : "") : ""}
                      </td>
                      <td className="px-4 py-2 text-right font-mono text-ink-900 num">
                        {ded ? fmtCOP(ded.valor) : ""}
                      </td>
                    </tr>
                  );
                })}
                {/* Totals row */}
                <tr className="border-t-2 border-ink-900 bg-cream-100 font-semibold text-sm">
                  <td colSpan={2} className="px-4 py-3 text-right text-ink-700">
                    Total Ingresos
                  </td>
                  <td className="px-4 py-3 text-right font-mono text-jade-600 num border-r border-cream-300">
                    {fmtCOP(data.total_ingresos)}
                  </td>
                  <td colSpan={2} className="px-4 py-3 text-right text-ink-700">
                    Total Deducciones
                  </td>
                  <td className="px-4 py-3 text-right font-mono text-terracotta-600 num">
                    {fmtCOP(data.total_deducciones)}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          {/* Neto final */}
          <div className="mt-4 flex justify-end">
            <div className="border-2 border-ink-900 px-6 py-3 flex items-center gap-6">
              <span className="text-sm font-bold uppercase tracking-[0.1em] text-ink-700">
                Neto a pagar
              </span>
              <span className="font-display text-2xl text-ink-900 num tracking-tightest">
                {fmtCOP(data.neto_a_pagar)}
              </span>
            </div>
          </div>

          {/* Footer */}
          <div className="mt-10 pt-4 rule-top text-[10px] text-ink-400 text-center">
            Este comprobante de nómina fue generado por el Sistema Nómina I&T.
            Documento informativo — no constituye título valor.
          </div>
        </div>
      </Card>
    </div>
  );
}
