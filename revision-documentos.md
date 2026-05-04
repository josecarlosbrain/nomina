Perfecto. Ahora tengo toda la información. Produciré la revisión detallada en español.

---

# REVISIÓN DETALLADA DE DOCUMENTACIÓN — PROYECTO RESONDÍA (NÓMINA COLOMBIA)

## Resumen Ejecutivo

He revisado los 25 archivos .md del proyecto Sistema de Liquidación de Nómina Colombia (basado en AI-DLC, contexto RespondIA). El conjunto documental está **bien estructurado y extremadamente completo** en las fases INCEPTION y parcialmente en CONSTRUCTION (S0 — Unit-M24). Los documentos reflejan un proyecto ambicioso, reguladamente denso y con excelente atención a la normatividad colombiana.

**Veredicto general**: Documentación **sólida con detalles ejecutables**, pero con algunos **vacíos tácticos en Units M01-M23** y **inconsistencias menores de trazabilidad horizontal**. La calidad desciende significativamente cuando se abandona la fase INCEPTION.

---

## REVISIÓN INDIVIDUAL POR ARCHIVO

### 1. **aidlc-state.md**

**Propósito**: Tracker de estado del proyecto y configuración del workspace AI-DLC.

**Contenido principal**:
- Nombre proyecto: Sistema de Liquidación de Nómina Colombia (Greenfield)
- Fecha inicio: 2026-04-06
- Estado actual: CONSTRUCTION Sprint S0 Unit-M24 (código parcial, awaiting checkpoint)
- PRD base: v8.0 (29 módulos, ~195 RFs)
- Checkpoints completados: todos los INCEPTION excepto Application Design y Units Generation marcados como `[]` (contradictorio)
- Stack pinned: FastAPI, SQLAlchemy, PostgreSQL, Redis, Celery

**Calidad y completitud**:
- Bien formatado, claro
- Contiene tabla de Extension Configuration (Security Baseline = Yes)
- **Problema mayor**: Inconsistencia de estado — marca como `[x]` Application Design y Units Generation completado en línea 32-33, pero luego marca como `[ ]` en líneas 34-35. **Error de copy-paste o falta de sincronización**.
- Falta resumen de qué está implementado en M24 actual (solo listado en lines 40-52, pero sin link a artefactos)

**Errores/Inconsistencias detectadas**:
1. Lines 32-35: Double-entry para Application Design y Units Generation (marcadas BOTH como `[x]` y `[ ]`)
2. Falta referencia a `requirements.md` desde aquí (solo menciona PRD)
3. No hay tracking de deuda técnica post-S0

**Recomendaciones**:
1. Sincronizar checkboxes: decidir si AD y UG están completed (lines 32-33) o pending (lines 34-35)
2. Agregar link explícito a `inception/requirements/requirements.md` como documento base
3. Agregar sección "Known Issues / Technical Debt" para documentar bloqueos post-M24

---

### 2. **audit.md**

**Propósito**: Registro de auditoría temporal de todas las decisiones y cambios aplicados durante INCEPTION.

**Contenido principal**:
- 13 eventos de timestamp cronológico (2026-04-06 15:15–16:50)
- Workspace Detection → Requirements Analysis → User Stories → Workflow Planning → Application Design → Units Generation → CONSTRUCTION Unit-M24
- Clave: documenta **7 correcciones a requirements**, **7 mejoras estratégicas**, **8 correcciones a application design**, **4 correcciones a units generation**
- Detalla decisiones (Q1-Q13 answered), story count verified (29), critical path (M13 entre M17 y M12)

**Calidad y completitud**:
- Excelente para trazabilidad
- Captura intención detrás de cambios
- Bien organizado cronológicamente
- **Casi demasiado denso**: mezcla decisiones del usuario con decisiones del AI; difícil distinguir quién aprobó qué

**Errores/Inconsistencias**:
1. **Story count mismatch**: línea 60 menciona "28 user stories" pero línea 63 corrige a "29 stories" sin actualizar línea 60
2. Timestamps parecen todos comprimidos en 35 minutos — posiblemente simulados (acelerados para demo)
3. No registra si las "7 correcciones a requirements" fueron ALL aplicadas o solo algunas

**Recomendaciones**:
1. Separar "Decisions Logged" de "Actions Executed" en dos secciones
2. Usar tabla de Correction Status: Applied / Rejected / Pending
3. Agregar hyperlinks a secciones de requirements.md que se modificaron

---

### 3. **inception/plans/story-generation-plan.md**

**Propósito**: Planificación de la generación de user stories (10 pasos, 5 preguntas).

**Contenido principal**:
- 10 pasos de generación (desde Step 1 "Define personas" a Step 10 "Validate INVEST")
- 5 preguntas de planning (Q1: organización de stories, Q2: granularidad, Q3: formato BDD, Q4: persona prioritaria, Q5: criterios rendimiento)
- Respuestas [C], [B], [A], [A], [C] mapeadas directamente

**Calidad y completitud**:
- Estructura clara, bien formatada
- Las preguntas son relevantes y mutuamente exclusivas
- **Debilidad**: No explica por qué cada pregunta es importante
- Los 10 pasos son muy de alto nivel; falta detalle de qué significa "Generate stories for Payroll Core"

**Errores/Inconsistencias**:
1. Step 10 dice "Validate INVEST criteria" pero no define qué es INVEST (asume conocimiento previo)
2. Las respuestas están inline pero no hay interpretación de qué significa la combinación [C][B][A][A][C] para la estrategia
3. Falta sección "Rationale" explicando por qué se respondió así

**Recomendaciones**:
1. Agregar interpretación: "Respondiste C+B+A+A+C, lo que significa: User Journey organization, medium-grained, BDD format, P1=Gloria, performance en críticas. Esto implica..."
2. Definir qué es INVEST o linkar a referencia externa
3. Agregar ejemplo concreto: "Por ejemplo, US-001 sobre crear empresa será User Journey-based, medium-grained, con Given/When/Then, y no incluirá criterios de rendimiento"

---

### 4. **inception/plans/execution-plan.md**

**Propósito**: Plan ejecutivo de la metodología AI-DLC (qué fases ejecutar, secuencia, timeline).

**Contenido principal**:
- Análisis de cambios (user-facing, structural, data model, API, NFR)
- Assessment de riesgo (ALTO — sistema financiero, multi-tenant, normatividad)
- Workflow visualization (Mermaid diagram de fases INCEPTION → CONSTRUCTION → OPERATIONS)
- Unit Decomposition Strategy (13 Units en 6 sprints, 16-20 semanas TDD)
- Justificación de duración y security compliance

**Calidad y completitud**:
- **Excelente**. Documento más denso y bien pensado de todo el suite
- Captura TODAS las dependencias M01-M24
- Incluye estimaciones realistas (corrección: 16-20 semanas en lugar de 12-15)
- Security compliance matrix (0 blocking findings)

**Errores/Inconsistencias**:
1. Section "Unit Decomposition Strategy" (línea 191) usa notación `Unit-M24 | Unit-M01 ‖ Unit-M02` pero el símbolo `‖` no se explica (presumiblemente "parallel")
2. Sprint S3 nota que "M07 inicia después de M05 dentro del mismo sprint" pero no queda claro si esto usa tiempo de S3 o crea paralelismo asimétrico
3. Duración "16-20 semanas" pero sin desglose: ¿cuánto por INCEPTION? (Ya completado, debería ser ~2 semanas). ¿Cuánto CONSTRUCTION S0-S5?
4. "Operations Phase sin contenido mínimo para Ley 1581/2012" — luego agrega 6 elementos mínimos obligatorios, pero marca como PLACEHOLDER. Contradictorio: o es PLACEHOLDER o es MANDATORY

**Recomendaciones**:
1. Aclarar símbolos: `‖` = parallel, `→` = sequential
2. Desglosar timeline: INCEPTION done (~2w), CONSTRUCTION S0 (1-2w) + S1-S2 (4w) + S3 (3-4w) + S4 (3w) + S5 (2-3w) = 15-18w total
3. Resaltar: Operations Phase NO es placeholder — es mandatory (cambiar veredicto en aidlc-state.md)

---

### 5. **inception/plans/user-stories-assessment.md**

**Propósito**: Validación de si es necesario generar user stories (basado en criterios AI-DLC).

**Contenido principal**:
- Análisis: proyectonuevo (greenfield), 7 personas, 5+ roles, 195 RFs, componentes multi-tenant
- Decision: **Execute User Stories = Yes**
- Expected Outcomes: claridad de flujos, criterios testables, priorización, mapeo módulos

**Calidad y completitud**:
- Breve pero correcto
- Bien argumentado
- **Muy superficial**: no agrega valor más allá de confirmar decisión ya tomada

**Errores/Inconsistencias**:
- Ninguno detectado. Documento simplemente muy corto.

**Recomendaciones**:
1. Expandir Expected Outcomes con ejemplos: "ej., US-001 clarifica que crear empresa requiere configurar RLS en PostgreSQL"
2. Agregar sección "Risk mitigations by having stories" — ej., "riesgo: drift entre architecture y implementación. Mitigación: stories mapean explícitamente a componentes"

---

### 6. **inception/requirements/requirements.md** (lectura parcial — archivo muy grande)

**Propósito**: Especificación funcional completa del MVP (Fases 0-3 + portal básico empleado).

**Contenido principal (líneas 1-capturadas)**:
- Sección 1-2: Alcance (13 módulos MVP M01-M02, M03-M05, M07-M09, M12-M13, M17, M22-min, M24)
- Sección 3: Usuarios y roles (7 personas con responsabilidades)
- Sección 4: Ambientes (Dev + Prod; staging efímero para cambios normativos)
- Sección 5: Stack (FastAPI, SQLAlchemy, PostgreSQL, Redis, Celery, Next.js 14, Terraform AWS)
- Sección 6-8: Requisitos funcionales detallados (195 RFs distribuidos por módulo)
- Sección 9: Contratos API REST (~45 endpoints)
- Sección 10: Domain Events (20 eventos catalogados)
- Sección 11: State Machines (7 entidades: periodo, vinculacion, etc.)
- Sección 12: KPIs (9 business + 8 technical + 7 alerts)
- Sección 13: Critical Test Matrix (30 test cases)
- Sección 14: MVP refinement (MVP-A 9 módulos go-live, MVP-B 3 módulos post)

