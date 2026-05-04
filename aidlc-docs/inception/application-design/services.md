# Services — Sistema de Nómina Colombia MVP

Servicios de orquestación que coordinan múltiples componentes para casos de uso de negocio.

---

## SVC-1 — PeriodoCierreOrchestrator
**Propósito**: Orquestar el ciclo completo de cierre de período mensual (Journey J3).

**Componentes que coordina**: C-PERIODO, C-PRELIQUIDADOR, C-NOVEDAD, C-MOTOR, C-PILA, C-DESPRENDIBLE, C-AUDIT

**Flujo de orquestación**:
```
1. PeriodoService.obtener(id) → validar estado ABIERTO o EN_REVISION
2. PreliquidadorService.obtener_ultimo_snapshot(id) → snapshot_final ya calculado por Gloria
3. PreliquidadorService.alertas_consistencia(id) → si bloqueantes, abort
4. PeriodoStateMachine.enviar_a_revision(id) [si estaba ABIERTO]
5. AuthService.require_2fa(usuario_id, "cierre_periodo")
6. ConfirmationWindowService.crear_token() → token con TTL 5s mínimo
7. PeriodoStateMachine.aprobar(id, snapshot_final.id, confirmation_token)
   → CRÍTICO: usa el snapshot existente, NO recalcula
   → calcula hash_nomina del snapshot ya aprobado por Gloria (RNF-02 inmutabilidad)
8. AuditLogger.log("periodo", id, CONFIRM, {hash_nomina, snapshot_id_aprobado})
9. Publica evento periodo.cerrado con referencia al snapshot_id congelado
10. (async) PILAGeneratorService.generar(id, snapshot_id) → lee del snapshot congelado
11. (async) DesprendibleService.generar_masivos(id, snapshot_id) → lee del snapshot congelado
```

**Garantía de inmutabilidad (RNF-02)**: El snapshot que Gloria aprueba en pantalla es exactamente el snapshot que se cierra. NUNCA se recalcula después del paso de aprobación. Cualquier recálculo posterior (post-cierre) requiere nómina de ajuste en el período siguiente.

**Eventos publicados**: `periodo.cerrado`

**Manejo de errores**:
- Si paso 2 detecta alertas bloqueantes → abort, retorna lista de alertas al usuario
- Si paso 4 falla 2FA → HTTP 403
- Si paso 5 falla la ventana de 5s → HTTP 429
- Si pasos 9-10 fallan → eventos en cola Celery con reintentos, no bloquea cierre

---

## SVC-2 — LiquidacionDefinitivaOrchestrator
**Propósito**: Coordinar el flujo completo de liquidación por retiro (Journey J5).

**Componentes que coordina**: C-LIQUIDACION-DEF, C-VACACIONES, C-INCAPACIDAD, C-IBC, C-MOTOR, C-PILA, C-XML-DIAN, C-AUDIT

**Flujo**:
```
1. LiquidacionDefinitivaService.iniciar(vinculacion_id, fecha_retiro)
2. VacacionesService.calcular_proporcionales() + saldo negativo
3. IncapacidadService.consolidar_periodo_actual()
4. CalculationEngine.calcular_empleado() → cesantías, intereses, prima, etc.
5. IBCCalculator.calcular_ibc_periodo_parcial()
6. PreviewLiquidacion al usuario para revisión
7. AuthService.require_2fa() + LiquidacionDefinitivaService.aprobar()
8. PILAGeneratorService.generar_novedad_retiro()
9. XMLDIANBuilder.construir_documento() + XSDValidator.validar() (sin transmisión)
10. PDFGenerator.render(liquidacion_template)
11. AuditLogger.log("liquidacion_definitiva", id, CONFIRM)
12. Inicia conteo de plazo legal (15 días hábiles sector público)
```

**Eventos publicados**: `liquidacion.iniciada`, `liquidacion.aprobada`, `vinculacion.retirada`

---

## SVC-3 — NovedadIngestionService
**Propósito**: Ingreso de novedades con validación en tiempo real (Journey J1).

**Componentes que coordina**: C-NOVEDAD, C-INCAPACIDAD, C-VACACIONES, C-PERIODO, C-PRELIQUIDADOR, C-AUDIT

