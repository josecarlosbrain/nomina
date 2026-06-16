"use client";

import { useMemo, useState } from "react";
import { ModulePage, StatGrid } from "@/components/module-page";
import { Card, Input, Select, Button, Badge } from "@/components/ui";
import { useAuth } from "@/lib/auth-context";
import { fmtNum } from "@/lib/api";

export default function ConvencionesPage() {
  const { ready, user } = useAuth();
  const [tipo, setTipo] = useState("CONVENCION");
  const [afiliados, setAfiliados] = useState("");
  const [planta, setPlanta] = useState("");
  const [verificado, setVerificado] = useState(false);

  const numAfiliados = Number(afiliados) || 0;
  const numPlanta = Number(planta) || 0;

  const { pct, mayoritario } = useMemo(() => {
    if (numPlanta <= 0) return { pct: 0, mayoritario: false };
    const p = (numAfiliados / numPlanta) * 100;
    return { pct: p, mayoritario: numAfiliados / numPlanta > 0.333 };
  }, [numAfiliados, numPlanta]);

  const verificarCobertura = () => {
    setVerificado(true);
  };

  if (!ready || !user) return null;

  return (
    <ModulePage
      eyebrow="Aportes · M16"
      title="Convenciones y pactos colectivos"
      description="Gestión de acuerdos colectivos vigentes. Extensión automática si sindicato mayoritario (>1/3), depósito MinTrabajo, ultraactividad."
      legalNotes={["Ley 50/1990", "Circular 078/2022", "Umbral 33.3%", "Depósito 15 días"]}
    >
      <StatGrid
        stats={[
          { label: "Afiliados", value: afiliados || "0" },
          { label: "Planta total", value: planta || "0" },
          { label: "Porcentaje", value: numPlanta > 0 ? `${pct.toFixed(1)}%` : "—", hint: "afiliación sindical" },
          { label: "Extensión", value: numPlanta > 0 ? (mayoritario ? "SI" : "NO") : "—" },
        ]}
      />

      <Card className="p-7 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Select
            label="Tipo de acuerdo"
            value={tipo}
            onChange={(e) => {
              setTipo(e.target.value);
              setVerificado(false);
            }}
            options={[
              { value: "CONVENCION", label: "Convención colectiva" },
              { value: "PACTO", label: "Pacto colectivo" },
              { value: "LAUDO", label: "Laudo arbitral" },
            ]}
          />
          <Input
            label="Afiliados sindicato"
            type="number"
            value={afiliados}
            onChange={(e) => {
              setAfiliados(e.target.value);
              setVerificado(false);
            }}
          />
          <Input
            label="Planta empleados"
            type="number"
            value={planta}
            onChange={(e) => {
              setPlanta(e.target.value);
              setVerificado(false);
            }}
          />
          <div className="flex items-end">
            <Button className="w-full" onClick={verificarCobertura} disabled={numPlanta <= 0}>
              Verificar cobertura
            </Button>
          </div>
        </div>
      </Card>

      <Card className="p-7">
        <div className="text-[11px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-3">
          Estado de vigencia
        </div>
        {verificado && numPlanta > 0 ? (
          <>
            <div className="flex flex-wrap gap-3 mb-4">
              <Badge tone={mayoritario ? "success" : "neutral"}>
                Cobertura: {pct.toFixed(1)}%
              </Badge>
              <Badge tone={mayoritario ? "warn" : "info"}>
                {mayoritario ? "Sindicato mayoritario (>33.3%)" : "Sindicato minoritario"}
              </Badge>
              {mayoritario && <Badge tone="warn">Extensión automática aplicada</Badge>}
            </div>
            <div className="bg-cream-100 border border-cream-300 p-4 mb-4">
              <div className="grid grid-cols-3 gap-4 text-sm">
                <div>
                  <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-1">Afiliados</div>
                  <div className="text-ink-900 font-medium num">{fmtNum(numAfiliados)}</div>
                </div>
                <div>
                  <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-1">Planta</div>
                  <div className="text-ink-900 font-medium num">{fmtNum(numPlanta)}</div>
                </div>
                <div>
                  <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-1">Ratio</div>
                  <div className="text-ink-900 font-medium num">{(numAfiliados / numPlanta).toFixed(4)}</div>
                </div>
              </div>
            </div>
          </>
        ) : (
          <div className="flex flex-wrap gap-3 mb-4">
            <Badge tone="neutral">Sin verificar</Badge>
          </div>
        )}
        <div className="text-xs text-ink-500">
          RF-16.4: Alertas de vencimiento a los 90 y 30 días. RF-16.7: Cuota sindical por extensión aplicable.
        </div>
      </Card>
    </ModulePage>
  );
}
