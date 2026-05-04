# Plan Completo de Ejecución — Sistema EVO Admin + Nómina

**Fecha**: 2026-04-25
**Versión**: 1.0
**Empresa**: Informática y Tributos S.A.S

---

## 1. ESTADO ACTUAL DEL SISTEMA

### Módulos implementados (30+)

| Módulo | Estado | Descripción |
|---|---|---|
| M01 Maestros | ✅ Completo | Personas, vinculaciones, cargos |
| M02 Motor DSL | ✅ Completo | 21 conceptos parametrizables, operadores comparación |
| M05 Tipos Nómina | ✅ Completo | Mensual, quincenal, prima, cesantías |
| M08 Vacaciones | ✅ Completo | Solicitudes, saldos, libro, causación |
| M09 Incapacidades | ✅ Completo | Tarifas por tipo, periodo asignado |
| M10 Libranzas | ✅ Completo | Estado de cuenta, cuotas |
| M11 Embargos | ✅ Completo | Juzgados, demandante, mínimo vital |
| M12 Liquidación Definitiva | ✅ Completo | Días adelantados, indemnización |
| M13 PILA | ✅ Completo | Planilla, validador, FSP escalonado |
| M14 DIAN | ✅ Completo | Nómina electrónica XML UBL 2.1 |
| M17 Periodo | ✅ Completo | Flujo 5 estados, retroactivos, retención |
| M21 Aumentos | ✅ Completo | Masivo %, individual valor, retroactivos |
| M24 Provisiones | ✅ Completo | Auto al cerrar periodo |
| M26 Dispersión | ✅ Completo | ACH + ISO 20022 |
| M29 Retención | ✅ Completo | Procedimiento 1, Art. 383 ET |
| M30 Convenios | ✅ Completo | Servicios con descuento nómina |
| M31 Centros Costo | ✅ Completo | Asignación porcentual 100% |
| M32 Novedades | ✅ Completo | Suspensiones, licencias, horas extras |
| M33 Migración IA | ✅ Completo | Agente LLM parametrizable |
| Prestaciones | ✅ Completo | Prima semestral, cesantías anuales |
| Dashboard | ✅ Completo | KPIs tiempo real |
| RBAC | ✅ Completo | Roles, permisos, múltiples roles/usuario |
| Auditoría | ✅ Completo | Log + consulta |
| Comprobante PDF | ✅ Completo | Reportlab |

### Infraestructura

- 55 parámetros legales en DB
- 6 tablas de tarifas parametrizables (FSP, ARL, incapacidad, retención, etc.)
- 505 unit tests + 49 E2E Playwright
- Docker (backend Python 3.14 + frontend Next.js 14)
- PostgreSQL con RLS multi-tenant

---

## 2. MÓDULOS PENDIENTES (del análisis EVO Admin)

### Fase 1 — Fundamentos (Semana 1-2)

| # | Módulo | Descripción | Prioridad |
|---|---|---|---|
| F1.1 | **Calendario Institucional** | Festivos nacionales/locales, horarios, eventos. Impacta horas extras y vacaciones. | CRITICA |
| F1.2 | **Sedes y Ubicaciones** | Sede principal, administrativas, puntos de atención. Campo sede en vinculación. | ALTA |
| F1.3 | **Datos Institucionales** | NIT, razón social, representante legal, información bancaria, logos. Multi-entidad. | ALTA |

**Entregables Fase 1:**
- Tabla `calendario_festivo` con festivos 2024-2027
- Tabla `sede` con CRUD
- Tabla `entidad` con datos institucionales
- Integración de festivos en cálculo de horas extras y vacaciones
- Frontend: páginas de configuración

---

### Fase 2 — Estructura Organizacional (Semana 3-4)

| # | Módulo | Descripción | Prioridad |
|---|---|---|---|
| F2.1 | **Organigrama Jerárquico** | Dependencias con niveles (Despacho → Secretaría → Subsecretaría → Dirección → Subdirección → Grupo) | ALTA |
| F2.2 | **Vinculación Dependencia-Cargo** | Cada cargo pertenece a una dependencia. Dependencia tiene centro de costo. | ALTA |
| F2.3 | **Visualización Organigrama** | Vista árbol interactiva, búsqueda, filtros por nivel/secretaría. | MEDIA |
| F2.4 | **Reportes Organizacionales** | Estructura completa, distribución por niveles, dependencias sin responsable. | BAJA |

