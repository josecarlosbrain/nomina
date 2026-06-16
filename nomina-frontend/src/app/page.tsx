"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ArrowUpRight, CalendarRange, Palmtree, HeartPulse, FileSpreadsheet, AlertTriangle, Users, TrendingUp, Wallet } from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { AppShell } from "@/components/app-shell";
import { Badge, Card, SectionHeader } from "@/components/ui";
import { api, fmtCOP } from "@/lib/api";

interface Dashboard {
  empleados_activos: number;
  ultimo_periodo: { fecha_inicio: string; fecha_fin: string; total_devengos: number; total_deducciones: number; total_neto: number; empleados_liquidados: number } | null;
  periodos_abiertos: number;
  embargos: { activos: number; cuota_mensual_total: number };
  libranzas: { activas: number; cuota_mensual_total: number };
  vacaciones_pendientes_dias: number;
  provisiones: Record<string, number>;
  alertas: { tipo: string; mensaje: string }[];
}

export default function HomePage() {
  const { user, ready } = useAuth();
  const [dash, setDash] = useState<Dashboard | null>(null);

  useEffect(() => {
    if (ready && user) {
      api<Dashboard>("/api/v1/dashboard").then(setDash).catch(() => {});
    }
  }, [ready, user]);

  if (!ready || !user) return null;

  const hour = new Date().getHours();
  const greeting = hour < 12 ? "Buenos dias" : hour < 19 ? "Buenas tardes" : "Buenas noches";
  const p = dash?.ultimo_periodo;

  return (
    <AppShell>
      <SectionHeader
        eyebrow="Dashboard ejecutivo"
        title={<>{greeting},<br /><span className="italic text-terracotta-600">operador.</span></>}
        description="Resumen operativo del sistema de nomina."
      />

      {/* KPIs principales */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-px bg-cream-300 mb-8 border border-cream-300">
        <Kpi icon={Users} label="Empleados activos" value={dash ? String(dash.empleados_activos) : "—"} />
        <Kpi icon={Wallet} label="Costo nomina" value={p ? fmtCOP(p.total_devengos) : "—"} sub={p ? `${p.fecha_inicio} → ${p.fecha_fin}` : "sin periodos"} />
        <Kpi icon={TrendingUp} label="Neto pagado" value={p ? fmtCOP(p.total_neto) : "—"} sub={p ? `${p.empleados_liquidados} empleados` : ""} accent />
        <Kpi icon={CalendarRange} label="Periodos abiertos" value={dash ? String(dash.periodos_abiertos) : "—"} />
      </div>

      {/* Alertas */}
      {dash && dash.alertas.length > 0 && (
        <div className="mb-8 space-y-2">
          {dash.alertas.map((a, i) => (
            <div key={i} className={`flex items-center gap-3 px-4 py-3 border text-sm ${
              a.tipo === "WARN" ? "border-amber-300 bg-amber-50 text-amber-800" : "border-blue-300 bg-blue-50 text-blue-800"
            }`}>
              <AlertTriangle size={16} />
              {a.mensaje}
            </div>
          ))}
        </div>
      )}

      {/* Indicadores secundarios */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <MiniCard label="Embargos activos" value={dash ? String(dash.embargos.activos) : "0"} sub={dash ? `${fmtCOP(dash.embargos.cuota_mensual_total)}/mes` : ""} />
        <MiniCard label="Libranzas activas" value={dash ? String(dash.libranzas.activas) : "0"} sub={dash ? `${fmtCOP(dash.libranzas.cuota_mensual_total)}/mes` : ""} />
        <MiniCard label="Vacaciones pendientes" value={dash ? `${dash.vacaciones_pendientes_dias.toFixed(0)}` : "0"} sub="dias acumulados" />
        <MiniCard label="Deducciones" value={p ? fmtCOP(p.total_deducciones) : "—"} sub="ultimo periodo" />
      </div>

      {/* Provisiones */}
      {dash && Object.keys(dash.provisiones).length > 0 && (
        <div className="mb-8">
          <div className="text-[11px] uppercase tracking-[0.18em] text-ink-500 font-semibold mb-3">Provisiones acumuladas</div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {Object.entries(dash.provisiones).map(([tipo, valor]) => (
              <div key={tipo} className="bg-cream-50 border border-cream-300 p-4">
                <div className="text-[10px] text-ink-400 uppercase mb-1">{tipo.replace(/_/g, " ")}</div>
                <div className="font-display text-xl text-ink-900 num">{fmtCOP(valor)}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Acciones rapidas */}
      <div className="text-[11px] uppercase tracking-[0.18em] text-ink-500 font-semibold mb-4">Acciones rapidas</div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
        <QuickAction href="/periodos" icon={CalendarRange} title="Abrir periodo" description="Crear y gestionar el ciclo de nomina." />
        <QuickAction href="/prenomina" icon={TrendingUp} title="Liquidar pre-nomina" description="Ejecutar motor de conceptos." />
        <QuickAction href="/vacaciones/libro" icon={Palmtree} title="Libro vacaciones" description="Saldos y control de dias." />
        <QuickAction href="/pila" icon={FileSpreadsheet} title="Generar PILA" description="Planilla de aportes SS." />
      </div>
    </AppShell>
  );
}

function Kpi({ icon: Icon, label, value, sub, accent }: { icon: any; label: string; value: string; sub?: string; accent?: boolean }) {
  return (
    <div className="bg-cream-50 p-5">
      <div className="flex items-center gap-2 mb-2">
        <Icon size={14} className="text-ink-400" />
        <span className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold">{label}</span>
      </div>
      <div className={`font-display text-2xl tracking-tightest leading-none num ${accent ? "text-jade-600" : "text-ink-900"}`}>{value}</div>
      {sub && <div className="text-[10px] text-ink-400 mt-1.5 font-mono">{sub}</div>}
    </div>
  );
}

function MiniCard({ label, value, sub }: { label: string; value: string; sub?: string }) {
  return (
    <Card className="p-4">
      <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-1">{label}</div>
      <div className="font-display text-xl text-ink-900 num">{value}</div>
      {sub && <div className="text-[10px] text-ink-400 font-mono mt-0.5">{sub}</div>}
    </Card>
  );
}

function QuickAction({ href, icon: Icon, title, description }: { href: string; icon: any; title: string; description: string }) {
  return (
    <Link href={href} className="group block bg-cream-50 border border-cream-300 p-6 hover:border-ink-900 hover:shadow-lift transition-all">
      <div className="flex items-start justify-between mb-6">
        <div className="w-10 h-10 bg-ink-900 text-cream-50 flex items-center justify-center group-hover:bg-terracotta-600 transition-colors">
          <Icon size={18} strokeWidth={1.75} />
        </div>
        <ArrowUpRight size={18} className="text-ink-400 group-hover:text-ink-900 transition-all" />
      </div>
      <div className="font-display text-xl text-ink-900 tracking-tight mb-1.5">{title}</div>
      <div className="text-[13px] text-ink-500 leading-relaxed">{description}</div>
    </Link>
  );
}