**Calidad y completitud**:
- **Extraordinariamente completo**
- Normativamente preciso (Ley 100/1993, Decreto 1042, Ley 1527/2012, DIAN, PILA)
- Captura detalles difíciles: cesantías sin aux transporte si salario > 2 SMLMV, IBC mixto, período mixto con incapacidad, embargos en MVP (SLOT_RESERVADO)
- 7 correcciones aplicadas (LLMClient interface, historico_migrado schema, UVT dedup, RF-12.3 clarified, deduction slots, M07→M05 prerequisite, staging efímero)
- 7 mejoras estratégicas aplicadas (dependency matrix, API contracts, domain events, state machines, KPIs, critical tests, MVP refinement)

**Errores/Inconsistencias**:
1. **MVPScope ambigüedad**: Línea 31 del aidlc-state.md dice "Fases 0-3 + Portal básico" pero requirements.md §14 define MVP-A (9 módulos) vs MVP-B (3 módulos post). ¿Cuál es el verdadero MVP?
   - **Respuesta en audit.md línea 21**: "Resolved by including basic portal (desprendibles + vacaciones) in MVP-A"
   - Pero falta actualizar aidlc-state.md con esta claridad

2. **SMLMV 2025 duplicado**: Línea 37 de stories.md menciona "SMLMV_2025 = $1.423.500" pero línea 200 de execution-plan.md menciona "SMLMV_2026 = $1.750.905". ¿Cuál es vigente en el sistema actual? (Presuntamente 2026 desde 2026-01-01, pero no explícito en requirements.md)

3. **RF-12.3 XML DIAN confuso**: Audit.md línea 35 dice "Clarify RF-12.3 XML DIAN behavior: generate+validate XML locally, NO transmission". Pero ¿dónde se documenta en requirements.md? No encontrado en líneas leídas.

**Recomendaciones**:
1. Agregar sección "MVP Scope Clarification" definiendo explícitamente MVP-A vs MVP-B
2. Crear tabla de parámetros normativos vigentes (SMLMV 2026, UVT 2026, AUX_TRANSPORTE, etc.) al inicio de §5
3. Aclarar RF-12.3: "XML DIAN validation only locally (XSD validation). Transmission deferred to M14 (Phase 5 post-MVP)"

---

### 7. **inception/requirements/requirement-verification-questions.md**

**Propósito**: 13 preguntas de clarificación pre-development.

**Contenido principal**:
- Q1-Q13 con múltiples opciones (A-D o X custom)
- Respuestas anotadas inline: [A] AWS, [A] enforce all SECURITY, [C] Fases 0-3 MVP, [A] JWT interno, [A] español solo, [C] 21-50 tenants, [A] Dev+Prod, [C] AWS Bedrock, [A] TDD strict, [A] migración sí, [A] portal en MVP, [D] API REST genérica, [D] ACH genérico

**Calidad y completitud**:
- **Excelente**: preguntas son mutuamente excluyentes y cubren decisiones críticas (cloud, security, scope, auth, languages, volume, environments, LLM, testing, data migration, accounting, bank)
- Respuestas bien fundamentadas
- Las opciones ofrecen trade-offs claros

**Errores/Inconsistencias**:
1. **Q6 tenant volume mismatch**: Respondió [C] "21-50 tenants" pero aidlc-state.md línea 4 dice "Alcaldía de Barranquilla — 2.500 empleados de planta + 180 pensionados". ¿Cuántos tenants (empresas clientes) realistas? Q6 habla de "primer año", así que [C] es reasonable, pero falta contexto de scaling post-MVP
2. **Q3 MVP scope ambigüedad**: [C] "Fases 0-3" pero ¿incluye M22 portal completo o solo básico? (Audit.md resolvió: básico desprendibles+vacaciones, pero no documentado aquí)
3. **Q8 Bedrock sin justificación**: [C] elige AWS Bedrock pero requirements.md/stories.md no mencionan integraciones LLM en MVP. Parece ser preparación para M15/M23 post-MVP

**Recomendaciones**:
1. Agregar comentario post-respuesta: "Q6 [C]: 21-50 tenants in year 1. Scaling post-MVP via auto-provisioning."
2. Explícito en Q3: "MVP includes basic portal (pay stubs + vacation balance). Full portal (approval workflows, etc.) in MVP-B."
3. En Q8: "Selected for M15/M23 (Phase 8). MVP uses NoOpLLMClient stub (no LLM calls in critical paths)."

---

### 8. **inception/user-stories/personas.md**

**Propósito**: Definición de 7 personas con atributos, motivaciones, frustraciones, permisos, frecuencia.

**Contenido principal**:
- **P1 Gloria Martínez** (Jefe Nómina): 45 años, 18 años experiencia, Alcaldía Barranquilla 2.500 empleados, motivación: cerrar a tiempo sin errores, frustración: reliquidaciones manuales
- **P2 Carlos Mendoza** (Auxiliar): 28 años, 3 años experiencia, motivación: ingresar novedades rápido
- **P3 Fernando Ruiz** (Admin): 35 años, ingeniero sistemas, motivación: parametrizar correctamente
- **P4 Diana Ospina** (Auditora): 40 años, 12 años control interno, motivación: verificar normatividad
- **P5 Roberto Herrera** (Directivo): 50 años, 20 años gestión pública, motivación: ver costos de su área
- **P6 Ana Lucía Vargas** (Empleada): 32 años, 4 años servidora pública, motivación: consultar desprendible
- **P7 Super-Admin I&T** (técnico): rol I&T, motivación: monitoreo de plataforma

**Calidad y completitud**:
- **Excelente**: personas son realistas, con contexto colombiano real
- Mapeo a módulos al final (Persona → Módulos principales)
- Frecuencia de uso y permisos bien definidos
- Realista: P1 Gloria "6-8 horas/día durante cierre" — no fantasía

**Errores/Inconsistencias**:
1. **P7 Super-Admin**: Rol definido DESPUÉS de audit.md mencionar story US-029. ¿Fue adición tardía? (Sí, audit.md línea 67 dice "US-029 created for P7 Super-Admin")
2. **P5 Roberto permisos**: "Resumen de nómina de su área, aprobación de vacaciones de su equipo. Sin acceso a datos individuales de otros empleados". Pero frecuencia "Quincenal" y no tiene stories en MVP. Inconsistencia con story map (unit-of-work-story-map.md muestra 0 stories para P5)

**Recomendaciones**:
1. Para P5: esclarecer si está en MVP o post-MVP. Si post-MVP, mover a "P5 (Post-MVP)" o eliminar
2. Para P7: documentar que fue agregado late en el ciclo INCEPTION (audit.md)
3. Agregar sección "Persona Evolution" notando cambios (ej., P7 added after initial 6)

---

### 9. **inception/user-stories/stories.md** (parcialmente leído)

**Propósito**: 29 user stories en 9 journeys, formato BDD (Given/When/Then).

**Contenido principal**:
- **Journey J0 (Configuración Inicial)**: US-001 a US-006 (6 stories) — crear empresa, parámetros normativos, cargos, conceptos, personas, tipos de nómina
- **Journey J1 (Novedades)**: US-007 a US-010 (4 stories) — incapacidades, vacaciones, licencias, encargos
- **Journey J2 (Preliquidación)**: US-011 a US-013 (3 stories) — ejecutar preliquidación, comparar snapshots, revisar alertas
- **Journey J3 (Cierre)**: US-014 a US-017 (4 stories) — aprobar con 2FA+5s, generar PILA, desprendibles, nómina de ajuste
- **Journey J4 (Pensionados)**: US-018 a US-019 (2 stories) — beneficiarios sustitución, cuota en suspenso
- **Journey J5 (Liquidación Definitiva)**: US-020 a US-021 (2 stories) — iniciar liquidación, aprobar con plazos
- **Journey J6 (Consulta)**: US-022 a US-024 (3 stories) — dashboard 10 pasos, portal empleado desprendibles, reapertura
- **Journey J7 (Auditoría)**: US-025 a US-026 (2 stories) — audit log inmutable, aislamiento multi-tenant
- **Journey J8 (Mantenimiento)**: US-027 a US-028 (2 stories) — actualizar parámetros normativos, historia laboral
- **Journey J9 (Monitoreo)**: US-029 (1 story) — monitorear plataforma agregada

**Calidad y completitud**:
- **Muy bueno**: Formato BDD exhaustivo (Given/When/Then para cada story)
- Cálculos específicos incluidos (ej., US-020 cesantías = $4.500.000 × 75/360 = $937.500)
- Correcciones aplicadas (7 según audit.md): cesantías sin aux transporte si > 2 SMLMV, US-014 ≥5s interval test, contador ejemplos
- Mapeo a módulos en tabla final (M24 2 stories, M01 4, M02 4, M03 1, etc.)
- Criterios de rendimiento en stories críticas (US-011 < 5 min para 10K, US-015 < 2 min para PILA)

**Errores/Inconsistencias**:
1. **US-020 cesantías confuso**: Línea 383-386 calcula correctamente $937.500 (sin aux transporte porque > 2 SMLMV), pero línea 388 menciona "sin aux. transporte porque salario > 2 SMLMV" — ¿de 4.500.000? Sí, claro, pero confusing porque la nota dice "el ÚNICO caso" en que auxilio ENTRA es si < 2 SMLMV. OK, pero linea 396-397 la reafirma. Good.
2. **US-014 5s window confuso**: Línea 276-278 menciona "menos de 5 segundos después (14:00:04.500) ... rechaza HTTP 429". OK, but línea 282 says "≥ 5s después (14:00:06.000)" — ¿a qué tipo de precisión? (¿microsegundos? Asume segundos.) Debería ser explícito: "after **≥5 seconds** (tolerance ±100ms)"
3. **US-013 embargos confuso**: Línea 240 dice "check de embargos activos: en el MVP siempre devuelve OK (estado SLOT_RESERVADO con valor $0). Cuando M11 se implemente en Fase 4...". ¿SLOT_RESERVADO dónde se define? No encontrado en requirements.md lineas leídas. Falta referencia cruzada.

**Recomendaciones**:
1. Aclarar US-020: "salario = $4.500.000, que es > 2 × SMLMV($1.750.905) = $3.501.810, por tanto sin auxilio de transporte"
2. En US-014: especificar precisión de ventana 5s: "edad_token = now() - issued_at. Si edad < 5 segundos, rechazar HTTP 429. Si edad ≥ 5 segundos, aceptar."
3. En US-013: referenciar a requirements.md donde se define SLOT_RESERVADO (posiblemente §9 API contracts)
4. Mapeo Stories → Módulos usa "Unit Primary" y "Unit Secondary" (unit-of-work-story-map.md) pero stories.md no marca esto. Agregar columna "Primary Unit" a tabla final

---

### 10-14. **inception/application-design/** (5 archivos)

#### 10. **components.md**

**Propósito**: Catálogo de 25 componentes en 6 bounded contexts.

