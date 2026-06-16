"use client";

import { useState } from "react";
import { Plus, Trash2, FileSpreadsheet } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Button, Card, Input, Select, SectionHeader } from "@/components/ui";
import { api, ApiError, fmtCOP } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Empleado {
  vinculacion_id: string;
  documento: string;
  ibc: string;
  ab: string;
}

interface PlanillaResp {
  planilla_id: string;
  tipo_planilla: string;
  total_aportes: string;
  n_lineas: number;
}

export default function PilaPage() {
  const { ready, user } = useAuth();
  const [periodo, setPeriodo] = useState("");
  const [tipo, setTipo] = useState("E");
  const [smlmv, setSmlmv] = useState("1300000");
  const [empleados, setEmpleados] = useState<Empleado[]>([
    { vinculacion_id: "emp-001", documento: "1010101", ibc: "2000000", ab: "2000000" },
  ]);
  const [resp, setResp] = useState<PlanillaResp | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  if (!ready || !user) return null;

  const addEmpleado = () => {
    const id = `emp-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`;
    setEmpleados((c) => [...c, { vinculacion_id: id, documento: "", ibc: "", ab: "" }]);
  };

  const removeEmpleado = (i: number) => setEmpleados((c) => c.filter((_, idx) => idx !== i));

  const update = (i: number, k: keyof Empleado, v: string) =>
    setEmpleados((c) => c.map((e, idx) => (idx === i ? { ...e, [k]: v } : e)));

  const generar = async () => {
    setError(null);
    setResp(null);
    setBusy(true);
    try {
      const r = await api<PlanillaResp>("/api/v1/pila/planillas", {
        method: "POST",
        json: { periodo_id: periodo, tipo_planilla: tipo, smlmv, empleados },
      });
      setResp(r);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error generando planilla");
    } finally {
      setBusy(false);
    }
  };

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Aportes · M13"
        title="Planilla PILA"
        description="Genera la planilla integrada de liquidación de aportes con tarifas LEGAL-01/02. Tipos E, N, S, Y, A."
      />

      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">{error}</div>
      )}

      <Card className="p-7 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-5 mb-6">
          <Input label="Período (UUID)" value={periodo} onChange={(e) => setPeriodo(e.target.value)} className="font-mono text-xs" />
          <Select
            label="Tipo planilla"
            value={tipo}
            onChange={(e) => setTipo(e.target.value)}
            options={[
              { value: "E", label: "E — Empleador" },
              { value: "N", label: "N — Nuevos" },
              { value: "S", label: "S — Sector" },
              { value: "Y", label: "Y — Indep." },
              { value: "A", label: "A — Ajuste" },
            ]}
          />
          <Input label="SMLMV" type="number" value={smlmv} onChange={(e) => setSmlmv(e.target.value)} />
        </div>

        <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-3">Empleados</div>
        <div className="space-y-2 mb-4">
          {empleados.map((e, i) => (
            <div key={i} className="grid grid-cols-12 gap-3 items-end">
              <div className="col-span-4">
                <Input label={i === 0 ? "Vinculación" : undefined} value={e.vinculacion_id} onChange={(ev) => update(i, "vinculacion_id", ev.target.value)} className="font-mono text-xs" />
              </div>
              <div className="col-span-2">
                <Input label={i === 0 ? "Documento" : undefined} value={e.documento} onChange={(ev) => update(i, "documento", ev.target.value)} />
              </div>
              <div className="col-span-2">
                <Input label={i === 0 ? "IBC" : undefined} type="number" value={e.ibc} onChange={(ev) => update(i, "ibc", ev.target.value)} />
              </div>
              <div className="col-span-3">
                <Input label={i === 0 ? "AB (asignación básica)" : undefined} type="number" value={e.ab} onChange={(ev) => update(i, "ab", ev.target.value)} />
              </div>
              <div className="col-span-1">
                <Button type="button" variant="ghost" size="sm" onClick={() => removeEmpleado(i)} className="w-full">
                  <Trash2 size={14} />
                </Button>
              </div>
            </div>
          ))}
        </div>
        <Button type="button" variant="secondary" size="sm" onClick={addEmpleado}>
          <Plus size={14} /> Agregar empleado
        </Button>

        <div className="mt-6 rule-top pt-6 flex items-center justify-between">
          <div className="text-xs text-ink-400 font-mono">{empleados.length} empleados</div>
          <Button onClick={generar} loading={busy}>
            <FileSpreadsheet size={16} /> Generar planilla
          </Button>
        </div>
      </Card>

      {resp && (
        <Card className="p-7">
          <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-2">Planilla generada</div>
          <div className="flex items-baseline gap-6">
            <div>
              <div className="font-display text-5xl text-ink-900 num">{fmtCOP(resp.total_aportes)}</div>
              <div className="text-xs text-ink-400 mt-2 font-mono uppercase">Total aportes — Tipo {resp.tipo_planilla}</div>
            </div>
            <div className="rule-top md:rule-top-0 md:border-l md:border-cream-300 md:pl-6 ml-auto">
              <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold">ID Planilla</div>
              <div className="font-mono text-xs text-ink-700 mt-1">{resp.planilla_id}</div>
              <div className="text-[11px] text-ink-400 mt-1 font-mono">{resp.n_lineas} líneas</div>
            </div>
          </div>
        </Card>
      )}
    </AppShell>
  );
}
