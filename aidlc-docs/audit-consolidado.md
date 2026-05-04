# Auditoría Consolidada de Documentación y Código — Fase 1

**Proyecto:** Sistema de Liquidación de Nómina Colombia
**Fecha de auditoría:** 2026-04-07
**Alcance:** 38 documentos en `aidlc-docs/` + ~70 archivos de código S0/S1 en `nomina-backend/`
**Metodología:** AI-DLC (greenfield, multi-tenant, sector público colombiano)
**Estado del proyecto al inicio de la auditoría:** S0 (M24) y S1 (M01, M02) documentados y con código generado; S2 (M03, M04, M05) movido a `nomina-backend-v0-deprecated/` por inconsistencias graves.

---

## Resumen Ejecutivo

La documentación de inception (38 archivos) está en muy buen estado, con trazabilidad clara entre requirements (~195 RFs, 5 NFRs), 29 user stories BDD, 7 personas, 25 componentes en 6 bounded contexts y 13 units de trabajo. La construcción documental de S0 (M24) es ejemplar y cubre las 7 etapas AI-DLC. S1 (M01 y M02) también cubre las 7 etapas pero con gaps de implementación significativos.

El código generado (~4.500 LOC, 77 archivos) presenta varios bugs críticos en aritmética decimal, RLS no garantizado en runtime, ausencia del servicio orquestador de período en M02, lógica de aplicación inadecuadamente colocada en endpoints en M01, y omisiones legales colombianas serias (cálculo de IBC con tope 25×SMLMV no implementado, tarifas ARL ausentes, cifrado KMS de cuentas bancarias planeado pero no implementado).

Se identificaron **3 hallazgos críticos**, **8 hallazgos altos**, **12 hallazgos medios** y **7 puntos que requieren validación legal** del usuario antes de avanzar a la Fase 2.

---

## 1. Inventario de Archivos Auditados

### Documentación (38 .md)

| Carpeta | Archivos | Estado |
|---|---|---|
| `aidlc-docs/` (raíz) | aidlc-state.md, audit.md | Completo |
| `inception/plans/` | execution-plan, story-generation-plan, user-stories-assessment | Completo |
| `inception/requirements/` | requirements, requirement-verification-questions | Completo |
| `inception/user-stories/` | personas, stories | Completo |
| `inception/application-design/` | components, component-methods, component-dependency, services, unit-of-work, unit-of-work-dependency, unit-of-work-story-map | Completo (services parcial) |
| `construction/unit-m24/` | 7 archivos + addendum.md | Completo |
| `construction/unit-m01/` | 7 archivos | Completo |
| `construction/unit-m02/` | 7 archivos | Completo |

### Código (77 archivos Python, ~4.500 LOC)

| Módulo | Archivos | LOC aprox | Estado |
|---|---|---|---|
| `core/auth/` | 9 | ~1.000 | Casi completo |
| `core/tenant/` | 4 | ~150 | Funcional con bug RLS |
| `core/audit/` | 5 | ~250 | Casi completo |
| `core/llm/` | 4 | ~50 | Stub OK |
| `modules/m01_maestros/` | 7 | ~600 | Servicios faltantes |
| `modules/m02_conceptos/` | 9 | ~1.000 | Orquestador faltante |
| `shared/` | 3 | ~200 | OK |
| `alembic/` | 4 (1 env + 3 versions) | ~600 | Migrations 2/3 con gaps |
| `tests/unit/` | 9 | ~600 | Cobertura desigual |
| `tests/integration/` | 1 | ~150 | Solo RLS |

---

## 2. Hallazgos Críticos (Bloqueantes)

### CRIT-01 — RLS no garantizado en runtime
**Ubicación:** `core/tenant/application/tenant_middleware.py:77` y `core/tenant/infrastructure/` (helper esperado pero no usado).

**Descripción:** El middleware setea `request.state.tenant_id` y existe una función helper `apply_rls_for_session()` que ejecuta `SET LOCAL app.tenant_id`, pero **nunca se invoca desde el flujo de request**. Las queries pueden ejecutarse sin que la política RLS reciba el `tenant_id` correcto, lo que silenciosamente puede retornar 0 filas o, peor, exponer datos cross-tenant si la política se evalúa con valor `NULL`.

**Impacto:** Aislamiento multi-tenant comprometido. Riesgo de fuga de datos entre entidades públicas distintas.

