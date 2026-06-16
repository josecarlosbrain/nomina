"use client";

import { useState } from "react";
import { Bot, Play, CheckCircle2, XCircle, Clock } from "lucide-react";
import { ModulePage } from "@/components/module-page";
import { Card, Button, Badge } from "@/components/ui";

interface Tarea {
  id: string;
  desc: string;
  agente: string;
  estado: "PENDIENTE" | "EN_CURSO" | "COMPLETADA" | "FALLIDA";
}

const FLUJO: Tarea[] = [
  { id: "1", desc: "Liquidar nómina", agente: "liquidador", estado: "PENDIENTE" },
  { id: "2", desc: "Validar cuadratura", agente: "validador", estado: "PENDIENTE" },
  { id: "3", desc: "Dispersar pagos", agente: "pagador", estado: "PENDIENTE" },
  { id: "4", desc: "Generar reportes", agente: "reportero", estado: "PENDIENTE" },
];

const AGENTES = [
  { nombre: "coordinador", desc: "Orquesta el flujo completo del cierre" },
  { nombre: "liquidador", desc: "Ejecuta el motor de liquidación DSL" },
  { nombre: "validador", desc: "Revisa cuadratura y reglas legales" },
  { nombre: "pagador", desc: "Prepara dispersión bancaria multibanco" },
  { nombre: "reportero", desc: "Genera reportes post-cierre y auditoría" },
];

export default function AgentesPage() {
  const [tareas, setTareas] = useState<Tarea[]>(FLUJO);
  const [corriendo, setCorriendo] = useState(false);

  const ejecutar = async () => {
    setCorriendo(true);
    setTareas(FLUJO);
    for (let i = 0; i < FLUJO.length; i++) {
      await new Promise((r) => setTimeout(r, 700));
      setTareas((prev) => prev.map((t, idx) => (idx === i ? { ...t, estado: "EN_CURSO" } : t)));
      await new Promise((r) => setTimeout(r, 500));
      setTareas((prev) => prev.map((t, idx) => (idx === i ? { ...t, estado: "COMPLETADA" } : t)));
    }
    setCorriendo(false);
  };

  const IconFor = (e: Tarea["estado"]) =>
    e === "COMPLETADA" ? <CheckCircle2 size={18} className="text-jade-500" /> :
    e === "FALLIDA" ? <XCircle size={18} className="text-terracotta-600" /> :
    e === "EN_CURSO" ? <Clock size={18} className="text-ochre-500 animate-spin" /> :
    <Clock size={18} className="text-ink-400" />;

  return (
    <ModulePage
      eyebrow="Analítica · M23"
      title="Arquitectura multi-agente"
      description="Orquestación determinística de agentes especializados que colaboran en el cierre de nómina. Protocolo de mensajes tipados con dependencias."
      legalNotes={["Protocolo de mensajes", "Dependencias", "Log auditable"]}
    >
      <div className="grid grid-cols-1 md:grid-cols-5 gap-3 mb-8">
        {AGENTES.map((a) => (
          <Card key={a.nombre} className="p-4">
            <div className="flex items-center gap-2 mb-2">
              <Bot size={14} className="text-terracotta-600" />
              <span className="font-mono text-xs text-ink-900 uppercase">{a.nombre}</span>
            </div>
            <div className="text-[11px] text-ink-500 leading-relaxed">{a.desc}</div>
          </Card>
        ))}
      </div>

      <Card className="p-7">
        <div className="flex items-center justify-between mb-5">
          <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold">
            Flujo de cierre de nómina
          </div>
          <Button onClick={ejecutar} loading={corriendo}>
            <Play size={14} /> Ejecutar flujo
          </Button>
        </div>

        <div className="space-y-3">
          {tareas.map((t) => (
            <div key={t.id} className="flex items-center gap-4 py-3 px-4 border border-cream-200 bg-cream-50">
              {IconFor(t.estado)}
              <div className="flex-1">
                <div className="text-sm text-ink-900">{t.desc}</div>
                <div className="text-[11px] text-ink-400 font-mono uppercase">{t.agente}</div>
              </div>
              <Badge tone={t.estado === "COMPLETADA" ? "success" : t.estado === "EN_CURSO" ? "warn" : "neutral"}>
                {t.estado}
              </Badge>
            </div>
          ))}
        </div>
      </Card>
    </ModulePage>
  );
}
