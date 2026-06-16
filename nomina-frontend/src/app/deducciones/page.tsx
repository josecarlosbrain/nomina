"use client";

import { useCallback, useEffect, useState } from "react";
import { Plus, Calculator } from "lucide-react";
import { ModulePage, StatGrid } from "@/components/module-page";
import { Card, Input, Select, Button, Badge } from "@/components/ui";
import { api, ApiError, fmtCOP } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface TipoDeduccion {
  value: string;
  label: string;
}

interface Solicitud {
  tipo: string;
  valor_mensual: number;
}

interface DeduccionResultado {
  tipo: string;
  valor_solicitado: number;
  valor_aplicado: number;
  tope_alcanzado: boolean;
}

interface CalculoResponse {
  ingreso_bruto_mensual: number;
  uvt_valor: number;
  tope_40_pct: number;
  tope_1340_uvt_anual: number;
  deducciones: DeduccionResultado[];
  total_deducciones: number;
}

const FALLBACK_TIPOS: TipoDeduccion[] = [
  { value: "DEPENDIENTES", label: "Dependientes (art. 387 ET)" },
  { value: "INTERES_VIVIENDA", label: "Interés vivienda (art. 119 ET)" },
  { value: "SALUD_PREPAGADA", label: "Salud prepagada (art. 387 ET)" },
  { value: "AFC", label: "AFC (art. 126-4 ET)" },
  { value: "PENSION_VOLUNTARIA", label: "Pensión voluntaria (art. 126-1 ET)" },
];

export default function DeduccionesPage() {
  const { ready, user } = useAuth();
  const [tipos, setTipos] = useState<TipoDeduccion[]>(FALLBACK_TIPOS);
  const [tipo, setTipo] = useState("DEPENDIENTES");
  const [valor, setValor] = useState("500000");
  const [ingresoBruto, setIngresoBruto] = useState("8000000");
  const [solicitudes, setSolicitudes] = useState<Solicitud[]>([]);
  const [resultado, setResultado] = useState<CalculoResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadTipos = useCallback(async () => {
    try {
      const ts = await api<TipoDeduccion[]>("/api/v1/deducciones/tipos");
      if (ts.length > 0) setTipos(ts);
    } catch {
      // Keep fallback tipos
    }
  }, []);

  useEffect(() => {
    if (ready && user) loadTipos();
  }, [ready, user, loadTipos]);

  const agregarSolicitud = () => {
    const v = Number(valor);
    if (!tipo || v <= 0) return;
    setSolicitudes((prev) => [...prev, { tipo, valor_mensual: v }]);
    setValor("500000");
  };

  const removeSolicitud = (index: number) => {
    setSolicitudes((prev) => prev.filter((_, i) => i !== index));
  };

  const calcular = useCallback(async () => {
    if (solicitudes.length === 0) return;
    setLoading(true);
    setError(null);
    try {
      const res = await api<CalculoResponse>("/api/v1/deducciones/calcular", {
        method: "POST",
        json: {
          ingreso_bruto_mensual: Number(ingresoBruto),
          uvt_valor: 52375,
          solicitudes,
        },
      });
      setResultado(res);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error calculando deducciones");
    } finally {
      setLoading(false);
    }
  }, [solicitudes, ingresoBruto]);

  const totalVigente = resultado
    ? resultado.total_deducciones
    : solicitudes.reduce((a, s) => a + s.valor_mensual, 0);

  const tipoLabel = (t: string) => tipos.find((x) => x.value === t)?.label ?? t;

  if (!ready || !user) return null;

  return (
    <ModulePage
      eyebrow="Tributario · M29"
      title="Portal deducciones tributarias"
      description="Solicitud de deducciones voluntarias del empleado. Aplica topes del 40% y 1340 UVT/año (art. 336 ET)."
      legalNotes={["Art. 387 ET", "Art. 336 ET", "Art. 126-1/126-4 ET", "Tope 40% / 1340 UVT"]}
    >
      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}

      <StatGrid
        stats={[
          { label: "Solicitudes", value: String(solicitudes.length) },
          { label: "Total mensual", value: fmtCOP(totalVigente) },
          { label: "Ingreso bruto", value: fmtCOP(Number(ingresoBruto)) },
          { label: "Tope 40% mensual", value: resultado ? fmtCOP(resultado.tope_40_pct) : fmtCOP(Number(ingresoBruto) * 0.4) },
        ]}
      />

      <Card className="p-7 mb-6">
        <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">
          Nueva solicitud
        </div>
        <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
          <Select
            label="Tipo de deducción"
            value={tipo}
            onChange={(e) => setTipo(e.target.value)}
            options={tipos}
          />
          <Input label="Valor mensual" type="number" value={valor} onChange={(e) => setValor(e.target.value)} />
          <Input label="Ingreso bruto mensual" type="number" value={ingresoBruto} onChange={(e) => setIngresoBruto(e.target.value)} />
          <div className="flex items-end">
            <Button variant="secondary" className="w-full" onClick={agregarSolicitud}>
              <Plus size={16} /> Agregar
            </Button>
          </div>
          <div className="flex items-end">
            <Button className="w-full" onClick={calcular} loading={loading} disabled={solicitudes.length === 0}>
              <Calculator size={16} /> Calcular
            </Button>
          </div>
        </div>
      </Card>

      <Card className="p-7 mb-6">
        <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">
          Solicitudes
        </div>
        <div className="space-y-0">
          {solicitudes.length === 0 ? (
            <div className="text-ink-400 text-xs py-4">Agregue al menos una solicitud para calcular.</div>
          ) : (
            solicitudes.map((s, i) => (
              <div key={i} className="grid grid-cols-12 gap-3 py-3 border-b border-cream-200 last:border-0 items-center">
                <div className="col-span-5 text-sm text-ink-900">{tipoLabel(s.tipo)}</div>
                <div className="col-span-4 num text-right">{fmtCOP(s.valor_mensual)}</div>
                <div className="col-span-3 text-right">
                  <Button size="sm" variant="ghost" onClick={() => removeSolicitud(i)}>
                    Quitar
                  </Button>
                </div>
              </div>
            ))
          )}
        </div>
      </Card>

      {resultado && (
        <Card className="p-7">
          <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">
            Resultado del cálculo
          </div>
          <div className="space-y-0">
            {resultado.deducciones.map((d, i) => (
              <div key={i} className="grid grid-cols-12 gap-3 py-3 border-b border-cream-200 last:border-0 items-center">
                <div className="col-span-4 text-sm text-ink-900">{tipoLabel(d.tipo)}</div>
                <div className="col-span-3 num text-right text-ink-500">{fmtCOP(d.valor_solicitado)}</div>
                <div className="col-span-3 num text-right font-semibold text-ink-900">{fmtCOP(d.valor_aplicado)}</div>
                <div className="col-span-2 text-right">
                  {d.tope_alcanzado ? (
                    <Badge tone="warn">Tope</Badge>
                  ) : (
                    <Badge tone="success">OK</Badge>
                  )}
                </div>
              </div>
            ))}
          </div>
          <div className="mt-4 pt-4 border-t border-cream-300 flex justify-between text-sm font-semibold text-ink-900">
            <span>Total deducciones aplicadas</span>
            <span className="num">{fmtCOP(resultado.total_deducciones)}</span>
          </div>
        </Card>
      )}
    </ModulePage>
  );
}