**Fix requerido:** Cablear `apply_rls_for_session()` dentro de `get_db()` o en un dependency de FastAPI que se ejecute antes de cualquier endpoint protegido. Añadir test de integración que verifique que un request sin `tenant_id` falla en lugar de operar.

---

### CRIT-02 — Cálculo de IBC sin tope de 25×SMLMV
**Ubicación:** `modules/m02_conceptos/domain/calculation_engine.py` y código relacionado.

**Descripción:** El motor de cálculo evalúa conceptos por orden topológico y respeta la flag `enters_ibc: bool` en cada concepto, pero **no aplica el tope legal de 25×SMLMV al IBC** (Acto Legislativo 01/2005 art. 5). Los aportes a pensión, salud y ARL deben calcularse sobre un IBC capado a 25×SMLMV.

**Impacto:** Sobre-aporte sistemático para empleados con salarios > 25×SMLMV. Pasivo legal contra la entidad cliente y la I&T como proveedor del software.

**Fix requerido:** Implementar el cap como paso post-evaluación en `CalculationEngine.calcular_empleado()`, o como concepto especial `IBC_CAPPED = min(IBC_BRUTO, 25 * SMLMV)` con orden topológico forzado.

---

### CRIT-03 — Doble redondeo introduce error y rompe idempotencia
**Ubicación:** `shared/decimal_arithmetic.py:43` (`safe_divide` con `ROUND_HALF_EVEN`) seguido de `calculation_engine.py:110` (`round_ceiling_peso`).

**Descripción:** Las operaciones de división se redondean primero a 6 decimales con `ROUND_HALF_EVEN` y luego el resultado final se redondea al peso con `ROUND_CEILING`. Esto produce errores acumulativos y, lo más grave, **rompe la idempotencia** que TC-06 supuestamente valida: al re-ejecutar un cálculo cuyos inputs ya pasaron por `safe_divide`, se obtiene un valor distinto.

**Ejemplo:** `100 / 3 = 33.333333` (HALF_EVEN) → ceiling al peso = 34. Tres divisiones paralelas suman 102 en lugar de 100. Si el segundo cálculo toma 34 como input, el resultado diverge.

**Impacto:** Inconsistencia en redondeo, idempotencia falsa, pasivos por re-liquidación.

**Fix requerido:** Usar `Decimal` con precisión 28 sin redondeo intermedio. Aplicar `ROUND_CEILING` solo en el paso final canónico (write a snapshot). Documentar y testear que dos ejecuciones del mismo input producen byte-idéntico el mismo output.

---

## 3. Hallazgos Altos

### ALT-01 — `aidlc-state.md` checkboxes inconsistentes
Líneas 32-35 marcan Application Design y Units Generation simultáneamente como `[x]` y `[ ]`. El `audit.md` confirma que ambos fueron aprobados (timestamps 2026-04-06T16:30Z y 16:35Z). Es un residuo de plantilla.

### ALT-02 — Servicios de aplicación M01 ausentes
`code-plan.md` de M01 prevé `persona_service.py`, `vinculacion_service.py`, `cargo_service.py`, `parametro_service.py`. Ninguno existe. Toda la lógica está embebida en `api/v1.py`, violando las capas hexagonales que el `nfr-design.md` documenta. Tests de servicio inexistentes.

### ALT-03 — Orquestador de período M02 ausente
No existe `periodo_calculation_service.py`. El `CalculationEngine` solo procesa un empleado a la vez. No hay forma de cerrar un período (cargar 10K empleados, evaluar topológicamente una vez, persistir snapshots y auditar).

### ALT-04 — Cifrado KMS de cuenta bancaria sin implementar
BR-M01-07 y `nfr-design.md` de M01 especifican `CuentaBancariaCifrada` con `kms_client.py`. Ese archivo no existe. Las cuentas bancarias se almacenarían en plano si se ejecutara el código actual.

### ALT-05 — Catálogos Banco/EPS/AFP no implementados
`code-plan.md` lista `domain/catalogos.py` con seed estático nacional. No existe. Las FK `afp_codigo`, `eps_codigo`, `banco_codigo` aceptarían cualquier valor.

### ALT-06 — Tarifas de ARL por clase de riesgo no implementadas
El enum `ClaseRiesgoARL` (I a V) existe en M01 pero no hay tarifas (2%, 4.35%, 6.45%, 8.7%, 10.45%) ni cálculo de aporte ARL. El motor M02 no contempla este aporte.

