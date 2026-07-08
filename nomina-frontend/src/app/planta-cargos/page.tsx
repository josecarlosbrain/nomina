"use client";
import { useEffect, useState } from "react";
import { Layers } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Card, EmptyState, SectionHeader } from "@/components/ui";
import { api } from "@/lib/api";

interface Grado { id: string; nivel: string; grado: string; denominacion: string; asignacion_basica: number; vigencia_desde: string; }

export default function PlantaCargosPage() {
  const [grados, setGrados] = useState<Grado[]>([]);
  useEffect(() => { api<Grado[]>("/api/v1/planta-cargos/grados").then(setGrados).catch(() => {}); }, []);

  return (
    <AppShell>
      <SectionHeader title="Planta de Cargos" description="Grados salariales, clasificación de empleos, nomenclatura DAFP" />
      {grados.length > 0 ? (
        <Card>
          <table className="w-full text-sm">
            <thead><tr className="border-b text-left"><th className="pb-2">Nivel</th><th className="pb-2">Grado</th><th className="pb-2">Denominación</th><th className="pb-2">Asignación Básica</th><th className="pb-2">Vigencia</th></tr></thead>
            <tbody>
              {grados.map((g) => (
                <tr key={g.id} className="border-b last:border-0">
                  <td className="py-2"><Badge tone="info">{g.nivel}</Badge></td>
                  <td className="py-2">{g.grado}</td>
                  <td className="py-2">{g.denominacion}</td>
                  <td className="py-2 font-medium">${g.asignacion_basica.toLocaleString()}</td>
                  <td className="py-2 text-neutral-500 text-xs">{g.vigencia_desde}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      ) : <EmptyState icon={Layers} title="Sin grados" description="Configure los grados salariales" />}
    </AppShell>
  );
}
