"use client";

import { useCallback, useState } from "react";
import { Download } from "lucide-react";
import { ModulePage, StatGrid } from "@/components/module-page";
import { Card, Input, Button } from "@/components/ui";
import { api, ApiError, fmtCOP } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Casilla {
  casilla: string;
  label: string;
  valor: number;
}

interface Cert220Response {
  anio_gravable: number;
  trabajador_documento: string;
  trabajador_nombre: string;
  casillas: Casilla[];
  total_ingresos: number;
  total_aportes_obligatorios: number;
  total_retencion: number;
}

export default function Cert220Page() {
  const { ready, user } = useAuth();
  const [anio, setAnio] = useState("2025");
  const [doc, setDoc] = useState("");
  const [nombre, setNombre] = useState("");
  const [resultado, setResultado] = useState<Cert220Response | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const generar = useCallback(async () => {
    if (!doc.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const res = await api<Cert220Response>("/api/v1/certificado-220/generar", {
        method: "POST",
        json: {
          anio_gravable: Number(anio),
          trabajador_documento: doc.trim(),
          trabajador_nombre: nombre.trim(),
        },
      });
      setResultado(res);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error generando certificado");
      setResultado(null);
    } finally {
      setLoading(false);
    }
  }, [anio, doc, nombre]);

  if (!ready || !user) return null;

  const totalIngresos = resultado?.total_ingresos ?? 0;
  const totalAportes = resultado?.total_aportes_obligatorios ?? 0;
  const totalRetencion = resultado?.total_retencion ?? 0;

  return (
    <ModulePage
      eyebrow="Tributario · M28"
      title="Certificado de Ingresos y Retenciones · F220"
      description="Generación del Formulario 220 DIAN por año gravable. Plazo límite: 31 de marzo del año siguiente."
      legalNotes={["Art. 378 ET", "Res. DIAN vigente", "Plazo 31/03"]}
    >
      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}

      <Card className="p-7 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Input label="Año gravable" type="number" value={anio} onChange={(e) => setAnio(e.target.value)} />
          <Input label="Documento empleado" value={doc} onChange={(e) => setDoc(e.target.value)} />
          <Input label="Nombre empleado" value={nombre} onChange={(e) => setNombre(e.target.value)} />
          <div className="flex items-end">
            <Button className="w-full" onClick={generar} loading={loading} disabled={!doc.trim()}>
              <Download size={16} /> Generar F220
            </Button>
          </div>
        </div>
      </Card>

      <StatGrid
        stats={[
          { label: "Total ingresos", value: fmtCOP(totalIngresos) },
          { label: "Aportes obligatorios", value: fmtCOP(totalAportes) },
          { label: "Retención practicada", value: fmtCOP(totalRetencion) },
          { label: "Año", value: anio },
        ]}
      />

      <Card className="p-7">
        <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">
          Casillas F220
        </div>
        <div className="space-y-2 text-sm">
          {resultado && resultado.casillas.length > 0 ? (
            resultado.casillas.map((c) => (
              <Row key={c.casilla} label={`${c.casilla} — ${c.label}`} value={c.valor} bold={c.casilla === "c87"} />
            ))
          ) : (
            <div className="text-ink-400 text-xs py-4">
              Ingrese el documento del empleado y presione Generar para ver las casillas.
            </div>
          )}
        </div>
      </Card>
    </ModulePage>
  );
}

function Row({ label, value, bold }: { label: string; value: number; bold?: boolean }) {
  return (
    <div className={`flex justify-between py-2 border-b border-cream-200 last:border-0 ${bold ? "font-semibold text-ink-900" : "text-ink-700"}`}>
      <span>{label}</span>
      <span className="num">{fmtCOP(value)}</span>
    </div>
  );
}
