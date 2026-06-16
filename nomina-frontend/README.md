# Nomina Frontend

Aplicación web (Next.js 14) para el sistema de liquidación de nómina.

## Requisitos

- Node.js 20+
- npm 10+
- Backend corriendo en `http://localhost:8765` (o definir `NEXT_PUBLIC_API_BASE`)

## Instalación

```bash
cd nomina-frontend
npm install
```

## Desarrollo local

```bash
cd nomina-frontend
NEXT_PUBLIC_API_BASE=http://127.0.0.1:8765 npm run dev -- --hostname 127.0.0.1 --port 3000
```

Abrir:

- `http://127.0.0.1:3000`

## Build de producción

```bash
cd nomina-frontend
npm run build
npm run start
```

## Variables de entorno

- `NEXT_PUBLIC_API_BASE`:
  URL base del API backend. Default en código: `http://localhost:8765`.

## Vacaciones (M08)

En la pantalla de vacaciones la solicitud pide:
- Empleado
- Fecha inicio
- Fecha fin
- Fecha de pago

El número de días hábiles lo calcula automáticamente el backend.

## Tipos de nómina (M05)

En el formulario de creación:
- El usuario diligencia `Nombre` y `Periodicidad`.
- El `Código` lo asigna automáticamente el backend.

## Problemas comunes

- Error de fuentes Google en build (`fonts.googleapis.com`):
  ejecutar `npm run build` con conectividad de red.
- Error de módulo `caniuse-lite/dist/unpacker/agents`:
  ejecutar `npm install caniuse-lite browserslist`.
