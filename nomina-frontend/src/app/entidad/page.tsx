"use client";

import { useEffect, useState } from "react";
import { Save } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Button, Card, Input, SectionHeader } from "@/components/ui";
import { api, ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Entidad {
  nit: string; razon_social: string; representante_legal: string;
  direccion: string; ciudad: string; telefono: string; email: string;
}

const EMPTY: Entidad = { nit: "", razon_social: "", representante_legal: "", direccion: "", ciudad: "", telefono: "", email: "" };

export default function EntidadPage() {
  const { ready, user } = useAuth();
  const [form, setForm] = useState<Entidad>(EMPTY);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const [loading, setLoading] = useState(false);

  const load = async () => {
    setLoading(true); setError(null);
    try { setForm(await api<Entidad>("/api/v1/entidad")); }
    catch (e) { if ((e as ApiError).status !== 404) setError(e instanceof ApiError ? e.message : "Error cargando entidad"); }
    finally { setLoading(false); }
  };

  useEffect(() => { if (ready && user) load(); }, [ready, user]);
  if (!ready || !user) return null;

  const guardar = async (e: React.FormEvent) => {
    e.preventDefault(); setError(null); setSuccess(false);
    try {
      await api("/api/v1/entidad", { method: "PUT", json: form });
      setSuccess(true); setTimeout(() => setSuccess(false), 3000);
    } catch (err) { setError(err instanceof ApiError ? err.message : "Error guardando entidad"); }
  };

  const upd = (field: keyof Entidad) => (e: React.ChangeEvent<HTMLInputElement>) =>
    setForm({ ...form, [field]: e.target.value });

  return (
    <AppShell>
      <SectionHeader eyebrow="Configuracion" title="Datos institucionales" description="Informacion general de la entidad empleadora." />
      {error && <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">{error}</div>}
      {success && <div className="mb-6 px-4 py-3 border border-jade-600/40 bg-jade-50 text-sm text-jade-700">Datos guardados correctamente.</div>}

      {loading ? <div className="h-32 skeleton" /> : (
        <Card className="p-7">
          <form onSubmit={guardar} className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <Input label="NIT" value={form.nit} onChange={upd("nit")} required />
            <Input label="Razon social" value={form.razon_social} onChange={upd("razon_social")} required />
            <div className="md:col-span-2">
              <Input label="Representante legal" value={form.representante_legal} onChange={upd("representante_legal")} required />
            </div>
            <Input label="Direccion" value={form.direccion} onChange={upd("direccion")} required />
            <Input label="Ciudad" value={form.ciudad} onChange={upd("ciudad")} required />
            <Input label="Telefono" value={form.telefono} onChange={upd("telefono")} required />
            <Input label="Email" type="email" value={form.email} onChange={upd("email")} required />
            <div className="md:col-span-2 pt-2">
              <Button type="submit"><Save size={16} /> Guardar cambios</Button>
            </div>
          </form>
        </Card>
      )}
    </AppShell>
  );
}