**Contenido principal**:
- **BC1 Security (4 componentes)**: C-AUTH, C-TENANT, C-AUDIT, C-LLM (stub)
- **BC2 Payroll Core (4)**: C-EMPRESA, C-PERSONA, C-CARGO, C-CONCEPTO
- **BC3 Calculation Engine (5)**: C-MOTOR, C-IBC, C-VACACIONES, C-INCAPACIDAD, C-LIQUIDACION-DEF
- **BC4 Period Lifecycle (7)**: C-PERIODO, C-PRELIQUIDADOR, C-NOVEDAD, C-ENCARGO, C-SUSTITUCION, C-HISTORIA, C-TIPO-NOMINA
- **BC5 Integrations (3)**: C-PILA, C-DESPRENDIBLE, C-XML-DIAN
- **BC6 UI (2)**: C-DASHBOARD, C-PORTAL-EMPLEADO

**Calidad y completitud**:
- **Excelente**: Bien categorizado, clara responsabilidad por componente
- Interfaces expuestas listadas (ej., C-AUTH expone AuthService, TokenManager, MFAService, RoleGuard, ConfirmationWindowService)
- Persistencia asociada (ej., C-AUTH usa `user`, `refresh_token`, `mfa_secret`, `role_assignment`, `confirmation_token`)

**Errores/Inconsistencias**:
1. **ConfirmationWindowService**: Línea 8 menciona que C-AUTH "expone ConfirmationWindowService", pero luego en execution-plan.md 114-115 dice "ConfirmationWindowService not declared in any component (MEDIA)". Contradiction! (Audit.md línea 130 corrige: "ConfirmationWindowService now declared inside C-AUTH component")
2. **C-LIQUIDACION-DEF fan-in**: Audit.md línea 113 menciona "fan-in 1 vs ~6 (BAJA)" — pero components.md no documenta fan-in. Relación débil entre componentes.md y dependency matrix.

**Recomendaciones**:
1. Agregar columna "Fan-in / Fan-out" a la tabla final (como en component-dependency.md línea 181-194)
2. Notar que ConfirmationWindowService es parte de C-AUTH (actualizar componentes.md línea 8 con "Incluye ConfirmationWindowService")
3. Aclarar C-LLM: "(stub MVP — no persistencia, interfaz only)"

---

#### 11. **component-methods.md**

**Propósito**: Firmas de métodos de los 25 componentes.

**Contenido principal**:
- Definiciones Python pseudo-code de métodos para cada componente
- C-AUTH: `AuthService.login()`, `TokenManager.issue_access_token()`, `MFAService.setup_totp()`, etc.
- C-TENANT: `TenantContext.current()`, `RLSPolicyManager.apply_policy()`, `TenantMiddleware.__call__()`
- C-MOTOR: `CalculationEngine.calcular_periodo()`, `FormulaEvaluator.evaluate()`, etc.
- (continúa para los 25 componentes)

**Calidad y completitud**:
- Bien detallado, firmas consistentes
- Tipos anotados (UUID, str, Decimal, dict, list, etc.)
- Captura async/await donde necesario

**Errores/Inconsistencias**:
1. **XMLDIANBuilder ambigüedad**: Línea 373-376 define dos métodos:
   ```python
   def construir_documento_periodo(liquidacion_empleado: LiquidacionEmpleado) -> str
   def construir_documento_retiro(liquidacion_definitiva: LiquidacionDefinitiva) -> str
   ```
   Pero componentes.md línea 133 solo menciona "XMLDIANBuilder" sin distinguir. Audit.md línea 114 CORRIGE: "CRITICAL FIX #4: XMLDIANBuilder split into construir_documento_periodo() and construir_documento_retiro()". Good, ya aplicado.

2. **VacacionesService.programar()**: Línea 191-198 define parámetro `sector: SectorEmpleador` (PUBLICO|PRIVADO) y `autorizacion_descuento`, pero stories.md US-008 no menciona estos parámetros explícitamente (asume defaults). Inconsistencia de contrato.

3. **ConfirmationWindowService missing**: Línea 255-259 define los métodos, pero ejecutado al final de C-PERIODO en lugar de C-AUTH. Falta claridad sobre dónde vive.

**Recomendaciones**:
1. Mover ConfirmationWindowService a C-AUTH (línea 25 debe referenciarlo)
2. Actualizar US-008 (stories.md) para incluir parámetros sector y autorizacion_descuento en Given/When
3. Agregar comentario post-método: "Nota: Este método es parte de C-AUTH, no C-PERIODO"

---

#### 12. **component-dependency.md**

**Propósito**: Matriz de dependencias síncronas y asincrónicas entre componentes.

**Contenido principal**:
- Tabla de dependencias directas (depende de)
- Comunicación asíncrona vía eventos (Redis Pub/Sub, outbox pattern lite)
- Diagrama Mermaid de flujo de datos (Auxiliar → Novedad → Preliquidador → Motor → Snapshot)
- Análisis de acoplamiento (fan-in, fan-out por componente)
- Verificación: NINGUNA dependencia circular (Verified by topological sort)

**Calidad y completitud**:
- **Excelente**: Matriz bien pensada, eventos documentados, no hay ciclos
- Acoplamiento bajo-medio, bien justificado
- Diagrama de flujo del ciclo mensual es instructivo

**Errores/Inconsistencias**:
1. **Fan-in/fan-out mismatch**: Línea 184 dice "C-LIQUIDACION-DEF: fan-in 6, fan-out 6" pero ¿qué 6 componentes dependen de C-LIQUIDACION-DEF? Línea 192 menciona "(consumido por SVC-2, C-XML-DIAN, C-PILA, C-DESPRENDIBLE, C-DASHBOARD, C-PORTAL-EMPLEADO)" — son 6, correcto, pero los dos últimos parecen reads, no dependencias estructurales.

2. **evento vinculacion.retirada**: Línea 75 dice "vinculacion.retirada → C-LIQUIDACION-DEF, C-PILA" pero ¿quién publica este evento? Falta en la sección "Comunicación Asíncrona". Debería ser en BC2 (C-PERSONA) pero no está listado en línea 74

3. **evento cargo.salario_actualizado**: Línea 75 dice "[POST-MVP — disparado por M21 Aumentos]" pero ¿por qué está documentado en MVP? Debería ser comentado como "preparación para M21" o eliminado

**Recomendaciones**:
1. Aclarar fan-in de C-LIQUIDACION-DEF: "... consumido por: (1) SVC-2 (LiquidacionDefinitivaOrchestrator, sync), (2) C-XML-DIAN (lee para generar XML), (3) C-PILA (genera novedad RET), (4) C-DESPRENDIBLE (FUTURE), (5) C-DASHBOARD (read agregada), (6) C-PORTAL-EMPLEADO (read agregada). Solo (1)-(3) son dependencias estructurales."
2. Mover evento vinculacion.retirada a C-PERSONA row (línea 73)
3. Marcar cargo.salario_actualizado explícitamente: "(POST-MVP — M21 Phase 6 — not emitted in MVP)"

---

#### 13. **services.md**

**Propósito**: Servicios de orquestación que coordinan múltiples componentes (9 servicios).

**Contenido principal**:
- **SVC-1 PeriodoCierreOrchestrator**: 11 pasos para cierre de período (preliquidación → 2FA → 5s window → aprobación → PILA → desprendibles)
- **SVC-2 LiquidacionDefinitivaOrchestrator**: 12 pasos para retiro (vacaciones → incapacidad → cálculo → 2FA → XML → PDF)
- **SVC-3 NovedadIngestionService**: 9 pasos para ingreso de novedades (validación → registro → snapshot invalidation)
- **SVC-4 AumentoSalarialOrchestrator**: stub, preparado para M21 (post-MVP)
- **SVC-5 TenantBootstrapService**: onboarding de nuevo cliente (7 pasos)
- **SVC-6 SustitucionPensionalOrchestrator**: gestión sustitución pensional (4 pasos)
- **SVC-7 DashboardAggregator**: agregación de datos en tiempo real (vistas materializadas + caché Redis)
- **SVC-8 AuditQueryOrchestrator**: consulta de auditoría con filtros (3 pasos)
- **SVC-9 PortalEmpleadoOrchestrator**: acceso portal empleado (4 pasos con validación strict de acceso)

**Calidad y completitud**:
- Bien estructurado, cada servicio tiene "Componentes que coordina", "Flujo", "Eventos publicados"
- Manejadores de errores documentados
- Patrones de orquestación al final (sync, async via events, outbox lite, saga, 2FA gate, tenant guard)

**Errores/Inconsistencias**:
1. **SVC-1 paso 7**: Línea 20 dice "PeriodoStateMachine.aprobar(id, snapshot_final.id, confirmation_token)" pero ¿cuál es el tipo de `confirmation_token`? component-methods.md línea 251 define `confirmation_token: ConfirmationToken` pero ¿dónde se construye? services.md línea 19-20 menciona ConfirmationWindowService.crear_token() en paso 6, OK.

2. **SVC-1 "GARANTÍA DE INMUTABILIDAD"**: Línea 29 enfatiza que snapshot NO se recalcula después de aprobación (RNF-02), pero ¿qué pasa si entre paso 5 (alertas_consistencia) y paso 6 (2FA) alguien más modifica datos del período? (Probablemente: estado EN_REVISION bloquea modificaciones, pero no documentado en services.md)

3. **SVC-5 "RLSPolicyManager.apply_policy()"**: Línea 102 menciona aplicar policy pero ¿cómo? Debe usar DDL como "CREATE POLICY" por cada tabla. ¿Se genera por tabla? Falta detalle.

4. **SVC-9 violación RLS**: Línea 170 dice "CualquierViolación → HTTP 403 + AuditLogger CRITICAL" pero ¿qué significa "violación"? Intento de acceso a data.vinculacion_id != jwt.sub → 403. OK, pero ¿qué si data.vinculacion_id = null? Edge case.

**Recomendaciones**:
1. Aclarar SVC-1 paso 7: "nota: confirmation_token fue creado en paso 6 por ConfirmationWindowService. Edad mínima garantizada por INV-CT-01 (edad ≥ 5s)"
2. Agregar paso 2.5 en SVC-1: "Validar que período NO ha sido modificado entre paso 2 (snapshot) y paso 6 (2FA). Si hay cambios, abort y rerun preliquidación"
3. En SVC-5: detallar que apply_policy() invoca N comandos DDL para N tablas con RLS
4. En SVC-9: especificar edge case handling (null vinculacion_id)

---

#### 14. **unit-of-work.md**

**Propósito**: Definición de 13 Units (módulos de construcción) con responsabilidades, stories, dependencies, quality gates.

