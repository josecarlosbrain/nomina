"use client";

import { useState } from "react";
import { Sparkles, Send } from "lucide-react";
import { ModulePage } from "@/components/module-page";
import { Card, Button, Input, Badge } from "@/components/ui";

interface Mensaje {
  rol: "user" | "asistente";
  texto: string;
  intencion?: string;
}

const RESPUESTAS: Record<string, string> = {
  SALDO_VACACIONES: "Tienes 15 días de vacaciones disponibles y 7 días acumulados del período anterior.",
  ULTIMO_PAGO: "Tu último pago fue el 28 de febrero de 2026 por $2.450.000 (neto).",
  CONSULTAR_EMBARGOS: "No tienes embargos activos registrados.",
  CONSULTAR_LIBRANZAS: "Tienes 1 libranza activa con Fondecom: cuota $400.000, saldo $7.200.000.",
  CONSULTAR_HISTORICO: "Te muestro tu histórico de los últimos 6 períodos en el portal del empleado.",
  INCAPACIDADES_PENDIENTES: "Tu incapacidad del 10-15 enero está pendiente de cobro a la EPS.",
  CERTIFICADO_INGRESOS: "Tu certificado F220 del año 2025 está disponible para descarga en el portal.",
};

const KEYWORDS: [string, string][] = [
  ["vacaciones", "SALDO_VACACIONES"],
  ["último pago", "ULTIMO_PAGO"],
  ["pago", "ULTIMO_PAGO"],
  ["embargo", "CONSULTAR_EMBARGOS"],
  ["libranza", "CONSULTAR_LIBRANZAS"],
  ["histórico", "CONSULTAR_HISTORICO"],
  ["historico", "CONSULTAR_HISTORICO"],
  ["incapacidad", "INCAPACIDADES_PENDIENTES"],
  ["certificado", "CERTIFICADO_INGRESOS"],
  ["220", "CERTIFICADO_INGRESOS"],
];

function clasificar(texto: string): string {
  const t = texto.toLowerCase();
  for (const [kw, int] of KEYWORDS) if (t.includes(kw)) return int;
  return "DESCONOCIDA";
}

export default function AsistentePage() {
  const [mensajes, setMensajes] = useState<Mensaje[]>([
    { rol: "asistente", texto: "Hola, soy tu asistente de nómina. Puedes preguntarme por vacaciones, pagos, libranzas o certificados." },
  ]);
  const [input, setInput] = useState("");

  const enviar = () => {
    if (!input.trim()) return;
    const user: Mensaje = { rol: "user", texto: input };
    const intencion = clasificar(input);
    const resp: Mensaje = {
      rol: "asistente",
      texto: RESPUESTAS[intencion] ?? "No comprendí tu solicitud. Intenta reformularla.",
      intencion,
    };
    setMensajes([...mensajes, user, resp]);
    setInput("");
  };

  return (
    <ModulePage
      eyebrow="Analítica · M15"
      title="Asistente IA Conversacional"
      description="Consultas en lenguaje natural con clasificación de intención, ACL por rol y auditoría completa."
      legalNotes={["ACL por rol", "Auditoría", "Redacción datos sensibles"]}
    >
      <Card className="p-7">
        <div className="space-y-4 mb-6 max-h-[500px] overflow-y-auto">
          {mensajes.map((m, i) => (
            <div key={i} className={`flex ${m.rol === "user" ? "justify-end" : "justify-start"}`}>
              <div className={`max-w-[70%] px-4 py-3 ${m.rol === "user" ? "bg-ink-900 text-cream-50" : "bg-cream-100 text-ink-900 border border-cream-300"}`}>
                <div className="text-sm leading-relaxed">{m.texto}</div>
                {m.intencion && m.intencion !== "DESCONOCIDA" && (
                  <div className="mt-2">
                    <Badge tone="info">{m.intencion}</Badge>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
        <div className="flex gap-3 rule-top pt-5">
          <div className="flex-1">
            <Input
              placeholder="Escribe tu consulta..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && enviar()}
            />
          </div>
          <Button onClick={enviar}>
            <Send size={16} /> Enviar
          </Button>
        </div>
      </Card>
    </ModulePage>
  );
}
