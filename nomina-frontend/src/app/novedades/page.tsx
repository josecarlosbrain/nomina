"use client";

import { useEffect, useState, useMemo, useCallback } from "react";
import { ListTree, Plus, Check, X, ArrowRight, Search } from "lucide-react";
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

interface Periodo {
  id: string;
  nombre: string;
  fecha_inicio: string;
  fecha_fin: string;
}

interface Resumen {
  total: number;
  pendientes: number;
  aplicadas: number;
  rechazadas: number;
  diferidas: number;
}

interface Novedad {
  id: string;
  tipo: string;
  vinculacion_id: string | null;
  descripcion: string;
  valor: number;
  fecha_efectiva: string;
  estado: string;
  empleado_nombre?: string;
  motivo_rechazo?: string;
}

const TIPOS_NOVEDAD = [
  { value: "INGRESO", label: "Ingreso" },
  { value: "RETIRO", label: "Retiro" },
  { value: "CAMBIO_SALARIO", label: "Cambio de salario" },
  { value: "CAMBIO_CARGO", label: "Cambio de cargo" },
  { value: "CAMBIO_CENTRO_COSTO", label: "Cambio centro de costo" },
  { value: "CAMBIO_EPS", label: "Cambio de EPS" },
  { value: "CAMBIO_AFP", label: "Cambio de AFP" },
  { value: "LICENCIA", label: "Licencia" },
  { value: "SUSPENSION", label: "Suspension" },
  { value: "HORAS_EXTRA", label: "Horas extra" },
  { value: "BONIFICACION", label: "Bonificacion" },
  { value: "DESCUENTO", label: "Descuento" },
  { value: "OTRO", label: "Otro" },
];

const ESTADO_TONE: Record<string, "neutral" | "info" | "warn" | "success" | "danger"> = {
  PENDIENTE: "warn",
  APLICADA: "success",
  RECHAZADA: "danger",
  DIFERIDA: "info",
};

