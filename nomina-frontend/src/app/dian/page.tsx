"use client";

import { useCallback, useEffect, useState } from "react";
import { Send, AlertTriangle } from "lucide-react";
import { ModulePage, StatGrid } from "@/components/module-page";
import { Card, Button, Select, Badge } from "@/components/ui";
import { api, ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Periodo {
  id: string;
  fecha_inicio: string;
  fecha_fin: string;
  estado: string;
}

interface LiquidacionSnap {
  vinculacion_id: string;
  estado: string;
  total_devengos: number;
  total_deducciones: number;
  neto: number;
}

interface TransmisionResult {
  documento_count?: number;
  estado: string;
  cune?: string;
}

export default function DianPage() {
  const { ready, user } = useAuth();
  const [periodos, setPeriodos] = useState<Periodo[]>([]);
  const [periodoId, setPeriodoId] = useState("");
  const [tipo, setTipo] = useState("102");
  const [estado, setEstado] = useState<"BORRADOR" | "FIRMADO" | "TRANSMITIDO" | "ACEPTADO">("BORRADOR");
  const [cune, setCune] = useState("");
  const [docCount, setDocCount] = useState(0);
  const [liqCount, setLiqCount] = useState(0);
  const [transmitidos, setTransmitidos] = useState(0);
  const [pendientes, setPendientes] = useState(0);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setError(null);
    try {
      const ps = await api<Periodo[]>("/api/v1/periodos?estado=CERRADO");
      setPeriodos(ps);
      if (ps.length > 0 && !periodoId) {
        setPeriodoId(ps[0].id);
      }
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando períodos");
    } finally {
      setLoading(false);
    }
  }, [periodoId]);

  useEffect(() => {
    if (ready && user) load();
  }, [ready, user, load]);

  // Load liquidaciones when periodo changes
  useEffect(() => {
    if (!periodoId) return;
    (async () => {
      try {
        const liqs = await api<LiquidacionSnap[]>(`/api/v1/periodos/${periodoId}/liquidaciones`);
        setLiqCount(liqs.length);
        const tx = liqs.filter((l) => l.estado === "TRANSMITIDO" || l.estado === "ACEPTADO").length;
        setTransmitidos(tx);
        setPendientes(liqs.length - tx);
      } catch {
        setLiqCount(0);
        setTransmitidos(0);
        setPendientes(0);
      }
    })();
  }, [periodoId]);

  const transmitir = async () => {
    if (!periodoId) return;
    setBusy(true);
    setError(null);
    try {
      const result = await api<TransmisionResult>("/api/v1/liquidacion-definitiva", {
        method: "POST",
        json: { periodo_id: periodoId, tipo },
      });
      setEstado(result.estado as typeof estado ?? "TRANSMITIDO");
      setCune(result.cune ?? "");
      setDocCount(result.documento_count ?? 0);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error transmitiendo a DIAN");
    } finally {
      setBusy(false);
    }
  };

  const selectedPeriodo = periodos.find((p) => p.id === periodoId);
  const periodoLabel = selectedPeriodo
    ? `${selectedPeriodo.fecha_inicio} — ${selectedPeriodo.fecha_fin}`
    : "—";

  if (!ready || !user) return null;

  return (
    <ModulePage
      eyebrow="Cierre · M14"
      title="DIAN · Nómina electrónica"
      description="Emisión y transmisión del documento UBL 2.1 a la DIAN. CUNE SHA256, plazo 10 días hábiles, notas de ajuste en 3 días."
      legalNotes={["Res. DIAN 000013/2021", "UBL 2.1", "RF-14.3 transmisión 10d", "RF-14.5 ajuste 3d"]}
    >
      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}

      <StatGrid
        stats={[
          { label: "Período", value: periodoLabel },
          { label: "Documentos", value: String(liqCount) },
          { label: "Transmitidos", value: String(transmitidos), hint: liqCount > 0 ? `${((transmitidos / liqCount) * 100).toFixed(1)}%` : "0%" },
          { label: "Pendientes", value: String(pendientes), hint: "dentro del plazo" },
        ]}
      />

      <Card className="p-7 mb-6">
        <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">Documento</div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Select
            label="Período"
            value={periodoId}
            onChange={(e) => {
              setPeriodoId(e.target.value);
              setEstado("BORRADOR");
              setCune("");
              setDocCount(0);
            }}
            options={periodos.map((p) => ({
              value: p.id,
              label: `${p.fecha_inicio} — ${p.fecha_fin}`,
            }))}
          />
          <Select
            label="Tipo"
            value={tipo}
            onChange={(e) => setTipo(e.target.value)}
            options={[
              { value: "102", label: "102 — Individual" },
              { value: "103", label: "103 — Ajuste" },
            ]}
          />
          <div>
            <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 mb-1.5 font-medium">Estado</div>
            <Badge tone={estado === "ACEPTADO" ? "success" : estado === "TRANSMITIDO" ? "info" : "neutral"}>
              {estado}
            </Badge>
          </div>
          <div className="flex items-end">
            <Button onClick={transmitir} className="w-full" disabled={estado !== "BORRADOR" || !periodoId} loading={busy}>
              <Send size={16} /> Firmar y transmitir
            </Button>
          </div>
        </div>

        {cune && (
          <div className="mt-6 rule-top pt-5">
            <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-2">CUNE SHA-256</div>
            <div className="font-mono text-[10px] text-ink-700 break-all">{cune}</div>
            {docCount > 0 && (
              <div className="mt-2 text-xs text-ink-500">{docCount} documento(s) generado(s)</div>
            )}
          </div>
        )}
      </Card>

      <Card className="p-7">
        <div className="flex items-start gap-4">
          <AlertTriangle className="text-ochre-500" size={20} />
          <div>
            <div className="text-sm text-ink-900 font-medium mb-1">Alerta de certificado</div>
            <div className="text-xs text-ink-500">
              Certificado digital vence en 45 días. Renueve antes del vencimiento para evitar interrupciones en la transmisión.
            </div>
          </div>
        </div>
      </Card>
    </ModulePage>
  );
}
