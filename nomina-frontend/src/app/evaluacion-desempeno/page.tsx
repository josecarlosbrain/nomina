"use client";

import { useEffect, useState } from "react";
import { Plus, BarChart3, Users, CheckCircle } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, EmptyState, SectionHeader } from "@/components/ui";
import { api, fmtDate } from "@/lib/api";

interface Periodo {
  id: string;
  nombre: string;
  fecha_inicio: string;
  fecha_fin: string;
  estado: string;
  peso_compromisos: number;
  peso_competencias: number;
}

const ESTADO_TONE: Record<string, "neutral" | "info" | "warn" | "success" | "danger"> = {
  configuracion: "neutral",
  concertacion: "info",
  seguimiento: "warn",
  calificacion: "success",
  cerrado: "neutral",
};

export default function EvaluacionPage() {
  const [periodos, setPeriodos] = useState<Periodo[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api<Periodo[]>("/api/v1/evaluacion/periodos")
      .then(setPeriodos)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  return (
    <AppShell>
      <SectionHeader title="Evaluación de Desempeño" description="Períodos, compromisos, competencias y calificaciones" />

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {periodos.map((p) => (
          <Card key={p.id}>
            <div className="flex justify-between items-start mb-3">
              <h3 className="font-semibold">{p.nombre}</h3>
              <Badge tone={ESTADO_TONE[p.estado] || "neutral"}>{p.estado}</Badge>
            </div>
            <div className="text-sm text-neutral-500 space-y-1">
              <p>{fmtDate(p.fecha_inicio)} — {fmtDate(p.fecha_fin)}</p>
              <p>Pesos: Compromisos {p.peso_compromisos}% / Competencias {p.peso_competencias}%</p>
            </div>
            <div className="mt-3 flex gap-2">
              <Button size="sm" variant="secondary" data-testid={`eval-periodo-${p.id}`}>
                <BarChart3 className="w-3 h-3 mr-1" /> Ver detalle
              </Button>
            </div>
          </Card>
        ))}
      </div>

      {!loading && periodos.length === 0 && (
        <EmptyState icon={Users} title="Sin períodos" description="Cree un período de evaluación para comenzar" />
      )}
    </AppShell>
  );
}
