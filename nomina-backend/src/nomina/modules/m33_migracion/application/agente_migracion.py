"""M33 — Agente de migración con LLM.

Flujo secuencial:
1. INICIO → usuario sube archivo
2. ANALISIS → LLM analiza contenido, detecta columnas, conceptos, fórmulas
3. MAPEO → usuario confirma/ajusta mapeo
4. VALIDACION → valida datos contra reglas del sistema
5. CARGA_EMPLEADOS → carga personas + vinculaciones
6. CARGA_SALARIOS → historial salarial
7. CARGA_VACACIONES → saldos
8. CARGA_EMBARGOS → embargos/libranzas activos
9. CARGA_ACUMULADOS → retención, cesantías
10. CARGA_CONCEPTOS → conceptos de nómina detectados con fórmulas
11. COMPLETADO
"""
from __future__ import annotations

import csv
import io
import json
from decimal import Decimal
from typing import Any

from ..infrastructure.llm_client import LLMClient, LLMConfig

PASOS = [
    "INICIO", "ANALISIS", "MAPEO", "VALIDACION",
    "CARGA_EMPLEADOS", "CARGA_SALARIOS", "CARGA_VACACIONES",
    "CARGA_EMBARGOS", "CARGA_ACUMULADOS", "CARGA_CONCEPTOS",
    "COMPLETADO",
]

SYSTEM_PROMPT = """Eres un agente experto en migración de datos de nómina colombiana.
Tu trabajo es analizar archivos de sistemas de nómina anteriores y ayudar a migrarlos al nuevo sistema.

Debes:
1. Analizar las columnas del archivo y mapearlas a los campos del sistema destino
2. Detectar conceptos de nómina (devengos, deducciones, aportes)
3. Inferir fórmulas de cálculo analizando patrones en los datos
4. Reportar problemas de calidad de datos
5. Guiar al usuario paso a paso

Campos destino del sistema:
- Empleados: cedula, tipo_documento, nombres, apellidos, fecha_nacimiento, direccion, telefono, email
- Vinculación: fecha_ingreso, salario_base, cargo, tipo_contrato, tipo_salario, eps, afp, arl, ccf, banco, cuenta_bancaria
- Vacaciones: dias_disponibles
- Embargos: categoria, monto_total, cuota_mensual, cuenta_judicial, numero_proceso
- Libranzas: operadora, valor_cuota, cuotas_totales, cuotas_pagadas
- Conceptos: codigo, nombre, tipo (DEVENGO_SALARIAL/DEDUCCION_OBLIGATORIA/APORTE_EMPLEADOR), formula, grupo

Para inferir fórmulas, analiza:
- Si una columna siempre es X% de otra → fórmula: ceiling(base * porcentaje)
- Si una columna es condicional → fórmula con if()
- Porcentajes comunes: salud 4%, pensión 4%, ARL 0.522%, SENA 2%, ICBF 3%, CCF 4%

Responde SIEMPRE en español. Sé conciso y claro. Usa formato markdown cuando ayude.
Cuando muestres datos, usa tablas markdown.
"""


class AgenteMigracion:
    def __init__(self, llm: LLMClient):
        self.llm = llm

    async def analizar_archivo(self, contenido: str, nombre: str, n_filas_muestra: int = 10) -> str:
        """Envía muestra del archivo al LLM para análisis inicial."""
        # Tomar las primeras N filas como muestra
        lineas = contenido.strip().split("\n")
        muestra = "\n".join(lineas[:min(n_filas_muestra + 1, len(lineas))])
        total_filas = len(lineas) - 1  # menos header

        prompt = f"""Analiza este archivo de nómina llamado "{nombre}" con {total_filas} filas de datos.

Muestra de las primeras {n_filas_muestra} filas (incluyendo encabezado):

```
{muestra}
```

Por favor:
1. Identifica qué tipo de datos contiene (empleados, liquidación, vacaciones, etc.)
2. Mapea cada columna al campo destino del sistema (o marca como "no aplica")
3. Detecta conceptos de nómina (devengos, deducciones, aportes)
4. Para cada concepto detectado, infiere la fórmula analizando los valores
5. Reporta problemas de calidad (datos vacíos, formatos incorrectos, etc.)
6. Indica cuántos registros se cargarían

Responde en formato estructurado con secciones claras."""

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]
        return await self.llm.chat(messages)

    async def confirmar_mapeo(self, historial: list[dict], mensaje_usuario: str) -> str:
        """Continúa la conversación para ajustar el mapeo."""
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + historial
        messages.append({"role": "user", "content": mensaje_usuario})
        return await self.llm.chat(messages)

    async def generar_plan_carga(self, historial: list[dict], mapeo: dict) -> str:
        """Genera el plan de carga basado en el mapeo confirmado."""
        prompt = f"""El usuario confirmó el mapeo. Genera un plan de carga con:

Mapeo confirmado:
{json.dumps(mapeo, indent=2, ensure_ascii=False)}

Genera:
1. Orden de carga (qué se carga primero)
2. Validaciones que se harán por cada paso
3. Estimación de registros por paso
4. Conceptos de nómina que se crearán con sus fórmulas
5. Advertencias o riesgos

Responde con el plan detallado."""

        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + historial
        messages.append({"role": "user", "content": prompt})
        return await self.llm.chat(messages)

    async def validar_datos(self, historial: list[dict], datos_muestra: str) -> str:
        """Valida una muestra de datos contra las reglas del sistema."""
        prompt = f"""Valida estos datos contra las reglas del sistema de nómina colombiano:

{datos_muestra}

Verifica:
- Cédulas válidas (numéricas, longitud correcta)
- Salarios >= SMLMV ($1,535,000 para 2026) o justificación
- Fechas en formato correcto
- Campos obligatorios no vacíos
- Valores numéricos coherentes (no negativos, dentro de rangos)

Reporta errores, advertencias y registros válidos."""

        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + historial
        messages.append({"role": "user", "content": prompt})
        return await self.llm.chat(messages)

    async def generar_informe(self, historial: list[dict], resultados: dict) -> str:
        """Genera informe final de migración."""
        prompt = f"""La migración terminó. Genera un informe ejecutivo con:

Resultados:
{json.dumps(resultados, indent=2, ensure_ascii=False)}

Incluye:
1. Resumen ejecutivo
2. Registros cargados por tipo
3. Errores encontrados y cómo se resolvieron
4. Conceptos de nómina creados con sus fórmulas
5. Recomendaciones post-migración
6. Siguiente paso recomendado"""

        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + historial
        messages.append({"role": "user", "content": prompt})
        return await self.llm.chat(messages)
