"use client";
import { useState } from "react";
import { BarChart3, Download, FileSpreadsheet } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Button, Card, SectionHeader } from "@/components/ui";
import { API_BASE } from "@/lib/api";

export default function ReportesTHPage() {
  return (
    <AppShell>
      <SectionHeader title="Reportes de Gestión Humana" description="Reportes operacionales, gerenciales y BI" />
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <Card>
          <h3 className="font-semibold flex items-center gap-2"><BarChart3 className="w-4 h-4" /> Listado Empleados</h3>
          <p className="text-sm text-neutral-500 mt-1">Listado filtrable por dependencia, cargo, estado</p>
          <div className="flex gap-2 mt-3">
            <Button size="sm" variant="secondary" onClick={() => window.open(`${API_BASE}/api/v1/reportes/empleados/pdf`, "_blank")} data-testid="rep-emp-pdf"><Download className="w-3 h-3 mr-1" /> PDF</Button>
            <Button size="sm" variant="secondary" onClick={() => window.open(`${API_BASE}/api/v1/reportes/empleados/csv`, "_blank")} data-testid="rep-emp-csv"><FileSpreadsheet className="w-3 h-3 mr-1" /> CSV</Button>
          </div>
        </Card>
        <Card>
          <h3 className="font-semibold flex items-center gap-2"><BarChart3 className="w-4 h-4" /> Costos por Dependencia</h3>
          <p className="text-sm text-neutral-500 mt-1">Costo de nómina agrupado por dependencia</p>
          <Button size="sm" variant="secondary" className="mt-3" data-testid="rep-costos">Ver reporte</Button>
        </Card>
        <Card>
          <h3 className="font-semibold flex items-center gap-2"><BarChart3 className="w-4 h-4" /> Dashboard TH</h3>
          <p className="text-sm text-neutral-500 mt-1">KPIs: evaluaciones, dotación, vacantes, situaciones</p>
          <Button size="sm" variant="secondary" className="mt-3" data-testid="rep-dashboard">Ver dashboard</Button>
        </Card>
        <Card>
          <h3 className="font-semibold flex items-center gap-2"><FileSpreadsheet className="w-4 h-4" /> Medios Magnéticos DIAN</h3>
          <p className="text-sm text-neutral-500 mt-1">Formato 2276 — Información exógena anual</p>
          <Button size="sm" variant="secondary" className="mt-3" data-testid="rep-2276">Generar 2276</Button>
        </Card>
      </div>
    </AppShell>
  );
}
