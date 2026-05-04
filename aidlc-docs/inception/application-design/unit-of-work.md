# Units of Work — Sistema de Nómina Colombia MVP

## Decomposition Strategy

**Architectural pattern**: Monolito Modular con bounded contexts. Cada Unit es un **módulo** dentro del monolito (no microservicio), con su propio package Python, sus propias migraciones Alembic, sus propios tests, y sus propios endpoints en el router unificado.

**Total Units**: 13

## Code Organization (Greenfield)

```
nomina-backend/                       # Workspace root
├── pyproject.toml
├── alembic/
│   └── versions/
├── src/
│   └── nomina/
│       ├── __init__.py
│       ├── main.py                   # FastAPI app
│       ├── core/                     # Unit-M24 base
│       │   ├── auth/                 # Unit-M24
│       │   ├── tenant/               # Unit-M24
│       │   ├── audit/                # Unit-M24
│       │   ├── llm/                  # Unit-M24 (stub)
│       │   ├── decimal_arithmetic.py
│       │   └── exceptions.py
│       ├── modules/
│       │   ├── m01_maestros/         # Unit-M01
│       │   ├── m02_conceptos/        # Unit-M02
│       │   ├── m03_encargos/         # Unit-M03
│       │   ├── m04_historia/         # Unit-M04
│       │   ├── m05_tipos_nomina/     # Unit-M05
│       │   ├── m07_sustitucion/      # Unit-M07
│       │   ├── m08_vacaciones/       # Unit-M08
│       │   ├── m09_incapacidades/    # Unit-M09
│       │   ├── m12_liquidacion_def/  # Unit-M12
│       │   ├── m13_pila/             # Unit-M13
│       │   ├── m17_periodo/          # Unit-M17
│       │   └── m22_portal/           # Unit-M22-min
│       └── shared/
│           ├── domain/
│           ├── events/
│           └── infrastructure/
└── tests/
    ├── unit/
    ├── integration/
    └── e2e/

nomina-frontend/                      # Next.js 14
├── app/
├── components/
└── lib/

infrastructure/                       # Terraform AWS
├── modules/
└── environments/
    ├── dev/
    └── prod/
```

Cada `modules/mXX_*/` contiene:
```
mXX_xxx/
├── __init__.py
├── api/              # FastAPI routers
│   ├── __init__.py
│   └── v1.py
├── domain/           # Entities, value objects, domain services
│   ├── entities.py
│   ├── value_objects.py
│   └── services.py
├── infrastructure/   # Repositories, external clients
│   ├── repositories.py
│   └── orm_models.py
├── application/      # Use cases, orchestration
│   └── use_cases.py
└── tests/
    ├── unit/
    └── integration/
```

---

## Unit Definitions

### Unit-M24 — Core: Multi-tenant + Auth + Audit
**Sprint**: S0 (1-2 semanas)
**Components**: C-AUTH, C-TENANT, C-AUDIT, C-LLM (stub)
**Responsabilidad**: Fundamento transversal — autenticación JWT/2FA, tenant context, RLS, audit log inmutable, interfaz LLMClient stub
**Stories**: US-001, US-014 (2FA + ConfirmationWindowService), US-025, US-026, US-029
**Persistencia**: `empresa`, `user`, `refresh_token`, `mfa_secret`, `role_assignment`, `audit_log` (particionada)
**Endpoints**: `/auth/*`, `/empresas/*`
**Quality gates específicos**:
- Test de aislamiento RLS (cross-tenant query → 403)
- Test de inmutabilidad audit_log (UPDATE → error)
- Test de JWT con/sin claims, expiración, refresh
- Test de 2FA TOTP setup y verify
- Test de ConfirmationWindowService (5s window)

### Unit-M01 — Maestros (Empresas, Personas, Cargos, Vinculaciones)
**Sprint**: S1 (paralelizable con M02) (2-3 semanas)
**Components**: C-EMPRESA, C-PERSONA, C-CARGO
**Responsabilidad**: CRUD de maestros, separación persona/vinculación, historial de cargos con vigencia, parámetros normativos por empresa, reingreso por cédula
**Stories**: US-001, US-003, US-005, US-027
**Persistencia**: `empleado_persona`, `vinculacion`, `cargo`, `historial_cargo`, `parametro_normativo`
**Endpoints**: `/personas/*`, `/vinculaciones/*`, `/cargos/*`, `/parametros-normativos/*`
**Dependencies**: Unit-M24
**Quality gates**:
- Test de búsqueda persona por cédula (índice eficiente)
- Test de reingreso (recuperación de contadores)
- Test de validación liquidación anterior completada
- Test de historial de cargos con múltiples vigencias

