"use client";

import { useCallback, useEffect, useState } from "react";
import { ModulePage, StatGrid } from "@/components/module-page";
import { Card, Badge, Button, Select } from "@/components/ui";
import { api, ApiError, fmtCOP } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Periodo {
  id: string;
  fecha_inicio: string;
  fecha_fin: string;
  estado: string;
}

interface Partida {
  id: string;
  operador: string;
  tipo: string;
  valor_nomina: number;
  valor_pila: number;
  valor_extracto: number;
  diferencia_np: number;
  diferencia_pe: number;
  estado: string;
}

interface Conciliacion {
  id: string;
  periodo_id: string;
  estado: string;
  fecha_cierre: string;
  partidas: Partida[];
  total_nomina: number;
  total_pila: number;
  total_extracto: number;
  n_diferencias: number;
}

export default function ConciliacionPage() {
  const { ready, user } = useAuth();
  const [periodos, setPeriodos] = useState<Periodo[]>([]);
  const [periodoId, setPeriodoId] = useState("");
  const [conciliacion, setConciliacion] = useState<Conciliacion | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busyPartida, setBusyPartida] = useState<string | null>(null);

  const loadPeriodos = useCallback(async () => {
    try {
      const ps = await api<Periodo[]>("/api/v1/periodos?estado=CERRADO,APROBADO");
      setPeriodos(ps);
      if (ps.length > 0) setPeriodoId(ps[0].id);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando períodos");
    }
  }, []);

  useEffect(() => {
    if (ready && user) loadPeriodos();
  }, [ready, user, loadPeriodos]);

  const iniciarConciliacion = async () => {
    if (!periodoId) return;
    setLoading(true);
    setError(null);
    try {
      const hoy = new Date().toISOString().split("T")[0];
      const result = await api<Conciliacion>("/api/v1/conciliacion/iniciar", {
        method: "POST",
        json: { periodo_id: periodoId, fecha_cierre: hoy },
      });
      setConciliacion(result);

      // Ejecutar conciliación con saldos PILA
      const conciliado = await api<Conciliacion>(
        `/api/v1/conciliacion/${result.id}/conciliar`,
        {
          method: "POST",
          json: { saldos_pila: [] },
        }
      );
      setConciliacion(conciliado);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error en la conciliación");
    } finally {
      setLoading(false);
    }
  };

  const resolverPartida = async (partidaId: string) => {
    if (!conciliacion) return;
    setBusyPartida(partidaId);
    setError(null);
    try {
      const updated = await api<Conciliacion>(
        `/api/v1/conciliacion/${conciliacion.id}/resolver/${partidaId}`,
        { method: "POST" }
      );
      setConciliacion(updated);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error resolviendo partida");
    } finally {
      setBusyPartida(null);
    }
  };

  const partidas = conciliacion?.partidas ?? [];
  const diferencias = partidas.filter(
    (p) => Math.abs(p.diferencia_np) > 100 || Math.abs(p.diferencia_pe) > 100
  );
  const totNomina = conciliacion?.total_nomina ?? partidas.reduce((a, p) => a + p.valor_nomina, 0);

  return (
    <ModulePage
      eyebrow="Aportes · M19"
      title="Conciliacion parafiscales"
      description="Cuadratura nomina ↔ PILA ↔ extractos de operadores (EPS, AFP, ARL, cajas, SENA, ICBF). Tolerancia por redondeo."
      legalNotes={["Tolerancia +/-$100", "Cruce triangular", "Partidas conciliatorias"]}
    >
      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}

      <Card className="p-7 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
          <Select
            label="Periodo"
            value={periodoId}
            onChange={(e) => setPeriodoId(e.target.value)}
            options={periodos.map((p) => ({
              value: p.id,
              label: `${p.fecha_inicio} – ${p.fecha_fin} (${p.estado})`,
            }))}
          />
          <div className="flex items-end">
            <Button onClick={iniciarConciliacion} loading={loading} className="w-full">
              Iniciar conciliacion
            </Button>
          </div>
        </div>
      </Card>

      {conciliacion && (
        <>
          <StatGrid
            stats={[
              { label: "Operadores", value: partidas.length },
              { label: "Total liquidado", value: fmtCOP(totNomina) },
              { label: "Partidas", value: diferencias.length, hint: "con diferencias" },
              { label: "Estado", value: conciliacion.estado },
            ]}
          />

          <Card className="p-7 mb-6">
            <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">
              Saldos por operador
            </div>
            <div className="space-y-0">
              <div className="grid grid-cols-12 gap-3 pb-2 rule-bottom text-[10px] uppercase tracking-wider text-ink-500 font-semibold">
                <div className="col-span-3">Operador</div>
                <div className="col-span-2">Tipo</div>
                <div className="col-span-2 text-right">Nomina</div>
                <div className="col-span-2 text-right">PILA</div>
                <div className="col-span-2 text-right">Extracto</div>
                <div className="col-span-1 text-right">&Delta;</div>
              </div>
              {partidas.map((s) => {
                const dif = Math.abs(s.diferencia_np) + Math.abs(s.diferencia_pe);
                return (
                  <div key={s.id} className="grid grid-cols-12 gap-3 py-3 border-b border-cream-200 last:border-0 text-sm">
                    <div className="col-span-3 text-ink-900">{s.operador}</div>
                    <div className="col-span-2 font-mono text-xs text-ink-500">{s.tipo}</div>
                    <div className="col-span-2 text-right num">{fmtCOP(s.valor_nomina)}</div>
                    <div className="col-span-2 text-right num">{fmtCOP(s.valor_pila)}</div>
                    <div className="col-span-2 text-right num">{fmtCOP(s.valor_extracto)}</div>
                    <div className="col-span-1 text-right">
                      {dif > 100 ? <Badge tone="warn">&Delta;</Badge> : <Badge tone="success">OK</Badge>}
                    </div>
                  </div>
                );
              })}
            </div>
          </Card>

          {diferencias.length > 0 && (
            <Card className="p-7">
              <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-3">
                Partidas conciliatorias pendientes
              </div>
              <ul className="text-sm text-ink-700 space-y-3">
                {diferencias.map((d) => (
                  <li key={d.id} className="flex items-center justify-between">
                    <span>
                      {d.operador}: nomina {fmtCOP(d.valor_nomina)} vs PILA {fmtCOP(d.valor_pila)} vs extracto {fmtCOP(d.valor_extracto)}
                    </span>
                    {d.estado !== "RESUELTA" && (
                      <Button
                        size="sm"
                        variant="secondary"
                        loading={busyPartida === d.id}
                        onClick={() => resolverPartida(d.id)}
                      >
                        Resolver
                      </Button>
                    )}
                    {d.estado === "RESUELTA" && (
                      <Badge tone="success">Resuelta</Badge>
                    )}
                  </li>
                ))}
              </ul>
            </Card>
          )}
        </>
      )}

      {!conciliacion && !loading && (
        <StatGrid
          stats={[
            { label: "Operadores", value: "—" },
            { label: "Total liquidado", value: "—" },
            { label: "Partidas", value: "—" },
            { label: "Estado", value: "Sin iniciar" },
          ]}
        />
      )}
    </ModulePage>
  );
}
