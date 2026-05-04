# Component Dependency — Sistema de Nómina Colombia MVP

## Matriz de Dependencias

### Notación
- `→` : depende de (síncrono)
- `~>` : publica evento consumido por (asíncrono)
- `[T]` : transversal (atraviesa todos los componentes)

---

## Dependencias Síncronas

### BC1 Security (transversal)
```
C-AUTH       → C-AUDIT (todas las acciones de auth se loguean)
C-TENANT [T] → C-AUDIT (cada cambio de contexto se traza)
C-AUDIT [T]  → (none — base layer, sólo escribe)
C-LLM        → (none en MVP — stub)
```

### BC2 Payroll Core
```
C-EMPRESA   → C-TENANT, C-AUDIT
C-PERSONA   → C-TENANT, C-AUDIT, C-EMPRESA (FK)
C-CARGO     → C-TENANT, C-AUDIT, C-EMPRESA (FK)
C-CONCEPTO  → C-TENANT, C-AUDIT, C-EMPRESA (FK)
```

### BC3 Calculation Engine
```
C-MOTOR             → C-CONCEPTO (lee fórmulas), C-CARGO (lee AB), C-PARAMETRO-NORMATIVO
C-IBC               → C-MOTOR, C-CONCEPTO
C-VACACIONES        → C-MOTOR, C-PERSONA, C-CARGO
C-INCAPACIDAD       → C-MOTOR, C-PERSONA, C-IBC
C-LIQUIDACION-DEF   → C-MOTOR, C-VACACIONES, C-INCAPACIDAD, C-IBC, C-PERSONA, C-CARGO
```

### BC4 Period Lifecycle
```
C-PERIODO         → C-TIPO-NOMINA, C-AUDIT
C-PRELIQUIDADOR   → C-PERIODO, C-MOTOR, C-NOVEDAD
C-NOVEDAD         → C-PERIODO, C-VINCULACION (validar empleado activo)
C-ENCARGO         → C-PERSONA, C-CARGO
C-SUSTITUCION     → C-PERSONA, C-TIPO-NOMINA (PENSIONADOS)
C-HISTORIA        → C-PERSONA (lectura)
C-TIPO-NOMINA     → C-EMPRESA, C-CONCEPTO (conceptos disponibles por tipo)
```

### BC5 Integrations & Output
```
C-PILA          → C-PRELIQUIDADOR (lee snapshots), C-IBC, C-PERIODO
C-DESPRENDIBLE  → C-PRELIQUIDADOR, C-PERIODO
C-XML-DIAN      → C-LIQUIDACION-DEF (en MVP solo se invoca desde liquidación definitiva)
```

### BC6 UI
```
C-DASHBOARD        → C-PERIODO, C-PRELIQUIDADOR, C-NOVEDAD, C-INCAPACIDAD, C-PILA, C-DESPRENDIBLE
C-PORTAL-EMPLEADO  → C-DESPRENDIBLE, C-VACACIONES, C-AUTH (verifica self)
```

---

## Comunicación Asíncrona (eventos)

```
C-PERIODO          ~> periodo.abierto             ~> C-DASHBOARD
C-NOVEDAD          ~> novedad.registrada          ~> C-PRELIQUIDADOR (invalida snapshot), C-DASHBOARD
C-PRELIQUIDADOR    ~> preliquidacion.completada   ~> C-DASHBOARD, AlertasService
C-PERIODO          ~> periodo.cerrado             ~> C-PILA, C-DESPRENDIBLE, C-AUDIT
C-PRELIQUIDADOR    ~> validacion.fallida          ~> C-DASHBOARD, NotificationService
C-PERSONA          ~> vinculacion.creada          ~> C-HISTORIA
C-PERSONA          ~> vinculacion.retirada        ~> C-LIQUIDACION-DEF, C-PILA
C-CARGO            ~> cargo.salario_actualizado   ~> C-MOTOR (invalida caché) [POST-MVP — disparado por M21 Aumentos en Fase 6, no se emite en MVP]
C-ENCARGO          ~> encargo.activado/finalizado ~> C-PRELIQUIDADOR
C-VACACIONES       ~> vacaciones.programadas      ~> C-NOVEDAD, C-DASHBOARD
C-VACACIONES       ~> vacaciones.interrumpidas    ~> C-INCAPACIDAD
C-INCAPACIDAD      ~> incapacidad.registrada      ~> C-IBC, C-VACACIONES (cruzar vacaciones)
C-INCAPACIDAD      ~> incapacidad.transcrita      ~> C-PERIODO (desbloquea pago)
C-LIQUIDACION-DEF  ~> liquidacion.iniciada        ~> C-VACACIONES, C-INCAPACIDAD
C-LIQUIDACION-DEF  ~> liquidacion.aprobada        ~> C-PILA (novedad RET), C-XML-DIAN
C-PILA             ~> pila.generada               ~> C-DASHBOARD, C-AUDIT
C-PILA             ~> pila.mora_detectada         ~> NotificationService, C-DASHBOARD
```