### ALT-07 — `input_hash` de M02 con riesgo de colisión
`BR-M02-04` define `input_hash = sha256(ContextoEvaluacion)`. Si dos empleados tienen exactamente el mismo contexto (raro pero posible para cargos idénticos en mismo período), comparten hash y el segundo recupera el snapshot del primero. Falta incluir `(periodo_id, vinculacion_id)` en el hash.

### ALT-08 — Migration 0002 sin constraint de exclusión de vigencias
BR-M01-03 prescribe `EXCLUDE USING gist (tenant_id WITH =, codigo WITH =, daterange(...) WITH &&)` con extensión `btree_gist`. La migration 0002 no la incluye. Plan referencia migration 0002b que no existe.

---

## 4. Hallazgos Medios

### MED-01 — Redondeo CEILING en montos negativos
`round_ceiling_peso(-1.5)` produce `-1` (hacia +∞) en lugar de truncar a 0. En deducciones negativas o reembolsos esto subestima el valor absoluto.

### MED-02 — TenantContext post-transacción sin reset documentado
`BR-TENANT-01` setea con `SET LOCAL` (scope transaccional, OK), pero el `TenantContext.set()` en código Python persiste en el `ContextVar` después del request si no se limpia explícitamente.

### MED-03 — `failed_login_attempts` durabilidad ambigua
`BR-AUTH-02` incrementa el contador en pasos 4-5 del Use Case 1, pero si la transacción del request hace rollback por excepción posterior, el incremento se pierde. El addendum A5 menciona savepoint `pre_login_attempt` pero no se ve en código.

### MED-04 — `before_flush` overhead en batch sin pruebas
Addendum A5 menciona flag `_audit_skip` y batching de 100 inserts, pero no aparecen ni en el código ni en `audit_logger.py`.

### MED-05 — Metadata de AuditLog sin schema enforced
Addendum A5 dice "shape mínimo enforced en `AuditLogger.log()` con request_id, ip, user_agent". No se valida en el código del logger.

### MED-06 — `services.md` solo documenta SVC-1, SVC-2, SVC-3
Faltan SVC-4 a SVC-9 detallados. La revisión preliminar lo nota, sin solución hasta hoy.

### MED-07 — `HistoriaCargo` referenciada pero sin entidad definida
`business-logic-model.md` UC5 de M01 menciona `HistoriaCargo` append-only, pero no aparece en `domain-entities.md` de M01 ni en ORM.

### MED-08 — Race condition en cierre de vigencia de cargo
BR-M01-03: dos requests simultáneos crean nuevas vigencias del mismo cargo. Sin `SELECT ... FOR UPDATE`, ambos pueden cerrar la vigente y crear vigencias solapadas (depende de la constraint de exclusión, que tampoco existe — ver ALT-08).

### MED-09 — Boundary tests TC-07/TC-08 ausentes
"Estricto < 10×SMLMV" en TC-07 y "estricto < 2×SMLMV" en TC-08 no tienen test que verifique el caso exactamente igual.

### MED-10 — Tests legales con assertions vacuas
`test_calculation_engine.py:141-161` valida `> Decimal("0")` en lugar de un valor exacto.

### MED-11 — `business-logic-model.md` de M24 referencia §§7-9 inexistentes
Addendum A5 dice "see §§ 7-9" de password reset / logout / revocación masiva, pero el archivo solo tiene 6 use cases.

### MED-12 — Todos los archivos `code-plan.md` con `[x]` antes de generar
El patrón "marcar [x] al planear" reduce el valor del checkbox como tracker real de ejecución.

---

## 5. Trazabilidad

### Requirements → Stories → Units → Code

| Unit | Stories | RFs principales | Doc | Código |
|---|---|---|---|---|
| M24 | US-001, US-014, US-025, US-026, US-029 | RF-24.1..24.8 | ✅ + addendum | ✅ casi completo |
| M01 | US-001, US-003, US-005, US-027 | RF-01.1..01.11 | ✅ | ⚠️ parcial (servicios) |
| M02 | US-002, US-004, US-011, US-027 | RF-02.1..02.8 | ✅ | ⚠️ parcial (orquestador) |
| M03 | US-010 | RF-03.1..03.4 | ❌ | ❌ (deprecated) |
| M04 | US-005, US-028 | RF-04.1..04.3 | ❌ | ❌ (deprecated) |
| M05 | US-006, US-018 | RF-05.1..05.3 | ❌ | ❌ (deprecated) |

### Coherencia M24 ↔ M01/M02

