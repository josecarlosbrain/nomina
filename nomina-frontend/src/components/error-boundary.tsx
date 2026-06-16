"use client";

import { Component, ReactNode } from "react";

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
  error: Error | null;
}

export class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen flex items-center justify-center bg-cream-100 p-8">
          <div className="max-w-lg text-center">
            <h1 className="font-display text-4xl text-ink-900 tracking-tightest mb-4">
              Error inesperado
            </h1>
            <p className="text-ink-500 text-sm mb-6">
              Algo salió mal al renderizar esta página. Intenta recargar.
            </p>
            <pre className="text-left text-xs font-mono bg-cream-50 border border-cream-300 p-4 mb-6 overflow-auto max-h-40 text-terracotta-700">
              {this.state.error?.message}
            </pre>
            <button
              onClick={() => {
                this.setState({ hasError: false, error: null });
                window.location.reload();
              }}
              className="bg-ink-900 text-cream-50 px-6 py-3 text-sm font-medium hover:bg-terracotta-700 transition-colors"
            >
              Recargar página
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}
