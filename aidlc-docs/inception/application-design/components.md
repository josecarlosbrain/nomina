# Components — Sistema de Nómina Colombia MVP

## Bounded Contexts y Componentes

### BC1 — Multi-tenant & Security (transversal)

#### C-AUTH — Authentication & Authorization
- **Responsabilidad**: Gestionar autenticación JWT, OAuth2, 2FA TOTP, refresh tokens, RBAC, ventana de confirmación ≥5s para operaciones irreversibles
- **Interfaces expuestas**: `AuthService`, `TokenManager`, `MFAService`, `RoleGuard`, `ConfirmationWindowService`
- **Persistencia**: tablas `user`, `refresh_token`, `mfa_secret`, `role_assignment`, `confirmation_token` (con TTL)

#### C-TENANT — Tenant Context Manager
- **Responsabilidad**: Inyectar `tenant_id` en cada request, aplicar RLS, aislar datos
- **Interfaces expuestas**: `TenantContext`, `RLSPolicyManager`, `TenantMiddleware`
- **Persistencia**: tabla `empresa` (tenant root), políticas RLS PostgreSQL

#### C-AUDIT — Audit Log
- **Responsabilidad**: Capturar before/after de operaciones críticas, escribir append-only
- **Interfaces expuestas**: `AuditLogger`, `AuditQueryService`
- **Persistencia**: `audit_log` particionada por mes, archivado a S3 con object lock

#### C-LLM — LLMClient (interfaz abstracta — implementado en M33)
- **Responsabilidad**: Interfaz abstracta para modelos LLM con implementaciones concretas para OpenAI, Anthropic y Ollama (local). Usado por AgenteMigracion (M33) y asistente de fórmulas
- **Interfaces expuestas**: `LLMClient` (abstract), `OpenAIClient`, `AnthropicClient`, `OllamaClient`
- **Persistencia**: `llm_session`, `llm_message` (historial de conversaciones)

---

### BC2 — Payroll Core

#### C-EMPRESA — Empresa Manager (M24 + M01)
- **Responsabilidad**: CRUD de empresas (tenants), parámetros normativos por empresa, naturaleza jurídica
- **Interfaces expuestas**: `EmpresaService`, `ParametroNormativoService`
- **Persistencia**: `empresa`, `parametro_normativo` (con vigencias)

#### C-PERSONA — Persona & Vinculación (M01)
- **Responsabilidad**: Registro permanente de personas (por cédula), gestión de vinculaciones laborales, reingreso
- **Interfaces expuestas**: `PersonaService`, `VinculacionService`
- **Persistencia**: `empleado_persona`, `vinculacion`, `historial_vinculacion`

#### C-CARGO — Cargos y Escalas (M01)
- **Responsabilidad**: Maestro de cargos, niveles, grados, asignación básica con historial de vigencias
- **Interfaces expuestas**: `CargoService`, `EscalaSalarialService`
- **Persistencia**: `cargo`, `historial_cargo`

#### C-CONCEPTO — Motor de Conceptos (M02)
- **Responsabilidad**: Definición de conceptos parametrizables, fórmulas, dependencias topológicas, validación
- **Interfaces expuestas**: `ConceptoService`, `FormulaParser`, `FormulaValidator`, `TopologicalSorter`
- **Persistencia**: `concepto`, `concepto_dependencia`, `concepto_vigencia`

---

### BC3 — Calculation Engine

#### C-MOTOR — Motor de Cálculo Determinístico (M02 runtime)
- **Responsabilidad**: Evaluar fórmulas en orden topológico, aritmética Decimal(6), ROUND_CEILING, idempotencia
- **Interfaces expuestas**: `CalculationEngine`, `FormulaEvaluator`, `DecimalArithmetic`
- **Persistencia**: ninguna directa (lee de C-CONCEPTO, escribe en C-LIQUIDACION)

#### C-IBC — IBC Calculator (M13)
- **Responsabilidad**: Calcular IBC salud, pensión, ARL, parafiscales (con período mixto, salario integral, topes)
- **Interfaces expuestas**: `IBCCalculator`, `IBCMixtoCalculator`
- **Persistencia**: snapshot en `liquidacion_empleado.conceptos_calculados` (JSONB)

#### C-VACACIONES — Vacaciones Engine (M08)
- **Responsabilidad**: Cuenta corriente, 4 modalidades, interrupción por incapacidad, proporcionales, saldo negativo
- **Interfaces expuestas**: `VacacionesService`, `CuentaCorrienteVacaciones`
- **Persistencia**: `vacaciones`, `vacaciones_cuenta_corriente`

#### C-INCAPACIDAD — Incapacidades Engine (M09)
- **Responsabilidad**: Registro, transcripción, IBC mixto, alertas días 120/150/180/540, flujo cobro EPS/ARL/AFP
- **Interfaces expuestas**: `IncapacidadService`, `LicenciaService`
- **Persistencia**: `incapacidad`, `licencia`, `cobro_eps_arl`

