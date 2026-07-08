"use client";
import { useEffect, useState } from "react";
import { Building2, Plus, Check, X } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, EmptyState, Input, SectionHeader } from "@/components/ui";
import { api } from "@/lib/api";

interface Empresa {
  id: string;
  nombre: string;
  nit: string;
  activa: boolean;
  admin_email: string;
}

export default function EmpresasPage() {
  const [empresas, setEmpresas] = useState<Empresa[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [saving, setSaving] = useState(false);

  async function load() {
    setLoading(true);
    try {
      const data = await api<Empresa[]>("/api/v1/admin/empresas");
      setEmpresas(data);
    } catch (e: any) {
      setError(e.message || "Error cargando empresas");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(); }, []);

  async function crear(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setSaving(true);
    setError("");
    const fd = new FormData(e.currentTarget);
    try {
      await api("/api/v1/admin/empresas", {
        method: "POST",
        json: {
          nombre: fd.get("nombre"),
          nit: fd.get("nit"),
          admin_email: fd.get("admin_email"),
          admin_password: fd.get("admin_password"),
          admin_nombre: fd.get("admin_nombre") || "Administrador",
        },
      });
      setShowForm(false);
      load();
    } catch (e: any) {
      setError(e.message || "Error al crear empresa");
    } finally {
      setSaving(false);
    }
  }

  async function toggleActiva(id: string, activa: boolean) {
    try {
      await api(`/api/v1/admin/empresas/${id}`, {
        method: "PATCH",
        json: { activa: !activa },
      });
      load();
    } catch (e: any) {
      setError(e.message || "Error al actualizar");
    }
  }

  return (
    <AppShell>
      <SectionHeader
        title="Empresas"
        description="Gestión de empresas (tenants) del sistema"
        action={
          <Button onClick={() => setShowForm(!showForm)} data-testid="emp-nueva-btn">
            <Plus className="w-4 h-4 mr-1" /> Nueva empresa
          </Button>
        }
      />

      {error && <p className="text-red-500 mb-4" role="alert">{error}</p>}

      {showForm && (
        <Card className="mb-6">
          <h3 className="font-semibold mb-4">Nueva Empresa</h3>
          <form onSubmit={crear} className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input name="nombre" placeholder="Nombre de la empresa" required aria-label="Nombre" />
            <Input name="nit" placeholder="NIT" required aria-label="NIT" />
            <Input name="admin_email" type="email" placeholder="Email del administrador" required aria-label="Email admin" />
            <Input name="admin_password" type="password" placeholder="Contraseña del administrador" required aria-label="Contraseña admin" />
            <Input name="admin_nombre" placeholder="Nombre del administrador" aria-label="Nombre admin" />
            <div className="flex gap-2 items-end">
              <Button type="submit" loading={saving} data-testid="emp-guardar-btn">Crear empresa</Button>
              <Button type="button" variant="secondary" onClick={() => setShowForm(false)}>Cancelar</Button>
            </div>
          </form>
        </Card>
      )}

      {loading ? (
        <p className="text-neutral-500">Cargando...</p>
      ) : empresas.length > 0 ? (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b text-left">
                <th className="pb-2">Nombre</th>
                <th className="pb-2">NIT</th>
                <th className="pb-2">Admin</th>
                <th className="pb-2">Estado</th>
                <th className="pb-2"></th>
              </tr>
            </thead>
            <tbody>
              {empresas.map((emp) => (
                <tr key={emp.id} className="border-b last:border-0">
                  <td className="py-3 font-medium">{emp.nombre}</td>
                  <td className="py-3">{emp.nit}</td>
                  <td className="py-3 text-neutral-500">{emp.admin_email}</td>
                  <td className="py-3">
                    <Badge tone={emp.activa ? "success" : "danger"}>
                      {emp.activa ? "Activa" : "Inactiva"}
                    </Badge>
                  </td>
                  <td className="py-3">
                    <Button
                      size="sm"
                      variant="ghost"
                      onClick={() => toggleActiva(emp.id, emp.activa)}
                      data-testid={`emp-toggle-${emp.id}`}
                    >
                      {emp.activa ? <X className="w-3 h-3" /> : <Check className="w-3 h-3" />}
                      {emp.activa ? " Desactivar" : " Activar"}
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <EmptyState icon={Building2} title="Sin empresas" description="Cree la primera empresa para comenzar" />
      )}
    </AppShell>
  );
}
