"use client";
import { useEffect, useState } from "react";
import { Package, ShoppingCart, Truck, CheckCircle } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, Button, Card, EmptyState, Input, SectionHeader } from "@/components/ui";
import { api, fmtDate } from "@/lib/api";

interface Articulo { id: string; nombre: string; tipo: string; tallas_disponibles: string[]; activo: boolean; }

export default function DotacionPage() {
  const [articulos, setArticulos] = useState<Articulo[]>([]);
  const [tab, setTab] = useState<"catalogo"|"entregas"|"ordenes">("catalogo");

  useEffect(() => { api<Articulo[]>("/api/v1/dotacion/articulos").then(setArticulos).catch(() => {}); }, []);

  return (
    <AppShell>
      <SectionHeader title="Control de Dotación" description="Catálogo, tallas, proveedores, órdenes y entregas" />
      <div className="flex gap-2 mb-6">
        {(["catalogo","entregas","ordenes"] as const).map((t) => (
          <Button key={t} variant={tab === t ? "primary" : "secondary"} size="sm" onClick={() => setTab(t)} data-testid={`dot-tab-${t}`}>
            {t === "catalogo" && <Package className="w-3 h-3 mr-1" />}
            {t === "entregas" && <Truck className="w-3 h-3 mr-1" />}
            {t === "ordenes" && <ShoppingCart className="w-3 h-3 mr-1" />}
            {t.charAt(0).toUpperCase() + t.slice(1)}
          </Button>
        ))}
      </div>
      {tab === "catalogo" && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {articulos.map((a) => (
            <Card key={a.id}>
              <h3 className="font-semibold">{a.nombre}</h3>
              <Badge tone="neutral">{a.tipo}</Badge>
              <p className="text-xs text-neutral-500 mt-2">Tallas: {a.tallas_disponibles.join(", ")}</p>
            </Card>
          ))}
          {articulos.length === 0 && <EmptyState icon={Package} title="Sin artículos" description="Agregue artículos al catálogo" />}
        </div>
      )}
      {tab === "entregas" && <EmptyState icon={Truck} title="Entregas" description="Busque por vinculación para ver entregas" />}
      {tab === "ordenes" && <EmptyState icon={ShoppingCart} title="Órdenes de compra" description="Cree una orden de compra" />}
    </AppShell>
  );
}
