"use client";

import { useEffect, useState } from "react";
import { Plus, AlertTriangle, Clock, CheckCircle } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, EmptyState, Input, Select, SectionHeader } from "@/components/ui";
import { api, fmtDate } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Situacion {
  id: string;
  vinculacion_id: string;
  tipo: string;
  fecha_inicio: string;
  fecha_fin: string | null;
  acto_administrativo: string | null;
  motivo: string | null;
  estado: string;
  dias: number;
  impacto_nomina: string;
}

interface Alerta {
  situacion_id: string;
  vinculacion_id: string;
  tipo: string;
  fecha_fin: string;
  dias_restantes: number;
}

const TIPO_LABELS: Record<string, string> = {
  encargo: "Encargo",
  comision_servicios: "Comisión de Servicios",
  comision_estudios: "Comisión de Estudios",
  licencia_ordinaria: "Licencia Ordinaria",
  licencia_no_remunerada: "Licencia No Remunerada",
  suspension: "Suspensión",
  permiso: "Permiso",
  vacaciones: "Vacaciones",
};

const ESTADO_TONE: Record<string, "neutral" | "info" | "warn" | "success" | "danger"> = {
  solicitada: "info",
  aprobada: "warn",
  activa: "success",
  finalizada: "neutral",
  cancelada: "danger",
};

export default function SituacionesAdminPage() {
  const { user } = useAuth();
  const [alertas, setAlertas] = useState<Alerta[]>([]);
  const [vinculacionId, setVinculacionId] = useState("");
  const [situaciones, setSituaciones] = useState<Situacion[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api<Alerta[]>("/api/v1/situaciones-administrativas/alertas?dias=15")
      .then(setAlertas)
      .catch(() => {});
  }, []);

  const [error, setError] = useState("");

  async function buscar() {
    if (!vinculacionId) return;
    setLoading(true);
    setError("");
    try {
      const data = await api(`/api/v1/situaciones-administrativas/${vinculacionId}`);
      setSituaciones(data);
    } catch (e: any) {
      setError(e.message || "Error al buscar situaciones");
      setSituaciones([]);
    } finally { setLoading(false); }
  }

  return (
    <AppShell>
      <SectionHeader title="Situaciones Administrativas" description="Comisiones, licencias, suspensiones — Decreto 1083/2015" />

      {alertas.length > 0 && (
        <Card className="mb-4 border-amber-200 bg-amber-50">
          <h3 className="font-semibold text-amber-800 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4" /> Alertas de Vencimiento ({alertas.length})
          </h3>
          <ul className="mt-2 space-y-1 text-sm">
            {alertas.map((a) => (
              <li key={a.situacion_id} className="flex justify-between">
                <span>{TIPO_LABELS[a.tipo] || a.tipo} — vence {fmtDate(a.fecha_fin)}</span>
                <Badge tone="warn">{a.dias_restantes} días</Badge>
              </li>
            ))}
          </ul>
        </Card>
      )}

      <div className="flex gap-3 mb-6">
        <Input placeholder="ID vinculación..." value={vinculacionId} onChange={(e) => setVinculacionId(e.target.value)} data-testid="sit-admin-vinc-input" aria-label="ID de vinculación" />
        <Button onClick={buscar} loading={loading} data-testid="sit-admin-buscar-btn">Buscar</Button>
      </div>

      {error && <p className="text-red-500 mb-4" role="alert">{error}</p>}

      {situaciones.length > 0 ? (
        <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b text-left">
              <th className="pb-2">Tipo</th>
              <th className="pb-2">Desde</th>
              <th className="pb-2">Hasta</th>
              <th className="pb-2">Días</th>
              <th className="pb-2">Estado</th>
              <th className="pb-2">Impacto</th>
              <th className="pb-2">Acto Admin.</th>
            </tr>
          </thead>
          <tbody>
            {situaciones.map((s) => (
              <tr key={s.id} className="border-b last:border-0">
                <td className="py-2 font-medium">{TIPO_LABELS[s.tipo] || s.tipo}</td>
                <td className="py-2">{fmtDate(s.fecha_inicio)}</td>
                <td className="py-2">{s.fecha_fin ? fmtDate(s.fecha_fin) : "—"}</td>
                <td className="py-2">{s.dias}</td>
                <td className="py-2"><Badge tone={ESTADO_TONE[s.estado] || "neutral"}>{s.estado}</Badge></td>
                <td className="py-2"><Badge tone={s.impacto_nomina === "ninguno" ? "neutral" : "danger"}>{s.impacto_nomina}</Badge></td>
                <td className="py-2 text-neutral-500 text-xs">{s.acto_administrativo || "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
        </div>
      ) : (
        !loading && <EmptyState icon={Clock} title="Sin situaciones" description="Busque por ID de vinculación" />
      )}
    </AppShell>
  );
}