#### C-LIQUIDACION-DEF — Liquidación Definitiva (M12)
- **Responsabilidad**: Cálculo de retiro: cesantías, intereses, prima proporcional, vacaciones, sanción mora
- **Interfaces expuestas**: `LiquidacionDefinitivaService`
- **Persistencia**: `liquidacion_definitiva`, `liquidacion_documento`

---

### BC4 — Period Lifecycle

#### C-PERIODO — Periodo State Machine (M17)
- **Responsabilidad**: Ciclo del período (ABIERTO → EN_REVISION → CERRADO → AJUSTE), reapertura, hash_nomina
- **Interfaces expuestas**: `PeriodoService`, `PeriodoStateMachine`
- **Persistencia**: `periodo_nomina`, `periodo_evento`

#### C-PRELIQUIDADOR — Preliquidador (M17)
- **Responsabilidad**: Ejecutar motor de cálculo sobre todos los empleados del período, generar snapshots, comparar
- **Interfaces expuestas**: `PreliquidadorService`, `SnapshotService`, `DiffService`
- **Persistencia**: `liquidacion_empleado` (snapshots versionados)

#### C-NOVEDAD — Novedades Manager (M17)
- **Responsabilidad**: Ingreso, validación en tiempo real, invalidación de snapshots
- **Interfaces expuestas**: `NovedadService`, `NovedadValidator`
- **Persistencia**: `novedad`

#### C-ENCARGO — Encargos (M03)
- **Responsabilidad**: Encargos temporales, salario efectivo (in dubio pro operario), cupo titular, alertas
- **Interfaces expuestas**: `EncargoService`, `SalarioEfectivoResolver`
- **Persistencia**: `encargo`

#### C-SUSTITUCION — Sustitución Pensional (M07)
- **Responsabilidad**: Beneficiarios, distribución mesada, acrecimiento, controversia judicial
- **Interfaces expuestas**: `SustitucionService`, `MesadaDistributor`
- **Persistencia**: `sustitucion_pensional`, `beneficiario_sustitucion`

#### C-HISTORIA — Historia Laboral (M04)
- **Responsabilidad**: Cómputo de tiempo (4 modos), reingreso, recuperación de contadores
- **Interfaces expuestas**: `HistoriaLaboralService`, `ComputadorTiempo`
- **Persistencia**: lectura de `vinculacion`, escritura en `historia_computo`

#### C-TIPO-NOMINA — Tipos de Nómina (M05)
- **Responsabilidad**: Planta, pensionados, ESE, temporal, aprendices, adicional. Calendarios y conceptos por tipo
- **Interfaces expuestas**: `TipoNominaService`, `CalendarioNominaService`
- **Persistencia**: `tipo_nomina`, `calendario_nomina`

#### C-RETENCION — Retención en la Fuente (M13)
- **Responsabilidad**: Calcular retención en la fuente salarios Procedimiento 1 Art. 383 ET, tabla parametrizable de rangos UVT, deducciones y rentas exentas
- **Interfaces expuestas**: `RetencionService`
- **Persistencia**: `retencion_parametro` (rangos UVT vigentes), snapshot en `liquidacion_empleado.conceptos_calculados`

#### C-EMBARGO — Embargos (M13)
- **Responsabilidad**: Gestión de embargos judiciales con protección de mínimo vital (SMLMV), cálculo de cuota embargable según tipo (alimentos vs. otros)
- **Interfaces expuestas**: `EmbargoService`
- **Persistencia**: `embargo`, `embargo_descuento`

#### C-PRESTACIONES — Prestaciones Sociales (M14)
- **Responsabilidad**: Cálculo de prima semestral (junio/diciembre), cesantías anuales (14 feb), intereses sobre cesantías, provisiones mensuales
- **Interfaces expuestas**: `ProvisionService`, `PrimaService`, `CesantiasService`
- **Persistencia**: `provision_prestacion`, `liquidacion_prestacion`

---

### BC5 — Integrations & Output

#### C-PILA — PILA Generator (M13)
- **Responsabilidad**: Generar archivo plano PILA al cierre, novedades (IGN, RET, ING, MAT, VSP), trazabilidad
- **Interfaces expuestas**: `PILAGeneratorService`, `PILAArchivoService`
- **Persistencia**: `pila_planilla`, `pila_novedad`

#### C-DESPRENDIBLE — Desprendible Generator (M22)
- **Responsabilidad**: Generación masiva de PDFs de desprendible al cierre del período
- **Interfaces expuestas**: `DesprendibleService`, `PDFGenerator`
- **Persistencia**: archivos en S3, referencia en `desprendible`

