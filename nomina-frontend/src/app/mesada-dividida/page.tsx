"use client";

import { useCallback, useState } from "react";
import { Calculator, Plus, Trash2 } from "lucide-react";
import { ModulePage, StatGrid } from "@/components/module-page";
import { Card, Input, Select, Button, Badge } from "@/components/ui";
import { api, ApiError, fmtCOP } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface CuotaCompartida {
  concepto: string;
  valor: number;
  porcentaje: number;
}

interface CompartidaResponse {
  periodo: string;
  titular_doc: string;
  titular_nombre: string;
  valor_total: number;
  cuotas: CuotaCompartida[];
}

interface Beneficiario {
  documento: string;
  nombre: string;
  tipo: "CONYUGE" | "HIJO";
  vigente: boolean;
}

interface CuotaSustitucion {
  beneficiario_documento: string;
  beneficiario_nombre: string;
  tipo: string;
  valor: number;
  porcentaje: number;
}

interface SustitucionResponse {
  periodo: string;
  valor_total: number;
  cuotas: CuotaSustitucion[];
}

export default function MesadaDivididaPage() {
  const { ready, user } = useAuth();
  const [modo, setModo] = useState<"COMPARTIDA" | "SUSTITUCION">("COMPARTIDA");
  const [periodo, setPeriodo] = useState("2026-04");
  const [total, setTotal] = useState("2000000");
  const [pctEmpleador, setPctEmpleador] = useState("30");

  // Compartida fields
  const [titularDoc, setTitularDoc] = useState("");
  const [titularNombre, setTitularNombre] = useState("");

  // Sustitucion beneficiarios
  const [beneficiarios, setBeneficiarios] = useState<Beneficiario[]>([]);
  const [benDoc, setBenDoc] = useState("");
  const [benNombre, setBenNombre] = useState("");
  const [benTipo, setBenTipo] = useState<"CONYUGE" | "HIJO">("CONYUGE");

  // Results
  const [compartidaResult, setCompartidaResult] = useState<CompartidaResponse | null>(null);
  const [sustitucionResult, setSustitucionResult] = useState<SustitucionResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const agregarBeneficiario = () => {
    if (!benDoc.trim() || !benNombre.trim()) return;
    setBeneficiarios((prev) => [
      ...prev,
      { documento: benDoc.trim(), nombre: benNombre.trim(), tipo: benTipo, vigente: true },
    ]);
    setBenDoc("");
    setBenNombre("");
  };

  const removeBeneficiario = (index: number) => {
    setBeneficiarios((prev) => prev.filter((_, i) => i !== index));
  };

  const calcular = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      if (modo === "COMPARTIDA") {
        const res = await api<CompartidaResponse>("/api/v1/mesada/compartida", {
          method: "POST",
          json: {
            periodo,
            titular_doc: titularDoc.trim(),
            titular_nombre: titularNombre.trim(),
            valor_total: Number(total),
            pct_empleador: Number(pctEmpleador) / 100,
          },
        });
        setCompartidaResult(res);
        setSustitucionResult(null);
      } else {
        const res = await api<SustitucionResponse>("/api/v1/mesada/sustitucion", {
          method: "POST",
          json: {
            periodo,
            valor_total: Number(total),
            beneficiarios,
          },
        });
        setSustitucionResult(res);
        setCompartidaResult(null);
      }
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error calculando mesada");
    } finally {
      setLoading(false);
    }
  }, [modo, periodo, total, pctEmpleador, titularDoc, titularNombre, beneficiarios]);

  const vTotal = Number(total);
  const vEmp = Math.round((vTotal * Number(pctEmpleador)) / 100);
  const vFondo = vTotal - vEmp;

  if (!ready || !user) return null;

  return (
    <ModulePage
      eyebrow="Aportes · M20"
      title="Mesada pensional dividida"
      description="División de mesada entre empleador y fondo (pensión compartida), o entre cónyuge e hijos (sustitución pensional)."
      legalNotes={["Ley 100/1993", "Art. 47 L100", "Ley 797/2003"]}
    >
      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}

      <Card className="p-7 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
          <Select
            label="Modo"
            value={modo}
            onChange={(e) => {
              setModo(e.target.value as "COMPARTIDA" | "SUSTITUCION");
              setCompartidaResult(null);
              setSustitucionResult(null);
            }}
            options={[
              { value: "COMPARTIDA", label: "Pensión compartida" },
              { value: "SUSTITUCION", label: "Sustitución pensional" },
            ]}
          />
          <Input label="Período" value={periodo} onChange={(e) => setPeriodo(e.target.value)} />
          <Input label="Valor total" type="number" value={total} onChange={(e) => setTotal(e.target.value)} />
        </div>

        {modo === "COMPARTIDA" ? (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Input label="Documento titular" value={titularDoc} onChange={(e) => setTitularDoc(e.target.value)} />
            <Input label="Nombre titular" value={titularNombre} onChange={(e) => setTitularNombre(e.target.value)} />
            <Input label="% a cargo empleador" type="number" value={pctEmpleador} onChange={(e) => setPctEmpleador(e.target.value)} />
            <div className="flex items-end">
              <Button className="w-full" onClick={calcular} loading={loading}>
                <Calculator size={16} /> Calcular
              </Button>
            </div>
          </div>
        ) : (
          <>
            <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-3">
              Beneficiarios
            </div>
            <div className="grid grid-cols-1 md:grid-cols-5 gap-4 mb-4">
              <Input label="Documento" value={benDoc} onChange={(e) => setBenDoc(e.target.value)} />
              <Input label="Nombre" value={benNombre} onChange={(e) => setBenNombre(e.target.value)} />
              <Select
                label="Tipo"
                value={benTipo}
                onChange={(e) => setBenTipo(e.target.value as "CONYUGE" | "HIJO")}
                options={[
                  { value: "CONYUGE", label: "Cónyuge" },
                  { value: "HIJO", label: "Hijo" },
                ]}
              />
              <div className="flex items-end">
                <Button variant="secondary" className="w-full" onClick={agregarBeneficiario} disabled={!benDoc.trim() || !benNombre.trim()}>
                  <Plus size={16} /> Agregar
                </Button>
              </div>
              <div className="flex items-end">
                <Button className="w-full" onClick={calcular} loading={loading} disabled={beneficiarios.length === 0}>
                  <Calculator size={16} /> Calcular
                </Button>
              </div>
            </div>
            {beneficiarios.length > 0 && (
              <div className="space-y-0 mb-2">
                {beneficiarios.map((b, i) => (
                  <div key={i} className="grid grid-cols-12 gap-3 py-2 border-b border-cream-200 last:border-0 items-center text-sm">
                    <div className="col-span-3 text-ink-900 font-mono">{b.documento}</div>
                    <div className="col-span-4 text-ink-900">{b.nombre}</div>
                    <div className="col-span-3">
                      <Badge tone={b.tipo === "CONYUGE" ? "info" : "neutral"}>{b.tipo}</Badge>
                    </div>
                    <div className="col-span-2 text-right">
                      <button onClick={() => removeBeneficiario(i)} className="text-ink-400 hover:text-terracotta-600 transition-colors">
                        <Trash2 size={14} />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </>
        )}
      </Card>

      {/* Results from API or local preview */}
      {modo === "COMPARTIDA" && compartidaResult ? (
        <StatGrid
          stats={compartidaResult.cuotas.map((c) => ({
            label: c.concepto,
            value: fmtCOP(c.valor),
            hint: `${(c.porcentaje * 100).toFixed(0)}%`,
          }))}
        />
      ) : modo === "COMPARTIDA" ? (
        <StatGrid
          stats={[
            { label: "Total", value: fmtCOP(vTotal) },
            { label: "Empleador", value: fmtCOP(vEmp), hint: `${pctEmpleador}%` },
            { label: "Fondo", value: fmtCOP(vFondo), hint: `${100 - Number(pctEmpleador)}%` },
            { label: "Cuotas", value: "2" },
          ]}
        />
      ) : sustitucionResult ? (
        <StatGrid
          stats={[
            { label: "Total", value: fmtCOP(sustitucionResult.valor_total) },
            ...sustitucionResult.cuotas.map((c) => ({
              label: `${c.beneficiario_nombre} (${c.tipo})`,
              value: fmtCOP(c.valor),
              hint: `${(c.porcentaje * 100).toFixed(0)}%`,
            })),
          ]}
        />
      ) : (
        <StatGrid
          stats={[
            { label: "Total", value: fmtCOP(vTotal) },
            { label: "Beneficiarios", value: String(beneficiarios.length) },
          ]}
        />
      )}

      <Card className="p-7">
        <Badge tone="info">Redondeo absorbido en última cuota</Badge>
      </Card>
    </ModulePage>
  );
}
