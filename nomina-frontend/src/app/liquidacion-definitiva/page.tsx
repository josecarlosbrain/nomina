"use client";

import { useState } from "react";
import { Banknote, FileText } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, Input, Select, SectionHeader } from "@/components/ui";
import { api, ApiError, fmtCOP } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Liquidacion {
  id: string;
  vinculacion_id: string;
  fecha_ingreso: string;
  fecha_retiro: string;
  causal: string;
  dias_trabajados: number;
  salario_base_liquidacion: string;
  cesantias: string;
  intereses_cesantias: string;
  prima_servicios: string;
  vacaciones: string;
  indemnizacion_moratoria: string;
  total: string;
}

interface DianResp {
  id: string;
  numero: string;
  cune: string;
  estado_dian: string;
}

export default function LiquidacionDefinitivaPage() {
  const { ready, user } = useAuth();
  const [liq, setLiq] = useState<Liquidacion | null>(null);
  const [dian, setDian] = useState<DianResp | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  if (!ready || !user) return null;

  const calcular = async (body: {
    vinculacion_id: string;
    fecha_ingreso: string;
    fecha_retiro: string;
    causal: string;
    salario_base_ultimo: string;
    salario_promedio_anual: string;
    dias_mora_pago: number;
  }) => {
    setError(null);
    setLiq(null);
    setDian(null);
    setBusy(true);
    try {
      const r = await api<Liquidacion>("/api/v1/liquidacion-definitiva", { method: "POST", json: body });
      setLiq(r);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error calculando");
    } finally {
      setBusy(false);
    }
  };

  const generarDian = async () => {
    if (!liq) return;
    setError(null);
    try {
      const r = await api<DianResp>(`/api/v1/liquidacion-definitiva/${liq.id}/dian`, {
        method: "POST",
        json: { nit_empleador: "900123456", empleado_doc: "1010101" },
      });
      setDian(r);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error generando DIAN");
    }
  };

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Cierre · M12"
        title="Liquidación definitiva"
        description="Liquidación final con LEGAL-12 (in dubio pro operario): toma el mayor entre salario último y promedio anual. Genera nómina electrónica DIAN con CUNE."
      />

      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">{error}</div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        <div className="lg:col-span-2">
          <Card className="p-7">
            <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">Datos del retiro</div>
            <LiquidacionForm onSubmit={calcular} busy={busy} />
          </Card>
        </div>

        <div className="lg:col-span-3 space-y-6">
          {liq ? (
            <>
              <Card className="p-7">
                <div className="flex items-baseline justify-between mb-6">
                  <div>
                    <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold">Total a pagar</div>
                    <div className="font-display text-6xl text-terracotta-600 num leading-none mt-1">{fmtCOP(liq.total)}</div>
                  </div>
                  <Badge tone="info">{liq.causal.replace("_", " ")}</Badge>
                </div>

                <div className="grid grid-cols-2 md:grid-cols-3 gap-px bg-cream-300 border border-cream-300">
                  <Concept label="Cesantías" value={liq.cesantias} />
                  <Concept label="Intereses ces." value={liq.intereses_cesantias} />
                  <Concept label="Prima servicios" value={liq.prima_servicios} />
                  <Concept label="Vacaciones" value={liq.vacaciones} />
                  <Concept label="Indem. moratoria" value={liq.indemnizacion_moratoria} />
                  <Concept label="Días trabajados" value={String(liq.dias_trabajados)} mono />
                </div>

                <div className="mt-6 rule-top pt-4 flex items-center justify-between">
                  <div className="text-[11px] text-ink-400 font-mono">
                    Base liquidación · {fmtCOP(liq.salario_base_liquidacion)}
                  </div>
                  {!dian && (
                    <Button onClick={generarDian}>
                      <FileText size={16} /> Generar DIAN
                    </Button>
                  )}
                </div>
              </Card>

              {dian && (
                <Card className="p-7 border-l-4 border-l-jade-500">
                  <Badge tone="success" className="mb-3">Documento DIAN emitido</Badge>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                    <div>
                      <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold">Número</div>
                      <div className="font-mono text-lg text-ink-900 mt-1">{dian.numero}</div>
                    </div>
                    <div className="md:col-span-2">
                      <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold">CUNE (sha256)</div>
                      <div className="font-mono text-[11px] text-ink-700 mt-1 break-all">{dian.cune}</div>
                    </div>
                  </div>
                  <div className="mt-3 text-[11px] text-ink-400">
                    Estado <span className="font-mono">{dian.estado_dian}</span> · LEGAL-06 inmutable post-aceptación
                  </div>
                </Card>
              )}
            </>
          ) : (
            <Card className="p-12 text-center">
              <Banknote size={32} className="text-ink-400 mx-auto mb-4" />
              <div className="font-display text-2xl text-ink-900 mb-1">Aún sin liquidación</div>
              <div className="text-sm text-ink-500">Completa el formulario para calcular el retiro definitivo.</div>
            </Card>
          )}
        </div>
      </div>
    </AppShell>
  );
}