**Flujo (ejemplo: incapacidad)**:
```
1. PeriodoService.obtener_activo() → debe estar ABIERTO
2. NovedadValidator.validar_empleado_activo()
3. NovedadValidator.validar_fechas_coherentes()
4. NovedadValidator.validar_no_conflicto_vacaciones()
5. IF conflicto con vacaciones programadas → VacacionesService.interrumpir_por_incapacidad()
6. IncapacidadService.registrar() → estado PENDIENTE_TRANSCRIPCION
7. NovedadService.invalidar_snapshots(periodo_id) → próxima preliquidación detecta el cambio
8. AuditLogger.log("novedad", id, INSERT)
9. Publica evento novedad.registrada
```

**Eventos publicados**: `novedad.registrada`, `incapacidad.registrada`

---

## SVC-4 — AumentoSalarialOrchestrator (preparado, ejecutable post-MVP)
**Propósito**: Aplicar aumentos salariales colectivos con retroactivo (M21 Fase 6 — preparación de interfaz).

**Estado en MVP**: Interfaz definida, implementación stub. La lógica completa se construye en Fase 6.

---

## SVC-5 — TenantBootstrapService
**Propósito**: Onboarding de un nuevo cliente (tenant) (Journey J0).

**Componentes que coordina**: C-EMPRESA, C-TENANT, C-AUTH, C-PARAMETRO-NORMATIVO, C-CARGO, C-CONCEPTO, C-TIPO-NOMINA

**Flujo**:
```
1. EmpresaService.crear(data) → genera tenant_id UUID
2. RLSPolicyManager.apply_policy() para todas las tablas con el nuevo tenant
3. ParametroNormativoService.cargar_valores_default_2026() → SMLMV, UVT, tarifas SS
4. TipoNominaService.crear("PLANTA") como tipo default
5. CalendarioNominaService.configurar() según calendario del cliente
6. AuthService.crear_admin_inicial() del tenant
7. AuditLogger.log("empresa", id, INSERT)
```

---

## SVC-6 — SustitucionPensionalOrchestrator
**Propósito**: Gestionar sustitución pensional (Journey J4).

**Componentes que coordina**: C-SUSTITUCION, C-MOTOR, C-PERSONA, C-AUDIT

**Flujo**:
```
1. SustitucionService.crear(pensionado_id, beneficiarios)
2. MesadaDistributor.distribuir() → calcula cuota por beneficiario
3. SustitucionService.validar_invariante_100pct() → suma debe = 100%
4. Cada beneficiario se trata como "receptor" independiente para retención y deducciones
5. AuditLogger.log("sustitucion", id, INSERT)

Eventos en evolución:
- Extinción de beneficiario → MesadaDistributor.acrecimiento_automatico()
- Controversia judicial → suspende cuota, provisiona valor
```

---

## SVC-7 — DashboardAggregator
**Propósito**: Agregar datos en tiempo real para dashboard de cierre (Journey J6).

**Componentes que coordina**: C-PERIODO, C-PRELIQUIDADOR, C-NOVEDAD, C-INCAPACIDAD, C-PILA, C-DESPRENDIBLE

**Estrategia**:
- Agregaciones via vistas materializadas en PostgreSQL
- Caché Redis con TTL de 60s para reducir carga
- Invalidación de caché por eventos: `novedad.registrada`, `preliquidacion.completada`, `periodo.cerrado`

---

## SVC-8 — AuditQueryOrchestrator (Journey J7)
**Propósito**: Servicio de consulta para auditoría con filtros avanzados.

**Componentes que coordina**: C-AUDIT, C-TENANT (filtra por tenant del usuario auditor)

**Flujo**:
```
1. RoleGuard.require_role(AUDITOR)
2. AuditQueryService.find(...) con filtros (período, usuario, módulo, tipo_accion)
3. Resultados siempre limitados al tenant del usuario
4. AuditLogger.log("audit_query", query_id, "QUERY") → meta-auditoría
```

---

## SVC-9 — PortalEmpleadoOrchestrator (Journey J6)
**Propósito**: Servir datos del portal del empleado con control estricto de acceso.

**Componentes que coordina**: C-PORTAL-EMPLEADO, C-AUTH, C-DESPRENDIBLE, C-VACACIONES