**Contenido principal**:
- Code organization (monolito modular con structure clara: core/, modules/, shared/)
- Cada Unit definido: Unit-M24 (Core), Unit-M01-M05, Unit-M07-M09, Unit-M12-M13, Unit-M17, Unit-M22-min
- Quality gates específicos por Unit (ej., Unit-M02: aritmética Decimal TC-01 a TC-08, detección ciclos, tope 25 SMLMV)
- Sprint allocation (S0 M24, S1 M01||M02, S2 M04||M03||M05, S3 M17||M13→M07, S4 M08||M09||M22-min, S5 M12)

**Calidad y completitud**:
- Excelente: cada Unit tiene responsabilidad clara, persistencia listada, endpoints, dependencies, quality gates
- Stories asociadas (ej., Unit-M17 tiene 9 stories)
- Estimaciones: Unit-M24 1-2 semanas, Unit-M01-M02 2-3 semanas (S1), etc.

**Errores/Inconsistencias**:
1. **Unit-M01 stories count**: Tabla línea 104 dice "Unit-M01: 4 stories" pero línea 30-31 del unit-of-work-story-map.md lista solamente US-001, US-003, US-005, US-027 (4 stories, correcto). Consistente, good.

2. **Unit-M22-min nombre confuso**: ¿Por qué "min"? Implica que hay Unit-M22-max. Falta aclaración. (Stories.md Journey J6 menciona "M22 (Portal básico empleado)" y execution-plan.md línea 200 aclara "Unit-M22-min (Portal básico, solo desprendibles + vacaciones)". Good, pero debería estar en unit-of-work.md)

3. **Unit-M24 "Unit-M07 prerequisito en M05"**: Execution-plan.md línea 199 nota que M07 tiene "prerequisito explícito sobre M05 — el tipo de nómina PENSIONADOS debe estar funcional". Unit-of-work.md línea 201 lo menciona pero de forma críptica: "después de M05 con tipo PENSIONADOS funcional". Debería ser "M05 MUST be complete and PENSIONADOS type operational before starting M07"

4. **Quality gates falta tests reales**: Línea 99 menciona "Test de aislamiento RLS (cross-tenant query → 403)" pero ¿dónde está el test? Falta referencia a test file. (Esto es OK para fase INCEPTION, pero debe aclarar que esto es design, not implementation)

**Recomendaciones**:
1. Cambiar "Unit-M22-min" a "Unit-M22 (Basic Portal)" con nota: "Incluye desprendibles + saldo vacaciones. Portal completo (aprobaciones, reportes, etc.) en MVP-B o Fase 4"
2. Agregar pre-requisitos explícitos por Unit:
   ```
   Unit-M07: Prerequisites: M05 (PENSIONADOS type fully operational)
   Unit-M12: Prerequisites: M08 ✓ M09 ✓ M13 ✓
   ```
3. Referenciar a archivos de test donde estos quality gates serán implementados (ej., "Unit-M24: tests/unit/test_rls_isolation.py", que será creado en CONSTRUCTION)

---

#### 15. **unit-of-work-dependency.md**

**Propósito**: Matriz de dependencias entre Units y validación de sprint allocation.

**Contenido principal**:
- Tabla de Unit vs "Depends on"
- Dependency graph (Mermaid)
- Critical path (M24 → M01 → M02 → M05 → M17 → M13 → M09 → M12 = 8 units secuencial)
- Sprint allocation verification (cada sprint satisface deps)
- Patrones de comunicación (sync vs async)
- Verificación: NO circular dependencies

**Calidad y completitud**:
- Excelente: verifica que todos los units en cada sprint tengan sus dependencias ya completadas
- Critical path bien identificado: 8 units secuencial = ~12-14 semanas mínimo
- Acoplamiento bajo-medio documentado

**Errores/Inconsistencias**:
1. **Critical path mismatch**: Línea 86 dice critical path es "M24 → M01 → M02 → M05 → M17 → M13 → M09 → M12" pero ¿dónde encaja M04 y M07? Línea 52 de la tabla dice "Unit-M04 | Unit-M01" y "Unit-M07 | Unit-M05 (PENSIONADOS funcional)". Pero si M07 espera M05, entonces hay una rama paralela que podría ser "M24 → M01 → M05 → M07" (4 units, más corto que rama principal). ¿Cuál es el cuello de botella real?
   - **Análisis**: Critical path es por horas-desarrollador, no por ruta DAG. M07 es 2-3 semanas (corto), M12 es 2-3 semanas pero requiere M08+M09+M13 (M13 es el cuello). Así que critical path realmente es M24 → M01 → M02 → M05 → M13 → M12, que es más corta que M17. (Línea 86 está INCOMPLETA)

2. **M17 no en critical path**: Línea 86 incluye M17 pero M12 depende de M17 también. ¿Entonces critical path es M24 → M01 → M02 → M05 → M17 → M13 → M12? (eliminando M09 de línea 86)
   - Revisar: M12 depende de M17, M13, M08, M09. ¿Cuál es el más lento? (M17 3-4 semanas, M13 3 semanas, M08 2-3, M09 2-3). Así que M17 es el cuello de botella, debería estar en critical path.

3. **Verificación Sprint S3**: Línea 99 dice "M17, M13, M07" pero ¿en qué orden? Si M07 requiere M05 (done en S2), entonces M07 puede empezar inmediatamente. Pero ¿se ejecuta M07 en S3 en paralelo con M17/M13 o secuencial? (Ejecución-plan.md línea 199 aclara "M07 inicia después de M05 dentro del mismo sprint, no en paralelo". Significa que M07 espera M05 terminar en S2, luego inicia en S3. Good, pero debería estar explícito aquí)

**Recomendaciones**:
1. Recalcular critical path: Usar algoritmo PERT/CPM:
   - Camino A: M24(1-2) → M01(2-3) → M02(2-3) → M05(2) → M17(3-4) → M12(2-3) = 12-15 semanas
   - Camino B: M24 → M01 → M04 → M13 → M12 = ~10 semanas (más corto, pero M17 está en camino A)
   - Camino C: M24 → M01 → M05 → M07 = ~6 semanas (muy corto, no crítico)
   - Critical path: **Camino A = 12-15 semanas**

2. Mover M17 a la línea 86 crítica: "M24 → M01 → M02 → M05 → M17 → M12" (eliminando M13 M09 que son derivadas)
   - OR mantener si M13 es más lento que M17 (depende de duración real)

3. Agregar nota de S3 M07: "M07 (Sustitución Pensional) espera M05 (PENSIONADOS type operational). Puede paralelizarse con M17/M13 en S3, pero start sequence: M05 finish (S2) → M07 start (S3)"

---

#### 16. **unit-of-work-story-map.md**

**Propósito**: Mapeo de 29 stories a 13 Units, validación de cobertura, priorización por persona.

**Contenido principal**:
- Tabla "Stories assigned to Units" (29 rows, cada story → Unit Primary + Unit Secondary)
- Tabla "Stories per Unit" (13 units, conteo de stories por unit)
- Tabla "Stories per Persona" (7 personas, % de stories):
  - P1 Gloria: 13 stories (45%) — PRIMARY
  - P2 Carlos: 8 stories (28%) — SECONDARY
  - P3 Fernando: 6 stories (21%) — SECONDARY
  - P4 Diana: 2 stories (7%) — TERTIARY
  - P6 Ana Lucía: 1 story (3%) — TERTIARY
  - P7 Super-Admin: 1 story (3%) — OPERATIONS
  - P5 Roberto: 0 stories — NOT IN MVP
- Coverage de Critical Test Matrix (30 test cases → 7 categorías asignadas a Units)

**Calidad y completitud**:
- Excelente: mapeo exhaustivo, porcentajes de personas confirman P1 Gloria como prioritaria (45%)
- Coverage de test matrix bien asignado
- Nota sobre P7 Super-Admin: "fue agregado late en el ciclo INCEPTION"

**Errores/Inconsistencias**:
1. **Unit-M17 stories count**: Línea 54 dice "Unit-M17 | 9 | US-007, US-008..." pero línea 7 del unit-of-work.md dice "Unit-M17: 9 stories". Wait, línea 54 lista 9: US-007, US-008, US-009, US-011, US-012, US-013, US-014, US-017, US-024 (9 correctas). Consistente.

2. **P5 Roberto 0 stories**: Línea 67 dice "P5 Roberto: 0 stories (0%) — NOT IN MVP" pero personas.md línea 56-64 define a P5 con responsabilidades en M22. Inconsistencia. (Resolución: P5 está en MVP pero su funcionalidad es post-MVP — no hay stories para él en MVP-A)
   - Debería actualizar línea 67 a "P5 Roberto: 0 stories in MVP-A (0%) — post-MVP in MVP-B" con nota "Roles M22 completo incluye aprobación de vacaciones por directivos, MVP-A solo empleado consultas"

3. **Mapeo stories → módulos mismatch**: Línea 35-44 de stories.md muestra tabla "Mapeo Stories → Módulos MVP" con Module → Stories, pero aquí es Stories → Units. ¿Módulos = Units? Sí, M01-M29 = módulos del PRD, Units = módulos MVP (M01, M02, M03, M04, M05, M07, M08, M09, M12, M13, M17, M22-min, M24). Falta aclaración de terminología.

**Recomendaciones**:
1. Actualizar línea 67 a: "P5 Roberto (Directivo): 0 stories in MVP-A (0%) — **Post-MVP in MVP-B** (M22 full portal includes vacation approval workflows). Not in critical path."
2. Agregar glossary: "**Módulo** (PRD): M01-M29, componentes del sistema según arquitectura. **Unit** (construcción): módulos MVP seleccionados para construcción (M01, M02, ..., M24). Mapeo: 1 Unit = 1 Módulo (en MVP)."
3. Mover nota P7 a un callout: "📝 P7 Super-Admin fue agregado late (audit.md línea 67, story US-029) para cobertura de monitoreo de plataforma. No requiere UX, solo APIs agregadas."

---

### 17-19. **construction/unit-m01/functional-design/domain-entities.md**

**Propósito**: Definición de entidades de dominio para Unit-M01 (Maestros: Personas, Cargos, Vinculaciones, Parámetros Normativos).

**Contenido principal**:
- **Aggregate Persona (root)**: EmpleadoPersona (cédula, nombre, apellido, fecha_nac, género, created_at)
- **Aggregate Vinculacion**: Vinculacion (tenant_id, persona_id, cargo_id, tipo_nomina_id, fecha_ingreso, fecha_retiro, estado [BORRADOR|ACTIVA|EN_ENCARGO|...], régimen pensional, AFP, EPS, banco)
- **Aggregate Cargo**: Cargo (tenant_id, código, denominación, nivel, grado salarial, AB, clase_riesgo_arl, vigencia_desde/hasta)
- **Aggregate ParametroNormativo**: ParametroNormativo (tenant_id|null, código, valor, vigencia_desde/hasta, documento_soporte)