function Concept({ label, value, mono }: { label: string; value: string; mono?: boolean }) {
  return (
    <div className="bg-cream-50 p-5">
      <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-1.5">{label}</div>
      <div className={`text-xl text-ink-900 ${mono ? "font-mono num" : "font-display num"}`}>
        {mono ? value : fmtCOP(value)}
      </div>
    </div>
  );
}

function LiquidacionForm({
  onSubmit,
  busy,
}: {
  onSubmit: (b: {
    vinculacion_id: string;
    fecha_ingreso: string;
    fecha_retiro: string;
    causal: string;
    salario_base_ultimo: string;
    salario_promedio_anual: string;
    dias_mora_pago: number;
  }) => void;
  busy: boolean;
}) {
  const [body, setBody] = useState({
    vinculacion_id: "",
    fecha_ingreso: "2024-01-01",
    fecha_retiro: "2025-12-31",
    causal: "RENUNCIA",
    salario_base_ultimo: "2000000",
    salario_promedio_anual: "2100000",
    dias_mora_pago: 0,
  });
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit(body);
      }}
      className="space-y-4"
    >
      <Input label="Vinculación (UUID)" value={body.vinculacion_id} onChange={(e) => setBody({ ...body, vinculacion_id: e.target.value })} className="font-mono text-xs" />
      <div className="grid grid-cols-2 gap-3">
        <Input label="Ingreso" type="date" value={body.fecha_ingreso} onChange={(e) => setBody({ ...body, fecha_ingreso: e.target.value })} />
        <Input label="Retiro" type="date" value={body.fecha_retiro} onChange={(e) => setBody({ ...body, fecha_retiro: e.target.value })} />
      </div>
      <Select
        label="Causal"
        value={body.causal}
        onChange={(e) => setBody({ ...body, causal: e.target.value })}
        options={[
          { value: "RENUNCIA", label: "Renuncia" },
          { value: "DESPIDO_JUSTO", label: "Despido justo" },
          { value: "DESPIDO_INJUSTO", label: "Despido injusto" },
          { value: "MUTUO_ACUERDO", label: "Mutuo acuerdo" },
          { value: "PENSION", label: "Pensión" },
          { value: "FIN_CONTRATO", label: "Fin de contrato" },
        ]}
      />
      <Input label="Salario último" type="number" value={body.salario_base_ultimo} onChange={(e) => setBody({ ...body, salario_base_ultimo: e.target.value })} />
      <Input label="Promedio anual" type="number" value={body.salario_promedio_anual} onChange={(e) => setBody({ ...body, salario_promedio_anual: e.target.value })} />
      {(body.causal === "DESPIDO_INJUSTO" || body.causal === "DESPIDO_JUSTO") && (
        <Input label="Días mora pago" type="number" value={body.dias_mora_pago} onChange={(e) => setBody({ ...body, dias_mora_pago: parseInt(e.target.value || "0") })} />
      )}
      <Button type="submit" loading={busy} className="w-full">
        <Banknote size={16} /> Calcular liquidación
      </Button>
    </form>
  );
}