**Entregables Fase 2:**
- Tabla `dependencia` (id, parent_id, nombre, codigo, nivel, centro_costo_id, responsable_vinc_id)
- API CRUD + árbol jerárquico
- Frontend: organigrama visual + CRUD
- Integración con centros de costo existentes

---

### Fase 3 — Planta de Cargos Mejorada (Semana 5-6)

| # | Módulo | Descripción | Prioridad |
|---|---|---|---|
| F3.1 | **Grados y Niveles Salariales** | Escalafón salarial por grado. Decreto 1042/1978 para empleados públicos. | ALTA |
| F3.2 | **Clasificación de Empleos** | Carrera administrativa, libre nombramiento, provisional, temporal. | ALTA |
| F3.3 | **Nomenclatura de Cargos** | Código DAFP, denominación oficial, naturaleza del empleo. | MEDIA |
| F3.4 | **Planta Global vs Estructural** | Planta global (cuántos cargos), planta estructural (dónde están). | MEDIA |

**Entregables Fase 3:**
- Tabla `grado_salarial` (nivel, grado, asignacion_basica, vigencia)
- Tabla `clasificacion_empleo` (carrera, LNR, provisional, temporal)
- Actualización de tabla `cargo` con grado, clasificación, nomenclatura DAFP
- Frontend: gestión de planta de cargos

---

### Fase 4 — Talento Humano (Semana 7-10)

| # | Módulo | Descripción | Prioridad |
|---|---|---|---|
| F4.1 | **Hoja de Vida Integral** | Formación académica, experiencia laboral, competencias, certificaciones, foto. | ALTA |
| F4.2 | **Proceso de Selección** | Convocatoria, requisitos, postulantes, evaluación, nombramiento. | MEDIA |
| F4.3 | **Situaciones Administrativas** | Comisión de servicios, comisión de estudios, encargo, licencia ordinaria, vacaciones, suspensión. Decreto 1083/2015. | ALTA |
| F4.4 | **Bienestar e Incentivos** | Programas de bienestar, incentivos, subsidios, programas de capacitación. | BAJA |
| F4.5 | **Gestión Documental del Empleado** | Expediente digital: actas de posesión, resoluciones, certificaciones, soportes. | MEDIA |
| F4.6 | **Control de Dotación** | Entrega de dotación (3 veces/año), tallas, control de entregas, ley. | BAJA |

**Entregables Fase 4:**
- Tablas: `formacion_academica`, `experiencia_laboral`, `competencia_empleado`, `situacion_administrativa`, `expediente_digital`
- API completa de hoja de vida
- Frontend: ficha del empleado ampliada con todas las pestañas
- Integración con vinculaciones y situaciones administrativas

---

### Fase 5 — Evaluación de Desempeño (Semana 11-12)

| # | Módulo | Descripción | Prioridad |
|---|---|---|---|
| F5.1 | **Periodos de Evaluación** | Anual (Feb 1 - Ene 31), con corte intermedio. Acuerdo CNSC. | ALTA |
| F5.2 | **Compromisos Laborales** | Definición de compromisos por empleado, peso porcentual, evidencias. | ALTA |
| F5.3 | **Calificación** | Escalas (Sobresaliente, Satisfactorio, No satisfactorio), puntaje 1-100. | MEDIA |
| F5.4 | **Competencias Comportamentales** | Evaluación de competencias comunes y por nivel jerárquico. | MEDIA |
| F5.5 | **Reportes de Evaluación** | Consolidado por dependencia, ranking, alertas de no evaluados. | BAJA |

**Entregables Fase 5:**
- Tablas: `periodo_evaluacion`, `compromiso_laboral`, `calificacion_desempeno`, `competencia_evaluacion`
- Flujo de evaluación: Concertación → Seguimiento → Calificación → Notificación
- Frontend: formularios de evaluación, dashboard de resultados
- Integración con situaciones administrativas (no satisfactorio → acciones)

---

### Fase 6 — Manuales de Funciones (Semana 13-14)

| # | Módulo | Descripción | Prioridad |
|---|---|---|---|
| F6.1 | **Fichas de Cargo** | Propósito, funciones esenciales, contribuciones, conocimientos, requisitos. Decreto 785/2005. | ALTA |
| F6.2 | **Competencias por Cargo** | Competencias comunes + nivel jerárquico + área funcional. | MEDIA |
| F6.3 | **Requisitos de Estudio y Experiencia** | Validación automática vs hoja de vida del empleado. | MEDIA |
| F6.4 | **Versionamiento** | Historial de cambios del manual con acto administrativo soporte. | BAJA |