- ✅ Las entidades de M01/M02 incluyen `tenant_id` y heredan políticas RLS.
- ✅ M01 usa `ConfirmationToken` en operaciones HITL (UC3 retiro, UC6 carga parámetros).
- ❌ M01 y M02 no invocan `audit_logger` desde el código actual; los hooks SQLAlchemy `before_flush` no están cableados para estos módulos.
- ❌ El runtime RLS no se garantiza (ver CRIT-01) — M01 y M02 podrían bypassear la política sin saberlo.

---

## 6. Inventario de Bugs y Gaps por Unit

### M24 — Estado: FUNCIONAL CON OBSERVACIONES
- ✅ Auth completo, JWT RS256, MFA, ConfirmationToken
- ✅ Audit append-only con trigger PG
- ✅ Migration 0001 con tabla particionada por mes
- ⚠️ RLS runtime no garantizado (CRIT-01)
- ⚠️ Addendum referencia §§7-9 que no existen en BLM
- ⚠️ Métricas observabilidad sin thresholds en código

### M01 — Estado: DEFICIENTE
- ✅ Entidades, ORM y repositorios completos
- ✅ Endpoints API básicos
- ✅ Tests de invariantes de dominio
- ❌ Servicios de aplicación inexistentes (ALT-02)
- ❌ `kms_client.py` faltante (ALT-04)
- ❌ `catalogos.py` faltante (ALT-05)
- ❌ Constraint exclusión vigencias faltante (ALT-08)
- ❌ Migración 0002b/0002c no creada
- ❌ Tests integración sin RLS, sin KMS, sin no-overlap

### M02 — Estado: FUNCIONAL CON RIESGOS LEGALES
- ✅ FormulaEvaluator, TopologicalSorter, CalculationEngine implementados
- ✅ Tests TC-01..08 presentes (con observaciones de calidad)
- ✅ Migration 0002 con tablas y políticas RLS
- ❌ Cap IBC 25×SMLMV no implementado (CRIT-02)
- ❌ Doble redondeo (CRIT-03)
- ❌ `periodo_calculation_service.py` ausente (ALT-03)
- ❌ Aporte ARL por clase de riesgo ausente (ALT-06)
- ❌ `input_hash` con riesgo colisión (ALT-07)
- ❌ Particionado de `liquidacion_empleado` faltante en migration
- ❌ Sin perf test de 10K empleados (NFR-M02-P4 sin validación)

### S2 (M03, M04, M05) — Estado: DEPRECATED
- Movido a `nomina-backend-v0-deprecated/`
- Razones: errores legales (tarifas pensionados, mesada 14, aprendices SENA), bug "último bloque continuo" en M04, sin documentación previa, sin tests, sin migrations

---

## 7. Puntos que Requieren Validación Legal del Usuario

Estos puntos no se resolverán en este informe; cada uno será planteado al usuario individualmente en la siguiente etapa de la Fase 1.

| ID | Tema | Norma de referencia |
|---|---|---|
| LEGAL-01 | Tope IBC 25×SMLMV — momento de aplicación (concepto vs post-evaluación) | Acto Legislativo 01/2005 art. 5 |
| LEGAL-02 | Exoneración parafiscal: estricto `< 10×SMLMV` o inclusivo `≤` | Ley 1607/2012 art. 25, Decreto 1828/2013 |
| LEGAL-03 | Auxilio de transporte: estricto `< 2×SMLMV` o inclusivo `≤` | Ley 15/1959, Decreto anual de auxilio |
| LEGAL-04 | Override de SMLMV/UVT por tenant — ¿permitido o bloqueado? | Ley 4/1992 art. 150, Estatuto Tributario |
| LEGAL-05 | Reajuste de cargo por alza SMLMV — ¿retroactivo a período en curso? | Ley 4/1992, Sentencias C-815/99 |
| LEGAL-06 | Validez jurídica de embargos en MVP — ¿qué soporte se exige? | CGP art. 593-599 |
| LEGAL-07 | Acceso a datos sensibles `EmpleadoPersona` post-retiro — ¿ventana temporal? | Ley 1581/2012, Decreto 1377/2013 |
| LEGAL-08 | Tarifas ARL por clase de riesgo — ¿valores oficiales 2026 vigentes? | Decreto 1607/2002, Ley 1562/2012 |
| LEGAL-09 | Aporte salud pensionados — ¿4% empleado o 12% completo? | Ley 100/93 art. 204, Ley 1250/2008 |
| LEGAL-10 | Mesada 14 — ¿solo régimen prima media con derecho causado pre-2011? | Acto Legislativo 01/2005 |
| LEGAL-11 | Aprendices SENA en etapa lectiva vs productiva — ¿qué aportes aplican? | Ley 789/2002 art. 30, Decreto 933/2003 |
| LEGAL-12 | Retención S3 Object Lock — ¿5 años DIAN o 10 años para sector financiero? | DIAN, Estatuto Tributario art. 632 |

