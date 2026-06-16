"use client";

import { useState } from "react";
import { KeyRound, Plus, Copy } from "lucide-react";
import { ModulePage, StatGrid } from "@/components/module-page";
import { Card, Button, Input, Badge } from "@/components/ui";

export default function PortalOperadorasPage() {
  const [operadoras] = useState([
    { nit: "900111222", runeol: "RUNEOL001", razon: "Fondecom", estado: "ACTIVA", superfin: true },
    { nit: "900333444", runeol: "RUNEOL015", razon: "Coopserp", estado: "ACTIVA", superfin: true },
    { nit: "900555666", runeol: "RUNEOL027", razon: "Cooprudea", estado: "SUSPENDIDA", superfin: false },
  ]);
  const [tokenGenerado, setTokenGenerado] = useState<string | null>(null);

  return (
    <ModulePage
      eyebrow="Analítica · M18"
      title="Portal B2B operadoras de libranza"
      description="Registro de operadoras autorizadas, emisión de API keys y endpoint de consulta de cupo en tiempo real. Ley 1527/2012."
      legalNotes={["Ley 1527/2012", "RUNEOL", "API Key SHA-256", "Vigencia 365 días"]}
    >
      <StatGrid
        stats={[
          { label: "Operadoras", value: operadoras.length },
          { label: "Activas", value: operadoras.filter((o) => o.estado === "ACTIVA").length },
          { label: "API Keys vigentes", value: "2" },
          { label: "Consultas/día", value: "142" },
        ]}
      />

      <Card className="p-7 mb-6">
        <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-4">
          Operadoras registradas
        </div>
        <div className="space-y-0">
          <div className="grid grid-cols-12 gap-3 pb-2 rule-bottom text-[10px] uppercase tracking-wider text-ink-500 font-semibold">
            <div className="col-span-3">Razón social</div>
            <div className="col-span-2">RUNEOL</div>
            <div className="col-span-2">NIT</div>
            <div className="col-span-2">Superfinanciera</div>
            <div className="col-span-1">Estado</div>
            <div className="col-span-2 text-right">API Key</div>
          </div>
          {operadoras.map((o) => (
            <div key={o.nit} className="grid grid-cols-12 gap-3 py-3 border-b border-cream-200 last:border-0 items-center text-sm">
              <div className="col-span-3 text-ink-900">{o.razon}</div>
              <div className="col-span-2 font-mono text-xs text-ink-500">{o.runeol}</div>
              <div className="col-span-2 font-mono text-xs text-ink-500">{o.nit}</div>
              <div className="col-span-2">
                {o.superfin ? <Badge tone="success">Inscrita</Badge> : <Badge tone="danger">No</Badge>}
              </div>
              <div className="col-span-1">
                <Badge tone={o.estado === "ACTIVA" ? "success" : "warn"}>{o.estado}</Badge>
              </div>
              <div className="col-span-2 text-right">
                <Button
                  size="sm"
                  variant="ghost"
                  disabled={o.estado !== "ACTIVA"}
                  onClick={() => setTokenGenerado(Array.from(crypto.getRandomValues(new Uint8Array(24))).map((b) => b.toString(16).padStart(2, "0")).join(""))}
                >
                  <KeyRound size={14} /> Emitir
                </Button>
              </div>
            </div>
          ))}
        </div>
      </Card>

      {tokenGenerado && (
        <Card className="p-7 border-terracotta-600/40">
          <div className="text-[11px] uppercase tracking-[0.14em] text-terracotta-600 font-semibold mb-2">
            API Key generada (mostrada una sola vez)
          </div>
          <div className="flex items-center gap-3">
            <code className="flex-1 font-mono text-xs text-ink-900 bg-cream-100 px-4 py-3 break-all">{tokenGenerado}</code>
            <Button size="sm" variant="secondary" onClick={() => navigator.clipboard.writeText(tokenGenerado)}>
              <Copy size={14} /> Copiar
            </Button>
          </div>
        </Card>
      )}
    </ModulePage>
  );
}
