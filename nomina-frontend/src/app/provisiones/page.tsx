"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { Calculator, Users } from "lucide-react";
import { ModulePage, StatGrid } from "@/components/module-page";
import { Button, Card, Select, EmptyState, Badge } from "@/components/ui";
import { api, ApiError, fmtCOP } from "@/lib/api";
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

interface TotalTipo {
  tipo: string;
  total_causado: number;
  total_saldo: number;
}

interface LineaProvision {
  vinculacion_id: string;
  documento: string;
  nombre: string;
  salario_base: number;
  dias_laborados: number;
  tipo: string;
  base_calculo: number;
  porcentaje: number;
  valor_causado: number;
  saldo_anterior: number;
  pagos_mes: number;
  nuevo_saldo: number;
}

interface ProvisionResumen {
  id: string;
  tenant_id: string;
  periodo_id: string;
  anio: number;
  mes: number;
  fecha_cierre: string;
  total_causado: number;
  totales_por_tipo: TotalTipo[];
  alertas_retirados: string[];
}

interface ProvisionDetalle extends ProvisionResumen {
  lineas: LineaProvision[];
}

/* ------------------------------------------------------------------ */
/* Page                                                                */
/* ------------------------------------------------------------------ */

export default function ProvisionesPage() {
  const { ready, user } = useAuth();

  const [periodos, setPeriodos] = useState<Periodo[]>([]);
  const [selectedPeriodo, setSelectedPeriodo] = useState("");
  const [result, setResult] = useState<ProvisionDetalle | null>(null);
  const [loading, setLoading] = useState(false);
  const [loadingPeriodos, setLoadingPeriodos] = useState(true);
  const [error, setError] = useState<string | null>(null);

  /* Load periods */
  const loadPeriodos = useCallback(async () => {
    try {
      const ps = await api<Periodo[]>("/api/v1/periodos");
      setPeriodos(ps);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando períodos");
    } finally {
      setLoadingPeriodos(false);
    }
  }, []);

  useEffect(() => {
    if (ready && user) loadPeriodos();
  }, [ready, user, loadPeriodos]);

  /* Calculate provisions */
  const calcular = async () => {
    if (!selectedPeriodo) return;
    const p = periodos.find((x) => x.id === selectedPeriodo);
    if (!p) return;
    const fin = new Date(p.fecha_fin);
    const anio = fin.getFullYear();
    const mes = fin.getMonth() + 1;
    const fecha_cierre = p.fecha_fin;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const resumen = await api<ProvisionResumen>("/api/v1/provisiones/calcular", {
        method: "POST",
        json: { periodo_id: selectedPeriodo, anio, mes, fecha_cierre },
      });
      const detalle = await api<ProvisionDetalle>(`/api/v1/provisiones/${resumen.id}`);
      setResult(detalle);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error calculando provisiones");
    } finally {
      setLoading(false);
    }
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

  const tipoVal = useCallback(
    (tipo: string) => result?.totales_por_tipo.find((t) => t.tipo === tipo)?.total_causado ?? 0,
    [result],
  );

  const totalCausado = useMemo(() => result?.total_causado ?? 0, [result]);

  if (!ready || !user) return null;

  return (
    <ModulePage
      eyebrow="Cierre"
      title="Provisiones mensuales"
      description="Cálculo de provisiones de cesantías, intereses, prima y vacaciones por período."
      legalNotes={["Art. 249 CST", "Art. 306 CST", "Art. 186 CST"]}
    >
      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}

      {/* Period selector + action */}
      <Card className="p-7 mb-8">
        <div className="flex items-end gap-5">
          <div className="flex-1 max-w-md">
            <Select
              label="Periodo de nomina"
              value={selectedPeriodo}
              onChange={(e) => {
                setSelectedPeriodo(e.target.value);
                setResult(null);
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
          <Button
            onClick={calcular}
            loading={loading}
            disabled={!selectedPeriodo || loading}
          >
            <Calculator size={16} /> Calcular provisiones
          </Button>
        </div>
      </Card>

      {/* Results */}
      {loading && (
        <div className="space-y-3 mb-8">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="skeleton h-20 rounded" />
          ))}
        </div>
      )}

      {result && !loading && (
        <>
          {/* Stat cards */}
          <StatGrid
            stats={[
              {
                label: "Cesantias",
                value: fmtCOP(tipoVal("CESANTIAS")),
                hint: "8.33% salario",
              },
              {
                label: "Intereses cesantias",
                value: fmtCOP(tipoVal("INTERESES_CESANTIAS")),
                hint: "12% s/ cesantias",
              },
              {
                label: "Prima de servicios",
                value: fmtCOP(tipoVal("PRIMA")),
                hint: "8.33% salario",
              },
              {
                label: "Vacaciones",
                value: fmtCOP(tipoVal("VACACIONES")),
                hint: "4.17% salario",
              },
            ]}
          />

          {/* Total causado banner */}
          <div className="flex items-center justify-between bg-ink-900 text-cream-50 px-6 py-4 mb-8">
            <span className="text-sm uppercase tracking-[0.14em] font-semibold">
              Total causado del periodo
            </span>
            <span className="font-display text-3xl tracking-tightest num">
              {fmtCOP(totalCausado)}
            </span>
          </div>

          {/* Employee detail table */}
          {result.lineas.length === 0 ? (
            <EmptyState
              title="Sin empleados"
              description="No se encontraron empleados para este periodo."
            />
          ) : (
            <Card className="overflow-hidden">
              <div className="px-5 py-3 bg-cream-100 rule-bottom flex items-center justify-between">
                <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold">
                  Detalle por empleado
                </div>
                <div className="flex items-center gap-2 text-[11px] text-ink-400 font-mono">
                  <Users size={14} />
                  {new Set(result.lineas.map((l) => l.vinculacion_id)).size} empleados
                </div>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead className="bg-cream-100 rule-bottom">
                    <tr className="text-left text-[10px] uppercase tracking-[0.14em] text-ink-500">
                      <th className="px-5 py-3 font-semibold">Empleado</th>
                      <th className="px-5 py-3 font-semibold text-right">Salario</th>
                      <th className="px-5 py-3 font-semibold">Tipo</th>
                      <th className="px-5 py-3 font-semibold text-right">Base</th>
                      <th className="px-5 py-3 font-semibold text-right">%</th>
                      <th className="px-5 py-3 font-semibold text-right">Causado</th>
                      <th className="px-5 py-3 font-semibold text-right">Saldo</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-cream-300">
                    {result.lineas.map((l) => (
                      <tr
                        key={`${l.vinculacion_id}-${l.tipo}`}
                        className="hover:bg-cream-100/50 transition-colors"
                      >
                        <td className="px-5 py-3">
                          <div className="text-sm text-ink-900 font-medium">
                            {l.nombre}
                          </div>
                          <div className="text-[10px] text-ink-400 font-mono">
                            CC {l.documento}
                          </div>
                        </td>
                        <td className="px-5 py-3 text-right font-mono text-sm text-ink-700 num">
                          {fmtCOP(l.salario_base)}
                        </td>
                        <td className="px-5 py-3">
                          <Badge tone="info">{l.tipo}</Badge>
                        </td>
                        <td className="px-5 py-3 text-right font-mono text-sm text-ink-700 num">
                          {fmtCOP(l.base_calculo)}
                        </td>
                        <td className="px-5 py-3 text-right font-mono text-sm text-ink-500 num">
                          {Number(l.porcentaje).toFixed(2)}%
                        </td>
                        <td className="px-5 py-3 text-right font-mono text-sm text-jade-600 num">
                          {fmtCOP(l.valor_causado)}
                        </td>
                        <td className="px-5 py-3 text-right font-mono text-sm font-semibold text-ink-900 num">
                          {fmtCOP(l.nuevo_saldo)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                  <tfoot>
                    <tr className="bg-cream-100 rule-top text-sm font-mono">
                      <td colSpan={5} className="px-5 py-3 text-ink-500">
                        {result.lineas.length} lineas
                      </td>
                      <td className="px-5 py-3 text-right text-jade-600 font-semibold num">
                        {fmtCOP(totalCausado)}
                      </td>
                      <td className="px-5 py-3 text-right text-ink-900 font-bold num">
                        {fmtCOP(result.lineas.reduce((a, l) => a + l.nuevo_saldo, 0))}
                      </td>
                    </tr>
                  </tfoot>
                </table>
              </div>
            </Card>
          )}
        </>
      )}

      {!result && !loading && selectedPeriodo && (
        <EmptyState
          title="Provisiones pendientes"
          description="Seleccione un periodo y presione Calcular para generar las provisiones."
          action={
            <Button onClick={calcular} disabled={!selectedPeriodo}>
              <Calculator size={16} /> Calcular
            </Button>
          }
        />
      )}
    </ModulePage>
  );
}
