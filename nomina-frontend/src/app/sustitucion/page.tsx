"use client";

import { useState } from "react";
import { Plus, Calculator } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, Input, Select, SectionHeader } from "@/components/ui";
import { api, ApiError, fmtCOP } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface BeneficiarioOut {
  id: string;
  nombre: string;
  tipo: string;
  fecha_nacimiento: string;
  convivencia_anios: number;
  tiempo_convivencia_dias: number;
  estudiando: boolean;
  invalidez: boolean;
}

interface RepartoOut {
  mesada: string;
  asignaciones: { beneficiario_id: string; monto: string; proporcion: string }[];
}

export default function SustitucionPage() {
  const { ready, user } = useAuth();
  const [pensionado, setPensionado] = useState("");
  const [beneficiarios, setBeneficiarios] = useState<BeneficiarioOut[]>([]);
  const [reparto, setReparto] = useState<RepartoOut | null>(null);
  const [error, setError] = useState<string | null>(null);

  if (!ready || !user) return null;

  const addBeneficiario = async (b: Omit<BeneficiarioOut, "id">) => {
    setError(null);
    try {
      const created = await api<BeneficiarioOut>("/api/v1/sustitucion/beneficiarios", {
        method: "POST",
        json: { pensionado_id: pensionado, ...b },
      });
      setBeneficiarios((c) => [...c, created]);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error agregando beneficiario");
    }
  };

  const calcular = async (mesada: string) => {
    setError(null);
    try {
      const r = await api<RepartoOut>("/api/v1/sustitucion/calcular-reparto", {
        method: "POST",
        json: { pensionado_id: pensionado, periodo_id: pensionado, mesada, causante_pensionado: true },
      });
      setReparto(r);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error calculando reparto");
    }
  };

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Aportes · M07"
        title="Sustitución pensional"
        description="Reparto de mesada según Ley 100 art. 47 y Sentencia C-1035/08. Aplica LEGAL-09 (salud 12% pensionado) y LEGAL-10 (mesada 14)."
      />

      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">{error}</div>
      )}

      <Card className="p-7 mb-6">
        <Input label="Pensionado (UUID)" value={pensionado} onChange={(e) => setPensionado(e.target.value)} className="font-mono text-xs" />
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="p-7">
          <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">Agregar beneficiario</div>
          <BeneficiarioForm onSubmit={addBeneficiario} />

          <div className="mt-6 rule-top pt-5">
            <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-3">Beneficiarios registrados</div>
            {beneficiarios.length === 0 ? (
              <div className="text-sm text-ink-400 italic">Sin beneficiarios.</div>
            ) : (
              <div className="space-y-2">
                {beneficiarios.map((b) => (
                  <div key={b.id} className="flex items-center justify-between p-3 border border-cream-300">
                    <div>
                      <div className="text-sm text-ink-900 font-medium">{b.nombre}</div>
                      <div className="text-[11px] text-ink-400 font-mono">
                        {b.tipo} · {b.convivencia_anios}a convivencia
                      </div>
                    </div>
                    {b.invalidez && <Badge tone="danger">Invalidez</Badge>}
                  </div>
                ))}
              </div>
            )}
          </div>
        </Card>

        <Card className="p-7">
          <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">Calcular reparto</div>
          <RepartoForm onSubmit={calcular} disabled={beneficiarios.length === 0} />

          {reparto && (
            <div className="mt-6 rule-top pt-5">
              <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-2">Mesada base</div>
              <div className="font-display text-4xl text-ink-900 num mb-5">{fmtCOP(reparto.mesada)}</div>

              <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-3">Asignaciones</div>
              <div className="space-y-2">
                {reparto.asignaciones.map((a, i) => {
                  const beneficiario = beneficiarios.find((b) => b.id === a.beneficiario_id);
                  return (
                    <div key={i} className="flex items-center justify-between p-3 bg-cream-100 border border-cream-300">
                      <div>
                        <div className="text-sm text-ink-900">{beneficiario?.nombre ?? a.beneficiario_id.slice(0, 8)}</div>
                        <div className="text-[11px] text-ink-400 font-mono">{(parseFloat(a.proporcion) * 100).toFixed(2)}%</div>
                      </div>
                      <div className="font-mono text-base font-semibold text-terracotta-700">{fmtCOP(a.monto)}</div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </Card>
      </div>
    </AppShell>
  );
}

function BeneficiarioForm({ onSubmit }: { onSubmit: (b: Omit<BeneficiarioOut, "id">) => void }) {
  const [body, setBody] = useState({
    nombre: "",
    tipo: "CONYUGE",
    fecha_nacimiento: "",
    convivencia_anios: 0,
    tiempo_convivencia_dias: 0,
    estudiando: false,
    invalidez: false,
  });
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit(body);
        setBody({ ...body, nombre: "" });
      }}
      className="space-y-3"
    >
      <Input label="Nombre" value={body.nombre} onChange={(e) => setBody({ ...body, nombre: e.target.value })} required />
      <div className="grid grid-cols-2 gap-3">
        <Select
          label="Tipo"
          value={body.tipo}
          onChange={(e) => setBody({ ...body, tipo: e.target.value })}
          options={[
            { value: "CONYUGE", label: "Cónyuge" },
            { value: "COMPANERO_PERMANENTE", label: "Compañero permanente" },
            { value: "HIJO", label: "Hijo" },
            { value: "PADRE", label: "Padre" },
            { value: "HERMANO_INVALIDO", label: "Hermano inválido" },
          ]}
        />
        <Input label="Nacimiento" type="date" value={body.fecha_nacimiento} onChange={(e) => setBody({ ...body, fecha_nacimiento: e.target.value })} required />
      </div>
      <div className="grid grid-cols-2 gap-3">
        <Input label="Años convivencia" type="number" value={body.convivencia_anios} onChange={(e) => setBody({ ...body, convivencia_anios: parseInt(e.target.value || "0") })} />
        <Input label="Días convivencia" type="number" value={body.tiempo_convivencia_dias} onChange={(e) => setBody({ ...body, tiempo_convivencia_dias: parseInt(e.target.value || "0") })} />
      </div>
      <Button type="submit" variant="secondary" size="sm" className="w-full">
        <Plus size={14} /> Agregar
      </Button>
    </form>
  );
}

function RepartoForm({ onSubmit, disabled }: { onSubmit: (mesada: string) => void; disabled: boolean }) {
  const [m, setM] = useState("2000000");
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit(m);
      }}
      className="space-y-3"
    >
      <Input label="Mesada base (COP)" type="number" value={m} onChange={(e) => setM(e.target.value)} />
      <Button type="submit" disabled={disabled} className="w-full">
        <Calculator size={14} /> Calcular reparto
      </Button>
    </form>
  );
}
