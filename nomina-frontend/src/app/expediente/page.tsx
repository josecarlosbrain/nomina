"use client";
import { useState } from "react";
import { Upload, Search, FileText, Download, Trash2 } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, EmptyState, Input, Select, SectionHeader } from "@/components/ui";
import { api, fmtDate } from "@/lib/api";

interface Documento { id: string; nombre: string; tipo_documento: string; fecha_documento: string; content_type: string; tamano_bytes: number; }
const TIPOS = ["acta_posesion","resolucion","certificacion","soporte_formacion","evaluacion","acto_administrativo","otro"];

export default function ExpedientePage() {
  const [vincId, setVincId] = useState("");
  const [docs, setDocs] = useState<Documento[]>([]);
  const [total, setTotal] = useState(0);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function buscar() {
    if (!vincId) return;
    setLoading(true);
    setError("");
    try {
      const data = await api<{ items: Documento[]; total: number }>(`/api/v1/expediente/${vincId}/documentos`);
      setDocs(data.items || []);
      setTotal(data.total || 0);
    } catch (e: any) {
      setError(e.message || "Error al buscar documentos");
      setDocs([]);
    } finally {
      setLoading(false);
    }
  }

  async function descargar(docId: string) {
    try {
      const data = await api<{ download_url?: string }>(`/api/v1/expediente/documentos/${docId}/descargar`);
      if (data.download_url) window.open(data.download_url, "_blank");
    } catch {
      setError("Error al generar enlace de descarga");
    }
  }

  return (
    <AppShell>
      <SectionHeader title="Expediente Digital" description="Documentos del empleado almacenados en S3" />
      <div className="flex gap-3 mb-6">
        <Input placeholder="ID vinculación..." value={vincId} onChange={(e) => setVincId(e.target.value)} data-testid="exp-vinc-input" aria-label="ID de vinculación" />
        <Button onClick={buscar} loading={loading} data-testid="exp-buscar-btn"><Search className="w-4 h-4 mr-1" /> Buscar</Button>
      </div>
      {error && <p className="text-red-500 mb-4" role="alert">{error}</p>}
      {docs.length > 0 ? (
        <Card><div className="overflow-x-auto">
          <p className="text-sm text-neutral-500 mb-3">{total} documentos</p>
          <table className="w-full text-sm">
            <thead><tr className="border-b text-left"><th className="pb-2">Nombre</th><th className="pb-2">Tipo</th><th className="pb-2">Fecha</th><th className="pb-2">Tamaño</th><th className="pb-2"></th></tr></thead>
            <tbody>
              {docs.map((d) => (
                <tr key={d.id} className="border-b last:border-0">
                  <td className="py-2 font-medium">{d.nombre}</td>
                  <td className="py-2"><Badge tone="neutral">{d.tipo_documento}</Badge></td>
                  <td className="py-2">{fmtDate(d.fecha_documento)}</td>
                  <td className="py-2 text-neutral-500">{(d.tamano_bytes / 1024).toFixed(0)} KB</td>
                  <td className="py-2"><Button size="sm" variant="ghost" onClick={() => descargar(d.id)} data-testid={`exp-download-${d.id}`}><Download className="w-3 h-3" /></Button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div></Card>
      ) : <EmptyState icon={FileText} title="Sin documentos" description="Busque por vinculación" />}
    </AppShell>
  );
}