---

## 8. Plan Priorizado de Fase 2

### Bloque A — Correcciones críticas de S0/S1 (semana 1)
1. CRIT-01 RLS runtime: cablear `apply_rls_for_session` y test integración.
2. CRIT-02 Cap IBC 25×SMLMV: implementar como concepto canónico o post-eval.
3. CRIT-03 Eliminar doble redondeo: refactorizar `safe_divide`, agregar test idempotencia adversarial.
4. ALT-01 Limpiar `aidlc-state.md`.

### Bloque B — Completar S1 documental y de código (semana 1-2)
5. ALT-02 Generar servicios de aplicación M01 (persona, vinculacion, cargo, parametro).
6. ALT-04 `kms_client.py` para cifrado bancario.
7. ALT-05 `catalogos.py` con seed nacional Banco/EPS/AFP.
8. ALT-08 Migration 0002b con `EXCLUDE USING gist`.
9. ALT-03 `periodo_calculation_service.py` para M02.
10. ALT-06 Tarifas ARL por clase de riesgo.
11. ALT-07 Corregir `input_hash` para incluir `(periodo_id, vinculacion_id)`.
12. Migrations 0002c, 0002d, 0002e.
13. Tests faltantes: integración RLS M01, KMS, no-overlap, 10K empleados M02, idempotencia adversarial, boundary tests TC-07/08.

### Bloque C — Resolver hallazgos medios (semana 2)
14. MED-01..MED-12 según severidad y dependencias.
15. Sincronizar addendum M24 con BLM (use cases 7-9).
16. Completar `services.md` con SVC-4..SVC-9.
17. Definir entidad `HistoriaCargo` en domain-entities de M01.

### Bloque D — Regenerar S2 desde cero (semana 3-4)
18. Generar documentación AI-DLC completa para M03, M04, M05 (7 archivos cada uno).
19. Aplicar correcciones legales aprobadas (puntos LEGAL-08..LEGAL-11).
20. Generar código S2 con TDD estricto, RLS aplicado, audit hooks, migrations, tests.

### Bloque E — Validación final (semana 4)
21. Test de carga 10K empleados M02 contra DB replicada.
22. Test E2E flujo cierre de período.
23. Restore test de DR (RTO 4h, RPO 6h).
24. Auditoría de seguridad final antes de S3.

---

## 9. Estado del Workspace al Cierre de la Auditoría

- `nomina-backend/`: código S0 + S1 con bugs documentados, intacto. Tests S2 huérfanos removidos.
- `nomina-backend-v0-deprecated/`: snapshot completo del código S2 + tests S2 movidos aquí como referencia histórica.
- `aidlc-docs/`: 38 archivos auditados sin cambios + este nuevo `audit-consolidado.md`.
- `aidlc-state.md` y `audit.md`: pendientes de actualizar al cierre de la Fase 1 con la decisión del usuario sobre los puntos legales.

---

**Próximo paso:** validar uno por uno los 12 puntos legales con el usuario, registrar las decisiones en este informe y arrancar la Fase 2 según el plan priorizado.

## Decisiones Legales (Fase 1 — validación punto por punto)

