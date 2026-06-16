"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Plus, FunctionSquare, ArrowUpRight } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, EmptyState, Input, Select, SectionHeader } from "@/components/ui";
import { api, ApiError, fmtDate } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Concepto {
  id: string;
  concept_code: string;
  concept_name: string;
  tipo: string;
  formula: string;
  depends_on: string[];
  priority: number;
  rounding_rule: string;
  is_salary_factor: boolean;
  enters_ibc: boolean;
  enters_parafiscal_base: boolean;
  is_taxable: boolean;
  legal_basis: string;
  vigencia_desde: string;
  vigencia_hasta: string | null;
  applies_to_nomina_types: string[];
}

const TIPOS = [
  { value: "DEVENGO_SALARIAL", label: "Devengo salarial", range: "100-199", tone: "info" as const },
  { value: "DEVENGO_NO_SALARIAL", label: "Devengo no salarial", range: "200-299", tone: "info" as const },
  { value: "HORA_EXTRA", label: "Hora extra", range: "300-399", tone: "warn" as const },
  { value: "PRESTACION", label: "Prestación", range: "400-499", tone: "success" as const },
  { value: "DEDUCCION_OBLIGATORIA", label: "Deducción obligatoria", range: "600-699", tone: "danger" as const },
  { value: "DEDUCCION_AUTORIZADA", label: "Deducción autorizada", range: "700-799", tone: "danger" as const },
  { value: "EMBARGO", label: "Embargo", range: "800-899", tone: "danger" as const },
  { value: "LIBRANZA", label: "Libranza", range: "700-799", tone: "neutral" as const },
  { value: "NETO", label: "Neto", range: "1000", tone: "success" as const },
];

const TONE_BY_TIPO: Record<string, "neutral" | "info" | "warn" | "success" | "danger"> = Object.fromEntries(
  TIPOS.map((t) => [t.value, t.tone])
);