### Unit-M02 — Motor de Conceptos
**Sprint**: S1 (paralelizable con M01) (2-3 semanas)
**Components**: C-CONCEPTO, C-MOTOR (calculation engine)
**Responsabilidad**: Definición de conceptos parametrizables, fórmulas con DSL, evaluación topológica, aritmética Decimal exacta, detección de referencias circulares
**Stories**: US-002, US-004, US-011, US-027
**Persistencia**: `concepto`, `concepto_dependencia`, `concepto_vigencia`
**Endpoints**: `/conceptos/*`, `/conceptos/validar-formula`, `/conceptos/arbol-dependencias`
**Dependencies**: Unit-M24, Unit-M01 (lee AB de cargo)
**Quality gates**:
- Test de aritmética Decimal (TC-01 a TC-08 del requirements.md §13.1)
- Test de evaluación topológica
- Test de detección de referencia circular
- Test de tope 25 SMLMV
- Test de salario integral (factor 70%)
- Test de exoneración parafiscal (umbral exacto)

### Unit-M04 — Historia Laboral Discontinua
**Sprint**: S2 (paralelizable con M03, M05) (2 semanas)
**Components**: C-HISTORIA
**Responsabilidad**: Cómputo de tiempo en 4 modos (continuo, acumulado simple, con tolerancia, sector público total), recuperación de contadores
**Stories**: US-005, US-028
**Persistencia**: `historia_computo`
**Endpoints**: `/personas/{cedula}/historial`
**Dependencies**: Unit-M01
**Quality gates**:
- Test de los 4 modos de cómputo
- Test de tolerancia de brechas
- Test de pensión Ley 33/1985

### Unit-M03 — Encargos
**Sprint**: S2 (paralelizable con M04, M05) (2 semanas)
**Components**: C-ENCARGO
**Responsabilidad**: Encargos temporales/definitivos, in dubio pro operario, cupo titular, alertas vencimiento
**Stories**: US-010
**Persistencia**: `encargo`
**Endpoints**: `/encargos/*`
**Dependencies**: Unit-M01
**Quality gates**:
- Test de in dubio pro operario (cargo encargado mayor/menor)
- Test de cupo siempre sobre titular
- Test de alertas a 75 y 165 días

### Unit-M05 — Tipos de Nómina Paralelas
**Sprint**: S2 (paralelizable con M04, M03) (2 semanas)
**Components**: C-TIPO-NOMINA
**Responsabilidad**: 7 tipos de nómina (planta, oficiales, ESE, pensionados, temporal, aprendices, adicional), calendarios, conceptos por tipo, exoneraciones
**Stories**: US-006, US-018
**Persistencia**: `tipo_nomina`, `calendario_nomina`, `tipo_nomina_concepto`
**Endpoints**: `/tipos-nomina/*`
**Dependencies**: Unit-M01, Unit-M02
**Quality gates**:
- Test de configuración de tipo PENSIONADOS (sin pensión empleado, salud 4%, mesada 14)
- Test de aprendices SENA (lectiva vs productiva, 75% SMLMV)
- Test de aislamiento entre tipos de nómina

### Unit-M17 — Período y Pre-nómina
**Sprint**: S3 (paralelizable con M13) (3 semanas)
**Components**: C-PERIODO, C-PRELIQUIDADOR, C-NOVEDAD
**Responsabilidad**: State machine del período, ingreso de novedades, preliquidación N veces, snapshots versionados, diff entre snapshots, alertas de consistencia, reapertura controlada
**Stories**: US-007, US-008, US-009, US-011, US-012, US-013, US-014, US-017, US-024
**Persistencia**: `periodo_nomina`, `liquidacion_empleado` (snapshots), `novedad`, `periodo_evento`
**Endpoints**: `/periodos/*`, `/novedades/*`
**Dependencies**: Unit-M01, Unit-M02, Unit-M05
**Quality gates**:
- Test de state machine completa (TC-13 a TC-16)
- Test de preliquidación idempotente
- Test de aprobación con 2FA + ventana ≥5s
- Test de inmutabilidad: snapshot aprobado nunca se recalcula (RNF-02)
- Test de rendimiento: preliquidación 10K empleados < 5 min

### Unit-M13 — Seguridad Social y PILA
**Sprint**: S3 (paralelizable con M17) (3 semanas)
**Components**: C-IBC, C-PILA
**Responsabilidad**: Cálculo IBC diferenciado (salud, pensión, ARL, parafiscales), IBC mixto para período con incapacidad, generación archivo plano PILA, novedades PILA
**Stories**: US-015
**Persistencia**: `pila_planilla`, `pila_novedad`, `ibc_calculado`
**Endpoints**: `/periodos/{id}/pila/*`, `/empleados/{id}/ibc`
**Dependencies**: Unit-M01, Unit-M02, Unit-M04, Unit-M05
**Quality gates**:
- Test IBC mixto (TC-22)
- Test salario integral 70% (TC-03)
- Test tope 25 SMLMV (TC-02)
- Test aprendices SENA (lectiva sin SS)
- Test de generación PILA 10K empleados < 2 min
- Test de validación de layout PILA (parser oficial del operador)

### Unit-M07 — Sustitución Pensional
**Sprint**: S3 (después de M05 con tipo PENSIONADOS funcional) (2-3 semanas)
**Components**: C-SUSTITUCION
**Responsabilidad**: Beneficiarios, distribución mesada, acrecimiento automático, controversia judicial, invariante 100%, reajuste anual
**Stories**: US-018, US-019
**Persistencia**: `sustitucion_pensional`, `beneficiario_sustitucion`
**Endpoints**: `/sustituciones/*`
**Dependencies**: Unit-M01, Unit-M05 (PENSIONADOS funcional — prerequisito explícito)
**Quality gates**:
- Test invariante suma cuotas = 100%
- Test acrecimiento automático
- Test cuota en suspenso
- Test reajuste IPC/SMLMV (el mayor)

