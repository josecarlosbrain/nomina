"use client";

import { useCallback, useEffect, useState } from "react";
import {
  BookOpen,
  Download,
  ShieldCheck,
  Banknote,
  HeartPulse,
  PiggyBank,
} from "lucide-react";
import { ModulePage, StatGrid } from "@/components/module-page";
import { Button, Card, Select, EmptyState, Badge } from "@/components/ui";
import { api, API_BASE, ApiError, fmtCOP } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

/* ------------------------------------------------------------------ */
/* Types                                                               */
/* ------------------------------------------------------------------ */

interface Periodo {
  id: string;
  tipo_nomina_id: string;
  tipo: string;
  fecha_inicio: string;
  fecha_fin: string;
  estado: string;
}

interface LineaAsiento {
  cuenta: string;
  centro_costo: string;
  concepto: string;
  debito: number;
  credito: number;
}

interface AsientoResult {
  tipo: string;
  total_debitos: number;
  total_creditos: number;
  cuadrado: boolean;
  lineas: LineaAsiento[];
}

type TipoAsiento = "nomina" | "seguridad-social" | "parafiscales" | "provisiones";

const ASIENTOS: {
  key: TipoAsiento;
  label: string;
  icon: typeof BookOpen;
  description: string;
}[] = [
  {
    key: "nomina",
    label: "Asiento Nomina",
    icon: Banknote,
    description: "Devengos, deducciones y neto a pagar",
  },
  {
    key: "seguridad-social",
    label: "Asiento SS",
    icon: HeartPulse,
    description: "Salud, pension y ARL empleador",
  },
  {
    key: "parafiscales",
    label: "Asiento Parafiscales",
    icon: ShieldCheck,
    description: "SENA, ICBF y caja de compensacion",
  },
  {
    key: "provisiones",
    label: "Asiento Provisiones",
    icon: PiggyBank,
    description: "Cesantias, intereses, prima, vacaciones",
  },
];

/* ------------------------------------------------------------------ */
/* Page                                                                */
/* ------------------------------------------------------------------ */