**Entregables Fase 6:**
- Tablas: `manual_funciones`, `funcion_cargo`, `requisito_cargo`, `competencia_cargo`
- API CRUD + validación de requisitos vs empleado
- Frontend: editor de manuales de funciones
- Generación PDF del manual

---

### Fase 7 — Integraciones y Avanzados (Semana 15-16)

| # | Módulo | Descripción | Prioridad |
|---|---|---|---|
| F7.1 | **Integración SIGEP** | Exportación de datos para SIGEP II (Sistema de Gestión del Empleo Público). | ALTA |
| F7.2 | **Integración DAFP** | Estructura para el Departamento Administrativo de la Función Pública. | MEDIA |
| F7.3 | **Workflow Configurable** | Diseñador de flujos de aprobación parametrizables (no solo nómina). | MEDIA |
| F7.4 | **Notificaciones** | Alertas de vencimientos, recordatorios de obligaciones, email/push. | MEDIA |
| F7.5 | **Firma Digital** | Integración con certificados digitales para firmar resoluciones/actos. | BAJA |
| F7.6 | **Sincronización Bancaria** | APIs de bancos colombianos para estado de dispersiones. | BAJA |

**Entregables Fase 7:**
- Exportadores SIGEP y DAFP (formatos oficiales)
- Motor de workflow genérico (estados, transiciones, responsables)
- Sistema de notificaciones (email + in-app)
- Integración firma digital (certificados .p12)

---

### Fase 8 — Reportes y BI (Semana 17-18)

| # | Módulo | Descripción | Prioridad |
|---|---|---|---|
| F8.1 | **Reportes Operacionales** | Listados filtrados de empleados, dependencias, cargos vacantes. | ALTA |
| F8.2 | **Reportes Gerenciales** | Costo de nómina por dependencia, tendencias, comparativos. | ALTA |
| F8.3 | **Reportes Legales** | Cumplimiento Ley 617, estructura para Contraloría, certificaciones. | MEDIA |
| F8.4 | **Dashboard Configurables** | Gráficos interactivos, KPIs por módulo, semáforos. | MEDIA |
| F8.5 | **Medios Magnéticos DIAN** | Formato 2276, información exógena anual. | ALTA |

**Entregables Fase 8:**
- 15+ reportes nuevos en PDF/Excel
- Dashboard por módulo con gráficos
- Generador de medios magnéticos DIAN
- Reporte Ley 617 (límites de gasto)

---

## 3. CRONOGRAMA

```
Semana  1-2:  ████ Fase 1 — Calendario, Sedes, Datos Institucionales
Semana  3-4:  ████ Fase 2 — Estructura Organizacional (Organigrama)
Semana  5-6:  ████ Fase 3 — Planta de Cargos Mejorada
Semana  7-10: ████████ Fase 4 — Talento Humano (la más grande)
Semana 11-12: ████ Fase 5 — Evaluación de Desempeño
Semana 13-14: ████ Fase 6 — Manuales de Funciones
Semana 15-16: ████ Fase 7 — Integraciones y Avanzados
Semana 17-18: ████ Fase 8 — Reportes y BI
```

**Duración total estimada: 18 semanas (4.5 meses)**

---

## 4. PRIORIZACIÓN POR VALOR DE NEGOCIO

### Impacto inmediato (hacer primero)

1. **Calendario de festivos** → sin esto, horas extras y vacaciones no se calculan bien
2. **Estructura organizacional** → conecta todo: cargos, centros de costo, dependencias
3. **Situaciones administrativas** → comisiones, encargos, licencias impactan la nómina
4. **Grados salariales** → obligatorio para sector público (Decreto 1042)

### Impacto medio (hacer después)

5. Hoja de vida integral
6. Evaluación de desempeño
7. Manuales de funciones
8. Reportes gerenciales
9. Medios magnéticos DIAN

### Impacto bajo (hacer al final)

10. Workflow configurable
11. Firma digital
12. Sincronización bancaria
13. Dashboard configurables

---

## 5. MODELO DE DATOS NUEVOS

### Fase 1 — Tablas nuevas

```sql
-- Calendario de festivos
calendario_festivo (id, fecha, nombre, tipo, ambito, anio)

-- Sedes
sede (id, tenant_id, nombre, tipo, direccion, ciudad, telefono, activa)

-- Datos institucionales
entidad (id, tenant_id, nit, razon_social, representante_legal, 
         direccion, telefono, email, logo_url)
```

