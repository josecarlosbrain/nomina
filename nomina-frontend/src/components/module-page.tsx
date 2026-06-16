"use client";

import { ReactNode } from "react";
import { AppShell } from "@/components/app-shell";
import { SectionHeader, Card, Badge } from "@/components/ui";
import { useAuth } from "@/lib/auth-context";

export function ModulePage({
  eyebrow,
  title,
  description,
  children,
  action,
  legalNotes,
}: {
  eyebrow: string;
  title: string;
  description: string;
  children: ReactNode;
  action?: ReactNode;
  legalNotes?: string[];
}) {
  const { ready, user } = useAuth();
  if (!ready || !user) return null;
  return (
    <AppShell>
      <SectionHeader eyebrow={eyebrow} title={title} description={description} action={action} />
      {legalNotes && legalNotes.length > 0 && (
        <div className="mb-8 flex flex-wrap gap-2">
          {legalNotes.map((n, i) => (
            <Badge key={i} tone="info">
              {n}
            </Badge>
          ))}
        </div>
      )}
      {children}
    </AppShell>
  );
}

export function StatGrid({ stats }: { stats: { label: string; value: ReactNode; hint?: string }[] }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
      {stats.map((s, i) => (
        <Card key={i} className="p-5">
          <div className="text-[10px] uppercase tracking-[0.14em] text-ink-500 font-semibold mb-2">
            {s.label}
          </div>
          <div className="font-display text-3xl text-ink-900 num">{s.value}</div>
          {s.hint && <div className="text-[11px] text-ink-400 font-mono mt-1">{s.hint}</div>}
        </Card>
      ))}
    </div>
  );
}