- **LEGAL-01** Tope IBC 25×SMLMV → **Ambos**: hardcode en calculation engine (`min(IBC, 25*SMLMV)` post-evaluación, antes de persistir) + concepto sentinel `CAP_IBC_CHECK` que falla el período si cualquier snapshot excede. Base: Acto Legislativo 01/2005 art. 5.
- **LEGAL-02** Exoneración parafiscal Ley 1607/2012 → **Estricto `< 10 SMLMV`**. Empleado con exactamente 10 SMLMV paga parafiscales.
- **LEGAL-03** Auxilio de transporte → **Estricto `< 2 SMLMV`**. Interpretación Mintrabajo tradicional.
- **LEGAL-04** Override SMLMV/UVT por tenant → **Permitido** (mantener prioridad tenant > global). Requiere: alerta visible cuando un tenant sobrescribe SMLMV/UVT, y validación dura `valor >= valor_global` (no se puede pagar bajo el nacional).
- **LEGAL-05** Reajuste por SMLMV → **Solo alerta + bloqueo cierre** (BR-M01-01 vigente). Sistema no auto-niveles; nivelación requiere acto administrativo.
- **LEGAL-06** Embargos → **Incluir en MVP** como módulo nuevo M-EMB (o submódulo M02). Topes: 50% para alimentos (Ley 1564/2012 art. 594), 1/5 del excedente sobre SMLMV para otros (CST art. 155). Modelar como concepto de deducción con prelación legal. Agregar a backlog Sprint S3+.
- **LEGAL-07** Acceso post-retiro a EmpleadoPersona → **Acceso permanente** para tenant con vinculación histórica. Requisito: cada lectura de datos sensibles post-retiro genera evento en `audit_log` con marca `POST_RETIREMENT_ACCESS`. Reporte mensual al DPO.
- **LEGAL-08** Tarifas ARL → **ParametroNormativo dinámico** con códigos `ARL_RIESGO_I`..`ARL_RIESGO_V`. Seed inicial con valores Decreto 1295/1994 art. 27 (0.522%, 1.044%, 2.436%, 4.350%, 6.960%). Vigencia abierta hasta nueva norma.
- **LEGAL-09** Salud pensionados → **12% sobre mesada** (Ley 100/93 art. 204 modif. Ley 1250/2008). Corrige bug M05 (estaba en 4%). Acción Fase 2: regenerar M05 con tarifa correcta.
- **LEGAL-10** Mesada 14 → **Solo régimen prima media pre-2011** (Acto Legislativo 01/2005). Modelar flag `aplica_mesada_14` por persona/vinculación pensional, no universal. Corrige bug M05.
- **LEGAL-11** Aprendices SENA → **Sin aportes (simplificado)** elegido por el usuario. ⚠️ RIESGO LEGAL DOCUMENTADO: Ley 789/2002 art. 30 exige salud + ARL en etapa productiva. Decisión registrada como gap conocido del MVP; agregar advertencia visible al crear vinculación tipo APRENDIZ y ticket en backlog `LEGAL-DEBT-01` para implementar distinción lectiva/productiva antes de onboarding de cliente con aprendices reales.
- **LEGAL-12** Audit retention S3 Object Lock → **10 años**. Cubre prescripción laboral CST + DIAN extendido. Actualizar `var.audit_retention_years` default de 5 → 10 en addendum M24.

---

## Cierre Fase 1

Las 12 decisiones legales quedan registradas. Gaps y deudas técnicas/legales identificadas se priorizan así para Fase 2:

**Bloque A — Bloqueantes (antes de cualquier código nuevo):**
1. CRIT-01 RLS runtime: invocar `apply_rls_for_session()` en middleware FastAPI por request.
2. CRIT-02 Tope IBC 25×SMLMV: implementar en calculation engine + concepto sentinel.
3. CRIT-03 Doble redondeo: eliminar `ROUND_HALF_EVEN` intermedio en `safe_divide`; usar `Decimal` exacto y aplicar `ROUND_CEILING` solo al persistir.

**Bloque B — Completar S0/S1:**
4. Servicios M01 (PersonaService, CargoService, VinculacionService) con BR-M01-01..09.
5. Orquestador M02 (`PeriodCalculationOrchestrator`) sobre engine ya existente.
6. KMS para `cuenta_bancaria` y `mfa_secret`; HIBP fallback offline; rate limiter Redis.

**Bloque C — Re-generación S2 (TDD desde docs):**
7. M05 con tarifas corregidas (LEGAL-09/10/11) y flag mesada 14 + advertencia aprendices.
8. M03 con regla "in dubio pro operario" usando TITULAR en empate.
9. M04 con algoritmo de bloque continuo más largo (no último), `dias()+1`, gap correcto.

**Bloque D — Decisiones legales materializadas:**
10. ParametroNormativo seed: ARL_RIESGO_I..V (LEGAL-08).
11. Validación override SMLMV/UVT por tenant (LEGAL-04).
12. Audit retention default 10 años (LEGAL-12).
13. Backlog: módulo de embargos M-EMB (LEGAL-06), deuda LEGAL-DEBT-01 aprendices SENA.

**Bloque E — Performance & DR:**
14. Tests perf addendum M24 (login P95, RLS overhead, audit hook).
15. Replica cross-region + runbook DR.

Fase 1 cerrada. Listo para iniciar Fase 2 cuando el usuario lo confirme.