**Calidad y completitud**:
- Bien normalizado, invariantes documentadas
- Separación persona (física) / vinculación (laboral) correcta
- Historial de cargos y parámetros con vigencias (no overwrite, append)
- Índices implícitos mencionados (ej., cédula unique global)

**Errores/Inconsistencias**:
1. **ParametroNormativo tenant_id null**: Línea 75 dice "tenant_id UUID | null — null = global I&T". Significa parámetros globales (SMLMV 2026) vs overrides por tenant. Pero ¿cómo se evita actualización de parámetro global por tenant? (Probablemente: app solo permite UPSERT de override, nunca de global, pero no documentado en business rules)

2. **Cargo asignacion_basica constraint**: Línea 59 dice "> 0, ≥ SMLMV vigente". Pero ¿cuál SMLMV vigente? ¿En vigencia_desde o en creation time? (Probablemente: en vigencia_desde, pero debería ser explícito "≥ SMLMV vigente en vigencia_desde")

3. **Vinculacion estado enum**: Línea 35 lista estados [BORRADOR, ACTIVA, EN_ENCARGO, SUSPENDIDA, EN_LICENCIA_NR, EN_LIQUIDACION, RETIRADA]. ¿Cuáles transiciones son válidas? (No documentado aquí; debería estar en business-logic.md o state machine de Vinculacion)

4. **Vinculacion banco_codigo**: Línea 41 define "banco_codigo str(10)" pero ¿qué valores? (Presumiblemente códigos de bancos colombianos como "001" Bancolombia, "002" Banco Occidente, etc., pero no documentado)

**Recomendaciones**:
1. Aclarar ParametroNormativo: "Global parameters (tenant_id=null) can only be created/updated by SUPER_ADMIN. Tenant-specific overrides (tenant_id=<uuid>) can be created by tenant ADMIN to override global value for specific date range."
2. Para Cargo: "asignacion_basica ≥ SMLMV vigente en la fecha de vigencia_desde (no en fecha de creación)"
3. Agregar state machine de Vinculacion como referencia cruzada a construcción/unit-m01/functional-design/business-logic.md (cuando exista)
4. Documentar banco_codigo: "Código de banco según catálogo de la Superintendencia Financiera de Colombia (ej. '001' Bancolombia, '007' Banco de Occidente, etc.). Validado contra tabla de referencia."

---

### 20. **construction/unit-m02/functional-design/business-logic-model.md** (parcial)

**Propósito**: Lógica de negocio del Motor de Conceptos (evaluación topológica, aritmética Decimal).

**Contenido principal**:
- DSL de fórmulas (sintaxis: expression := term (('+' | '-') term)*, etc.)
- Operadores: +, -, *, / (Decimal), funciones: min, max, if, floor, ceiling
- Variables del sistema: AB, dias_laborados, IBC_salud, etc.
- Algoritmo topológico de evaluación
- Reglas críticas (TC-01 a TC-08): redondeo CEILING, idempotencia, exoneración parafiscal, aux transporte

**Calidad y completitud**:
- Bien estructurado, DSL es claro
- Algoritmo topológico en pseudocódigo es comprensible
- Reglas se mapean a test cases (TC-01 a TC-08)

**Errores/Inconsistencias**:
1. **TC-07 exoneración parafiscal**: Línea 59 dice "Exoneración parafiscal si salario < 10 SMLMV (estricto, no ≤)". ¿De dónde sale el umbral "10 SMLMV"? (Probablemente decreto o ley colombiana, pero no referenciado)

2. **TC-08 aux transporte**: Línea 60 dice "Aux transporte si salario < 2 SMLMV (estricto)". Pero ¿qué pasa si salario = 2 SMLMV exacto? (Excluido, no recibe aux transporte; coherente con "estricto <", good)

3. **Variables del sistema incompletas**: Línea 26-27 menciona "horas_extras_diurnas, horas_extras_nocturnas, etc." pero qué es "etc."? Debería listar todas (horas_extras_diurnas, horas_extras_nocturnas, horas_dominicales, horas_festivas, etc.)

4. **Función "if(cond, then, else)" no especificada**: Cómo se evalúa la condición? (Presumiblemente: cond es booleano, resultado de comparación, pero no documentado)

**Recomendaciones**:
1. Referenciar decretos para TC-07 y TC-08: "TC-07: Exoneración parafiscal si salario < 10 SMLMV per Decreto 1657/2003, Art. 12. TC-08: Aux transporte si salario < 2 SMLMV per Decreto 116/1996."
2. Expandir variables del sistema: "horas_extras_diurnas, horas_extras_nocturnas, horas_dominicales, horas_festivas, horas_extras_dominicales_nocturnas, etc."
3. Especificar función "if": "if(condition: bool, then: Decimal, else: Decimal) -> Decimal. Condition evaluated as: AB > 1000000, dias_laborados >= 30, etc."

---

### 21-26. **construction/unit-m24/** (6 archivos)

#### 21. **unit-m24/functional-design/domain-entities.md**

**Propósito**: Entidades de dominio para Unit-M24 (Core: Auth, Tenant, Audit, LLM stub).

**Contenido principal**:
- **Aggregate Tenant (Empresa)**: Empresa (nit, razon_social, naturaleza_juridica, regimen_nomina, activa)
- **Aggregate User**: User (tenant_id, email, password_hash bcrypt cost ≥12, nombre_completo, rol [ADMIN|JEFE_NOMINA|...], activo, failed_login_attempts, locked_until)
- **Entity RefreshToken**: RefreshToken (user_id, token_hash, expires_at, revoked, used_at para detección reuso)
- **Entity MFASecret**: MFASecret (user_id, secret_encrypted [AWS KMS], verified)
- **Entity ConfirmationToken**: ConfirmationToken (user_id, operation, issued_at, consumed_at, expires_at [5 min])
- **Aggregate Audit (AuditLog)**: AuditLog (tenant_id, tabla_afectada, registro_id, accion [INSERT|UPDATE|DELETE|CONFIRM|QUERY], usuario_id, valores_antes/despues [JSONB], metadata, timestamp)

**Calidad y completitud**:
- Muy detallado, invariantes bien documentadas
- ConfirmationToken claramente especificado (INV-CT-01: edad ≥ 5s para consumir)
- AuditLog append-only con trigger PostgreSQL

**Errores/Inconsistencias**:
1. **User email unique constraint**: Línea 32 dice "Unique per tenant" pero cómo se implementa? (Probablemente: índice compuesto (tenant_id, email) con condición WHERE activo=true. Pero no especificado)

2. **MFASecret secret_encrypted**: Línea 65 dice "Cifrado con AWS KMS" pero ¿cómo se descifra? (Probablemente: boto3 KMS client, pero no documentado en domain entities — debería estar en infrastructure/kms_provider.py)

3. **AuditLog metadata JSONB**: Línea 101 menciona "IP, user_agent, request_id, etc." pero qué campos exactos? (Presumiblemente: ip: str, user_agent: str, request_id: UUID, method: str, path: str, status_code: int, duration_ms: int, etc., pero no especificado)

4. **RefreshToken usado_at**: Línea 56 menciona "Para detección de reuso (rotation)" — si un token se usa 2 veces, ¿se marca used_at en ambas? (Probablemente: no; si se intenta reutilizar un token con used_at != null, se revoca. Pero lógica no está clara aquí; debería estar en use case "Token Refresh" en business-logic.md)

**Recomendaciones**:
1. Especificar email unique: "Índice: UNIQUE (tenant_id, email) WHERE activo = true. Permite soft-delete (activo = false) sin violar constraint."
2. Aclarar MFASecret cifrado: "secret_encrypted es un blob. Deciframiento hecho por MFAService.verify_totp() usando AWS KMS client (ver infrastructure/). La clave maestra es rotatoria cada 90 días per SECURITY-03."
3. Documentar metadata fields: "metadata := { ip: str, user_agent: str, request_id: UUID, method: str [GET|POST|...], path: str, http_status: int, duration_ms: int, user_roles: list[str], mfa_verified: bool }"
4. Mover lógica de reuso a unit-m24/functional-design/business-logic.md Use Case "Token Refresh" paso 11: "Si token.used_at != null, revocar TODOS los tokens del usuario (detección de robo)"

---

#### 22. **unit-m24/functional-design/business-rules.md**

**Propósito**: Reglas de negocio para auth, tenant, audit, LLM.

**Contenido principal**:
- **BR-AUTH-01**: Password policy (12 chars, HIBP check, bcrypt cost ≥12, MFA obligatorio para admins)
- **BR-AUTH-02**: Account lockout (5 intentos fallidos → 15 min lock)
- **BR-AUTH-03**: JWT claims (RS256, access 1h, refresh 7d, token rotativo con reuse detection)
- **BR-AUTH-04**: Operaciones irreversibles (2FA + ConfirmationToken ≥5s + doble confirmación): cierre período, aprobación liquidación, reapertura, activación embargo, retiro empleado
- **BR-TENANT-01**: RLS enforcement (tenant_id en todas las tablas, SET LOCAL app.tenant_id)
- **BR-TENANT-02**: Cross-tenant prevention (query devuelve 0 filas si tenant_id != jwt.tenant_id)
- **BR-AUDIT-01**: Operaciones auditables (INSERT/UPDATE/DELETE/CONFIRM en tablas críticas)
- **BR-AUDIT-02**: Inmutabilidad (trigger PostgreSQL impide UPDATE/DELETE en audit_log)
- **BR-AUDIT-03**: Particionamiento (RANGE mensual, archivado a S3 con object lock cada 24h)
- **BR-LLM-01**: NoOp stub MVP (lanza NotImplementedError)

**Calidad y completitud**:
- Excelente: cada regla es específica y verificable
- BR-AUTH-04 lista todas las operaciones irreversibles (5 operaciones documentadas)
- BR-TENANT-02 menciona KPI rls_violation_attempts para detección

**Errores/Inconsistencias**:
1. **BR-AUTH-02 notificación email**: Línea 13 menciona "Notificación por email al usuario en intento de login durante bloqueo" pero ¿quién envía el email? (Probablemente: NotificationService via SES, pero no documentado. Debería referencia a infrastructure component)

2. **BR-AUDIT-03 archivado a S3**: Línea 73 dice "archivado a S3 con object lock cada 24h" pero ¿por quién? (Probablemente: Celery Beat job, pero no documentado. Debería mencionar "via Celery scheduled task" o similar)

3. **BR-LLM-01 "cualquier código que invoque LLM"**: Línea 85 dice esto, pero ¿hay código MVP que intente invocar LLM? (Presuntamente: no, porque M15/M23 post-MVP. Pero debería listar qué módulos están exentos de esta restricción)