export default function InterfazContablePage() {
  const { ready, user } = useAuth();

  const [periodos, setPeriodos] = useState<Periodo[]>([]);
  const [selectedPeriodo, setSelectedPeriodo] = useState("");
  const [activeTipo, setActiveTipo] = useState<TipoAsiento | null>(null);
  const [result, setResult] = useState<AsientoResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [loadingPeriodos, setLoadingPeriodos] = useState(true);
  const [error, setError] = useState<string | null>(null);

  /* Load periods */
  const loadPeriodos = useCallback(async () => {
    try {
      const ps = await api<Periodo[]>("/api/v1/periodos");
      setPeriodos(ps);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando periodos");
    } finally {
      setLoadingPeriodos(false);
    }
  }, []);

  useEffect(() => {
    if (ready && user) loadPeriodos();
  }, [ready, user, loadPeriodos]);

  /* Generate journal entry */
  const generarAsiento = async (tipo: TipoAsiento) => {
    if (!selectedPeriodo) return;
    setActiveTipo(tipo);
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const r = await api<AsientoResult>(
        `/api/v1/interfaz-contable/${tipo}`,
        {
          method: "POST",
          json: { periodo_id: selectedPeriodo },
        }
      );
      setResult(r);
    } catch (e) {
      setError(
        e instanceof ApiError ? e.message : "Error generando asiento contable"
      );
    } finally {
      setLoading(false);
    }
  };

  /* CSV download */
  const descargarCSV = () => {
    if (!result) return;

    const header = "Cuenta,Centro Costo,Concepto,Debito,Credito";
    const rows = result.lineas.map(
      (l) =>
        `"${l.cuenta}","${l.centro_costo}","${l.concepto}",${l.debito},${l.credito}`
    );
    const csv = [header, ...rows].join("\n");

    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `asiento_${activeTipo}_${selectedPeriodo.slice(0, 8)}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  /* Format helper for period label */
  const fmtDate = (iso: string) => {
    const [y, m, d] = iso.split("-").map(Number);
    const dt = new Date(y, m - 1, d);
    return new Intl.DateTimeFormat("es-CO", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    }).format(dt);
  };

  if (!ready || !user) return null;

  return (
    <ModulePage
      eyebrow="Cierre"
      title="Interfaz contable"
      description="Genera asientos contables de nomina, seguridad social, parafiscales y provisiones para el periodo seleccionado."
      legalNotes={["NIC 19", "Art. 2649/93 PUC"]}
    >
      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}

      {/* Period selector */}
      <Card className="p-7 mb-8">
        <div className="max-w-md">
          <Select
            label="Periodo de nomina"
            value={selectedPeriodo}
            onChange={(e) => {
              setSelectedPeriodo(e.target.value);
              setResult(null);
              setActiveTipo(null);
            }}
            options={[
              { value: "", label: "-- Seleccionar periodo --" },
              ...periodos.map((p) => ({
                value: p.id,
                label: `${fmtDate(p.fecha_inicio)} → ${fmtDate(p.fecha_fin)} · ${p.estado}`,
              })),
            ]}
          />
        </div>
      </Card>

      {/* Action buttons grid */}
      {selectedPeriodo && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          {ASIENTOS.map((a) => {
            const Icon = a.icon;
            const isActive = activeTipo === a.key && result !== null;
            return (
              <button
                key={a.key}
                onClick={() => generarAsiento(a.key)}
                disabled={loading}
                className={`text-left p-5 border transition-all duration-150 ${
                  isActive
                    ? "bg-ink-900 text-cream-50 border-ink-900"
                    : "bg-cream-50 text-ink-900 border-cream-300 hover:border-ink-900 hover:bg-cream-100"
                } disabled:opacity-50 disabled:cursor-not-allowed`}
              >
                <Icon
                  size={20}
                  strokeWidth={1.75}
                  className={isActive ? "text-terracotta-400" : "text-terracotta-600"}
                />
                <div className="font-display text-lg tracking-tight mt-3">
                  {a.label}
                </div>
                <div
                  className={`text-xs mt-1 ${
                    isActive ? "text-cream-300" : "text-ink-400"
                  }`}
                >
                  {a.description}
                </div>
              </button>
            );
          })}
        </div>
      )}

      {/* Loading state */}
      {loading && (
        <div className="space-y-3 mb-8">
          {[1, 2, 3].map((i) => (
            <div key={i} className="skeleton h-14 rounded" />
          ))}
        </div>
      )}

      {/* Results */}
      {result && !loading && (
        <>
          {/* Stat cards */}
          <StatGrid
            stats={[
              {
                label: "Total debitos",
                value: fmtCOP(result.total_debitos),
              },
              {
                label: "Total creditos",
                value: fmtCOP(result.total_creditos),
              },
              {
                label: "Diferencia",
                value: fmtCOP(
                  Math.abs(result.total_debitos - result.total_creditos)
                ),
                hint: result.cuadrado ? "Cuadrado" : "Descuadrado",
              },
              {
                label: "Estado",
                value: (
                  <Badge tone={result.cuadrado ? "success" : "danger"}>
                    {result.cuadrado ? "Cuadrado" : "Descuadrado"}
                  </Badge>
                ),
                hint: `${result.lineas.length} lineas`,
              },
            ]}
          />

          {/* Journal entry table */}
          {result.lineas.length === 0 ? (
            <EmptyState
              title="Sin lineas"
              description="El asiento contable no genero lineas para este periodo."
            />
          ) : (
            <Card className="overflow-hidden">
              <div className="px-5 py-3 bg-cream-100 rule-bottom flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold">
                    {ASIENTOS.find((a) => a.key === activeTipo)?.label ??
                      "Asiento"}
                  </div>
                  <Badge tone={result.cuadrado ? "success" : "danger"}>
                    {result.cuadrado ? "Cuadrado" : "Descuadrado"}
                  </Badge>
                </div>
                <Button size="sm" variant="secondary" onClick={descargarCSV}>
                  <Download size={14} /> Descargar CSV
                </Button>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead className="bg-cream-100 rule-bottom">
                    <tr className="text-left text-[10px] uppercase tracking-[0.14em] text-ink-500">
                      <th className="px-5 py-3 font-semibold">Cuenta</th>
                      <th className="px-5 py-3 font-semibold">Centro costo</th>
                      <th className="px-5 py-3 font-semibold">Concepto</th>
                      <th className="px-5 py-3 font-semibold text-right">
                        Debito
                      </th>
                      <th className="px-5 py-3 font-semibold text-right">
                        Credito
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-cream-300">
                    {result.lineas.map((l, i) => (
                      <tr
                        key={i}
                        className="hover:bg-cream-100/50 transition-colors"
                      >
                        <td className="px-5 py-3 font-mono text-sm text-ink-900">
                          {l.cuenta}
                        </td>
                        <td className="px-5 py-3 text-sm text-ink-500">
                          {l.centro_costo}
                        </td>
                        <td className="px-5 py-3 text-sm text-ink-700">
                          {l.concepto}
                        </td>
                        <td className="px-5 py-3 text-right font-mono text-sm num">
                          <span
                            className={
                              l.debito > 0
                                ? "text-ink-900"
                                : "text-ink-300"
                            }
                          >
                            {fmtCOP(l.debito)}
                          </span>
                        </td>
                        <td className="px-5 py-3 text-right font-mono text-sm num">
                          <span
                            className={
                              l.credito > 0
                                ? "text-ink-900"
                                : "text-ink-300"
                            }
                          >
                            {fmtCOP(l.credito)}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                  <tfoot>
                    <tr className="bg-cream-100 rule-top text-sm font-mono font-semibold">
                      <td className="px-5 py-3 text-ink-500" colSpan={3}>
                        {result.lineas.length} lineas
                      </td>
                      <td className="px-5 py-3 text-right text-ink-900 num">
                        {fmtCOP(result.total_debitos)}
                      </td>
                      <td className="px-5 py-3 text-right text-ink-900 num">
                        {fmtCOP(result.total_creditos)}
                      </td>
                    </tr>
                  </tfoot>
                </table>
              </div>
            </Card>
          )}
        </>
      )}

      {/* Empty state when no period selected */}
      {!selectedPeriodo && !loadingPeriodos && (
        <EmptyState
          title="Seleccione un periodo"
          description="Escoja un periodo de nomina para generar los asientos contables."
        />
      )}

      {/* Empty state when period selected but no asiento generated */}
      {selectedPeriodo && !result && !loading && (
        <EmptyState
          title="Genere un asiento"
          description="Seleccione uno de los tipos de asiento contable para generar las lineas."
          action={
            <Button onClick={() => generarAsiento("nomina")}>
              <BookOpen size={16} /> Generar asiento nomina
            </Button>
          }
        />
      )}
    </ModulePage>
  );
}
