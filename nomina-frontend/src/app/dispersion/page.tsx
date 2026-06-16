"use client";

import { useCallback, useEffect, useState } from "react";
import { Send, Download } from "lucide-react";
import { ModulePage, StatGrid } from "@/components/module-page";
import { Card, Select, Button, Badge } from "@/components/ui";
import { api, ApiError, fmtCOP, API_BASE } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Periodo {
  id: string;
  fecha_inicio: string;
  fecha_fin: string;
  estado: string;
}

interface DispersionResult {
  id: string;
  n_empleados: number;
  total_neto: number;
  empleados_sin_cuenta: number;
  formato: string;
  estado: string;
  archivo_nombre: string | null;
  rechazos: number;
}

const FORMATOS = [
  { value: "BANCOLOMBIA_PAB", label: "Bancolombia PAB" },
  { value: "BOGOTA_TXT", label: "Banco de Bogota TXT" },
  { value: "DAVIVIENDA_CSV", label: "Davivienda CSV" },
  { value: "BBVA_PGP", label: "BBVA PGP" },
  { value: "AGRARIO_TXT", label: "Banco Agrario TXT" },
  { value: "ACH_GENERICO", label: "ACH generico" },
  { value: "PAIN001_ISO20022", label: "PAIN.001 ISO 20022" },
];

export default function DispersionPage() {
  const { ready, user } = useAuth();
  const [periodos, setPeriodos] = useState<Periodo[]>([]);
  const [periodoId, setPeriodoId] = useState("");
  const [formato, setFormato] = useState("BANCOLOMBIA_PAB");
  const [result, setResult] = useState<DispersionResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadPeriodos = useCallback(async () => {
    try {
      const ps = await api<Periodo[]>("/api/v1/periodos?estado=APROBADO,CERRADO");
      setPeriodos(ps);
      if (ps.length > 0) setPeriodoId(ps[0].id);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando periodos");
    }
  }, []);

  useEffect(() => {
    if (ready && user) loadPeriodos();
  }, [ready, user, loadPeriodos]);

  const generarArchivo = async () => {
    if (!periodoId) return;
    setLoading(true);
    setError(null);
    try {
      const hoy = new Date().toISOString().split("T")[0];
      const res = await api<DispersionResult>("/api/v1/dispersion/generar", {
        method: "POST",
        json: {
          periodo_id: periodoId,
          formato,
          banco_pagador: "BANCOLOMBIA",
          fecha_pago: hoy,
          numero_nomina: "001",
        },
      });
      setResult(res);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error generando archivo");
    } finally {
      setLoading(false);
    }
  };

  const descargar = async () => {
    if (!result) return;
    try {
      const token = localStorage.getItem("nomina:access_token");
      const res = await fetch(`${API_BASE}/api/v1/dispersion/${result.id}/descargar`, {
        headers: {
          ...(token ? { authorization: `Bearer ${token}` } : {}),
        },
      });
      if (!res.ok) throw new Error("Error descargando archivo");
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = result.archivo_nombre ?? `dispersion-${result.id}.txt`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error descargando archivo");
    }
  };

  const estado = result?.estado ?? "BORRADOR";
  const nEmpleados = result?.n_empleados ?? 0;
  const totalNeto = result?.total_neto ?? 0;
  const rechazos = result?.rechazos ?? 0;

  return (
    <ModulePage
      eyebrow="Cierre · M26"
      title="Dispersion bancaria"
      description="Generacion de archivos planos y XML ISO 20022 para dispersion masiva. Soporte para 7 formatos bancarios y registro de rechazos."
      legalNotes={["ACH Colombia", "ISO 20022 PAIN.001", "Ancho fijo 114 chars"]}
    >
      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}

      <StatGrid
        stats={[
          { label: "Empleados", value: nEmpleados || "—" },
          { label: "Total neto", value: totalNeto ? fmtCOP(totalNeto) : "—" },
          { label: "Rechazos", value: rechazos },
          { label: "Estado", value: estado },
        ]}
      />

      <Card className="p-7 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-4">
          <Select
            label="Periodo"
            value={periodoId}
            onChange={(e) => setPeriodoId(e.target.value)}
            options={periodos.map((p) => ({
              value: p.id,
              label: `${p.fecha_inicio} – ${p.fecha_fin} (${p.estado})`,
            }))}
          />
          <Select
            label="Formato bancario"
            value={formato}
            onChange={(e) => setFormato(e.target.value)}
            options={FORMATOS}
          />
          <div className="flex items-end">
            <Button onClick={generarArchivo} loading={loading} className="w-full">
              <Download size={16} /> Generar archivo
            </Button>
          </div>
          <div className="flex items-end">
            <Button
              onClick={descargar}
              className="w-full"
              variant="secondary"
              disabled={!result}
            >
              <Send size={16} /> Descargar
            </Button>
          </div>
        </div>

        {result && result.empleados_sin_cuenta > 0 && (
          <div className="mt-3 px-4 py-2 bg-terracotta-50 border border-terracotta-200 text-sm text-terracotta-700">
            {result.empleados_sin_cuenta} empleado(s) sin cuenta bancaria asignada - excluidos del archivo.
          </div>
        )}
      </Card>

      <Card className="p-7">
        <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-3">
          Pagos complementarios
        </div>
        <div className="flex flex-wrap gap-2">
          <Badge tone="info">Operadoras libranza (agrupado por RUNEOL)</Badge>
          <Badge tone="info">Pagos de embargos a juzgados</Badge>
          <Badge tone="info">Parafiscales PILA</Badge>
        </div>
        <div className="mt-4 text-xs text-ink-500">
          Exclusiones automaticas: sin cuenta bancaria, sin banco asignado, neto &le; 0.
        </div>
      </Card>
    </ModulePage>
  );
}
