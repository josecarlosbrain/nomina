"use client";

import { useEffect, useState, useMemo, useCallback } from "react";
import {
  HeartPulse,
  Plus,
  AlertTriangle,
  X,
  Pencil,
  Check,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import {
  Button,
  Card,
  SectionHeader,
  Badge,
  Input,
  Select,
  EmptyState,
} from "@/components/ui";
import { StatGrid } from "@/components/module-page";
import { api, ApiError, fmtCOP, fmtDate } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface Resumen {
  total_radicados: number;
  en_proceso: number;
  aprobados_pagados: number;
}

interface Tramite {
  id: string;
  tipo: string;
  entidad: string;
  radicado: string;
  vinculacion_id: string;
  empleado_nombre?: string;
  valor_reclamado: number;
  valor_reconocido: number | null;
  estado: string;
  fecha_radicado: string;
  fecha_vencimiento: string | null;
  observaciones: string;
}

const TIPOS_TRAMITE = [
  { value: "INCAPACIDAD", label: "Incapacidad" },
  { value: "LICENCIA_MATERNIDAD", label: "Licencia maternidad" },
  { value: "LICENCIA_PATERNIDAD", label: "Licencia paternidad" },
  { value: "TUTELA", label: "Tutela" },
  { value: "REEMBOLSO", label: "Reembolso" },
  { value: "RECOBRO", label: "Recobro" },
  { value: "OTRO", label: "Otro" },
];

const ESTADOS_TRAMITE = [
  { value: "RADICADO", label: "Radicado" },
  { value: "EN_PROCESO", label: "En proceso" },
  { value: "APROBADO", label: "Aprobado" },
  { value: "RECHAZADO", label: "Rechazado" },
  { value: "PAGADO", label: "Pagado" },
  { value: "VENCIDO", label: "Vencido" },
];

const ESTADO_TONE: Record<string, "neutral" | "info" | "warn" | "success" | "danger"> = {
  RADICADO: "neutral",
  EN_PROCESO: "info",
  APROBADO: "success",
  RECHAZADO: "danger",
  PAGADO: "success",
  VENCIDO: "warn",
};

export default function TramitesPage() {
  const { ready, user } = useAuth();
  const [tramites, setTramites] = useState<Tramite[]>([]);
  const [resumen, setResumen] = useState<Resumen | null>(null);
  const [proximosVencer, setProximosVencer] = useState<Tramite[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Filters
  const [filtroTipo, setFiltroTipo] = useState("ALL");
  const [filtroEstado, setFiltroEstado] = useState("ALL");

  // New tramite form
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    tipo: "INCAPACIDAD",
    entidad: "",
    radicado: "",
    vinculacion_id: "",
    valor_reclamado: "",
    fecha_vencimiento: "",
    observaciones: "",
  });
  const [submitting, setSubmitting] = useState(false);

  // Inline edit
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editEstado, setEditEstado] = useState("");
  const [editValorReconocido, setEditValorReconocido] = useState("");
  const [updating, setUpdating] = useState(false);

  const loadData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams();
      if (filtroTipo !== "ALL") params.set("tipo", filtroTipo);
      if (filtroEstado !== "ALL") params.set("estado", filtroEstado);

      const [res, ts, pv] = await Promise.all([
        api<Resumen>("/api/v1/tramites/resumen"),
        api<Tramite[]>(`/api/v1/tramites?${params.toString()}`),
        api<Tramite[]>("/api/v1/tramites/proximos-vencer"),
      ]);
      setResumen(res);
      setTramites(ts);
      setProximosVencer(pv);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando tramites");
    } finally {
      setLoading(false);
    }
  }, [filtroTipo, filtroEstado]);

  useEffect(() => {
    if (ready && user) loadData();
  }, [ready, user, loadData]);

  const submitTramite = async () => {
    setSubmitting(true);
    setError(null);
    setSuccess(null);
    try {
      await api("/api/v1/tramites", {
        method: "POST",
        json: {
          tipo: formData.tipo,
          entidad: formData.entidad,
          radicado: formData.radicado,
          vinculacion_id: formData.vinculacion_id || null,
          valor_reclamado: Number(formData.valor_reclamado) || 0,
          fecha_vencimiento: formData.fecha_vencimiento || null,
          observaciones: formData.observaciones,
        },
      });
      setSuccess("Tramite radicado correctamente");
      setShowForm(false);
      setFormData({
        tipo: "INCAPACIDAD",
        entidad: "",
        radicado: "",
        vinculacion_id: "",
        valor_reclamado: "",
        fecha_vencimiento: "",
        observaciones: "",
      });
      loadData();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error radicando tramite");
    } finally {
      setSubmitting(false);
    }
  };

  const startEdit = (tramite: Tramite) => {
    setEditingId(tramite.id);
    setEditEstado(tramite.estado);
    setEditValorReconocido(
      tramite.valor_reconocido != null ? String(tramite.valor_reconocido) : ""
    );
  };

  const cancelEdit = () => {
    setEditingId(null);
    setEditEstado("");
    setEditValorReconocido("");
  };

  const submitUpdate = async (id: string) => {
    setUpdating(true);
    setError(null);
    setSuccess(null);
    try {
      await api(`/api/v1/tramites/${id}`, {
        method: "PATCH",
        json: {
          estado: editEstado,
          valor_reconocido: editValorReconocido
            ? Number(editValorReconocido)
            : null,
        },
      });
      setSuccess("Tramite actualizado");
      cancelEdit();
      loadData();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error actualizando tramite");
    } finally {
      setUpdating(false);
    }
  };

  if (!ready || !user) return null;

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Gestion Humana · M33"
        title={
          <>
            Seguimiento de
            <br />
            <span className="italic text-terracotta-600">tramites</span>
          </>
        }
        description="Radicacion y seguimiento de tramites ante EPS, fondos de pensiones y otras entidades."
        action={
          <Button onClick={() => setShowForm(true)}>
            <Plus size={16} strokeWidth={1.75} />
            Radicar tramite
          </Button>
        }
      />

      {error && (
        <div className="mb-6 px-4 py-3 border border-terracotta-600/40 bg-terracotta-50 text-sm text-terracotta-700">
          {error}
        </div>
      )}
      {success && (
        <div className="mb-6 px-4 py-3 border border-jade-600/40 bg-jade-50 text-sm text-jade-700">
          {success}
        </div>
      )}

      {/* Alert: proximos a vencer */}
      {proximosVencer.length > 0 && (
        <div className="mb-6 px-5 py-4 border border-ochre-400/40 bg-ochre-400/10">
          <div className="flex items-center gap-2 mb-2">
            <AlertTriangle size={16} className="text-ochre-500" strokeWidth={2} />
            <span className="text-sm font-semibold text-ochre-600">
              {proximosVencer.length} tramite{proximosVencer.length !== 1 ? "s" : ""} proximo{proximosVencer.length !== 1 ? "s" : ""} a vencer
            </span>
          </div>
          <div className="space-y-1">
            {proximosVencer.slice(0, 5).map((t) => (
              <div key={t.id} className="text-xs text-ochre-600">
                <span className="font-mono">{t.radicado}</span> &mdash;{" "}
                {t.entidad} &mdash; vence{" "}
                {t.fecha_vencimiento ? fmtDate(t.fecha_vencimiento) : "N/A"}
              </div>
            ))}
            {proximosVencer.length > 5 && (
              <div className="text-xs text-ochre-500 mt-1">
                y {proximosVencer.length - 5} mas...
              </div>
            )}
          </div>
        </div>
      )}

      {/* Stats */}
      {resumen && (
        <StatGrid
          stats={[
            { label: "Total radicados", value: resumen.total_radicados },
            { label: "En proceso", value: resumen.en_proceso },
            { label: "Aprobados / Pagados", value: resumen.aprobados_pagados },
            {
              label: "Proximos a vencer",
              value: proximosVencer.length,
              hint: proximosVencer.length > 0 ? "Requiere atencion" : undefined,
            },
          ]}
        />
      )}

      {/* Filter bar */}
      <Card className="p-5 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Select
            label="Tipo"
            value={filtroTipo}
            onChange={(e) => setFiltroTipo(e.target.value)}
            options={[
              { value: "ALL", label: "Todos los tipos" },
              ...TIPOS_TRAMITE,
            ]}
          />
          <Select
            label="Estado"
            value={filtroEstado}
            onChange={(e) => setFiltroEstado(e.target.value)}
            options={[
              { value: "ALL", label: "Todos los estados" },
              ...ESTADOS_TRAMITE,
            ]}
          />
        </div>
      </Card>

      {/* New tramite form */}
      {showForm && (
        <Card className="p-6 mb-6 rule-top">
          <div className="flex items-center justify-between mb-5">
            <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold">
              Radicar nuevo tramite
            </div>
            <button onClick={() => setShowForm(false)}>
              <X size={16} className="text-ink-400 hover:text-ink-700" />
            </button>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
            <Select
              label="Tipo"
              value={formData.tipo}
              onChange={(e) => setFormData({ ...formData, tipo: e.target.value })}
              options={TIPOS_TRAMITE}
            />
            <Input
              label="Entidad"
              placeholder="EPS, fondo de pensiones..."
              value={formData.entidad}
              onChange={(e) =>
                setFormData({ ...formData, entidad: e.target.value })
              }
            />
            <Input
              label="Numero de radicado"
              placeholder="RAD-2026-001"
              value={formData.radicado}
              onChange={(e) =>
                setFormData({ ...formData, radicado: e.target.value })
              }
            />
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
            <Input
              label="Vinculacion ID"
              placeholder="UUID del empleado"
              value={formData.vinculacion_id}
              onChange={(e) =>
                setFormData({ ...formData, vinculacion_id: e.target.value })
              }
            />
            <Input
              label="Valor reclamado"
              type="number"
              placeholder="0"
              value={formData.valor_reclamado}
              onChange={(e) =>
                setFormData({ ...formData, valor_reclamado: e.target.value })
              }
            />
            <Input
              label="Fecha vencimiento"
              type="date"
              value={formData.fecha_vencimiento}
              onChange={(e) =>
                setFormData({ ...formData, fecha_vencimiento: e.target.value })
              }
            />
          </div>
          <div className="mb-4">
            <Input
              label="Observaciones"
              placeholder="Notas adicionales..."
              value={formData.observaciones}
              onChange={(e) =>
                setFormData({ ...formData, observaciones: e.target.value })
              }
            />
          </div>
          <div className="flex gap-3">
            <Button onClick={submitTramite} loading={submitting}>
              Radicar
            </Button>
            <Button variant="ghost" onClick={() => setShowForm(false)}>
              Cancelar
            </Button>
          </div>
        </Card>
      )}

      {/* Tramites list */}
      {loading ? (
        <div className="py-16 text-center text-ink-400 text-sm">
          Cargando tramites...
        </div>
      ) : tramites.length === 0 ? (
        <EmptyState
          title="Sin tramites"
          description="No hay tramites registrados con los filtros seleccionados."
          action={
            <Button variant="secondary" onClick={() => setShowForm(true)}>
              <Plus size={16} strokeWidth={1.75} />
              Radicar tramite
            </Button>
          }
        />
      ) : (
        <div className="space-y-0">
          {/* Table header */}
          <div className="hidden md:grid grid-cols-8 gap-3 px-5 py-3 rule-bottom text-[10px] uppercase tracking-wider text-ink-500 font-semibold">
            <div>Radicado</div>
            <div>Tipo</div>
            <div>Entidad</div>
            <div>Empleado</div>
            <div className="text-right">Reclamado</div>
            <div className="text-right">Reconocido</div>
            <div>Estado</div>
            <div className="text-right">Acciones</div>
          </div>

          {tramites.map((t) => (
            <Card key={t.id} className="mb-2">
              {editingId === t.id ? (
                <div className="p-5">
                  <div className="flex items-center justify-between mb-4">
                    <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold">
                      Actualizar tramite
                    </div>
                    <button onClick={cancelEdit}>
                      <X size={16} className="text-ink-400 hover:text-ink-700" />
                    </button>
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                    <div>
                      <div className="text-xs text-ink-500 mb-1">
                        Radicado: <span className="font-mono">{t.radicado}</span>
                      </div>
                      <div className="text-xs text-ink-500">
                        Entidad: {t.entidad}
                      </div>
                    </div>
                    <Select
                      label="Nuevo estado"
                      value={editEstado}
                      onChange={(e) => setEditEstado(e.target.value)}
                      options={ESTADOS_TRAMITE}
                    />
                    <Input
                      label="Valor reconocido"
                      type="number"
                      placeholder="0"
                      value={editValorReconocido}
                      onChange={(e) => setEditValorReconocido(e.target.value)}
                    />
                  </div>
                  <div className="flex gap-3">
                    <Button
                      size="sm"
                      onClick={() => submitUpdate(t.id)}
                      loading={updating}
                    >
                      <Check size={14} strokeWidth={2} />
                      Guardar
                    </Button>
                    <Button variant="ghost" size="sm" onClick={cancelEdit}>
                      Cancelar
                    </Button>
                  </div>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-8 gap-3 px-5 py-4 items-center">
                  <div className="font-mono text-xs text-ink-700">
                    {t.radicado}
                  </div>
                  <div>
                    <Badge tone="info">{t.tipo}</Badge>
                  </div>
                  <div className="text-sm text-ink-700 truncate">
                    {t.entidad}
                  </div>
                  <div className="text-sm text-ink-700 truncate">
                    {t.empleado_nombre ?? "—"}
                  </div>
                  <div className="text-right font-mono text-sm text-ink-700">
                    {fmtCOP(t.valor_reclamado)}
                  </div>
                  <div className="text-right font-mono text-sm text-ink-700">
                    {t.valor_reconocido != null ? fmtCOP(t.valor_reconocido) : "—"}
                  </div>
                  <div>
                    <Badge tone={ESTADO_TONE[t.estado] ?? "neutral"}>
                      {t.estado}
                    </Badge>
                    {t.fecha_vencimiento && (
                      <div className="text-[10px] text-ink-400 mt-1">
                        Vence {fmtDate(t.fecha_vencimiento)}
                      </div>
                    )}
                  </div>
                  <div className="text-right">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => startEdit(t)}
                    >
                      <Pencil size={14} strokeWidth={1.75} />
                      Actualizar
                    </Button>
                  </div>
                </div>
              )}
            </Card>
          ))}
        </div>
      )}
    </AppShell>
  );
}
