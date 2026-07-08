"use client";
import { useEffect, useState } from "react";
import { Plus, Award } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, EmptyState, SectionHeader } from "@/components/ui";
import { api } from "@/lib/api";

interface Competencia { id: string; nombre: string; descripcion: string | null; tipo: string; nivel_jerarquico: string | null; activo: boolean; }

export default function CompetenciasPage() {
  const [items, setItems] = useState<Competencia[]>([]);
  useEffect(() => { api<Competencia[]>("/api/v1/competencias").then(setItems).catch(() => {}); }, []);

  return (
    <AppShell>
      <SectionHeader title="Catálogo de Competencias" description="Competencias compartidas entre evaluación y manuales de funciones" />
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {items.map((c) => (
          <Card key={c.id}>
            <h3 className="font-semibold">{c.nombre}</h3>
            <div className="flex gap-2 mt-1">
              <Badge tone="info">{c.tipo}</Badge>
              {c.nivel_jerarquico && <Badge tone="neutral">{c.nivel_jerarquico}</Badge>}
            </div>
            {c.descripcion && <p className="text-xs text-neutral-500 mt-2">{c.descripcion}</p>}
          </Card>
        ))}
      </div>
      {items.length === 0 && <EmptyState icon={Award} title="Sin competencias" description="Agregue competencias al catálogo" />}
    </AppShell>
  );
}