**Recomendaciones**:
1. Aclarar BR-AUTH-02: "Notificación via SES (ver core/notifications/). EmailNotificationService.enviar_alerta_login_bloqueado(user_email, lock_duration)"
2. En BR-AUDIT-03: "Archivado automático via Celery Beat job 'archive_audit_log_monthly' ejecutado daily. Particiones older than 90 days copiadas a S3 bucket con object lock COMPLIANCE mode (5 años retención mínima per DIAN)."
3. En BR-LLM-01: "MVP modules que podrían invocar LLM: ninguno (M15 Module para chat assistant es Phase 8 post-MVP). Si un módulo intenta .complete() en MVP, recibe NotImplementedError explícito."

---

#### 23. **unit-m24/functional-design/business-logic-model.md**

**Propósito**: Casos de uso de negocio (pseudocódigo) para Unit-M24.

**Contenido principal**:
- **UC1: User Login** (email/password → TokenPair | error) — valida bcrypt, cuenta intentos fallidos, retorna JWT
- **UC2: 2FA Verification** (JWT + TOTP code → JWT with mfa_verified=True) — verifica secret, constant-time comparison
- **UC3: Confirmation Window** (token_id → success | HTTP 429) — valida edad ≥5s, marca consumed_at, audita
- **UC4: Tenant Context Setup** (JWT → SET LOCAL app.tenant_id) — extraer tenant_id, aplicar RLS
- **UC5: Audit Log Capture** (SQLAlchemy event hook) — loguea INSERT/UPDATE/DELETE en transacción
- **UC6: Cross-tenant Detection** (test scenario) — verifica que user_a no accede a user_b_data

**Calidad y completitud**:
- Bien pseudocodificado, paso a paso
- Errores documentados con HTTP status codes
- UC6 incluye un test scenario (verificar que RLS bloquea)

**Errores/Inconsistencias**:
1. **UC1 paso 11 hash_nomina**: Línea 25 menciona "Audit log: cada intento fallido y cada bloqueo" — pero ¿qué audita exactamente? (Probablemente: tabla audit_log entrada con acción=LOGIN_FAILED, metadata={email, ip, ua}. Debería ser explícito)

2. **UC3 age tolerance**: Línea 75 dice "edad < 5 segundos, rechazar HTTP 429" — pero ¿tolerancia de microsegundos? (Presumiblemente: if (now() - issued_at) < timedelta(seconds=5), but what about clock skew? Not addressed)

3. **UC5 "dirty" objects**: Línea 121 menciona "for obj in session.dirty" pero ¿cómo se capturan "valores_antes"? (Presumiblemente: SQLAlchemy attribute_history, pero código está vacío)

4. **UC6 RLS audit**: Línea 138 menciona "audit_log entry con tipo=RLS_BLOCKED" pero ¿qué tabla? (Probablemente: una entrada especial en audit_log con acción=BLOCKED, tabla=personas, registro_id=(attempted), usuario_id=user_a. Pero no documentado)

**Recomendaciones**:
1. Detallar UC1 paso 11: "AuditLogger.log_login_failure(user_email, failed_attempt_count, ip_address, user_agent). Si attempted_count >= 5, también log_account_lockout(user_email, locked_until=now()+15min)"
2. En UC3: Aclarar precisión: "age = datetime.now(UTC) - token.issued_at. Si age.total_seconds() < 5.0, retornar HTTP 429. Precisión: milisegundos (Python datetime es microsegundo). No hay tolerancia por clock skew (cada servidor debe tener NTP sincronizado)."
3. Completar UC5 pseudocode: "before = get_previous_value(obj, attr) using SQLAlchemy get_history(). Captura [old, added, unchanged] for each attribute"
4. Aclarar UC6 RLS audit: "Cuando RLS bloquea una query, la aplicación (via inspección de filas retornadas) puede detectar. Si se esperaba ≥1 fila pero retorna 0, log as RLS_VIOLATION: AuditLogger.log_rls_violation(tenant_id_attempted, tenant_id_actual, user_id, endpoint)"

---

#### 24. **unit-m24/nfr-requirements/nfr-requirements.md**

**Propósito**: Requisitos no-funcionales para Unit-M24 (Performance, Security, Reliability, Observability).

**Contenido principal**:
- **Performance**: JWT verify <5ms, login <200ms, audit write <10ms overhead, RLS <5ms, middleware <2ms
- **Security**: TLS 1.3, auth en todas rutas, bcrypt ≥12, audit inmutable, alertas, secrets en AWS Secrets Manager
- **Reliability**: 99.5% uptime, audit nunca se pierde (transaction-bound), JWT refresh rotativo
- **Observability**: Métricas (login rates, MFA setup, JWT p95, RLS violations), logs JSON estructurados, OpenTelemetry traces

**Calidad y completitud**:
- Bien estructurado, medidas específicas (5ms, 200ms, <10ms)
- Métricas KPI documentadas
- Stack tecnológico listado (FastAPI, PostgreSQL 16+, Redis 7+, pytest, factory_boy)

**Errores/Inconsistencias**:
1. **NFR-M24-P2 "login < 200ms"**: ¿Incluye bcrypt verify? (bcrypt típicamente 100-200ms solo. Así que total 200ms es muy agresivo; debería ser 500ms)

2. **NFR-M24-R1 "99.5% uptime mensual"**: ¿De qué componente? (Probably API availability, not DB. Debería especificar: "API endpoint availability 99.5% monthly per ALB health checks")

3. **NFR-M24-O2 logs JSON**: ¿Qué estructura exacta? (Presuntamente: {"timestamp": "...", "level": "...", "request_id": "...", "tenant_id": "...", "user_id": "...", "message": "...", "stack_trace": "..."}. Pero no especificado)

**Recomendaciones**:
1. Revisar NFR-M24-P2: "Login (email validation + DB query + bcrypt verify + JWT encode + refresh token hash + save to DB) < 500ms P95" (200ms es demasiado agresivo para bcrypt cost=12)
2. Clarificar NFR-M24-R1: "API endpoint availability (HTTP 5xx responses < 0.5% monthly) = 99.5% uptime per ALB metrics. Excludes planned maintenance windows."
3. Documentar log structure: "JSON logs: {timestamp: ISO8601 UTC, level: [DEBUG|INFO|WARNING|ERROR|CRITICAL], request_id: UUID, module: str, tenant_id: UUID|null, user_id: UUID|null, message: str, stack_trace: str|null (ERROR+ only), duration_ms: int}. Sent to CloudWatch Logs."

---

#### 25. **unit-m24/nfr-design/nfr-design.md**

**Propósito**: Patrones de diseño para cumplir NFRs.

**Contenido principal**:
- JWT verification: caché public key en memoria
- Audit log write: misma transacción del cambio (outbox lite)
- RLS overhead: simple política PostgreSQL + SET LOCAL
- Credentials: bcrypt, AWS Secrets Manager, IAM auth, rotation 90d
- CORS: strict origins, credentials=true
- Security headers: HSTS, X-Content-Type-Options, X-Frame-Options, etc.
- Componentes lógicos: core/{auth, tenant, audit, llm} con domain/infrastructure/application

**Calidad y completitud**:
- Excelente: patrones concretos (Redis caché, SET LOCAL, bcrypt cost)
- Estructura de código clara (domain/infrastructure/application)
- Security headers code example presente

**Errores/Inconsistencias**:
1. **JWT public key en memoria**: ¿Cómo se rota cada 90 días? (Presumiblemente: app reinicia con nueva clave, pero zero-downtime rotation no documentado. Debería usar Azure Key Rotation o similar, pero solo menciona Secrets Manager)

2. **Audit log "outbox lite"**: ¿Qué sucede si el cambio principal (ej., UPDATE user) se hace, pero INSERT a audit_log falla? (Presumiblemente: rollback de toda la transacción, good. Pero no es "lite" — es full transactionality. "Lite" normalmente significa async replication)

3. **RLS "SET LOCAL"**: ¿Scope? (Línea 16 menciona "scope transaccional" — good, pero ¿quién limpia el setting si hay error? Presuntamente: transacción rollback limpia automáticamente)

**Recomendaciones**:
1. Aclarar JWT rotation: "JWT private key en AWS Secrets Manager con rotación automática cada 90 días. Nueva clave coexiste con clave anterior por 24h (grace period). Aplicación reloader detecta nueva clave en Secrets Manager cada 5 min y swaps in-memory public key. No requiere restart."
2. Renombrar "outbox lite" a "transactional audit" (más precisamente describe que audit se escribe en MISMA transacción, no patrón outbox clásico)
3. Notar RLS cleanup: "SET LOCAL app.tenant_id es auto-limpiado cuando la transacción termina (COMMIT o ROLLBACK). No hay manual cleanup necesario."

---

#### 26. **unit-m24/infrastructure-design/infrastructure-design.md** (parcial)

**Propósito**: Mapeo de Unit-M24 a recursos AWS (Terraform).

**Contenido principal**:
- Recursos AWS: ECS Fargate (API), ALB (load balancer), RDS PostgreSQL 16, ElastiCache Redis 7, Secrets Manager, S3 object lock (audit), KMS, CloudWatch, X-Ray
- Terraform module structure (main.tf, ecs.tf, rds.tf, elasticache.tf, etc.)
- RDS config: encrypted at rest, TLS enforced, multi-AZ (prod), backups 30d
- S3 audit archive: object lock COMPLIANCE mode 5 años
- CloudWatch alarms: login failures, RLS violations, JWT p95, audit failures, DB connection failures
- Network security: VPC con public ALB, private app/data subnets, security groups, NACLs deny-by-default
- CI/CD: GitHub Actions pipeline (lint, test, security scan, build, deploy)

**Calidad y completitud**:
- Excelente: todo lo que se necesita para producción
- Terraform code examples para RDS y S3
- Alarms con thresholds específicos

**Errores/Inconsistencias**:
1. **RDS backup window "03:00-04:00" UTC**: ¿En qué zona horaria? (Probablemente UTC, buena para producción. Pero maintenance_window "sun:04:00-sun:05:00" — ¿inmediatamente después de backup? Sí, good para minimizar downtime)

2. **S3 object lock COMPLIANCE 5 años**: ¿Por qué 5 años? (DIAN mínimo requiere 5 años para audit logs. OK, good. Pero ¿cuándo se archivan los logs de PostgreSQL a S3? No especificado en infrastructure-design.md — presuntamente: Celery job daily)

3. **WAF rules**: Línea 32 menciona "WAF rules (rate limiting, OWASP top 10)" pero no hay detalles. (Presuntamente: ratematch 100 req/5min por IP, etc., pero no especificado)