**Flujo**:
```
1. AuthService valida sesión del empleado
2. PortalEmpleadoService extrae vinculacion_id del JWT (claim sub)
3. Cualquier consulta verifica: data.vinculacion_id == jwt.sub
4. CualquierViolación → HTTP 403 + AuditLogger CRITICAL
```

---

## SVC-10 — RetencionService
**Propósito**: Calcular retención en la fuente por salarios usando Procedimiento 1 Art. 383 ET.

**Componentes que coordina**: C-RETENCION, C-IBC, C-EMPRESA (parámetros normativos)

**Flujo**:
```
1. Obtener tabla de rangos UVT vigente (parametrizable por empresa)
2. Calcular base gravable: ingresos laborales - ingresos no constitutivos - deducciones - rentas exentas
3. Convertir base a UVT
4. Aplicar tabla de rangos Art. 383 ET (marginal rate por tramo)
5. Convertir resultado a pesos (ROUND_CEILING)
6. Retornar valor de retención
```

**Notas**:
- Tabla de rangos parametrizable: permite actualización anual sin cambio de código
- Soporta límites de deducciones (40% ingresos, 5040 UVT máximo rentas exentas)

---

## SVC-11 — EmbargoOrchestrator
**Propósito**: Gestionar embargos judiciales con protección de mínimo vital.

**Componentes que coordina**: C-EMBARGO, C-MOTOR, C-EMPRESA

**Flujo**:
```
1. EmbargoService.set_embargo_params(vinculacion_id, embargo_data)
2. Calcular salario neto después de deducciones legales
3. Aplicar protección mínimo vital (1 SMLMV inembargable)
4. Para embargo de alimentos: hasta 50% del salario total
5. Para otros embargos: 1/5 del excedente sobre SMLMV
6. Distribuir cuota entre embargos activos por prioridad (fecha de radicación)
7. AuditLogger.log("embargo", id, UPDATE)
```

---

## SVC-12 — MigracionIAOrchestrator
**Propósito**: Orquestar sesiones de migración asistida por IA desde sistemas legacy (M33).

**Componentes que coordina**: C-MIGRACION-IA, C-LLM, C-CONCEPTO, C-PERSONA, C-AUDIT

**Flujo**:
```
1. AgenteMigracion.crear_sesion(usuario_id, nombre_sistema_origen) → sesion_id
2. FileAnalyzer.analizar_archivo(sesion_id, archivo) → estructura detectada (columnas, tipos, muestras)
3. AgenteMigracion.chat(sesion_id, mensaje_usuario) → LLMClient responde con análisis/sugerencias
4. FormulaSuggester.inferir_formulas(columnas_origen, conceptos_destino) → mapeo sugerido
5. AgenteMigracion.confirmar_mapeo(sesion_id, mapeo_aprobado)
6. AgenteMigracion.ejecutar_migracion(sesion_id) → importación con validación
7. AuditLogger.log("migracion", sesion_id, INSERT)
```

**Notas**:
- Sesiones de chat persistentes para continuidad de contexto
- LLMClient soporta OpenAI, Anthropic y Ollama (configurable por empresa)
- Análisis de archivos Excel/CSV con detección automática de estructura

---

## SVC-13 — ConvenioService
**Propósito**: Gestionar convenios y suscripciones de empleados (M30).

**Componentes que coordina**: C-CONVENIO, C-PERSONA, C-MOTOR, C-AUDIT

**Flujo**:
```
1. ConvenioService.crear(data) → convenio_id (tipo: libranza, cooperativa, seguro, fondo)
2. SuscripcionRepository.suscribir(vinculacion_id, convenio_id, valor, fecha_inicio)
3. En preliquidación: motor consulta suscripciones activas y genera concepto de deducción
4. ConvenioService.listar_suscripciones(convenio_id) → reporte para entidad beneficiaria
```

---

## SVC-14 — CentroCostoDistributor
**Propósito**: Distribuir costos de nómina entre centros de costo (M31).

**Componentes que coordina**: C-CENTRO-COSTO, C-PRELIQUIDADOR, C-AUDIT

**Flujo**:
```
1. CentroCostoService.validar_asignacion_100pct(vinculacion_id) → invariante: suma porcentajes = 100%
2. Al cierre de período: distribuir cada concepto calculado entre centros según porcentaje
3. Generar reporte de costos por centro de costo
```

---