#### C-XML-DIAN — XML DIAN Builder & Nómina Electrónica (M14)
- **Responsabilidad**: Generar XML UBL 2.1, validar contra XSD, router de nómina electrónica (generar, descargar), transmisión a DIAN
- **Interfaces expuestas**: `XMLDIANBuilder`, `XSDValidator`, `NominaElectronicaRouter`
- **Persistencia**: `xml_dian_documento` (estados: pendiente, generado, transmitido, aceptado, rechazado)

---

### BC6 — User Interface

#### C-DASHBOARD — Dashboard Service (M22)
- **Responsabilidad**: Estado del checklist 10 pasos, alertas pendientes, agregaciones, endpoint `/dashboard` con KPIs en tiempo real (total empleados, costo nómina, novedades pendientes, estado períodos)
- **Interfaces expuestas**: `DashboardService`, `AlertasService`, `KPIAggregator`
- **Persistencia**: lectura agregada de varias tablas + caché Redis

#### C-PORTAL-EMPLEADO — Portal Empleado (M22)
- **Responsabilidad**: Acceso del empleado a sus propios desprendibles, saldo vacaciones
- **Interfaces expuestas**: `PortalEmpleadoService`
- **Persistencia**: lectura filtrada por `vinculacion_id` del usuario autenticado

---

### BC7 — Extended Modules

#### C-CONVENIO — Convenios (M30)
- **Responsabilidad**: CRUD de convenios (libranzas, cooperativas, seguros, fondos), gestión de suscripciones de empleados, cálculo de descuentos periódicos
- **Interfaces expuestas**: `ConvenioRepository`, `SuscripcionRepository`, `ConvenioService`
- **Persistencia**: `convenio`, `suscripcion_convenio`

#### C-CENTRO-COSTO — Centros de Costo (M31)
- **Responsabilidad**: Maestro de centros de costo jerárquico, asignación de empleados a centros (con porcentaje), validación invariante 100% por empleado, distribución de costos de nómina
- **Interfaces expuestas**: `CentroCostoRepository`, `AsignacionRepository`, `CentroCostoService`
- **Persistencia**: `centro_costo`, `asignacion_centro_costo`

#### C-NOVEDAD-EXT — Novedades Extendidas (M32)
- **Responsabilidad**: Modelo extendido de novedades con tipos SUSPENSION, LICENCIA, AUSENCIA; campo `metadata_json` para datos variables (horas extras: tipo, cantidad, factor; recargos nocturnos, dominicales)
- **Interfaces expuestas**: `NovedadModel`, `NovedadExtService`
- **Persistencia**: `novedad` (con columna `metadata_json` JSONB), `novedad_tipo`

#### C-MIGRACION-IA — Migración Asistida por IA (M33)
- **Responsabilidad**: Agente de migración con chat interactivo, análisis de archivos (Excel/CSV) de sistemas legacy, inferencia de fórmulas y mapeo de conceptos, sesiones de chat persistentes
- **Interfaces expuestas**: `AgenteMigracion`, `LLMClient`, `FileAnalyzer`, `FormulaSuggester`
- **Persistencia**: `migracion_sesion`, `migracion_archivo`, `migracion_mapeo`, `chat_session`, `chat_message`

#### C-DETALLE-LIQ — Detalle de Liquidación (transversal)
- **Responsabilidad**: Tabla normalizada de detalle de liquidación con una fila por concepto calculado, permite consultas analíticas y trazabilidad granular
- **Interfaces expuestas**: `DetalleLiquidacionService`
- **Persistencia**: `detalle_liquidacion` (vinculacion_id, periodo_id, concepto_id, valor, base, cantidad, tipo)

---

## Resumen: 33 componentes en 7 bounded contexts

| BC | Componentes | Total |
|---|---|---|
| BC1 Security | C-AUTH (incluye ConfirmationWindowService), C-TENANT, C-AUDIT, C-LLM | 4 |
| BC2 Payroll Core | C-EMPRESA, C-PERSONA, C-CARGO, C-CONCEPTO | 4 |
| BC3 Calculation Engine | C-MOTOR, C-IBC, C-VACACIONES, C-INCAPACIDAD, C-LIQUIDACION-DEF, C-RETENCION, C-EMBARGO, C-PRESTACIONES | 8 |
| BC4 Period Lifecycle | C-PERIODO, C-PRELIQUIDADOR, C-NOVEDAD, C-ENCARGO, C-SUSTITUCION, C-HISTORIA, C-TIPO-NOMINA | 7 |
| BC5 Integrations | C-PILA, C-DESPRENDIBLE, C-XML-DIAN | 3 |
| BC6 UI | C-DASHBOARD, C-PORTAL-EMPLEADO | 2 |
| BC7 Extended Modules | C-CONVENIO, C-CENTRO-COSTO, C-NOVEDAD-EXT, C-MIGRACION-IA, C-DETALLE-LIQ | 5 |
| **Total** | | **33** |