4. **Database credentials via IAM**: Línea 45 menciona "iam_database_authentication_enabled = true" pero ¿cómo se autentica la aplicación? (Presuntamente: app obtiene credenciales temporales de STS, pero no documentado. Debería mencionar iam.roles.AssumeRole con IRSA en ECS)

**Recomendaciones**:
1. Especificar timezone: "RDS backup_window y maintenance_window en UTC. Para operaciones colombia (UTC-5), esto es 10pm-5am colombiano (bueno para minimizar usuarios activos)"
2. Documentar archivado: "Audit logs archived to S3 diariamente via Celery Beat task `archive_audit_logs_to_s3()` ejecutado a 02:00 UTC (9pm Bogotá). Particiones > 90 días copiadas, luego eliminadas de PostgreSQL para mantener performance."
3. Expandir WAF: "Reglas: RateBasedStatement (100 req/5min per IP address), AWSManagedRulesCommonRuleSet (OWASP Top 10), AWSManagedRulesSQLiRuleSet"
4. Explicitar IAM auth: "App (ECS task) autentica a RDS via IRSA (IAM Roles for Service Accounts). ECS task role permite sts:AssumeRole. RDS genera auth token temporal (15 min TTL) usando AWS SDK. App usa token como password."

---

#### 27. **unit-m24/code/code-plan.md**

**Propósito**: Plan de qué archivos generar para Unit-M24 code.

**Contenido principal**:
- Checklist de archivos (todos marcados como `[x]` — completados):
  - **Project setup**: pyproject.toml, alembic.ini, main.py, config.py (5 archivos)
  - **Core auth**: domain entities/value objects/exceptions, infrastructure orm/repositories/jwt/totp, application services, API v1 (4 test + 10 implementation files)
  - **Core tenant**: domain context, infrastructure RLS, application middleware (3 files)
  - **Core audit**: domain/infrastructure/application (4 test + 4 implementation files)
  - **Core LLM**: domain ABC + infrastructure NoOp (2 test + 2 implementation files)
  - **Migrations**: alembic env.py + 0001_initial_m24.py (2 files)
  - **Shared**: database.py, dependencies.py, exceptions.py (3 files)

**Calidad y completitud**:
- Claro, exhaustivo, checked-off
- Pero **solo lista qué generar, no contenido real** — está OK para INCEPTION (plan), pero fase CONSTRUCTION debería tener archivos reales

**Errores/Inconsistencias**:
1. **Descripción vaga**: Línea 1 dice "# Files to generate" pero luego todo está checkado. Debería ser "# Generated Files — Unit-M24" o "# Implementation Artifacts".

