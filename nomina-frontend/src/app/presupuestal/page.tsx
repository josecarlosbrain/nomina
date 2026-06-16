"use client";

import { useCallback, useEffect, useState } from "react";
import { ModulePage, StatGrid } from "@/components/module-page";
import { Card, Input, Button, Badge } from "@/components/ui";
import { api, ApiError, fmtCOP } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Rubro {
  id: string;
  codigo: string;
  nombre: string;
  apropiacion: number;
  comprometido: number;
  obligado: number;
  pagado: number;
}

export default function PresupuestalPage() {
  const { ready, user } = useAuth();
  const [rubros, setRubros] = useState<Rubro[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [busyCdp, setBusyCdp] = useState<string | null>(null);
  const [busyRp, setBusyRp] = useState<string | null>(null);

  // Form state
  const [formCodigo, setFormCodigo] = useState("");
  const [formNombre, setFormNombre] = useState("");
  const [formApropiacion, setFormApropiacion] = useState("");
  const [creating, setCreating] = useState(false);

  const loadRubros = useCallback(async () => {
    setError(null);
    try {
      const data = await api<Rubro[]>("/api/v1/presupuestal/rubros");
      setRubros(data);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando rubros");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (ready && user) loadRubros();
  }, [ready, user, loadRubros]);

  const crearRubro = async () => {
    if (!formCodigo || !formNombre || !formApropiacion) return;
    setCreating(true);
    setError(null);
    try {
      const nuevo = await api<Rubro>("/api/v1/presupuestal/rubros", {
        method: "POST",
        json: {
          codigo: formCodigo,
          nombre: formNombre,
          apropiacion: Number(formApropiacion),
        },
      });
      setRubros((prev) => [...prev, nuevo]);
      setFormCodigo("");
      setFormNombre("");
      setFormApropiacion("");
      setShowForm(false);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error creando rubro");
    } finally {
      setCreating(false);
    }
  };

  const expedirCdp = async (rubroId: string) => {
    setBusyCdp(rubroId);
    setError(null);
    try {
      await api("/api/v1/presupuestal/cdp", {
        method: "POST",
        json: { rubro_id: rubroId },
      });
      await loadRubros();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error expidiendo CDP");
    } finally {
      setBusyCdp(null);
    }
  };

  const registrarRp = async (rubroId: string) => {
    setBusyRp(rubroId);
    setError(null);
    try {
      await api("/api/v1/presupuestal/rp", {
        method: "POST",
        json: { rubro_id: rubroId },
      });
      await loadRubros();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error registrando RP");
    } finally {
      setBusyRp(null);
    }
  };

  const totalApropiacion = rubros.reduce((a, r) => a + r.apropiacion, 0);
  const totalComprometido = rubros.reduce((a, r) => a + r.comprometido, 0);
  const totalPagado = rubros.reduce((a, r) => a + r.pagado, 0);

  return (
    <ModulePage
      eyebrow="Cierre · M27"
      title="CDP / RP Presupuestal"
      description="Certificados de disponibilidad y registros presupuestales segun Estatuto Organico (Decreto 111/1996). Control de ejecucion por rubro."
      legalNotes={["Decreto 111/1996", "CDP -> RP -> Obligacion -> Pago"]}
    >
      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}

      <StatGrid
        stats={[
          { label: "Rubros", value: rubros.length },
          { label: "Apropiacion", value: fmtCOP(totalApropiacion) },
          { label: "Comprometido", value: fmtCOP(totalComprometido) },
          { label: "Pagado", value: fmtCOP(totalPagado) },
        ]}
      />

      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="skeleton h-20 rounded" />
          ))}
        </div>
      ) : (
        <Card className="p-7">
          <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">
            Ejecucion por rubro
          </div>
          <div className="space-y-4">
            {rubros.map((r) => {
              const pct = r.apropiacion > 0 ? (r.comprometido / r.apropiacion) * 100 : 0;
              return (
                <div key={r.id}>
                  <div className="flex items-baseline justify-between mb-1">
                    <div>
                      <span className="font-mono text-xs text-ink-500">{r.codigo}</span>
                      <span className="ml-3 text-sm text-ink-900">{r.nombre}</span>
                    </div>
                    <div className="flex items-center gap-3">
                      <div className="text-xs text-ink-500 font-mono">{pct.toFixed(1)}%</div>
                      <Button
                        size="sm"
                        variant="secondary"
                        loading={busyCdp === r.id}
                        onClick={() => expedirCdp(r.id)}
                      >
                        CDP
                      </Button>
                      <Button
                        size="sm"
                        variant="secondary"
                        loading={busyRp === r.id}
                        onClick={() => registrarRp(r.id)}
                      >
                        RP
                      </Button>
                    </div>
                  </div>
                  <div className="h-2 bg-cream-200 relative">
                    <div
                      className="absolute inset-y-0 left-0 bg-terracotta-500"
                      style={{ width: `${Math.min(pct, 100)}%` }}
                    />
                  </div>
                  <div className="mt-2 flex justify-between text-[11px] text-ink-400 font-mono">
                    <span>Apropiacion {fmtCOP(r.apropiacion)}</span>
                    <span>Comp. {fmtCOP(r.comprometido)}</span>
                    <span>Obl. {fmtCOP(r.obligado)}</span>
                    <span>Pagado {fmtCOP(r.pagado)}</span>
                  </div>
                </div>
              );
            })}
          </div>

          <div className="mt-6 rule-top pt-5 flex justify-between">
            <Badge tone="info">CDP expedido previo a cada liquidacion</Badge>
            <Button size="sm" onClick={() => setShowForm((s) => !s)}>
              {showForm ? "Cancelar" : "Nuevo rubro"}
            </Button>
          </div>

          {showForm && (
            <div className="mt-5 p-5 bg-cream-100 border border-cream-300">
              <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">
                Crear rubro presupuestal
              </div>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                <Input
                  label="Codigo"
                  value={formCodigo}
                  onChange={(e) => setFormCodigo(e.target.value)}
                  placeholder="2.1.1.01.01"
                />
                <Input
                  label="Nombre"
                  value={formNombre}
                  onChange={(e) => setFormNombre(e.target.value)}
                  placeholder="Sueldos personal nomina"
                />
                <Input
                  label="Apropiacion"
                  type="number"
                  value={formApropiacion}
                  onChange={(e) => setFormApropiacion(e.target.value)}
                  placeholder="12000000000"
                />
              </div>
              <Button onClick={crearRubro} loading={creating}>
                Crear rubro
              </Button>
            </div>
          )}
        </Card>
      )}
    </ModulePage>
  );
}
