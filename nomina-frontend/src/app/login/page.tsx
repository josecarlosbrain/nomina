"use client";

import { useState } from "react";
import { useAuth } from "@/lib/auth-context";
import { Button, Input } from "@/components/ui";
import { ApiError } from "@/lib/api";

export default function LoginPage() {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await login(email, password);
    } catch (err) {
      if (err instanceof ApiError)
        setError(err.message || "Credenciales incorrectas");
      else setError("Error de conexión con el servidor");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen grid grid-cols-1 lg:grid-cols-12">
      {/* Lado izquierdo: identidad */}
      <div className="hidden lg:flex lg:col-span-7 bg-ink-900 text-cream-50 relative overflow-hidden">
        <div className="absolute inset-0">
          <div className="absolute -top-32 -left-32 w-[600px] h-[600px] rounded-full bg-terracotta-700/30 blur-3xl" />
          <div className="absolute -bottom-32 -right-32 w-[500px] h-[500px] rounded-full bg-jade-600/15 blur-3xl" />
        </div>

        <div className="relative z-10 flex flex-col justify-between p-16 w-full">
          <div>
            <div className="text-[11px] uppercase tracking-[0.22em] text-cream-300/70 mb-2">
              I&T Barranquilla
            </div>
            <div className="font-display text-5xl tracking-tightest leading-none">
              Nómina<span className="text-terracotta-500">.</span>
            </div>
          </div>

          <div className="max-w-lg">
            <div className="text-[11px] uppercase tracking-[0.18em] text-terracotta-500 font-semibold mb-4">
              Sistema de liquidación · Colombia
            </div>
            <h2 className="font-display text-5xl leading-[0.95] tracking-tightest mb-6">
              Cada peso<br />
              <span className="italic text-terracotta-400">en su lugar.</span>
            </h2>
            <p className="text-cream-300/80 text-base leading-relaxed">
              29 módulos. 195 reglas. Un solo sistema construido sobre cumplimiento
              estricto de la legislación colombiana, con auditoría inmutable y
              aislamiento multi-tenant a nivel de base de datos.
            </p>
          </div>

          <div className="grid grid-cols-3 gap-8 rule-top pt-8 border-cream-300/15">
            <Stat label="Módulos" value="29" />
            <Stat label="Tests verde" value="299" />
            <Stat label="Aislamiento" value="RLS" mono={false} />
          </div>
        </div>
      </div>

      {/* Lado derecho: form */}
      <div className="lg:col-span-5 flex items-center justify-center p-8 lg:p-16 bg-cream-100">
        <div className="w-full max-w-sm">
          <div className="lg:hidden mb-10">
            <div className="font-display text-4xl tracking-tightest text-ink-900">
              Nómina<span className="text-terracotta-600">.</span>
            </div>
          </div>

          <div className="text-[11px] uppercase tracking-[0.18em] text-terracotta-600 font-semibold mb-3">
            Iniciar sesión
          </div>
          <h1 className="font-display text-4xl text-ink-900 tracking-tightest leading-none mb-2">
            Bienvenido
          </h1>
          <p className="text-ink-500 text-sm mb-10">
            Accedé con tus credenciales corporativas.
          </p>

          <form onSubmit={onSubmit} className="space-y-5">
            <Input
              label="Correo"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              autoComplete="email"
            />
            <Input
              label="Contraseña"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              autoComplete="current-password"
            />
            {error && (
              <div className="text-sm text-terracotta-700 bg-terracotta-50 border border-terracotta-600/30 px-3 py-2">
                {error}
              </div>
            )}
            <Button type="submit" loading={loading} className="w-full" size="lg">
              Acceder al sistema
            </Button>
          </form>

          <div className="mt-10 pt-6 rule-top text-[11px] text-ink-400 leading-relaxed">
            Sesión protegida con JWT RS256 · Refresh con detección de reuso
            (BR-AUTH-03) · Auditoría inmutable LEGAL-07.
          </div>
        </div>
      </div>
    </div>
  );
}

function Stat({ label, value, mono = true }: { label: string; value: string; mono?: boolean }) {
  return (
    <div>
      <div className={`${mono ? "font-mono" : "font-display"} text-3xl text-cream-50 leading-none num`}>
        {value}
      </div>
      <div className="text-[10px] uppercase tracking-[0.16em] text-cream-300/60 mt-1.5">
        {label}
      </div>
    </div>
  );
}
