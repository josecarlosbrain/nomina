"use client";

import { useEffect, useState } from "react";
import { Plus, Globe, Building } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, EmptyState, Input, SectionHeader } from "@/components/ui";
import { api, ApiError, fmtDate, fmtNum } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Parametro {
  id: string;
  tenant_id: string | null;
  codigo: string;
  valor: number;
  vigencia_desde: string;
  vigencia_hasta: string | null;
  documento_soporte: string;
}

export default function ParametrosPage() {
  const { ready, user } = useAuth();
  const [items, setItems] = useState<Parametro[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const list = await api<Parametro[]>("/api/v1/config/parametros");
      setItems(list);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando parámetros");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (ready && user) load();
  }, [ready, user]);

  if (!ready || !user) return null;

  // Group: globales (tenant_id null) vs overrides
  const globales = items.filter((p) => p.tenant_id === null);
  const overrides = items.filter((p) => p.tenant_id !== null);

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Configuración · M01"
        title={
          <>
            Parámetros
            <br />
            <span className="italic text-terracotta-600">normativos</span>
          </>
        }
        description="SMLMV, UVT, tarifas SS, topes y todos los valores legales que alimentan el motor de cálculo. Los globales son la fuente del MinTrabajo; los overrides del tenant siempre deben ser ≥ al global."
        action={
          <Button onClick={() => setShowForm((s) => !s)}>
            <Plus size={16} /> Nuevo parámetro
          </Button>
        }
      />

      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}

      {showForm && <ParametroForm onCreated={(p) => { setItems((c) => [p, ...c]); setShowForm(false); }} onCancel={() => setShowForm(false)} setError={setError} />}

      {loading ? (
        <div className="h-32 skeleton" />
      ) : items.length === 0 ? (
        <EmptyState title="Sin parámetros cargados" description="Crea el primer parámetro normativo." />
      ) : (
        <div className="space-y-10">
          <ParamSection title="Parámetros globales" subtitle="Fuente: MinTrabajo / DIAN — visibles a todos los tenants" items={globales} icon={Globe} />
          {overrides.length > 0 && (
            <ParamSection title="Overrides del tenant" subtitle="Valores específicos del tenant — siempre ≥ global" items={overrides} icon={Building} />
          )}
        </div>
      )}
    </AppShell>
  );
}

function ParamSection({
  title,
  subtitle,
  items,
  icon: Icon,
}: {
  title: string;
  subtitle: string;
  items: Parametro[];
  icon: typeof Globe;
}) {
  return (
    <div>
      <div className="flex items-center gap-3 mb-4">
        <Icon size={18} className="text-ink-500" />
        <div>
          <div className="text-[11px] uppercase tracking-[0.18em] text-terracotta-600 font-semibold">{title}</div>
          <div className="text-xs text-ink-400">{subtitle}</div>
        </div>
      </div>
      <Card className="overflow-hidden">
        <table className="w-full">
          <thead className="bg-cream-100 rule-bottom">
            <tr className="text-left text-[10px] uppercase tracking-[0.14em] text-ink-500">
              <th className="px-5 py-3 font-semibold">Código</th>
              <th className="px-5 py-3 font-semibold text-right">Valor</th>
              <th className="px-5 py-3 font-semibold">Vigencia</th>
              <th className="px-5 py-3 font-semibold">Soporte</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-cream-300">
            {items.map((p) => (
              <tr key={p.id} className="hover:bg-cream-100/50 transition-colors">
                <td className="px-5 py-3.5">
                  <div className="font-mono text-sm text-ink-900 font-semibold">{p.codigo}</div>
                </td>
                <td className="px-5 py-3.5 text-right font-mono text-base text-ink-900 num">
                  {p.valor < 10 ? p.valor.toFixed(4) : fmtNum(p.valor, 0)}
                </td>
                <td className="px-5 py-3.5 text-xs text-ink-500">
                  {fmtDate(p.vigencia_desde)}
                  {p.vigencia_hasta ? ` → ${fmtDate(p.vigencia_hasta)}` : <Badge tone="success" className="ml-2">vigente</Badge>}
                </td>
                <td className="px-5 py-3.5 text-xs text-ink-400 italic">{p.documento_soporte}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </div>
  );
}

function ParametroForm({
  onCreated,
  onCancel,
  setError,
}: {
  onCreated: (p: Parametro) => void;
  onCancel: () => void;
  setError: (e: string | null) => void;
}) {
  const [body, setBody] = useState({
    codigo: "",
    valor: 0,
    vigencia_desde: "",
    vigencia_hasta: null as string | null,
    documento_soporte: "",
    global_param: false,
  });

  return (
    <Card className="mb-8 p-7">
      <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">Nuevo parámetro</div>
      <form
        onSubmit={async (e) => {
          e.preventDefault();
          setError(null);
          try {
            const p = await api<Parametro>("/api/v1/config/parametros", { method: "POST", json: body });
            onCreated(p);
          } catch (err) {
            setError(err instanceof ApiError ? err.message : "Error creando parámetro");
          }
        }}
        className="grid grid-cols-1 md:grid-cols-3 gap-5"
      >
        <Input label="Código" value={body.codigo} onChange={(e) => setBody({ ...body, codigo: e.target.value.toUpperCase() })} required className="font-mono" />
        <Input label="Valor" type="number" step="any" value={body.valor} onChange={(e) => setBody({ ...body, valor: parseFloat(e.target.value || "0") })} required />
        <div>
          <span className="block text-[11px] uppercase tracking-[0.14em] text-ink-500 mb-1.5 font-medium">Alcance</span>
          <label className="flex items-center gap-3 px-3 py-2.5 border border-cream-300 bg-cream-50 cursor-pointer">
            <input
              type="checkbox"
              checked={body.global_param}
              onChange={(e) => setBody({ ...body, global_param: e.target.checked })}
              className="h-4 w-4 accent-terracotta-600"
            />
            <span className="text-sm text-ink-900">Global (todos los tenants)</span>
          </label>
        </div>
        <Input label="Vigencia desde" type="date" value={body.vigencia_desde} onChange={(e) => setBody({ ...body, vigencia_desde: e.target.value })} required />
        <Input label="Vigencia hasta (opcional)" type="date" value={body.vigencia_hasta ?? ""} onChange={(e) => setBody({ ...body, vigencia_hasta: e.target.value || null })} />
        <Input label="Soporte normativo" value={body.documento_soporte} onChange={(e) => setBody({ ...body, documento_soporte: e.target.value })} placeholder="Ej: Decreto 1572/2025" />
        <div className="md:col-span-3 flex gap-3 pt-2">
          <Button type="submit">Crear</Button>
          <Button type="button" variant="ghost" onClick={onCancel}>Cancelar</Button>
        </div>
      </form>
    </Card>
  );
}