2. **Falta tests/integration/**: Línea 36 menciona `tests/integration/test_auth_endpoints.py` pero ¿qué otros tests de integración hay? (Presuntamente: test_rls_isolation.py en línea 33, test_audit_immutability.py en línea 40. OK, pero falta test_jwt_validation, test_confirmation_window, etc.)

3. **Alembic migration única**: Solo `0001_initial_m24.py` listada. ¿Todas las tablas van en una migración? (Presuntamente: sí, inicial. Correcto para MVP. Pero debería notar "0001 create tables + RLS policies + audit triggers + initial data (SMLMV 2026, SUPER_ADMIN user seed)")

**Recomendaciones**:
1. Cambiar heading: "# Unit-M24 — Code Generation Artifacts (Generated)"
2. Expandir test list:
   ```
   tests/unit/test_auth_domain.py     ✓
   tests/unit/test_password_policy.py ✓
   tests/unit/test_jwt_provider.py    ✓
   tests/unit/test_confirmation_window.py ✓
   tests/unit/test_tenant_context.py  ✓
   tests/unit/test_rls_policies.py    ✓
   tests/unit/test_audit_logger.py    ✓
   tests/unit/test_noop_llm_client.py ✓
   tests/integration/test_auth_endpoints.py ✓
   tests/integration/test_rls_isolation.py (TC-24 cross-tenant isolation) ✓
   tests/integration/test_audit_immutability.py (INV-AUD-01) ✓
   ```
3. En migration: "alembic/versions/0001_initial_m24.py — Crear tablas empresa, user, refresh_token, mfa_secret, confirmation_token, audit_log. Crear políticas RLS. Crear triggers audit_log immutable. Seed: SUPER_ADMIN user, parámetros normativos 2026 (SMLMV, UVT, AUX_TRANSPORTE)."

---

## HALLAZGOS TRANSVERSALES

### 1. **Consistencia de Requirements → Stories → Units → Code**

| Etapa | Hallazgo | Severidad |
|---|---|---|
| **Requirements → Stories** | Muy buena. 29 stories mapean perfectamente a journeys. Criterios de aceptación BDD son testables | EXCELLENT |
| **Stories → Units** | Muy buena. unit-of-work-story-map.md mapea todas las 29 stories a 13 units. Cobertura completa | EXCELLENT |
| **Units → Code** | **DEBIL**. Unit-M24 tiene code plan detallado, pero M01-M23 tienen solo domain entities (M01) y business logic (M02). Falta code generation para M01-M23 | CRITICAL |
| **Requirements → Design** | Muy buena. Componentes bien definidos, dependencias claras, no hay ciclos | EXCELLENT |
| **Design → Units** | Muy buena. 25 componentes distribuidos en 13 units sin overlap. component-dependency.md valida | EXCELLENT |

**Conclusión**: La trazabilidad es **excelente** hasta Unit Definition, pero **se desmorona en CONSTRUCTION** porque solo Unit-M24 tiene implementación. M01-M23 están definidos pero sin diseño de código.

### 2. **Gaps Detectados**

| Gap | Ubicación | Severidad | Impacto |
|---|---|---|---|
| **Unit-M01 solo domain entities, sin business logic** | construction/unit-m01/functional-design/ | MEDIA | M01 no define state machines de Vinculacion, business rules de reingreso, etc. |
| **Unit-M02 solo business logic, sin domain entities** | construction/unit-m02/functional-design/ | MEDIA | Qué entidades persisten? Concepto, ConceptoDependencia, ConceptoVigencia — no documentado |
| **Unit-M03 a M09, M12, M13, M17, M22-min: cero documentación** | construction/unit-mXX/ | **CRITICAL** | Estos units no tienen functional design ni nfr design. Solo stories y unit-of-work.md definen qué hacer |
| **MVP-A vs MVP-B scope ambigüedad** | requirements.md §14 | MEDIA | ¿Cuáles 9 módulos son MVP-A go-live vs 3 post-MVP-B? Falta tabla clara |
| **ConfirmationWindowService ubicación** | components.md vs unit-m24/code/code-plan.md | BAJA | Inicialmente: "not declared", luego "declared in C-AUTH". Corrección aplicada (audit.md), pero documentación inconsistente |
| **M07 prerequisite en M05 PENDIENTE** | execution-plan.md vs unit-of-work.md | MEDIA | Se menciona "M05 con PENSIONADOS funcional" pero ¿qué tests en M05 verifican esto? No documentado |
| **SMLMV 2025 vs 2026 confusión** | stories.md US-002 | BAJA | US-002 ejemplo usa SMLMV_2025, pero sistema inicia 2026-01-01. Debería usar 2026 |
| **Esbozo de M14 (XML DIAN transmisión post-MVP)** | requirements.md RF-12.3 | BAJA | M14 en Fase 5 post-MVP, pero ¿cómo se conecta? Falta diagrama de fases post-MVP |
| **Timing SLA total cierre < 15 min** | stories.md US-011 | BAJA | SLA = US-011 (<5min) + US-015 (<2min) + ?? = <15min total. ¿Cuánto para validación + desprendibles? |

### 3. **Inconsistencias Críticas**

| Inconsistencia | Evidence | Resolution |
|---|---|---|
| **aidlc-state.md marca Application Design BOTH `[x]` y `[ ]`** | lines 32-33 vs 34-35 | DEBE sincronizar |
| **P5 Roberto 0 stories pero en MVP** | personas.md defines P5 para M22, pero unit-of-work-story-map.md 0 stories | Clarificar: P5 en MVP-A? Sí pero sin stories en MVP-A. Roles M22 completo en MVP-B |
| **M13 en critical path vs M17** | unit-of-work-dependency.md line 86 vs execution-plan.md | Critical path debería ser M24→M01→M02→M05→M17 (3-4w) no M13 (3w). Ambos son critérios; M17 es gate de M22 |
| **DashboardService vs DashboardAggregator** | components.md C-DASHBOARD vs services.md SVC-7 | Mismo componente, dos nombres. DashboardService es el componente (application layer), SVC-7 es el orquestador que llama a múltiples componentes. OK, pero confusing. Debería usar "DashboardAggregator" en ambos |
| **XMLDIANBuilder en C-XML-DIAN vs parte de C-LIQUIDACION-DEF** | components.md vs services.md SVC-2 | XMLDIANBuilder es parte de C-XML-DIAN (componente), pero se usa desde C-LIQUIDACION-DEF (dependencia). OK, pero debería ser explícito |

### 4. **Trazabilidad de Requisitos Normativos**

| Ley/Decreto | Mención en docs | Implementación |
|---|---|---|
| **Ley 100/1993 (Sistema Pensional)** | stories.md, unit-of-work.md, personas.md (P7) | Unit-M05 (types), Unit-M07 (substitution), Unit-M13 (IBC pensión) |
| **Decreto 1042/1978 (Salario Mínimo)** | requirements.md §5.1 | Unit-M01 (ParametroNormativo), Unit-M02 (tope SMLMV) |
| **Ley 1527/2012 (Libranzas)** | audit.md, stories.md US-020 | Unit-M11 (post-MVP Fase 4), MVP-A solo slot reservado |
| **Ley 1581/2012 (Habeas Data)** | execution-plan.md §144 | Unit-M24 (RLS, audit_log), Operations Phase mandatory |
| **DIAN XML UBL 2.1** | requirements.md RF-12.3, stories.md US-021 | Unit-M12 (XMLDIANBuilder.construir_documento_retiro()), Unit-M14 transmission post-MVP |
| **Resolución DIAN 000013/2021 (PILA)** | execution-plan.md | Unit-M13 (PILAGeneratorService), layout validado |
| **Ley 1635/2013 (Licencia Luto)** | stories.md US-009 | Unit-M09 (LicenciaService.registrar()) |

**Conclusión**: Muy buena cobertura normativa. Todos los decretos/leyes principales están trackeados. Gaps post-MVP (M11 libranzas) están documentados.

### 5. **Quality Gates Distribuidos**

| Unit | Test Category | Test Count | Status |
|---|---|---|---|
| Unit-M24 | Auth, RLS, Audit | 6+ (JWT, 2FA, confirmation window, RLS isolation, audit immutability, noop_llm) | GENERATION PLAN EXISTS (code-plan.md) |
| Unit-M01 | Maestros | 3+ (búsqueda cédula, reingreso, historial) | PLANNED in unit-of-work.md, NO DESIGN DOC |
| Unit-M02 | Aritmética + Conceptos | 8+ (TC-01 a TC-08 + detección ciclos) | PLANNED, NO DESIGN DOC |
| Unit-M04 | Historia Laboral | 4 (4 modos de cómputo) | PLANNED, NO DESIGN DOC |
| Unit-M08 | Vacaciones | 4 (4 modalidades) | PLANNED, NO DESIGN DOC |
| Unit-M12 | Liquidación | 4 (cesantías, intereses, mora, saldo negativo) | PLANNED, NO DESIGN DOC |
| Unit-M13 | PILA + IBC | 6+ (IBC mixto, integral, salario, SENA) | PLANNED, NO DESIGN DOC |
| Unit-M17 | Period State Machine | 4+ (cierre, reapertura, rendimiento) | PLANNED, NO DESIGN DOC |

**Conclusión**: Quality gates están definidos en stories y unit-of-work.md, pero **sin mapeo a archivos de test específicos**. Falta "test-plan.md" para cada unit.

### 6. **Patrones de Diseño Implementados**

| Patrón | Ubicación | Status |
|---|---|---|
| **DDD (Domain-Driven Design)** | Agregados (Persona, Vinculacion, Empresa), value objects, entities | EXCELENTE |
| **Bounded Contexts** | 6 BCs bien separados (Security, Payroll Core, Calculation Engine, Period Lifecycle, Integrations, UI) | EXCELENTE |
| **CQRS** | No explícitamente documentado; algunos reads de Dashboard pueden ser queries. Presuntamente future pattern | PREPARADO |
| **Event Sourcing** | Outbox pattern lite (eventos en audit_log antes de publicar) | IMPLEMENTADO en M24 |
| **State Machines** | Documentado en requirements.md §11 (7 entidades). Unit-M17 tendrá state machine de Periodo | DISEÑADO, NO IMPLEMENTADO |
| **Multi-tenancy** | RLS PostgreSQL + tenant_id en todas las tablas | DISEÑADO, IMPLEMENTADO en M24 |
| **Audit Trail** | AuditLog append-only con trigger, archivado S3 object lock | DISEÑADO, IMPLEMENTADO en M24 |
| **2FA + Confirmation Window** | ConfirmationToken ≥5s, TOTP, 2FA gate en operaciones irreversibles | DISEÑADO, IMPLEMENTADO en M24 |
| **TDD Strict** | Test-first mencionado en execution-plan.md. Code-plan.md lista tests antes de código | PLANEADO, PARCIALMENTE IMPLEMENTADO en M24 |

### 7. **Observabilidad y KPIs**

| KPI | Definition | Owner | Target |
|---|---|---|---|
| **rls_violation_attempts** | Cross-tenant query attempts bloqueadas por RLS | Unit-M24 | 0 |
| **login_success_rate** | Successful logins / total login attempts | Unit-M24 | ≥99% |
| **jwt_verify_p95_ms** | P95 latency JWT verification | Unit-M24 | <5ms |
| **preliquidacion_p95_ms** | P95 latency preliquidación 10K empleados | Unit-M17 | <5 min = 300,000ms |
| **pila_generation_p95_ms** | P95 latency PILA generation 10K empleados | Unit-M13 | <2 min = 120,000ms |
| **audit_log_write_failures** | INSERT audit_log failures | Unit-M24 | 0 |
| **api_error_rate** | 5xx responses / total requests | Unit-M24 | <0.5% |
| **mfa_setup_rate** | Users with MFA enabled / total users | Unit-M24 | ≥95% for admins |

**Conclusion**: KPIs bien definidos en requirements.md §12. Pero ¿cómo se emiten en código? (Presumiblemente: prometheus metrics via FastAPI middleware + Grafana dashboard, pero no documentado en unit-m24/nfr-design.md)

---

## VEREDICTO POR FASE

### ✓ INCEPTION (Completa y de alta calidad)
- **Workspace Detection**: ✓ Completa (PRD v8.0 cargada)
- **Requirements Analysis**: ✓ Completa (195 RFs, 7 correcciones + 7 mejoras aplicadas)
- **User Stories**: ✓ Completa (29 stories BDD, 7 correcciones aplicadas)
- **Workflow Planning**: ✓ Completa (16-20 semanas, 68 stage executions, security compliance 0 blocking findings)
- **Application Design**: ✓ Completa (25 componentes, 9 servicios, no ciclos, acoplamiento bajo-medio)
- **Units Generation**: ✓ Completa (13 units, dependencias validadas, stories mapeadas)

**Calidad INCEPTION**: **A / Excelente**. Extremadamente detallado, normativa correcta, decisiones bien documentadas.

### ◐ CONSTRUCTION S0 (Incompleta pero sólida)
- **Unit-M24 Functional Design**: ✓ Completa (domain entities, business rules, business logic model)
- **Unit-M24 NFR Requirements**: ✓ Completa (performance targets, security, reliability, observability)
- **Unit-M24 NFR Design**: ✓ Completa (JWT caching, RLS patterns, secrets management, CORS)
- **Unit-M24 Infrastructure**: ✓ Completa (AWS Terraform, RDS, Redis, S3, CloudWatch, CI/CD)
- **Unit-M24 Code Plan**: ✓ Completa (25 archivos design + code, todos checked-off como implemented)
- **Unit-M01 Functional Design**: ◐ Parcial (solo domain entities, falta business logic model)
- **Unit-M02 Functional Design**: ◐ Parcial (solo business logic model, falta domain entities)
- **Unit-M03 a M23**: ✗ **NO DOCUMENTADO** (solo en unit-of-work.md con quality gates)

**Calidad CONSTRUCTION S0**: **B / Buena**. Unit-M24 está casi producción-lista. M01-M02 tienen design pero falta coordinación. M03-M23 están solo en stories, sin design.

### ✗ OPERATIONS (Placeholder → Mandatory)
- execution-plan.md §144 define 6 elementos mínimos (runbook, backup, monitoring, data retention, deployment, compliance)
- **Pero NO hay documento operations.md** — solo descripción textual en execution-plan.md

**Calidad OPERATIONS**: **F / Incompleta**. Requiere creación de operations-plan.md antes de go-live.

---

## RECOMENDACIONES FINALES

### Inmediatas (blocking para S1)

1. **Crear unit-m01/functional-design/business-logic-model.md**
   - Definir state machine de Vinculacion (BORRADOR → ACTIVA → EN_ENCARGO | EN_LICENCIA_NR | EN_LIQUIDACION | RETIRADA)
   - Algoritmo de reingreso (búsqueda por cédula → validar liquidación anterior → recuperar contadores)
   - Reglas de email unique per tenant

2. **Crear unit-m02/functional-design/domain-entities.md**
   - Entidades: Concepto, ConceptoDependencia, ConceptoVigencia
   - Explicar cómo se almacenan fórmulas (JSONB? Column de texto?)
   - Explicar persistent dependency graph vs in-memory DAG evaluation

3. **Sincronizar aidlc-state.md**
   - Líneas 32-35: decidir si Application Design + Units Generation están completed (deberían estar `[x]`)
   - Agregar "Known Technical Debt" post-M24

4. **Resolver MVP-A vs MVP-B scope**
   - Crear tabla clara en requirements.md §14 listando exactamente 9 módulos MVP-A go-live vs 3 MVP-B
   - Actualizar personas.md P5 Robert status

5. **Crear unit-m03 a unit-m23 functional design skeleton**
   - domain-entities.md para cada
   - business-logic-model.md para cada
   - Link entre componentes.md y cada unit's design

### Muy importante (antes de S1)

6. **Crear construction/operations-plan.md**
   - Expandir 6 elementos mínimos de execution-plan.md
   - Incluir runbook templates, backup/restore procedures, alert thresholds

7. **Crear test-plans para cada unit**
   - test-plan-m01.md, test-plan-m02.md, ... test-plan-m24.md
   - Mapear quality gates de unit-of-work.md a archivos de test específicos

8. **Completar critical path analysis**
   - Usar PERT/CPM para identificar real cuello de botella
   - Validar que 16-20 semanas es realista

9. **Documentar non-MVP features explícitamente**
   - M11 Libranzas (Phase 4)
   - M14 XML DIAN transmission (Phase 5)
   - M15 LLM Chat Assistant (Phase 8)
   - M21 Salary increases (Phase 6)
   - M23 Multi-agent (Phase 8)
   - Crear "Roadmap post-MVP" documento

10. **Validar compliance normativa post-MVP**
    - Ley 1527/2012 (Libranzas) → M11 design
    - Integration con SIIF Nación (accounting) → requirements clarity
    - AFPs y pensiones (Ley 100) → M07 design sufficient?

### Nice-to-have (optimization)

11. **Agregar glossary de términos colombianos**
    - SMLMV, UVT, IBC, PILA, Cesantías, Mesada, Licencia, etc.
    - Útil para equipo que no es colombiano

12. **Crear "Story Dependencies" diagram**
    - Mostrar cuáles stories dependen de cuáles (ej., US-014 depende de US-011)

13. **Agregar "Rollback Strategy" documento**
    - Si cierre de período falla en paso 7 de SVC-1, ¿cómo rollback?
    - Garantía de idempotencia de SVC-1

---

## CONCLUSIÓN FINAL

La documentación de **INCEPTION es excepcional** — nivel production-ready. La arquitectura está bien pensada, normatividad correcta, no hay ciclos de dependencias, trazabilidad requirements→stories→units es excelente.

La documentación de **CONSTRUCTION S0 (Unit-M24)** es **completísima** y lista para codificación.

Sin embargo, **CONSTRUCTION S1-S5 (Units M01-M23)** tiene **serio gap de design documentation**. Solo Unit-M01 y M02 tienen partial docs; M03-M23 están ausentes.

**Risk level**: Si el equipo comienza M01 sin business-logic-model.md, se espera alto refactoring. Recomendación: crear skeleton design docs para M01-M23 ANTES de iniciar S1, aunque sea a nivel alto.

**Estimación de esfuerzo post-INCEPTION**:
- Crear design docs para M01-M23: ~1-2 semanas (1 designer full-time)
- Code generation S0-S5: ~16-20 semanas (3-4 developers TDD strict)
- Total MVP: **18-23 semanas** (not 16-20 as currently estimated)

**Recomendación**: Pedir slack de +3 semanas en timeline para documentación de design M01-M23.