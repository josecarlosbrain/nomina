"use client";
import { useState } from "react";
import { BookOpen, Search, FileText } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, EmptyState, Input, SectionHeader } from "@/components/ui";
import { api, fmtDate } from "@/lib/api";

interface Manual { id: string; cargo_id: string; version: number; proposito: string; es_borrador: boolean; vigencia_desde: string | null; codigo_dafp: string | null; }

export default function ManualesPage() {
  const [cargoId, setCargoId] = useState("");
  const [versiones, setVersiones] = useState<Manual[]>([]);

  async function buscar() {
    if (!cargoId) return;
    const data = await api(`/api/v1/manuales-funciones/${cargoId}/versiones`);
    setVersiones(data);
  }

  return (
    <AppShell>
      <SectionHeader title="Manuales de Funciones" description="Fichas de cargo, competencias, requisitos — Decreto 785/2005" />
      <div className="flex gap-3 mb-6">
        <Input placeholder="ID de cargo..." value={cargoId} onChange={(e) => setCargoId(e.target.value)} data-testid="mf-cargo-input" />
        <Button onClick={buscar} data-testid="mf-buscar-btn"><Search className="w-4 h-4 mr-1" /> Buscar</Button>
      </div>
      {versiones.length > 0 ? (
        <div className="space-y-3">
          {versiones.map((m) => (
            <Card key={m.id}>
              <div className="flex justify-between items-start">
                <div>
                  <h3 className="font-semibold">Versión {m.version}</h3>
                  <p className="text-sm text-neutral-500 mt-1">{m.proposito.slice(0, 120)}...</p>
                  {m.codigo_dafp && <p className="text-xs text-neutral-400 mt-1">DAFP: {m.codigo_dafp}</p>}
                </div>
                <div className="flex gap-2">
                  <Badge tone={m.es_borrador ? "warn" : "success"}>{m.es_borrador ? "Borrador" : "Publicado"}</Badge>
                  {m.vigencia_desde && <span className="text-xs text-neutral-500">Desde: {fmtDate(m.vigencia_desde)}</span>}
                </div>
              </div>
            </Card>
          ))}
        </div>
      ) : <EmptyState icon={BookOpen} title="Sin manuales" description="Busque por ID de cargo" />}
    </AppShell>
  );
}