export default function NovedadesPage() {
  const { ready, user } = useAuth();
  const [periodos, setPeriodos] = useState<Periodo[]>([]);
  const [periodoId, setPeriodoId] = useState("");
  const [resumen, setResumen] = useState<Resumen | null>(null);
  const [novedades, setNovedades] = useState<Novedad[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Filters
  const [filtroEstado, setFiltroEstado] = useState("ALL");
  const [filtroTipo, setFiltroTipo] = useState("ALL");

  // Form
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    tipo: "INGRESO",
    vinculacion_id: "",
    descripcion: "",
    valor: "",
    fecha_efectiva: "",
  });
  const [submitting, setSubmitting] = useState(false);

  // Arrastrar modal
  const [showArrastrar, setShowArrastrar] = useState(false);
  const [periodoDestino, setPeriodoDestino] = useState("");
  const [arrastrando, setArrastrando] = useState(false);

  const loadPeriodos = useCallback(async () => {
    try {
      const ps = await api<Periodo[]>("/api/v1/periodos");
      setPeriodos(ps);
      if (ps.length > 0) setPeriodoId(ps[0].id);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando periodos");
    }
  }, []);

  useEffect(() => {
    if (ready && user) loadPeriodos();
  }, [ready, user, loadPeriodos]);

  const loadData = useCallback(async () => {
    if (!periodoId) return;
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams({ periodo_id: periodoId });
      if (filtroEstado !== "ALL") params.set("estado", filtroEstado);
      if (filtroTipo !== "ALL") params.set("tipo", filtroTipo);

      const [res, novs] = await Promise.all([
        api<Resumen>(`/api/v1/novedades/resumen?periodo_id=${periodoId}`),
        api<Novedad[]>(`/api/v1/novedades?${params.toString()}`),
      ]);
      setResumen(res);
      setNovedades(novs);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error cargando novedades");
    } finally {
      setLoading(false);
    }
  }, [periodoId, filtroEstado, filtroTipo]);

  useEffect(() => {
    if (periodoId) loadData();
  }, [periodoId, loadData]);

  const submitNovedad = async () => {
    setSubmitting(true);
    setError(null);
    setSuccess(null);
    try {
      await api("/api/v1/novedades", {
        method: "POST",
        json: {
          periodo_id: periodoId,
          tipo: formData.tipo,
          vinculacion_id: formData.vinculacion_id || null,
          descripcion: formData.descripcion,
          valor: Number(formData.valor) || 0,
          fecha_efectiva: formData.fecha_efectiva,
        },
      });
      setSuccess("Novedad registrada correctamente");
      setShowForm(false);
      setFormData({ tipo: "INGRESO", vinculacion_id: "", descripcion: "", valor: "", fecha_efectiva: "" });
      loadData();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error registrando novedad");
    } finally {
      setSubmitting(false);
    }
  };

  const aplicar = async (id: string) => {
    setError(null);
    try {
      await api(`/api/v1/novedades/${id}/aplicar`, { method: "POST" });
      setSuccess("Novedad aplicada");
      loadData();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error aplicando novedad");
    }
  };

  const rechazar = async (id: string) => {
    const motivo = prompt("Motivo del rechazo:");
    if (!motivo) return;
    setError(null);
    try {
      await api(`/api/v1/novedades/${id}/rechazar`, {
        method: "POST",
        json: { motivo },
      });
      setSuccess("Novedad rechazada");
      loadData();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error rechazando novedad");
    }
  };

  const arrastrarPendientes = async () => {
    if (!periodoDestino) return;
    setArrastrando(true);
    setError(null);
    try {
      await api("/api/v1/novedades/arrastrar", {
        method: "POST",
        json: { periodo_origen: periodoId, periodo_destino: periodoDestino },
      });
      setSuccess("Novedades pendientes arrastradas al periodo destino");
      setShowArrastrar(false);
      loadData();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Error arrastrando novedades");
    } finally {
      setArrastrando(false);
    }
  };

  if (!ready || !user) return null;

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Operacion · M32"
        title={
          <>
            Control de
            <br />
            <span className="italic text-terracotta-600">novedades</span>
          </>
        }
        description="Registro, seguimiento y aplicacion de novedades de nomina por periodo."
        action={
          <Button onClick={() => setShowForm(true)}>
            <Plus size={16} strokeWidth={1.75} />
            Registrar novedad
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

      {/* Period selector */}
      <Card className="p-5 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Select
            label="Periodo"
            value={periodoId}
            onChange={(e) => setPeriodoId(e.target.value)}
            options={[
              { value: "", label: "Seleccionar periodo" },
              ...periodos.map((p) => ({
                value: p.id,
                label: p.nombre || `${p.fecha_inicio} - ${p.fecha_fin}`,
              })),
            ]}
          />
          <Select
            label="Estado"
            value={filtroEstado}
            onChange={(e) => setFiltroEstado(e.target.value)}
            options={[
              { value: "ALL", label: "Todos los estados" },
              { value: "PENDIENTE", label: "Pendiente" },
              { value: "APLICADA", label: "Aplicada" },
              { value: "RECHAZADA", label: "Rechazada" },
              { value: "DIFERIDA", label: "Diferida" },
            ]}
          />
          <Select
            label="Tipo"
            value={filtroTipo}
            onChange={(e) => setFiltroTipo(e.target.value)}
            options={[
              { value: "ALL", label: "Todos los tipos" },
              ...TIPOS_NOVEDAD,
            ]}
          />
        </div>
      </Card>

      {/* Stats */}
      {resumen && (
        <StatGrid
          stats={[
            { label: "Total", value: resumen.total },
            { label: "Pendientes", value: resumen.pendientes },
            { label: "Aplicadas", value: resumen.aplicadas },
            { label: "Rechazadas", value: resumen.rechazadas },
            { label: "Diferidas", value: resumen.diferidas },
          ]}
        />
      )}

      {/* New novedad form */}
      {showForm && (
        <Card className="p-6 mb-6 rule-top">
          <div className="flex items-center justify-between mb-5">
            <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold">
              Nueva novedad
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
              options={TIPOS_NOVEDAD}
            />
            <Input
              label="Vinculacion ID (opcional)"
              placeholder="UUID de la vinculacion"
              value={formData.vinculacion_id}
              onChange={(e) =>
                setFormData({ ...formData, vinculacion_id: e.target.value })
              }
            />
            <Input
              label="Fecha efectiva"
              type="date"
              value={formData.fecha_efectiva}
              onChange={(e) =>
                setFormData({ ...formData, fecha_efectiva: e.target.value })
              }
            />
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
            <Input
              label="Descripcion"
              placeholder="Detalle de la novedad..."
              value={formData.descripcion}
              onChange={(e) =>
                setFormData({ ...formData, descripcion: e.target.value })
              }
            />
            <Input
              label="Valor"
              type="number"
              placeholder="0"
              value={formData.valor}
              onChange={(e) =>
                setFormData({ ...formData, valor: e.target.value })
              }
            />
          </div>
          <div className="flex gap-3">
            <Button onClick={submitNovedad} loading={submitting}>
              Registrar
            </Button>
            <Button variant="ghost" onClick={() => setShowForm(false)}>
              Cancelar
            </Button>
          </div>
        </Card>
      )}

      {/* Novedades list */}
      {loading ? (
        <div className="py-16 text-center text-ink-400 text-sm">
          Cargando novedades...
        </div>
      ) : novedades.length === 0 ? (
        <EmptyState
          title="Sin novedades"
          description="No hay novedades registradas para este periodo y filtros seleccionados."
          action={
            <Button variant="secondary" onClick={() => setShowForm(true)}>
              <Plus size={16} strokeWidth={1.75} />
              Registrar novedad
            </Button>
          }
        />
      ) : (
        <div className="space-y-3 mb-8">
          {novedades.map((nov) => (
            <Card key={nov.id} className="p-5">
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-3 mb-2">
                    <Badge tone={ESTADO_TONE[nov.estado] ?? "neutral"}>
                      {nov.estado}
                    </Badge>
                    <Badge tone="info">{nov.tipo}</Badge>
                  </div>
                  <div className="text-sm text-ink-900 font-medium mb-1">
                    {nov.descripcion}
                  </div>
                  <div className="flex flex-wrap gap-4 text-xs text-ink-500">
                    {nov.empleado_nombre && <span>{nov.empleado_nombre}</span>}
                    {nov.valor > 0 && (
                      <span className="font-mono">{fmtCOP(nov.valor)}</span>
                    )}
                    {nov.fecha_efectiva && (
                      <span>{fmtDate(nov.fecha_efectiva)}</span>
                    )}
                  </div>
                  {nov.motivo_rechazo && (
                    <div className="mt-2 text-xs text-terracotta-600">
                      Motivo: {nov.motivo_rechazo}
                    </div>
                  )}
                </div>
                {nov.estado === "PENDIENTE" && (
                  <div className="flex gap-2 flex-shrink-0">
                    <Button
                      variant="secondary"
                      size="sm"
                      onClick={() => aplicar(nov.id)}
                    >
                      <Check size={14} strokeWidth={2} />
                      Aplicar
                    </Button>
                    <Button
                      variant="danger"
                      size="sm"
                      onClick={() => rechazar(nov.id)}
                    >
                      <X size={14} strokeWidth={2} />
                      Rechazar
                    </Button>
                  </div>
                )}
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Arrastrar pendientes */}
      <div className="rule-top pt-6">
        {!showArrastrar ? (
          <Button
            variant="secondary"
            onClick={() => setShowArrastrar(true)}
          >
            <ArrowRight size={16} strokeWidth={1.75} />
            Arrastrar pendientes a otro periodo
          </Button>
        ) : (
          <Card className="p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold">
                Arrastrar novedades pendientes
              </div>
              <button onClick={() => setShowArrastrar(false)}>
                <X size={16} className="text-ink-400 hover:text-ink-700" />
              </button>
            </div>
            <p className="text-sm text-ink-500 mb-4">
              Las novedades pendientes del periodo actual se copiaran al periodo
              destino seleccionado.
            </p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
              <Select
                label="Periodo destino"
                value={periodoDestino}
                onChange={(e) => setPeriodoDestino(e.target.value)}
                options={[
                  { value: "", label: "Seleccionar periodo destino" },
                  ...periodos
                    .filter((p) => p.id !== periodoId)
                    .map((p) => ({
                      value: p.id,
                      label: p.nombre || `${p.fecha_inicio} - ${p.fecha_fin}`,
                    })),
                ]}
              />
            </div>
            <div className="flex gap-3">
              <Button
                onClick={arrastrarPendientes}
                loading={arrastrando}
                disabled={!periodoDestino}
              >
                Arrastrar pendientes
              </Button>
              <Button variant="ghost" onClick={() => setShowArrastrar(false)}>
                Cancelar
              </Button>
            </div>
          </Card>
        )}
      </div>
    </AppShell>
  );
}