### Fase 2 — Tablas nuevas

```sql
-- Estructura organizacional
dependencia (id, tenant_id, parent_id FK, nombre, codigo, sigla,
             nivel, tipo, centro_costo_id FK, sede_id FK,
             responsable_vinc_id FK, estado, orden)
```

### Fase 3 — Tablas nuevas

```sql
-- Grados salariales
grado_salarial (id, tenant_id, nivel, grado, denominacion,
                asignacion_basica, vigencia_desde)

-- Clasificación de empleos
clasificacion_empleo (id, codigo, nombre, naturaleza)
-- Ej: carrera_admin, libre_nombramiento, provisional, temporal
```

### Fase 4 — Tablas nuevas

```sql
-- Hoja de vida
formacion_academica (id, persona_id, titulo, institucion, fecha_grado, nivel)
experiencia_laboral (id, persona_id, cargo, entidad, desde, hasta, funciones)
situacion_administrativa (id, vinculacion_id, tipo, desde, hasta, 
                          acto_administrativo, estado)
expediente_digital (id, vinculacion_id, tipo_doc, nombre, url, fecha)
```

### Fase 5 — Tablas nuevas

```sql
-- Evaluación de desempeño
periodo_evaluacion (id, tenant_id, nombre, fecha_inicio, fecha_fin, estado)
compromiso_laboral (id, evaluacion_id, vinculacion_id, descripcion, 
                    peso, meta, resultado, calificacion)
calificacion_desempeno (id, vinculacion_id, periodo_id, puntaje_total,
                        nivel, observaciones, evaluador_id)
```

### Fase 6 — Tablas nuevas

```sql
-- Manuales de funciones
manual_funciones (id, cargo_id, version, proposito, 
                  funciones_esenciales JSONB, 
                  conocimientos JSONB, requisitos JSONB,
                  competencias JSONB, acto_soporte, vigencia_desde)
```

---

## 6. MÉTRICAS DE ÉXITO

| Métrica | Meta | Medición |
|---|---|---|
| Cobertura funcional vs EVO Admin | 100% | Checklist módulo por módulo |
| Tiempo de configuración normativa | -85% | Horas manual vs automático |
| Independencia de código | 100% | Cambios sin programador |
| Tests automatizados | >600 | Unit + E2E |
| Tiempo liquidación 1000 empleados | <30 seg | Benchmark |
| Cumplimiento normativo | 100% | Auditoría legal |

---

## 7. RIESGOS

| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| Cambio normativo durante desarrollo | Alta | Medio | Parametrización completa (ya implementada) |
| Volumen de datos en migración | Media | Alto | Agente IA de migración (ya implementado) |
| Integración SIGEP cambia formato | Media | Medio | Adaptadores desacoplados |
| Performance con +5000 empleados | Baja | Alto | Fixes de rendimiento ya aplicados, paginación |
| Resistencia al cambio de usuarios | Media | Medio | Capacitación + UX intuitiva |

---

## 8. EQUIPO SUGERIDO

| Rol | Cantidad | Responsabilidad |
|---|---|---|
| Tech Lead / Arquitecto | 1 | Diseño, revisión de código, decisiones técnicas |
| Desarrollador Backend | 2 | Python/FastAPI, módulos nuevos |
| Desarrollador Frontend | 1 | Next.js/React, páginas nuevas |
| QA / Tester | 1 | Pruebas, Playwright, datos de prueba |
| Funcional / BA | 1 | Requisitos, validación con usuario, UAT |
| DBA | 0.5 | Migraciones, performance, backups |

---

## 9. RESUMEN EJECUTIVO

El sistema de nómina actual cubre **100% del checklist de liquidación** (31/31 puntos) con:
- 30+ módulos implementados
- 505 unit tests + 49 E2E tests
- 55 parámetros legales parametrizables
- 21 conceptos de nómina editables via DSL
- RBAC completo con roles/permisos
- Agente IA para migración histórica
- Dashboard ejecutivo en tiempo real

Para convertirlo en un **sistema integral de gestión administrativa** (EVO Admin completo), se requieren **8 fases adicionales en 18 semanas** que agregan:
- Estructura organizacional con organigrama
- Planta de cargos con grados salariales
- Talento humano con hoja de vida integral
- Evaluación de desempeño
- Manuales de funciones
- Calendario institucional
- Integraciones SIGEP/DAFP
- Reportes y BI avanzados

El sistema resultante cubrirá los 7 módulos del EVO Admin y será completamente parametrizable sin modificar código.
