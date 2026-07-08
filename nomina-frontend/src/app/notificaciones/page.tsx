"use client";
import { useEffect, useState } from "react";
import { Bell, Check } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, EmptyState, SectionHeader } from "@/components/ui";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Notificacion { id: string; tipo: string; mensaje: string; referencia: string | null; leida: boolean; }
const TIPO_TONE: Record<string, "info"|"warn"|"danger"|"neutral"> = { vencimiento:"warn", aprobacion_pendiente:"info", evaluacion:"info", dotacion:"neutral", informativa:"neutral" };

export default function NotificacionesPage() {
  const { user } = useAuth();
  const [items, setItems] = useState<Notificacion[]>([]);
  useEffect(() => {
    if (user?.sub) api<Notificacion[]>(`/api/v1/notificaciones/pendientes?usuario_id=${user.sub}`).then(setItems).catch(() => {});
  }, [user]);

  async function marcarLeida(id: string) {
    await api(`/api/v1/notificaciones/${id}/leer`, { method: "PATCH" });
    setItems((prev) => prev.filter((n) => n.id !== id));
  }

  return (
    <AppShell>
      <SectionHeader title="Notificaciones" description="Alertas y avisos pendientes" />
      {items.length > 0 ? (
        <div className="space-y-2">
          {items.map((n) => (
            <Card key={n.id} className="flex justify-between items-center">
              <div>
                <Badge tone={TIPO_TONE[n.tipo] || "neutral"}>{n.tipo}</Badge>
                <p className="mt-1 text-sm">{n.mensaje}</p>
              </div>
              <Button size="sm" variant="ghost" onClick={() => marcarLeida(n.id)} data-testid={`notif-leer-${n.id}`}><Check className="w-4 h-4" /></Button>
            </Card>
          ))}
        </div>
      ) : <EmptyState icon={Bell} title="Sin notificaciones" description="No tiene notificaciones pendientes" />}
    </AppShell>
  );
}