export default function ConceptosPage() {
  const { ready, user } = useAuth();
  const [items, setItems] = useState<Concepto[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setError(null);
    try {
      const list = await api<Concepto[]>("/api/v1/config/conceptos");
      setItems(list);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando conceptos");
    }
  };

  useEffect(() => {
    if (ready && user) load();
  }, [ready, user]);

  if (!ready || !user) return null;

  // group by tipo
  const grouped = items.reduce<Record<string, Concepto[]>>((acc, c) => {
    (acc[c.tipo] ??= []).push(c);
    return acc;
  }, {});

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Configuración · M02"
        title={
          <>
            Catálogo de
            <br />
            <span className="italic text-terracotta-600">conceptos</span>
          </>
        }
        description="Cada concepto liquidable del sistema con su fórmula DSL, prioridad de evaluación, dependencias y banderas (IBC, parafiscal, tributable). Las fórmulas se versionan al actualizarse (BR-M02-08)."
        action={
          <Button onClick={() => setShowForm((s) => !s)}>
            <Plus size={16} /> Nuevo concepto
          </Button>
        }
      />

      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}

      {showForm && <NuevoConceptoForm onCreated={(c) => { setItems((cur) => [c, ...cur]); setShowForm(false); }} onCancel={() => setShowForm(false)} setError={setError} />}

      {items.length === 0 ? (
        <EmptyState title="Sin conceptos en el catálogo" description="El motor M02 necesita al menos un concepto para calcular." />
      ) : (
        <div className="space-y-10">
          {TIPOS.filter((t) => grouped[t.value]?.length).map((t) => (
            <div key={t.value}>
              <div className="flex items-baseline gap-3 mb-4">
                <Badge tone={t.tone}>{t.label}</Badge>
                <span className="text-[11px] text-ink-400 font-mono">priority {t.range}</span>
              </div>
              <Card className="overflow-hidden">
                <table className="w-full">
                  <thead className="bg-cream-100 rule-bottom">
                    <tr className="text-left text-[10px] uppercase tracking-[0.14em] text-ink-500">
                      <th className="px-5 py-3 font-semibold">Concepto</th>
                      <th className="px-5 py-3 font-semibold">Fórmula DSL</th>
                      <th className="px-5 py-3 font-semibold">Banderas</th>
                      <th className="px-5 py-3 font-semibold text-right">Priority</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-cream-300">
                    {grouped[t.value].map((c) => (
                      <tr key={c.id} className="hover:bg-cream-100/50 transition-colors group">
                        <td className="px-5 py-4">
                          <Link href={`/conceptos/${c.id}`} className="flex items-start gap-3">
                            <FunctionSquare size={16} className="text-ink-400 mt-0.5" />
                            <div>
                              <div className="text-sm text-ink-900 font-semibold group-hover:text-terracotta-600 transition-colors">{c.concept_name}</div>
                              <div className="text-[11px] text-ink-400 font-mono">{c.concept_code} · {c.legal_basis}</div>
                            </div>
                            <ArrowUpRight size={14} className="text-ink-400 ml-auto opacity-0 group-hover:opacity-100 transition-opacity" />
                          </Link>
                        </td>
                        <td className="px-5 py-4">
                          <code className="font-mono text-xs text-ink-700 bg-cream-100 px-2 py-1 inline-block">{c.formula}</code>
                        </td>
                        <td className="px-5 py-4">
                          <div className="flex flex-wrap gap-1">
                            {c.enters_ibc && <Badge tone="info">IBC</Badge>}
                            {c.enters_parafiscal_base && <Badge tone="info">Parafis.</Badge>}
                            {c.is_taxable && <Badge tone="warn">Tributable</Badge>}
                            {c.is_salary_factor && <Badge tone="success">Salarial</Badge>}
                          </div>
                        </td>
                        <td className="px-5 py-4 text-right font-mono text-sm text-ink-700">{c.priority}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </Card>
            </div>
          ))}
        </div>
      )}
    </AppShell>
  );
}

function NuevoConceptoForm({
  onCreated,
  onCancel,
  setError,
}: {
  onCreated: (c: Concepto) => void;
  onCancel: () => void;
  setError: (e: string | null) => void;
}) {
  const [body, setBody] = useState({
    concept_code: "",
    concept_name: "",
    tipo: "DEVENGO_SALARIAL",
    formula: "AB",
    priority: 100,
    enters_ibc: true,
    enters_parafiscal_base: true,
    is_taxable: true,
    is_salary_factor: true,
    legal_basis: "",
    vigencia_desde: "",
  });
  const [dslValido, setDslValido] = useState<boolean | null>(null);
  const [dslError, setDslError] = useState<string | null>(null);
  const [validando, setValidando] = useState(false);

  // Auto-validar fórmula con debounce
  useEffect(() => {
    if (!body.formula) {
      setDslValido(null);
      return;
    }
    const t = setTimeout(async () => {
      setValidando(true);
      try {
        const r = await api<{ valido: boolean; error: string | null }>(
          "/api/v1/config/conceptos/validar-dsl",
          { method: "POST", json: { formula: body.formula } }
        );
        setDslValido(r.valido);
        setDslError(r.error);
      } catch {
        setDslValido(false);
      } finally {
        setValidando(false);
      }
    }, 350);
    return () => clearTimeout(t);
  }, [body.formula]);

  return (
    <Card className="mb-8 p-7">
      <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">Nuevo concepto</div>
      <form
        onSubmit={async (e) => {
          e.preventDefault();
          setError(null);
          try {
            const c = await api<Concepto>("/api/v1/config/conceptos", { method: "POST", json: body });
            onCreated(c);
          } catch (err) {
            setError(err instanceof ApiError ? err.message : "Error creando concepto");
          }
        }}
        className="space-y-5"
      >
        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          <Input label="Código" value={body.concept_code} onChange={(e) => setBody({ ...body, concept_code: e.target.value.toUpperCase() })} required className="font-mono" />
          <div className="md:col-span-2">
            <Input label="Nombre legible" value={body.concept_name} onChange={(e) => setBody({ ...body, concept_name: e.target.value })} required />
          </div>
          <Select label="Tipo" value={body.tipo} onChange={(e) => setBody({ ...body, tipo: e.target.value })} options={TIPOS.map((t) => ({ value: t.value, label: `${t.label} (${t.range})` }))} />
          <Input label="Priority" type="number" value={body.priority} onChange={(e) => setBody({ ...body, priority: parseInt(e.target.value || "0") })} required />
          <Input label="Vigencia desde" type="date" value={body.vigencia_desde} onChange={(e) => setBody({ ...body, vigencia_desde: e.target.value })} required />
        </div>

        {/* Editor de fórmula con validación en vivo */}
        <div>
          <div className="flex items-center justify-between mb-1.5">
            <span className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-medium">Fórmula DSL</span>
            <div className="text-[11px] flex items-center gap-2">
              {validando && <span className="text-ink-400">validando…</span>}
              {!validando && dslValido === true && <span className="text-jade-500 font-mono">✓ válida</span>}
              {!validando && dslValido === false && (
                <span className="text-terracotta-600 font-mono">✗ {dslError ?? "inválida"}</span>
              )}
            </div>
          </div>
          <textarea
            value={body.formula}
            onChange={(e) => setBody({ ...body, formula: e.target.value })}
            rows={3}
            className={`w-full bg-ink-900 text-cream-50 border px-4 py-3 font-mono text-sm outline-none focus:border-terracotta-500 transition-colors ${
              dslValido === false ? "border-terracotta-600" : "border-ink-700"
            }`}
            placeholder="Ej: AB + horas_extras_diurnas * (AB / 240) * 1.25"
          />
          <div className="text-[10px] text-ink-400 mt-1.5 font-mono">
            Variables disponibles: AB, SMLMV, UVT, AUX_TRANSPORTE, dias_laborados, horas_extras_*, factor_promedio_6m/12m, convencion_valor_*
          </div>
        </div>

        <Input label="Soporte normativo" value={body.legal_basis} onChange={(e) => setBody({ ...body, legal_basis: e.target.value })} placeholder="Ej: CST art. 127" />

        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          <FlagCheckbox label="Entra al IBC" checked={body.enters_ibc} onChange={(v) => setBody({ ...body, enters_ibc: v })} />
          <FlagCheckbox label="Base parafiscal" checked={body.enters_parafiscal_base} onChange={(v) => setBody({ ...body, enters_parafiscal_base: v })} />
          <FlagCheckbox label="Tributable (retefuente)" checked={body.is_taxable} onChange={(v) => setBody({ ...body, is_taxable: v })} />
          <FlagCheckbox label="Factor salarial" checked={body.is_salary_factor} onChange={(v) => setBody({ ...body, is_salary_factor: v })} />
        </div>

        <div className="flex gap-3 pt-2 rule-top">
          <div className="pt-5 flex gap-3">
            <Button type="submit" disabled={dslValido === false}>Crear concepto</Button>
            <Button type="button" variant="ghost" onClick={onCancel}>Cancelar</Button>
          </div>
        </div>
      </form>
    </Card>
  );
}

function FlagCheckbox({ label, checked, onChange }: { label: string; checked: boolean; onChange: (v: boolean) => void }) {
  return (
    <label className="flex items-center gap-2 px-3 py-2.5 border border-cream-300 bg-cream-50 cursor-pointer hover:border-ink-900 transition-colors">
      <input type="checkbox" checked={checked} onChange={(e) => onChange(e.target.checked)} className="h-4 w-4 accent-terracotta-600" />
      <span className="text-xs text-ink-700">{label}</span>
    </label>
  );
}
