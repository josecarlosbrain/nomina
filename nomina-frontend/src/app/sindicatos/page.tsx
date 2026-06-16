"use client";

import { useEffect, useState } from "react";
import { Plus, Users2 } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, EmptyState, Input, SectionHeader } from "@/components/ui";
import { api, ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Sindicato {
  id: string;
  codigo: string;
  nombre: string;
  convencion_vigente: boolean;
}

export default function SindicatosPage() {
  const { ready, user } = useAuth();
  const [items, setItems] = useState<Sindicato[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setError(null);
    try {
      const list = await api<Sindicato[]>("/api/v1/config/sindicatos");
      setItems(list);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando sindicatos");
    }
  };

  useEffect(() => {
    if (ready && user) load();
  }, [ready, user]);

  if (!ready || !user) return null;

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Configuración · M01"
        title="Sindicatos"
        description="Catálogo de organizaciones sindicales del tenant. Las que tienen convención colectiva vigente alimentan los conceptos convencionales del motor."
        action={
          <Button onClick={() => setShowForm((s) => !s)}>
            <Plus size={16} /> Nuevo sindicato
          </Button>
        }
      />

      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}

      {showForm && (
        <Card className="mb-6 p-7">
          <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">Nuevo sindicato</div>
          <Form
            onCreated={(s) => { setItems((c) => [...c, s]); setShowForm(false); }}
            onCancel={() => setShowForm(false)}
            setError={setError}
          />
        </Card>
      )}

      {items.length === 0 ? (
        <EmptyState title="Sin sindicatos registrados" description="El catálogo es opcional, solo se necesita si hay convenciones colectivas." />
      ) : (
        <div className="space-y-3">
          {items.map((s) => (
            <Card key={s.id} className="p-5 flex items-center justify-between hover:border-ink-900 transition-colors">
              <div className="flex items-center gap-4">
                <div className="w-11 h-11 bg-ink-900 text-cream-50 flex items-center justify-center">
                  <Users2 size={18} />
                </div>
                <div>
                  <div className="text-sm font-semibold text-ink-900">{s.nombre}</div>
                  <div className="text-[11px] text-ink-400 font-mono mt-0.5">{s.codigo}</div>
                </div>
              </div>
              {s.convencion_vigente ? (
                <Badge tone="success">Convención vigente</Badge>
              ) : (
                <Badge tone="neutral">Sin convención</Badge>
              )}
            </Card>
          ))}
        </div>
      )}
    </AppShell>
  );
}

function Form({ onCreated, onCancel, setError }: { onCreated: (s: Sindicato) => void; onCancel: () => void; setError: (e: string | null) => void }) {
  const [body, setBody] = useState({ codigo: "", nombre: "", convencion_vigente: false });
  return (
    <form
      onSubmit={async (e) => {
        e.preventDefault();
        setError(null);
        try {
          const s = await api<Sindicato>("/api/v1/config/sindicatos", { method: "POST", json: body });
          onCreated(s);
        } catch (err) {
          setError(err instanceof ApiError ? err.message : "Error creando sindicato");
        }
      }}
      className="grid grid-cols-1 md:grid-cols-3 gap-5"
    >
      <Input label="Código" value={body.codigo} onChange={(e) => setBody({ ...body, codigo: e.target.value.toUpperCase() })} required className="font-mono" />
      <div className="md:col-span-2">
        <Input label="Nombre" value={body.nombre} onChange={(e) => setBody({ ...body, nombre: e.target.value })} required />
      </div>
      <div className="md:col-span-3">
        <label className="flex items-center gap-3 px-3 py-2.5 border border-cream-300 bg-cream-50 cursor-pointer">
          <input
            type="checkbox"
            checked={body.convencion_vigente}
            onChange={(e) => setBody({ ...body, convencion_vigente: e.target.checked })}
            className="h-4 w-4 accent-terracotta-600"
          />
          <span className="text-sm text-ink-900">Tiene convención colectiva vigente</span>
        </label>
      </div>
      <div className="md:col-span-3 flex gap-3 pt-2">
        <Button type="submit">Crear</Button>
        <Button type="button" variant="ghost" onClick={onCancel}>Cancelar</Button>
      </div>
    </form>
  );
}
