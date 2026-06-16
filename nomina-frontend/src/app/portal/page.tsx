"use client";

import { useState } from "react";
import { ScrollText, Eye } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, Input, Select, SectionHeader } from "@/components/ui";
import { api, ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

export default function PortalPage() {
  const { ready, user } = useAuth();
  const [vinc, setVinc] = useState("");
  const [estado, setEstado] = useState<"ACTIVA" | "SUSPENDIDA" | "TERMINADA">("ACTIVA");
  const [retiro, setRetiro] = useState("");
  const [periodoId, setPeriodoId] = useState("");
  const [resultado, setResultado] = useState<unknown>(null);
  const [error, setError] = useState<string | null>(null);

  if (!ready || !user) return null;

  const upsert = async () => {
    setError(null);
    try {
      await api("/api/v1/portal/sesion", {
        method: "PUT",
        json: { vinculacion_id: vinc, estado, fecha_retiro: retiro || null },
      });
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error registrando sesión");
    }
  };

  const consultar = async () => {
    setError(null);
    setResultado(null);
    try {
      const r = await api("/api/v1/portal/desprendible", {
        method: "POST",
        json: { vinculacion_id: vinc, periodo_id: periodoId },
      });
      setResultado(r);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error consultando desprendible");
    }
  };

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Cierre · M22"
        title="Portal del empleado"
        description="Sesiones de empleados activos, suspendidos y ex-empleados (LEGAL-07: ventana de 10 años de acceso post-retiro con auditoría inmutable)."
      />

      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">{error}</div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="p-7">
          <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">Registrar sesión</div>
          <div className="space-y-4">
            <Input label="Vinculación (UUID)" value={vinc} onChange={(e) => setVinc(e.target.value)} className="font-mono text-xs" />
            <Select
              label="Estado"
              value={estado}
              onChange={(e) => setEstado(e.target.value as "ACTIVA" | "SUSPENDIDA" | "TERMINADA")}
              options={[
                { value: "ACTIVA", label: "Activa" },
                { value: "SUSPENDIDA", label: "Suspendida" },
                { value: "TERMINADA", label: "Terminada (post-retiro)" },
              ]}
            />
            {estado === "TERMINADA" && (
              <Input label="Fecha de retiro" type="date" value={retiro} onChange={(e) => setRetiro(e.target.value)} required />
            )}
            <Button onClick={upsert} className="w-full">
              <ScrollText size={16} /> Guardar sesión
            </Button>
          </div>
        </Card>

        <Card className="p-7">
          <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">Consultar desprendible</div>
          <div className="space-y-4">
            <Input label="Período (UUID)" value={periodoId} onChange={(e) => setPeriodoId(e.target.value)} className="font-mono text-xs" />
            <Button onClick={consultar} variant="secondary" className="w-full">
              <Eye size={16} /> Consultar
            </Button>
          </div>

          {resultado != null && (
            <div className="mt-6 rule-top pt-5">
              <Badge tone="success" className="mb-3">Acceso concedido</Badge>
              <pre className="text-[11px] font-mono text-ink-700 bg-cream-100 p-4 overflow-x-auto whitespace-pre-wrap">
                {JSON.stringify(resultado, null, 2)}
              </pre>
              {estado !== "ACTIVA" && (
                <div className="mt-3 text-[11px] text-ochre-500 font-mono">
                  ⚠ Acceso post-retiro auditado bajo motivo POST_RETIREMENT_ACCESS
                </div>
              )}
            </div>
          )}
        </Card>
      </div>
    </AppShell>
  );
}
