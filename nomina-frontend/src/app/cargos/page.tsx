"use client";

import { useEffect, useState } from "react";
import { Plus, Briefcase } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, EmptyState, Input, Select, SectionHeader } from "@/components/ui";
import { api, ApiError, fmtCOP, fmtDate } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Cargo {
  id: string;
  codigo: string;
  denominacion: string;
  nivel: "DIRECTIVO" | "ASESOR" | "PROFESIONAL" | "TECNICO" | "ASISTENCIAL";
  grado_salarial: string;
  asignacion_basica: number;
  clase_riesgo_arl: string;
  vigencia_desde: string;
  vigencia_hasta: string | null;
}

const NIVEL_TONE: Record<Cargo["nivel"], "neutral" | "info" | "warn" | "success" | "danger"> = {
  DIRECTIVO: "danger",
  ASESOR: "warn",
  PROFESIONAL: "info",
  TECNICO: "success",
  ASISTENCIAL: "neutral",
};

export default function CargosPage() {
  const { ready, user } = useAuth();
  const [items, setItems] = useState<Cargo[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const list = await api<Cargo[]>("/api/v1/maestros/cargos");
      setItems(list);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando cargos");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (ready && user) load();
  }, [ready, user]);

  if (!ready || !user) return null;

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Operación · M01"
        title="Cargos y nomenclátor"
        description="Catálogo de cargos con asignación básica, grado salarial, clase de riesgo ARL y vigencia. Cada cambio crea un registro nuevo (snapshot inmutable BR-M01-04)."
        action={
          <Button onClick={() => setShowForm((s) => !s)}>
            <Plus size={16} /> Nuevo cargo
          </Button>
        }
      />

      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}

      {showForm && <CargoForm onCreated={(c) => { setItems((cur) => [c, ...cur]); setShowForm(false); }} onCancel={() => setShowForm(false)} setError={setError} />}

      {loading ? (
        <div className="h-32 skeleton" />
      ) : items.length === 0 ? (
        <EmptyState title="Sin cargos en el catálogo" description="Crea el primer cargo del nomenclátor del tenant." />
      ) : (
        <Card className="overflow-hidden">
          <table className="w-full">
            <thead className="bg-cream-100 rule-bottom">
              <tr className="text-left text-[10px] uppercase tracking-[0.14em] text-ink-500">
                <th className="px-5 py-3 font-semibold">Cargo</th>
                <th className="px-5 py-3 font-semibold">Nivel · Grado</th>
                <th className="px-5 py-3 font-semibold">Asignación básica</th>
                <th className="px-5 py-3 font-semibold">Vigencia</th>
                <th className="px-5 py-3 font-semibold text-right">ARL</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-cream-300">
              {items.map((c) => (
                <tr key={c.id} className="hover:bg-cream-100/50 transition-colors">
                  <td className="px-5 py-4">
                    <div className="flex items-center gap-3">
                      <Briefcase size={16} className="text-ink-400" />
                      <div>
                        <div className="text-sm text-ink-900 font-medium">{c.denominacion}</div>
                        <div className="text-[11px] text-ink-400 font-mono">{c.codigo}</div>
                      </div>
                    </div>
                  </td>
                  <td className="px-5 py-4">
                    <Badge tone={NIVEL_TONE[c.nivel]}>{c.nivel}</Badge>
                    <span className="ml-2 text-[11px] text-ink-500 font-mono">G{c.grado_salarial}</span>
                  </td>
                  <td className="px-5 py-4 font-mono text-sm text-ink-900 num">{fmtCOP(c.asignacion_basica)}</td>
                  <td className="px-5 py-4 text-xs text-ink-500">
                    {fmtDate(c.vigencia_desde)}
                    {c.vigencia_hasta ? ` → ${fmtDate(c.vigencia_hasta)}` : <span className="text-jade-500"> · vigente</span>}
                  </td>
                  <td className="px-5 py-4 text-right text-[11px] font-mono text-ink-500">{c.clase_riesgo_arl}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
    </AppShell>
  );
}

function CargoForm({
  onCreated,
  onCancel,
  setError,
}: {
  onCreated: (c: Cargo) => void;
  onCancel: () => void;
  setError: (e: string | null) => void;
}) {
  const [body, setBody] = useState({
    codigo: "",
    denominacion: "",
    nivel: "PROFESIONAL",
    grado_salarial: "10",
    asignacion_basica: 2000000,
    clase_riesgo_arl: "I",
    vigencia_desde: "",
    vigencia_hasta: null as string | null,
  });

  return (
    <Card className="mb-8 p-7">
      <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">Nuevo cargo</div>
      <form
        onSubmit={async (e) => {
          e.preventDefault();
          setError(null);
          try {
            const c = await api<Cargo>("/api/v1/maestros/cargos", { method: "POST", json: body });
            onCreated(c);
          } catch (err) {
            setError(err instanceof ApiError ? err.message : "Error creando cargo");
          }
        }}
        className="grid grid-cols-1 md:grid-cols-3 gap-5"
      >
        <Input label="Código" value={body.codigo} onChange={(e) => setBody({ ...body, codigo: e.target.value })} required />
        <div className="md:col-span-2">
          <Input label="Denominación" value={body.denominacion} onChange={(e) => setBody({ ...body, denominacion: e.target.value })} required />
        </div>
        <Select
          label="Nivel"
          value={body.nivel}
          onChange={(e) => setBody({ ...body, nivel: e.target.value })}
          options={[
            { value: "DIRECTIVO", label: "Directivo" },
            { value: "ASESOR", label: "Asesor" },
            { value: "PROFESIONAL", label: "Profesional" },
            { value: "TECNICO", label: "Técnico" },
            { value: "ASISTENCIAL", label: "Asistencial" },
          ]}
        />
        <Input label="Grado salarial" value={body.grado_salarial} onChange={(e) => setBody({ ...body, grado_salarial: e.target.value })} required />
        <Input label="Asignación básica (COP)" type="number" value={body.asignacion_basica} onChange={(e) => setBody({ ...body, asignacion_basica: parseFloat(e.target.value || "0") })} required />
        <Select
          label="Clase ARL"
          value={body.clase_riesgo_arl}
          onChange={(e) => setBody({ ...body, clase_riesgo_arl: e.target.value })}
          options={[
            { value: "I", label: "I — Mínimo" },
            { value: "II", label: "II — Bajo" },
            { value: "III", label: "III — Medio" },
            { value: "IV", label: "IV — Alto" },
            { value: "V", label: "V — Máximo" },
          ]}
        />
        <Input label="Vigencia desde" type="date" value={body.vigencia_desde} onChange={(e) => setBody({ ...body, vigencia_desde: e.target.value })} required />
        <Input label="Vigencia hasta (opcional)" type="date" value={body.vigencia_hasta ?? ""} onChange={(e) => setBody({ ...body, vigencia_hasta: e.target.value || null })} />
        <div className="md:col-span-3 flex gap-3 pt-2">
          <Button type="submit">Crear cargo</Button>
          <Button type="button" variant="ghost" onClick={onCancel}>Cancelar</Button>
        </div>
      </form>
    </Card>
  );
}