### Unit-M08 — Vacaciones
**Sprint**: S4 (paralelizable con M09, M22-min) (2-3 semanas)
**Components**: C-VACACIONES
**Responsabilidad**: Cuenta corriente, 4 modalidades, sector público/privado, interrupción por incapacidad, proporcionales, saldo negativo
**Stories**: US-008
**Persistencia**: `vacaciones`, `vacaciones_cuenta_corriente`
**Endpoints**: `/vacaciones/*`, `/empleados/{id}/vacaciones/saldo`
**Dependencies**: Unit-M02, Unit-M04, Unit-M17
**Quality gates**:
- Test de las 4 modalidades (TC-17, TC-18, TC-19, TC-20)
- Test de causación mensual automática
- Test de interrupción por incapacidad
- Test de saldo negativo y descuento en liquidación

### Unit-M09 — Incapacidades y Licencias
**Sprint**: S4 (paralelizable con M08, M22-min) (2-3 semanas)
**Components**: C-INCAPACIDAD
**Responsabilidad**: Registro de incapacidades, IBC mixto, transcripción, alertas días acumulados, flujo cobro EPS/ARL/AFP, licencias con reglas por tipo
**Stories**: US-007, US-009
**Persistencia**: `incapacidad`, `licencia`, `cobro_eps_arl`
**Endpoints**: `/incapacidades/*`, `/licencias/*`
**Dependencies**: Unit-M02, Unit-M04, Unit-M13, Unit-M17
**Quality gates**:
- Test IBC mixto (TC-21, TC-22, TC-23)
- Test transcripción bloquea pago
- Test alertas días 120, 150, 180, 540
- Test interrupción de vacaciones
- Test licencia maternidad 18 semanas

### Unit-M22-min — Portal Básico Empleado y Dashboard
**Sprint**: S4 (paralelizable con M08, M09 — solo depende de M17) (2-3 semanas)
**Components**: C-DESPRENDIBLE, C-DASHBOARD, C-PORTAL-EMPLEADO
**Responsabilidad**: Generación masiva de PDFs de desprendible, dashboard de cierre 10 pasos, portal del empleado con consulta de desprendibles y saldo vacaciones
**Stories**: US-016, US-022, US-023
**Persistencia**: `desprendible` (refs a S3)
**Endpoints**: `/dashboard/*`, `/portal/*`
**Dependencies**: Unit-M17 (períodos cerrados)
**Quality gates**:
- Test de generación masiva 10K desprendibles
- Test de portal empleado: solo ve sus propios datos (validación cross-empleado)
- Test de portal empleado: consulta de saldo de vacaciones del usuario autenticado retorna el valor correcto (incluyendo casos de saldo negativo y saldo proporcional)
- Test de dashboard agregado en < 2s P95
- Test de WCAG AA en frontend

### Unit-M12 — Liquidación Definitiva y XML DIAN local
**Sprint**: S5 (después de M08, M09, M13) (2-3 semanas)
**Components**: C-LIQUIDACION-DEF, C-XML-DIAN
**Responsabilidad**: Cálculo de retiro completo (cesantías, intereses, prima, vacaciones, indemnización, sanción mora), XML DIAN UBL 2.1 generado y validado contra XSD localmente (sin transmisión)
**Stories**: US-020, US-021
**Persistencia**: `liquidacion_definitiva`, `liquidacion_documento`, `xml_dian_documento` (estado pendiente)
**Endpoints**: `/liquidaciones-definitivas/*`
**Dependencies**: Unit-M08, Unit-M09, Unit-M13, Unit-M17
**Quality gates**:
- Test cesantías sin aux. transporte si salario > 2 SMLMV (TC-27 corregido)
- Test cesantías CON aux. transporte si salario < 2 SMLMV
- Test intereses cesantías (TC-28)
- Test sanción mora sector público (TC-29)
- Test saldo negativo vacaciones en liquidación (TC-30)
- Test XML DIAN validado contra XSD oficial
- Test 2FA + ConfirmationWindowService

---

## Resumen de 13 Units

| Sprint | Units | Duración estimada | Paralelizable |
|---|---|---|---|
| S0 | Unit-M24 | 1-2 semanas | — |
| S1 | Unit-M01, Unit-M02 | 2-3 semanas | Sí |
| S2 | Unit-M04, Unit-M03, Unit-M05 | 2 semanas | Sí |
| S3 | Unit-M17, Unit-M13, Unit-M07 | 3 semanas | M17 ‖ M13. M07 después de M05. |
| S4 | Unit-M08, Unit-M09, Unit-M22-min | 3 semanas | Sí (M22-min solo depende de M17) |
| S5 | Unit-M12 | 2-3 semanas | — |
| **Total** | **13 Units** | **16-20 semanas** | |