**Implementación**:
- Bus de eventos: Redis Pub/Sub para MVP
- Persistencia: outbox pattern lite — eventos se graban en `audit_log` ANTES de publicar
- Workers: Celery para handlers asíncronos
- Idempotencia: cada evento tiene `event_id` UUID

---

## Diagrama de Flujo de Datos — Ciclo Mensual

```
+--------------------------------------------------+
|              FLUJO DEL CICLO MENSUAL             |
+--------------------------------------------------+

[Auxiliar P2 Carlos]
        |
        v
   C-NOVEDAD (ingresa novedades durante el mes)
        |
        | publica novedad.registrada
        v
   C-PRELIQUIDADOR (invalida snapshot anterior)
        |
        v
[Jefe nomina P1 Gloria]
        |
        v
   C-PRELIQUIDADOR.ejecutar()
        |
        v
   C-MOTOR.calcular_periodo()
        |     |        |          |
        v     v        v          v
     C-IBC  C-VACAC  C-INCAP  C-CONCEPTO
        |
        v
   Snapshot generado en liquidacion_empleado
        |
        v
   C-PRELIQUIDADOR.alertas_consistencia()
        |
        v (si todo OK)
   C-PERIODO.enviar_a_revision()
        |
        v
   C-AUTH.require_2fa()
        |
        v
   C-PERIODO.aprobar() [doble confirmacion >=5s]
        |
        | publica periodo.cerrado
        |
        +-------+----------+--------------+
        |       |          |              |
        v       v          v              v
     C-PILA  C-DESPRENDIBLE  C-AUDIT  C-XML-DIAN
        |       |
        v       v
     archivo  PDFs en S3
     plano
        |
        v
   [Operador PILA]              [Portal empleado P6 Ana Lucia]
```

---

## Comunicación cross-bounded-context

| Origen BC | Destino BC | Tipo | Caso de uso |
|---|---|---|---|
| BC4 Period | BC3 Calculation | Sync | Preliquidador → Motor para calcular |
| BC3 Calculation | BC2 Core | Sync | Motor → Concepto/Cargo para leer fórmulas y AB |
| BC4 Period | BC5 Integrations | Async event | periodo.cerrado → PILA + Desprendibles |
| BC2 Core | BC4 Period | Async event | vinculacion.retirada → liquidacion.iniciada |
| BC1 Security | All | Transversal | Tenant context, audit log, auth guard |
| BC6 UI | BC4 Period | Sync read | Dashboard → estado del período |
| BC6 UI | BC5 Integrations | Sync read | Portal → desprendibles del empleado |

---

## Componentes con dependencias circulares (NINGUNA)

El diseño está libre de dependencias circulares. Verificación:
- BC3 Calculation NO depende de BC4 Period (Motor recibe contexto, no consulta período)
- BC5 Integrations consume eventos de BC4 pero no llama métodos sync
- BC1 Security es base layer (todos dependen de él, él no depende de nadie funcional)
- BC6 UI es la capa más alta (lee de todos, nadie depende de él)

---

## Resumen de Acoplamiento

| Componente | Fan-in | Fan-out | Acoplamiento |
|---|---|---|---|
| C-AUDIT | 25 (todos) | 0 | Base — apropiado |
| C-TENANT | 25 (todos) | 1 | Base — apropiado |
| C-AUTH | 5 | 1 | Bajo |
| C-PERSONA | 8 | 3 | Medio |
| C-CARGO | 6 | 2 | Bajo |
| C-CONCEPTO | 4 | 2 | Bajo |
| C-MOTOR | 5 | 4 | Medio |
| C-PRELIQUIDADOR | 3 | 4 | Medio |
| C-PERIODO | 4 | 2 | Bajo |
| C-LIQUIDACION-DEF | 6 | 6 | Medio (consumido por SVC-2, C-XML-DIAN, C-PILA, C-DESPRENDIBLE, C-DASHBOARD, C-PORTAL-EMPLEADO) |
| C-DASHBOARD | 0 | 6 | Apropiado para UI |

**Acoplamiento general**: BAJO-MEDIO. Bounded contexts bien aislados. Eventos asíncronos entre BCs reducen acoplamiento estructural.