## SVC-15 — PrestacionesOrchestrator
**Propósito**: Orquestar cálculo de prestaciones sociales (prima, cesantías, intereses).

**Componentes que coordina**: C-PRESTACIONES, C-MOTOR, C-IBC, C-PERIODO, C-AUDIT

**Flujo**:
```
1. ProvisionService.calcular_provision_mensual(periodo_id) → provisión de prima, cesantías, intereses
2. PrimaService.liquidar_semestral(semestre, vinculacion_ids) → prima jun/dic
3. CesantiasService.liquidar_anual(año, vinculacion_ids) → cesantías a 14 feb
4. CesantiasService.calcular_intereses(año, vinculacion_ids) → 12% anual sobre cesantías
5. AuditLogger.log("prestacion", id, CONFIRM)
```

---

## SVC-16 — DashboardKPIService
**Propósito**: Endpoint `/dashboard` con KPIs en tiempo real.

**Componentes que coordina**: C-DASHBOARD, C-PERIODO, C-PERSONA, C-NOVEDAD, C-PRELIQUIDADOR

**KPIs expuestos**:
```
- total_empleados_activos: count vinculaciones activas
- costo_nomina_periodo_actual: sum devengados último snapshot
- novedades_pendientes: count novedades sin procesar
- estado_periodo: estado actual del período activo
- alertas_criticas: count alertas bloqueantes
- variacion_vs_periodo_anterior: porcentaje cambio costo nómina
```

---

## SVC-17 — FormulaAssistantService
**Propósito**: Endpoint de variables disponibles para asistente de fórmulas con IA.

**Componentes que coordina**: C-CONCEPTO, C-LLM, C-MOTOR

**Flujo**:
```
1. Listar variables disponibles en contexto de cálculo (conceptos, parámetros normativos, campos empleado)
2. Exponer endpoint GET /formulas/variables → catálogo completo con tipos y descripciones
3. LLMClient puede usar el catálogo como contexto para sugerir fórmulas
4. FormulaValidator.validar_sintaxis() valida sugerencia antes de guardar
```

---

## Resumen de Servicios (actualizado)

| Servicio | Journey | Componentes |
|---|---|---|
| SVC-1 PeriodoCierreOrchestrator | J3 Cierre | 8 componentes |
| SVC-2 LiquidacionDefinitivaOrchestrator | J5 Liquidación | 8 componentes |
| SVC-3 NovedadIngestionService | J1 Novedades | 6 componentes |
| SVC-4 AumentoSalarialOrchestrator | (post-MVP) | stub |
| SVC-5 TenantBootstrapService | J0 Configuración | 7 componentes |
| SVC-6 SustitucionPensionalOrchestrator | J4 Pensionados | 4 componentes |
| SVC-7 DashboardAggregator | J6 Dashboard | 6 componentes |
| SVC-8 AuditQueryOrchestrator | J7 Auditoría | 2 componentes |
| SVC-9 PortalEmpleadoOrchestrator | J6 Portal | 4 componentes |
| SVC-10 RetencionService | J3 Cálculo | 3 componentes |
| SVC-11 EmbargoOrchestrator | J3 Cálculo | 3 componentes |
| SVC-12 MigracionIAOrchestrator | J8 Migración | 5 componentes |
| SVC-13 ConvenioService | J1 Convenios | 4 componentes |
| SVC-14 CentroCostoDistributor | J3 Distribución | 3 componentes |
| SVC-15 PrestacionesOrchestrator | J3 Prestaciones | 5 componentes |
| SVC-16 DashboardKPIService | J6 Dashboard | 5 componentes |
| SVC-17 FormulaAssistantService | J8 Fórmulas | 3 componentes |

## Patrones de Orquestación

1. **Sync orchestration**: Operaciones críticas con consistencia fuerte (cierre de período, liquidación)
2. **Async via events**: Operaciones derivadas (generación PDF, transmisión, alertas)
3. **Outbox pattern lite**: Eventos se graban en `audit_log` ANTES de publicar al bus
4. **Saga pattern**: Para operaciones que cruzan bounded contexts con rollback necesario (preparado para M21 retroactivos)
5. **2FA gate**: Operaciones irreversibles requieren MFAService.require_2fa() ANTES de ejecutar
6. **Tenant guard**: TenantMiddleware aplica antes de cualquier servicio
