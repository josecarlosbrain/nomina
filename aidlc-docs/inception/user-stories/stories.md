# User Stories — Sistema de Nómina Colombia MVP

Organizadas por **User Journey** del ciclo mensual de nómina.
Formato: **BDD (Given/When/Then)** para acceptance criteria.
Granularidad: **Medium-grained** (3-8 stories por módulo).
Persona prioritaria: **P1 Gloria — Jefe de Nómina**.
Rendimiento: incluido solo en stories críticas (preliquidación, cierre, PILA).

---

# Journey 0: Configuración Inicial del Sistema

## Epic J0 — Fundamentos Multi-tenant y Parametrización

### US-001: Crear empresa (tenant) con aislamiento total
**Como** P3 Fernando (Admin), **quiero** registrar una nueva empresa en el sistema con su NIT, régimen y calendario, **para que** todos los datos de esa empresa queden aislados de las demás.

**Acceptance Criteria:**
```gherkin
Given el admin está autenticado con rol super-admin
When crea una empresa con NIT "900123456-1", naturaleza jurídica "PUBLICA_MUNICIPAL"
Then la empresa se crea con un tenant_id UUID único
And se habilitan las políticas RLS para todas las tablas del nuevo tenant
And ningún otro tenant puede consultar los datos de esta empresa

Given un usuario autenticado en Empresa A
When intenta consultar datos de Empresa B via API
Then recibe HTTP 403 o resultado vacío (RLS bloquea la consulta)
```

### US-002: Configurar parámetros normativos por vigencia
**Como** P3 Fernando (Admin), **quiero** registrar los parámetros normativos del año (SMLMV, UVT, tarifas SS) con su fecha de vigencia, **para que** el motor de cálculo use siempre los valores correctos para cada período.

**Acceptance Criteria:**
```gherkin
Given existe el parámetro SMLMV_2025 = $1.423.500 vigente hasta 2025-12-31
When el admin registra SMLMV_2026 = $1.750.905 vigente desde 2026-01-01
Then ambos valores coexisten en el sistema
And una liquidación del período 2025-12 usa $1.423.500
And una liquidación del período 2026-01 usa $1.750.905
And el parámetro anterior NO se elimina ni se modifica
```

### US-003: Registrar cargos con escala salarial y vigencia
**Como** P3 Fernando (Admin), **quiero** registrar cargos con su asignación básica, nivel, grado y clase de riesgo ARL, **para que** cada empleado tenga un salario determinado por su cargo.

**Acceptance Criteria:**
```gherkin
Given el admin está en la empresa "Alcaldía de Barranquilla"
When registra el cargo "Profesional Universitario" grado 11, AB = $4.500.000, riesgo ARL clase I
Then el cargo queda disponible para asignar vinculaciones
And el historial registra la fecha de vigencia del cargo

Given existe un cargo con AB = $4.500.000 desde 2025-01-01
When el admin actualiza la AB a $4.927.500 con vigencia 2026-01-01
Then el sistema conserva ambos registros en el historial
And una liquidación de 2025-12 usa $4.500.000
And una liquidación de 2026-01 usa $4.927.500
```

### US-004: Configurar motor de conceptos con fórmulas parametrizables
**Como** P3 Fernando (Admin), **quiero** definir conceptos de nómina con sus fórmulas, dependencias y reglas de aplicación, **para que** el motor calcule automáticamente devengos, deducciones y prestaciones.

**Acceptance Criteria:**
```gherkin
Given el admin define el concepto "HED" (hora extra diurna) con fórmula "(AB/240) * 1.25 * horas_extras_diurnas"
When el motor valida la fórmula
Then verifica que AB y horas_extras_diurnas existen como variables del sistema
And asigna prioridad 300 (rango horas extras)
And no detecta referencia circular

Given el admin intenta crear un concepto A que depende de B, y B depende de A
When el motor valida la fórmula
Then rechaza la definición con error "Referencia circular detectada: A → B → A"
```

### US-005: Registrar empleados con separación persona/vinculación
**Como** P2 Carlos (Auxiliar), **quiero** registrar un empleado buscando primero por cédula para verificar si ya existe en el sistema, **para que** no se dupliquen registros y se recupere la historia laboral.

**Acceptance Criteria:**
```gherkin
Given no existe persona con cédula 72.345.678
When Carlos registra la persona y crea una vinculación en cargo "Profesional Grado 11"
Then se crea un registro en empleado_persona y otro en vinculacion
And la vinculación queda en estado ACTIVA con fecha de ingreso

Given existe persona con cédula 72.345.678 con vinculación anterior RETIRADA
When Carlos inicia un reingreso para esa cédula
Then el sistema muestra el historial completo de vinculaciones anteriores
And valida que la liquidación de la vinculación anterior esté completada
And recupera los contadores de tiempo acumulado
```

### US-006: Configurar tipos de nómina paralelas
**Como** P3 Fernando (Admin), **quiero** crear múltiples tipos de nómina por entidad (planta, pensionados, ESE, temporal, aprendices), **para que** cada tipo tenga su propio régimen, conceptos y calendario.

**Acceptance Criteria:**
```gherkin
Given la empresa tiene tipo de nómina "PLANTA" configurado
When el admin crea tipo "PENSIONADOS" con calendario mensual y conceptos específicos
Then ambos tipos coexisten con aislamiento total de conceptos y períodos
And la nómina de pensionados no tiene aporte a pensión empleado
And la nómina de pensionados tiene salud solo 4%
And la nómina de pensionados tiene mesada 14 en junio
```

---

# Journey 1: Ingreso de Novedades del Período

## Epic J1 — Preparación del período: novedades diarias

### US-007: Registrar incapacidad con validación en tiempo real
**Como** P2 Carlos (Auxiliar), **quiero** registrar una incapacidad indicando el origen, los días y la EPS, **para que** el motor calcule correctamente el auxilio y el IBC mixto del período.

**Acceptance Criteria:**
```gherkin
Given el empleado CC 72.345.678 está activo en el período 2026-01
When Carlos registra incapacidad de origen común, 10 días, del 5 al 14 de enero, EPS Sura
Then la incapacidad queda en estado PENDIENTE_TRANSCRIPCION
And el sistema calcula: días 1-2 a cargo del empleador (66.67%), días 3-10 a cargo EPS
And se genera alerta de bloqueo de pago hasta transcripción
And el IBC del período se calcula como mixto: salario 20 días + auxilio 10 días

Given el empleado tiene vacaciones programadas del 10 al 20 de enero
When Carlos registra incapacidad del 12 al 15 de enero
Then las vacaciones se interrumpen automáticamente
And las vacaciones se extienden 4 días al finalizar la incapacidad
```

### US-008: Programar vacaciones en sus 4 modalidades
**Como** P2 Carlos (Auxiliar), **quiero** programar vacaciones para un empleado en cualquiera de las 4 modalidades (ordinarias, anticipadas, colectivas, proporcionales), **para que** el saldo de vacaciones se actualice correctamente.

**Acceptance Criteria:**
```gherkin
Given el empleado CC 72.345.678 tiene saldo de 18 días hábiles de vacaciones
When Carlos programa vacaciones ordinarias de 15 días del 3 al 21 de febrero
Then el saldo se actualiza a 3 días pendientes
And se genera automáticamente prima de vacaciones (15 días salario) y bonificación recreación (2 días AB)

Given el empleado tiene saldo de 5 días pero se programan 15 días (vacaciones anticipadas, sector privado)
When Carlos registra las vacaciones anticipadas
Then el saldo queda en -10 días
And el sistema registra los días adelantados para posible descuento en liquidación definitiva

Given se decretan vacaciones colectivas del 24 al 31 de diciembre
When Carlos registra vacaciones colectivas para toda la entidad
Then el sistema identifica empleados con año cumplido (causadas) y sin año cumplido (anticipadas)
And genera autorización escrita de descuento para los empleados con anticipadas
```

### US-009: Registrar licencias con reglas por tipo
**Como** P2 Carlos (Auxiliar), **quiero** registrar licencias (maternidad, paternidad, luto, ordinaria, sindical), **para que** el sistema aplique las reglas correctas de duración y pago según el tipo.

**Acceptance Criteria:**
```gherkin
Given una empleada solicita licencia de maternidad
When Carlos la registra con fecha probable de parto
Then el sistema calcula 18 semanas (126 días) automáticamente
And marca el pago a cargo de la EPS
And genera novedad PILA tipo MAT

Given un empleado solicita licencia de luto (servidor público)
When Carlos la registra
Then el sistema asigna 5 días hábiles automáticamente (Ley 1635/2013)
And marca el pago a cargo del empleador
```

### US-010: Gestionar encargos con in dubio pro operario
**Como** P2 Carlos (Auxiliar), **quiero** registrar un encargo temporal para un empleado, **para que** el sistema calcule su salario con la regla del cargo mayor.

**Acceptance Criteria:**
```gherkin
Given empleado titular cargo grado 9 (AB $3.800.000), encargado en cargo grado 11 (AB $4.500.000)
When Carlos activa el encargo
Then el salario efectivo del empleado es $4.500.000 (el mayor)
And el cupo de endeudamiento se calcula sobre $3.800.000 (cargo titular)

Given empleado titular cargo grado 11 (AB $4.500.000), encargado en cargo grado 9 (AB $3.800.000)
When Carlos activa el encargo
Then el salario efectivo es $4.500.000 (in dubio pro operario: conserva el mayor)

Given un encargo de vacante definitiva lleva 70 días
When el sistema ejecuta la validación diaria
Then genera alerta a 75 días (próximo al límite de 3 meses)
```

---

# Journey 2: Preliquidación y Revisión

## Epic J2 — Motor de cálculo y ciclo de preliquidación

### US-011: Ejecutar preliquidación del período
**Como** P1 Gloria (Jefe nómina), **quiero** ejecutar la preliquidación del período activo, **para que** el motor calcule todos los conceptos para todos los empleados y genere un snapshot de resultados.

**Acceptance Criteria:**
```gherkin
Given el período 2026-01 de nómina de planta está en estado ABIERTO
And hay 2.500 empleados activos con novedades ingresadas
When Gloria ejecuta la preliquidación
Then el motor evalúa los conceptos en orden topológico (prioridad 0 a 1000)
And genera un snapshot con total_devengos, total_deducciones, neto por empleado
And el snapshot se almacena con version_id incremental
And los slots de libranzas y embargos (post-MVP) producen $0

Given ya existe un snapshot v1 de este período
When Gloria ejecuta una segunda preliquidación después de ajustar novedades
Then se genera snapshot v2
And el sistema calcula automáticamente las diferencias v1 vs v2 por empleado y concepto
```

**Criterio de rendimiento (parte del SLA total de cierre)**: La preliquidación de 10.000 empleados debe completarse en < 5 minutos. Este tiempo es uno de los componentes del **tiempo total de cierre** (preliquidación + validación + generación PILA + generación desprendibles + cierre transaccional), cuyo objetivo total es **< 15 minutos para 10.000 empleados** (incluye los criterios de US-014, US-015, US-016).

### US-012: Comparar snapshots entre preliquidaciones
**Como** P1 Gloria (Jefe nómina), **quiero** ver un reporte comparativo entre dos preliquidaciones del mismo período, **para que** pueda identificar exactamente qué cambió después de ajustar novedades.

**Acceptance Criteria:**
```gherkin
Given existen snapshots v1 y v3 del período 2026-01
When Gloria solicita el comparativo v1 vs v3
Then el sistema muestra por cada empleado que cambió:
  - concepto afectado
  - valor en v1
  - valor en v3
  - diferencia absoluta y porcentual
And los cambios se clasifican por semáforo: verde (< 5%), amarillo (5-15%), rojo (> 15%)
```

### US-013: Revisar alertas de consistencia pre-cierre
**Como** P1 Gloria (Jefe nómina), **quiero** ver las alertas de consistencia antes de cerrar el período, **para que** no cierre con errores conocidos.

**Acceptance Criteria:**
```gherkin
Given el período está en estado ABIERTO y se ha ejecutado al menos una preliquidación
When Gloria solicita las alertas de pre-cierre
Then el sistema verifica:
  - todos los empleados activos tienen novedades procesadas
  - no hay incapacidades en estado PENDIENTE_TRANSCRIPCION
  - check de embargos activos: en el MVP siempre devuelve OK (estado SLOT_RESERVADO con valor $0). Cuando M11 se implemente en Fase 4, el check validará que todos los embargos activos hayan sido procesados.
  - los valores de SS están dentro de rangos esperados
  - la variación total vs período anterior no supera el umbral configurable (15%)
And las alertas bloqueantes impiden avanzar a EN_REVISION
And las alertas informativas se muestran pero no bloquean
```

---

# Journey 3: Cierre y Aprobación del Período

## Epic J3 — Cierre definitivo, PILA y desprendibles

### US-014: Enviar período a revisión y aprobar con 2FA
**Como** P1 Gloria (Jefe nómina), **quiero** enviar el período a revisión y, tras verificar los resultados, cerrarlo definitivamente con doble confirmación, **para que** la nómina quede aprobada e inmutable.

**Acceptance Criteria:**
```gherkin
Given el período está ABIERTO y no hay alertas bloqueantes
When Gloria envía a revisión
Then el estado cambia a EN_REVISION
And se bloquea la modificación de novedades (debe reabrir para cambiar)

Given el período está EN_REVISION
When Gloria ejecuta la aprobación
Then el sistema solicita verificación TOTP (2FA)
And después de verificar TOTP, solicita una segunda confirmación explícita
And advierte: "Esta operación es irreversible. ¿Confirma el cierre del período?"
And al confirmar, el estado cambia a CERRADO
And se genera hash_nomina SHA-256 del snapshot final
And se registra en audit_log: usuario, timestamp, hash

Given un usuario sin 2FA verificado intenta aprobar
When ejecuta la aprobación
Then recibe HTTP 403 con mensaje "Operación requiere verificación de segundo factor"

Given Gloria envía la primera confirmación a las 14:00:00.000
When envía la segunda confirmación menos de 5 segundos después (14:00:04.500)
Then el sistema rechaza con HTTP 429 "Confirmación demasiado rápida — espere al menos 5 segundos"
And esto previene confirmaciones automatizadas accidentales o por scripts maliciosos

Given Gloria envía la primera confirmación a las 14:00:00.000
When envía la segunda confirmación a las 14:00:06.000 (≥ 5s después)
Then el sistema acepta la confirmación y procede al cierre
```

### US-015: Generar archivo PILA al cierre
**Como** P1 Gloria (Jefe nómina), **quiero** que al cerrar el período se genere automáticamente el archivo plano PILA con todos los IBCs y novedades, **para que** pueda cargarlo al operador de información.

**Acceptance Criteria:**
```gherkin
Given el período 2026-01 acaba de cerrarse (estado CERRADO)
When el sistema genera el archivo PILA
Then incluye todos los empleados activos con sus IBCs diferenciados:
  - IBC salud, IBC pensión, IBC ARL, IBC parafiscales
And incluye las novedades del período: IGN (ingresos), RET (retiros), ING (incapacidades), MAT (maternidad), VSP (variación salario)
And para períodos mixtos (incapacidad): IBC parafiscal/ARL excluye días incapacitados
And para aprendices SENA en etapa lectiva: no genera liquidación SS
And la planilla queda con estado GENERADA y trazabilidad de fecha y usuario

Given un empleado con salario integral de $25.000.000
When se genera el PILA
Then su IBC para todos los aportes es $17.500.000 (70% del integral)
```

**Criterio de rendimiento (parte del SLA total de cierre)**: Generación PILA para 10.000 empleados en < 2 minutos. Componente del SLA total de cierre < 15 minutos (ver US-011).

### US-016: Generar desprendibles de pago masivos
**Como** P1 Gloria (Jefe nómina), **quiero** que al cerrar el período se generen automáticamente los desprendibles de pago PDF para todos los empleados, **para que** estén disponibles en el portal.

**Acceptance Criteria:**
```gherkin
Given el período 2026-01 está CERRADO
When el sistema genera los desprendibles masivos
Then crea un PDF por empleado con:
  - todos los devengos con código, nombre y valor
  - todas las deducciones con código, nombre y valor
  - total devengos, total deducciones, neto a pagar
  - banco y últimos 4 dígitos de la cuenta
And los desprendibles quedan disponibles en el portal del empleado
```

### US-017: Crear nómina de ajuste post-cierre
**Como** P1 Gloria (Jefe nómina), **quiero** crear una nómina de ajuste cuando se detecta un error después del cierre, **para que** la corrección se procese en el período siguiente sin modificar el período cerrado.

**Acceptance Criteria:**
```gherkin
Given el período 2026-01 está CERRADO y se detecta una incapacidad no registrada
When Gloria crea una nómina de ajuste
Then el sistema crea una nómina de ajuste asociada al período 2026-01
And la procesa dentro del período 2026-02 (el período siguiente)
And la nómina de ajuste tiene referencia explícita al período que corrige
And el período 2026-01 original NO se modifica
And se genera novedad PILA de corrección (planilla N)
```

---

# Journey 4: Gestión de Sustitución Pensional

## Epic J4 — Nómina de pensionados y sustitución

### US-018: Registrar beneficiarios de sustitución pensional
**Como** P2 Carlos (Auxiliar), **quiero** registrar los beneficiarios de sustitución pensional de un pensionado fallecido con sus cuotas porcentuales, **para que** la mesada se distribuya correctamente.

**Acceptance Criteria:**
```gherkin
Given pensionado CC 12.345.678 fallecido, mesada = $5.000.000
When Carlos registra beneficiarios: cónyuge 50%, hijo menor 50%
Then el sistema valida que la suma de cuotas = 100%
And genera desprendible individual por beneficiario
And calcula retención en la fuente sobre la cuota individual de cada uno

Given un beneficiario (hijo) cumple la mayoría de edad
When Carlos registra la extinción del derecho
Then el sistema aplica acrecimiento automático: cuota del hijo (50%) se transfiere al cónyuge
And la cónyuge pasa a recibir 100% de la mesada
```

### US-019: Gestionar cuota en suspenso por controversia judicial
**Como** P1 Gloria (Jefe nómina), **quiero** suspender la cuota de un beneficiario cuando hay controversia judicial, **para que** el valor se provisione contablemente hasta el fallo.

**Acceptance Criteria:**
```gherkin
Given beneficiario en estado ACTIVO con cuota de 50%
When Gloria registra la controversia judicial (número de proceso, juzgado)
Then el beneficiario pasa a estado EN_SUSPENSO
And el 50% se calcula y provisiona pero no se paga
And el invariante se mantiene: cuota activa (50%) + cuota en suspenso (50%) = 100%
```

---

# Journey 5: Liquidación Definitiva por Retiro

## Epic J5 — Retiro de empleado y liquidación

### US-020: Iniciar liquidación definitiva por retiro
**Como** P1 Gloria (Jefe nómina), **quiero** iniciar la liquidación definitiva de un empleado que se retira, **para que** el sistema calcule todos los conceptos legales a los que tiene derecho.

**Acceptance Criteria:**
```gherkin
Given empleado CC 72.345.678, salario $4.500.000 (> 2 SMLMV → SIN auxilio de transporte), 2 años y 6 meses de servicio, retiro el 15 de marzo
When Gloria inicia la liquidación definitiva
Then el sistema calcula:
  - Salario: ($4.500.000/30) × 15 días = $2.250.000
  - Cesantías: $4.500.000 × 75/360 = $937.500 (sin aux. transporte porque salario > 2 SMLMV)
  - Intereses cesantías: $937.500 × 75 × 0.12 / 360 = $23.438 (ceiling)
  - Prima servicios proporcional: promedio_semestre × 75/360
  - Vacaciones proporcionales: ($4.500.000 × días_pendientes) / 720
And descuenta SS sobre salario de los 15 días trabajados
And NO descuenta libranzas sobre prestaciones (Ley 1527/2012)
And el XML DIAN se genera y queda pendiente de transmisión por M14 (Fase 5 post-MVP)
And genera novedad PILA de retiro (RET)

Given empleado con salario $1.500.000 (< 2 SMLMV → CON auxilio de transporte), 360 días trabajados
When se calculan las cesantías
Then la base de cesantías incluye el auxilio de transporte: ($1.500.000 + $249.095) × 360/360 = $1.749.095
And este es el ÚNICO caso en que el auxilio de transporte entra en la base de cesantías

Given el empleado tiene saldo negativo de vacaciones (-5 días por anticipadas)
When se calcula la liquidación
Then descuenta 5 × ($4.500.000/30) = $750.000 de las prestaciones
```

### US-021: Aprobar liquidación con control de plazos legales
**Como** P1 Gloria (Jefe nómina), **quiero** aprobar la liquidación definitiva con 2FA, **para que** se generen los documentos y se controle el plazo legal de pago.

**Acceptance Criteria:**
```gherkin
Given la liquidación está CALCULADA y Gloria la ha revisado
When Gloria aprueba con verificación 2FA
Then la liquidación pasa a APROBADA
And se generan: PDF de liquidación, XML DIAN local, novedad PILA retiro
And el sistema inicia el conteo de 15 días hábiles para pago (sector público)
And a los 12 días hábiles sin pago genera alerta de proximidad de sanción

Given la liquidación lleva 18 días hábiles sin pago (3 días de mora)
When se consulta el estado
Then el sistema calcula sanción = 3 × ($4.500.000/30) = $450.000
And muestra la sanción acumulada en el dashboard
```

---

# Journey 6: Consulta y Autogestión

## Epic J6 — Dashboard operativo y portal del empleado

### US-022: Dashboard de cierre mensual con checklist de 10 pasos
**Como** P1 Gloria (Jefe nómina), **quiero** ver en un dashboard el estado de los 10 pasos del proceso de cierre mensual, **para que** sepa de un vistazo en qué paso está y qué falta.

**Acceptance Criteria:**
```gherkin
Given el período 2026-01 está activo
When Gloria accede al dashboard
Then ve los 10 pasos con indicador visual:
  - Gris = pendiente, Amarillo = en progreso, Verde = completado, Rojo = con error
And cada paso tiene un botón de acción directo (no requiere navegar a otro módulo)
And ve resumen: total empleados, total devengos, total neto, variación vs período anterior
```

### US-023: Consultar desprendible desde portal de empleado
**Como** P6 Ana Lucía (Empleada), **quiero** acceder al portal y descargar mi desprendible de pago de cualquier período, **para que** no tenga que pedírselo al área de nómina.

**Acceptance Criteria:**
```gherkin
Given Ana Lucía está autenticada en el portal de empleado
When navega a "Mis desprendibles"
Then ve la lista de períodos disponibles (solo períodos CERRADOS)
And puede descargar el PDF de cualquier período
And solo ve sus propios datos (nunca los de otro empleado)
And puede consultar su saldo actual de vacaciones en días hábiles
```

### US-024: Reabrir período con doble autorización excepcional
**Como** P1 Gloria (Jefe nómina), **quiero** reabrir un período cerrado en casos excepcionales con autorización del administrador, **para que** se pueda corregir sin crear nómina de ajuste cuando el error es grave.

**Acceptance Criteria:**
```gherkin
Given el período 2026-01 está CERRADO
When Gloria solicita reapertura
Then el sistema requiere autorización simultánea de jefe de nómina Y administrador
And requiere justificación obligatoria en texto libre
And al autorizar, el período vuelve a EN_REVISION (no a ABIERTO)
And todo queda registrado en audit_log: usuarios, justificación, timestamp
```

---

# Journey 7: Auditoría y Trazabilidad

## Epic J7 — Verificación post-cierre

### US-025: Consultar log de auditoría inmutable
**Como** P4 Diana (Auditora), **quiero** consultar el log de auditoría de cualquier operación de nómina filtrando por período, usuario, módulo y tipo de acción, **para que** pueda verificar la trazabilidad de cada cambio.

**Acceptance Criteria:**
```gherkin
Given Diana tiene rol de auditora
When consulta el audit_log del período 2026-01
Then ve todos los registros con: tabla, registro_id, acción, usuario, timestamp, valores_antes, valores_despues
And puede filtrar por: módulo, usuario, fecha, tipo de acción (INSERT/UPDATE/DELETE/CONFIRM)
And los registros son inmutables — no puede modificarlos ni eliminarlos
And los registros están particionados por mes para rendimiento
```

### US-026: Verificar aislamiento multi-tenant en auditoría
**Como** P4 Diana (Auditora), **quiero** verificar que no existen accesos cross-tenant en los logs, **para que** pueda certificar el cumplimiento del aislamiento de datos.

**Acceptance Criteria:**
```gherkin
Given Diana consulta el KPI rls_violation_attempts del último mes
When el valor es 0
Then confirma que no hubo intentos de acceso cross-tenant
And puede generar certificado de cumplimiento de aislamiento

Given el valor es > 0
When Diana investiga los registros
Then ve: timestamp, usuario, tenant_id solicitado, tenant_id real, endpoint, resultado (bloqueado)
```

---

# Journey 8: Parametrización Operativa Continua

## Epic J8 — Operaciones de mantenimiento del administrador

### US-027: Actualizar parámetros normativos sin cambio de código
**Como** P3 Fernando (Admin), **quiero** actualizar un parámetro normativo (SMLMV, UVT, tarifas SS) en menos de 48 horas después de la publicación oficial, **para que** la nómina del siguiente período use los valores correctos.

**Acceptance Criteria:**
```gherkin
Given se publica un nuevo decreto con SMLMV = $1.850.000 para 2027
When Fernando registra el nuevo parámetro con vigencia 2027-01-01
Then el valor queda disponible sin despliegue de código
And el parámetro anterior conserva su historial con vigencia_hasta = 2026-12-31
And cualquier liquidación futura de 2027 usa automáticamente el nuevo valor
And Fernando puede validar el cambio en el staging efímero (definido en requirements.md §4 — ECS task bajo demanda) antes de aplicar a producción
```

### US-028: Gestionar historia laboral discontinua
**Como** P2 Carlos (Auxiliar), **quiero** que el sistema compute correctamente el tiempo de servicio con los 4 modos de cómputo, **para que** las prestaciones que dependen de antigüedad sean precisas.

**Acceptance Criteria:**
```gherkin
Given empleado con 2 vinculaciones: 2018-2020 (retirado) y 2022-presente
When el sistema calcula tiempo para quinquenios (modo acumulado con tolerancia 30 días)
Then la brecha 2020-2022 (> 30 días) rompe la cadena
And el tiempo es solo desde 2022 (4 años)

Given el mismo empleado
When el sistema calcula tiempo para pensión Ley 33/1985 (modo acumulado sector público total)
Then suma ambas vinculaciones: 2 + 4 = 6 años
```

---

# Journey 9: Monitoreo de Plataforma (Super-Admin I&T)

## Epic J9 — Operación de la plataforma SaaS

### US-029: Monitorear salud agregada de la plataforma
**Como** P7 Super-Admin I&T, **quiero** consultar las métricas agregadas de todos los tenants y el estado de los KPIs operativos definidos en requirements.md §12, **para que** pueda detectar problemas de plataforma sin acceder a datos individuales de empleados.

**Acceptance Criteria:**
```gherkin
Given Super-Admin I&T está autenticado con rol super-admin
When consulta el dashboard de operación de la plataforma
Then ve métricas agregadas:
  - Número total de tenants activos
  - Número de períodos en cierre por estado (ABIERTO, EN_REVISION, CERRADO)
  - latencia_api_p95 global y por tenant
  - tasa_error_api global
  - tamano_cola_celery actual
  - rls_violation_attempts del último día (debe ser 0)
  - audit_log_gap (diferencia entre último evento y último archivado en S3)
And NUNCA ve datos individuales de empleados, salarios, ni valores de nómina
And cualquier intento de consulta a datos individuales requiere autorización expresa del cliente registrada en audit_log

Given una alerta crítica se dispara (ej. rls_violation_attempts > 0)
When Super-Admin I&T recibe la notificación por PagerDuty
Then puede ver el contexto técnico (timestamp, endpoint, tenant_id solicitado, tenant_id real)
And la investigación completa requiere autorización del tenant afectado para ver detalles operativos
```

---

# Resumen de Stories

| Journey | Epic | Stories | Persona primaria |
|---|---|---|---|
| J0 Configuración | Fundamentos | US-001 a US-006 (6) | P3 Fernando (Admin) |
| J1 Novedades | Preparación período | US-007 a US-010 (4) | P2 Carlos (Auxiliar) |
| J2 Preliquidación | Motor cálculo | US-011 a US-013 (3) | P1 Gloria (Jefe nómina) |
| J3 Cierre | Cierre definitivo | US-014 a US-017 (4) | P1 Gloria (Jefe nómina) |
| J4 Pensionados | Sustitución pensional | US-018 a US-019 (2) | P2 Carlos / P1 Gloria |
| J5 Liquidación | Retiro y liquidación | US-020 a US-021 (2) | P1 Gloria (Jefe nómina) |
| J6 Consulta | Dashboard y portal | US-022 a US-024 (3) | P1 Gloria / P6 Ana Lucía |
| J7 Auditoría | Trazabilidad | US-025 a US-026 (2) | P4 Diana (Auditora) |
| J8 Mantenimiento | Parametrización | US-027 a US-028 (2) | P3 Fernando / P2 Carlos |
| J9 Monitoreo plataforma | Operación SaaS | US-029 (1) | P7 Super-Admin I&T |
| **Total** | **9 Epics** | **29 Stories** | |

## Mapeo Stories → Módulos MVP

| Módulo | Stories |
|---|---|
| M24 | US-001, US-026 |
| M01 | US-003, US-005, US-010, US-028 |
| M02 | US-002, US-004, US-011, US-027 |
| M04 | US-005, US-028 |
| M03 | US-010 |
| M05 | US-006, US-018 |
| M17 | US-011, US-012, US-013, US-014, US-017, US-024 |
| M13 | US-015 |
| M07 | US-018, US-019 |
| M08 | US-008 |
| M09 | US-007, US-009 |
| M12 | US-020, US-021 |
| M22 | US-016, US-022, US-023 |
| Audit | US-025, US-026 |
| M24 + Observabilidad | US-029 |

---

# Journey 10: Convenios y Centros de Costo

## Epic J10 — Gestión de convenios y distribución de costos

### US-030: Registrar convenios con descuento en nómina
**Como** P3 Fernando (Admin), **quiero** registrar convenios entre la entidad y terceros (cooperativas, fondos de empleados, aseguradoras), **para que** los descuentos se apliquen automáticamente en la preliquidación respetando la prelación legal.

**Acceptance Criteria:**
```gherkin
Given el admin está en la empresa "Alcaldía de Barranquilla"
When registra un convenio con Cooperativa Financiera del Norte, tipo COOPERATIVA, periodicidad mensual, tope máximo por empleado $500.000
Then el convenio queda activo con vigencia desde la fecha de registro
And el slot de descuento se ubica entre Cooperativas y Ordinarios en la prelación legal

Given el convenio "Cooperativa Financiera del Norte" está activo
When Carlos afilia al empleado CC 72.345.678 con descuento fijo de $150.000/mes
Then el descuento aparece automáticamente en la siguiente preliquidación
And el total de descuentos por convenios del empleado no supera el tope de protección SMLMV

Given el período 2026-01 se cierra
When Gloria genera el reporte de descuentos por convenio
Then el reporte muestra: nombre convenio, NIT tercero, empleados afiliados, valor total descontado, detalle por empleado
And el reporte sirve para conciliación con el tercero beneficiario
```

### US-031: Configurar centros de costo con asignación porcentual
**Como** P3 Fernando (Admin), **quiero** crear centros de costo y asignar empleados con distribución porcentual, **para que** la liquidación genere el detalle de costo por centro para contabilidad.

**Acceptance Criteria:**
```gherkin
Given el admin crea centros de costo: "Secretaría de Educación" (código 100), "Secretaría de Salud" (código 200)
When asigna al empleado CC 72.345.678: 60% Educación, 40% Salud
Then la suma de porcentajes = 100% (validación estricta)
And la liquidación distribuye todos los conceptos proporcionalmente: devengos, aportes patronales, provisiones

Given el admin intenta asignar al empleado: 60% Educación, 30% Salud
When guarda la distribución
Then el sistema rechaza con error "La suma de porcentajes debe ser exactamente 100% (actual: 90%)"

Given el período se cierra exitosamente
When Gloria genera el reporte contable por centro de costo
Then cada concepto liquidado aparece distribuido según los porcentajes asignados
And la API contable genérica incluye el campo centro_costo en cada línea del detalle
```

---

# Journey 11: Novedades Integradas con Pre-nómina

## Epic J11 — Registro de suspensiones, horas extras y novedades operativas

### US-032: Registrar suspensiones que descuentan días del período
**Como** P2 Carlos (Auxiliar), **quiero** registrar suspensiones disciplinarias y licencias no remuneradas como novedades del período, **para que** el motor descuente proporcionalmente salario, auxilio de transporte y base de prestaciones.

**Acceptance Criteria:**
```gherkin
Given el empleado CC 72.345.678 tiene salario $3.000.000 y aux. transporte $249.095
When Carlos registra suspensión disciplinaria de 5 días en el período 2026-03
Then el motor calcula: salario = $3.000.000 × 25/30 = $2.500.000
And aux. transporte = $249.095 × 25/30 = $207.579 (ceiling)
And la base de prestaciones del período refleja solo 25 días
And la novedad queda con trazabilidad: usuario registrador, fecha, acto administrativo

Given el empleado tiene licencia no remunerada de 10 días
When Carlos registra la novedad
Then se descuentan 10 días calendario del período
And el IBC de SS se calcula sobre los 20 días efectivamente trabajados
And la novedad genera evento para ajustar la PILA del período
```

### US-033: Registrar horas extras con liquidación automática por recargo
**Como** P2 Carlos (Auxiliar), **quiero** registrar horas extras por tipo (diurna, nocturna, dominical, festivo) como novedad del período, **para que** el motor las liquide con los recargos legales vigentes.

**Acceptance Criteria:**
```gherkin
Given el empleado CC 72.345.678 tiene AB = $3.000.000
When Carlos registra 10 horas extras diurnas (HED) en el período 2026-01
Then el motor calcula: valor hora = $3.000.000/240 = $12.500
And HED = $12.500 × 1.25 × 10 = $156.250
And el concepto aparece en el detalle normalizado (una fila, RF-38)

Given Carlos registra 5 horas extras nocturnas dominicales (HEDN) para el mismo empleado
When el motor evalúa los conceptos en orden topológico
Then calcula: HEDN = $12.500 × 2.50 × 5 = $156.250
And los recargos aplicados son parametrizables (actualizables sin cambio de código)

Given Carlos registra novedades de horas extras para un empleado con salario integral
When el motor evalúa la fórmula
Then no liquida horas extras (empleados con salario integral no generan horas extras)
And el sistema muestra alerta informativa: "Empleado con salario integral — horas extras no aplican"
```

---

# Journey 12: Migración Histórica con Agente IA

## Epic J12 — Carga de datos históricos desde sistemas anteriores

### US-034: Migrar datos históricos con asistencia de agente IA
**Como** P3 Fernando (Admin), **quiero** cargar datos históricos de nómina desde archivos del sistema anterior, **para que** el sistema tenga el historial completo de los empleados sin digitación manual.

**Acceptance Criteria:**
```gherkin
Given Fernando sube un archivo Excel con 500 registros de nómina histórica (12 meses × ~42 empleados)
When el agente IA analiza el archivo
Then propone un mapeo de columnas: "Columna A (CEDULA) → vinculacion.persona.cedula", "Columna D (BASICO) → conceptos_migrados.salario_base", etc.
And Fernando revisa el mapeo propuesto y puede aceptar, modificar o rechazar cada asignación
And la carga NO se ejecuta hasta que Fernando confirme explícitamente el mapeo

Given Fernando confirma el mapeo y ejecuta la carga
When el agente procesa los 500 registros
Then valida: cuadre total_devengos - total_deducciones = neto por cada registro
And detecta 3 registros duplicados (mismo período + vinculación) y los reporta como excepciones
And carga exitosamente 497 registros en tabla historico_migrado con inmutable=true y origen='EXCEL'
And genera reporte de migración: 497 exitosos, 3 errores, 0 advertencias

Given el archivo tiene columnas que el agente no puede mapear automáticamente
When el agente presenta el mapeo parcial
Then las columnas sin mapeo quedan marcadas como "REQUIERE REVISIÓN MANUAL"
And Fernando puede asignarlas manualmente o descartarlas
And el LLM utilizado es el configurado via LLMClient (BedrockLLMClient en producción)
```

---

# Journey 13: Nómina Electrónica DIAN

## Epic J13 — Generación y transmisión de documentos electrónicos DIAN

### US-035: Generar nómina electrónica DIAN al cierre del período
**Como** P1 Gloria (Jefe nómina), **quiero** que al cerrar el período se genere automáticamente el XML de nómina electrónica según la Resolución 000013/2021 de la DIAN, **para que** cumpla con la obligación de transmisión.

**Acceptance Criteria:**
```gherkin
Given el período 2026-01 se cierra exitosamente
When el sistema genera la nómina electrónica
Then crea un XML UBL 2.1 por empleado con:
  - CUNE (Código Único de Nómina Electrónica) calculado según algoritmo DIAN
  - Devengos detallados: salario, horas extras por tipo, auxilios, bonificaciones, primas, vacaciones
  - Deducciones detalladas: salud, pensión, FSP, sindicato, retención en la fuente, embargos, libranzas, otros
  - Totales cuadrados: total_devengos - total_deducciones = total_a_pagar
And el XML se valida localmente contra el XSD oficial de la DIAN antes de firmar
And se firma digitalmente con el certificado del empleador
And el documento queda en estado GENERADO_LOCAL

Given el XML tiene un error de validación contra el XSD
When el sistema intenta generar el documento
Then rechaza la generación con error detallado: campo, valor, regla violada
And el documento NO se firma hasta que la validación sea exitosa

Given se detecta un error en la nómina del empleado CC 72.345.678 del período 2026-01
When Gloria genera una nota de ajuste tipo "Reemplazar"
Then el nuevo XML referencia el CUNE del documento original
And el tipo de nota es "2" (reemplazar) o "1" (eliminar) según el caso
And se genera un nuevo CUNE para la nota de ajuste
```

---

# Journey 14: Prestaciones Sociales (Prima y Cesantías)

## Epic J14 — Liquidación de prima semestral y cesantías anuales

### US-036: Liquidar prima semestral automáticamente en junio y diciembre
**Como** P1 Gloria (Jefe nómina), **quiero** que el sistema liquide automáticamente la prima de servicios en los períodos de junio y diciembre, **para que** se calcule correctamente según la antigüedad y el promedio del semestre.

**Acceptance Criteria:**
```gherkin
Given el empleado CC 72.345.678 trabajó el semestre completo (enero-junio 2026), salario $3.000.000, aux. transporte $249.095
When el sistema liquida la prima de junio
Then calcula: prima = ($3.000.000 + $249.095) × 180/360 = $1.624.548 (ceiling)
And el concepto aparece como devengo en el período de junio
And se genera el detalle normalizado (RF-38)

Given un empleado ingresó el 15 de marzo 2026
When el sistema liquida la prima de junio
Then calcula proporcionalmente: días trabajados en el semestre = 108 días (15 mar - 30 jun)
And prima = ($3.000.000 + $249.095) × 108/360 = $974.729 (ceiling)

Given una entidad pública liquida en diciembre
When el sistema calcula las prestaciones
Then genera prima de servicios (15 días) + prima de navidad (30 días)
And ambos conceptos se liquidan por separado con su propia fórmula
```

### US-037: Liquidar cesantías anuales e intereses con consignación a fondo
**Como** P1 Gloria (Jefe nómina), **quiero** que el sistema liquide cesantías anuales con corte al 31 de diciembre y calcule los intereses, **para que** se consignen al fondo antes del 14 de febrero.

**Acceptance Criteria:**
```gherkin
Given el empleado CC 72.345.678 trabajó el año completo, salario $3.000.000, aux. transporte $249.095
When el sistema liquida cesantías al 31 de diciembre
Then calcula: cesantías = ($3.000.000 + $249.095) × 360/360 = $3.249.095
And intereses = $3.249.095 × 360 × 12% / 360 = $389.891 (ceiling)
And los intereses se pagan directamente al empleado (en el período de enero)
And las cesantías se consignan al fondo del empleado

Given el sistema genera el reporte de consignación a fondos
When Gloria lo descarga
Then el reporte incluye: NIT fondo, nombre fondo, cédula empleado, valor cesantías, valor intereses
And el formato es compatible con los archivos planos requeridos por los fondos

Given un empleado de sector público con régimen retroactivo (vinculación anterior a 1996)
When el sistema calcula cesantías
Then aplica régimen retroactivo (acumulación total, sin consignación anual a fondo)
And muestra alerta: "Empleado con régimen retroactivo de cesantías — no se consigna a fondo"
```

---

# Journey 15: Dashboard Ejecutivo

## Epic J15 — KPIs y monitoreo en tiempo real

### US-038: Consultar dashboard ejecutivo con KPIs en tiempo real
**Como** P5 Directivo, **quiero** acceder a un dashboard con indicadores clave de la nómina de mi área, **para que** pueda tomar decisiones informadas sobre el costo laboral.

**Acceptance Criteria:**
```gherkin
Given el directivo está autenticado y tiene asignado el centro de costo "Secretaría de Educación"
When accede al dashboard ejecutivo
Then ve:
  - Costo total nómina del período actual y variación vs período anterior (%)
  - Distribución por centro de costo (gráfico de torta)
  - Top 10 conceptos por valor (gráfico de barras)
  - Estado de cierre del período (barra de progreso: 7/10 pasos completados)
  - Provisiones acumuladas: vacaciones, cesantías, primas (tabla)
  - Alertas activas agrupadas por severidad (rojo/amarillo/verde)
And puede filtrar por tipo de nómina y período
And puede exportar a PDF y Excel

Given el período está en proceso de cierre
When Gloria ejecuta una preliquidación
Then el dashboard del directivo se actualiza en tiempo real via WebSocket
And la variación mensual se recalcula automáticamente
```

---

# Journey 16: Detalle de Liquidación Normalizado

## Epic J16 — Formato estándar de liquidación por concepto

### US-039: Generar detalle de liquidación normalizado por concepto
**Como** P4 Diana (Auditora), **quiero** que cada liquidación tenga un detalle normalizado con una fila por concepto, **para que** pueda auditar concepto por concepto sin ambigüedad.

**Acceptance Criteria:**
```gherkin
Given el período 2026-01 se preliquidó para el empleado CC 72.345.678
When Diana consulta el detalle de liquidación
Then ve una tabla con una fila por concepto:
  | Código | Nombre | Tipo | Base cálculo | Cantidad | Valor calculado | Valor redondeado | Fórmula |
  | SAL001 | Salario básico | Devengo | $3.000.000 | 30 días | $3.000.000 | $3.000.000 | AB × dias/30 |
  | HED001 | Hora extra diurna | Devengo | $12.500 | 10 horas | $156.250 | $156.250 | (AB/240) × 1.25 × horas |
  | SAL004 | Aporte salud empleado | Deducción | $3.000.000 | 4% | $120.000 | $120.000 | IBC × 0.04 |
And el mismo formato alimenta: desprendible PDF, XML DIAN, reporte contable, API contable
And las comparaciones entre snapshots usan este formato para mostrar diferencias por concepto
```

---

# Journey 17: Motor de Conceptos DSL y Asistente de Fórmulas

## Epic J17 — DSL avanzado y herramientas de parametrización

### US-040: Definir conceptos con DSL de comparaciones y condicionales
**Como** P3 Fernando (Admin), **quiero** definir fórmulas de conceptos usando un DSL con operadores de comparación y condicionales, **para que** pueda parametrizar reglas complejas sin cambio de código.

**Acceptance Criteria:**
```gherkin
Given Fernando define el concepto "Bono de productividad" con fórmula DSL:
  "IF salario_base > 4 * SMLMV THEN salario_base * 0.05 ELSE salario_base * 0.10"
When el motor valida la fórmula
Then verifica: variables salario_base y SMLMV existen, operadores válidos, tipos compatibles
And no detecta referencia circular ni división por cero potencial
And asigna prioridad según las dependencias (después de salario_base y antes de conceptos que dependan de este bono)

Given Fernando escribe una fórmula con error: "IF salario_base >> 4 * SMLMV"
When el motor valida en tiempo real
Then muestra error de sintaxis: "Operador '>>' no reconocido en posición 20. ¿Quiso decir '>'?"
And no permite guardar la fórmula hasta corregir el error

Given Fernando define: "PROPORCIONAL(salario_base, dias_trabajados, 30)"
When el motor evalúa para un empleado con 25 días trabajados y salario $3.000.000
Then calcula: $3.000.000 × 25/30 = $2.500.000
And la función PROPORCIONAL está disponible como función nativa del DSL
```

### US-041: Usar asistente de fórmulas con variables disponibles
**Como** P3 Fernando (Admin), **quiero** tener un asistente que me muestre las variables disponibles y valide mi fórmula mientras la escribo, **para que** pueda parametrizar conceptos sin memorizar nombres de variables.

**Acceptance Criteria:**
```gherkin
Given Fernando está editando la fórmula de un concepto
When escribe "sal" en el campo de fórmula
Then el autocompletado sugiere: salario_base, salario_integral, salario_efectivo
And cada sugerencia muestra: tipo (Decimal), descripción ("Asignación básica del cargo"), módulo (M01)

Given Fernando tiene una fórmula completa: "salario_base * dias_trabajados / 30"
When solicita vista previa
Then el sistema evalúa con un empleado de ejemplo seleccionable
And muestra: "Con empleado CC 72.345.678 (AB $3.000.000, 30 días): resultado = $3.000.000"
And si cambia el empleado de ejemplo, el resultado se recalcula en tiempo real

Given Fernando consulta el historial de fórmulas del concepto "Prima de servicios"
When accede al historial
Then ve las versiones anteriores con fecha de vigencia, autor y fórmula completa
And puede copiar una fórmula anterior como base para la nueva versión
```

---

# Journey 18: Retención en la Fuente y Aportes

## Epic J18 — Cálculo automático de retención, FSP y ARL

### US-042: Calcular retención en la fuente automática (Procedimiento 1)
**Como** P1 Gloria (Jefe nómina), **quiero** que el motor calcule automáticamente la retención en la fuente según el Procedimiento 1 del Art. 383 ET, **para que** el descuento sea correcto y auditable.

**Acceptance Criteria:**
```gherkin
Given el empleado CC 72.345.678 tiene ingreso laboral bruto de $8.000.000 en el período
And aportes obligatorios SS empleado = $640.000 (salud 4% + pensión 4%)
And no tiene aportes voluntarios ni AFC
When el motor calcula la retención
Then determina: ingreso gravado = $8.000.000 - $640.000 = $7.360.000
And aplica renta exenta 25% = $1.840.000 (verifica no supere 240 UVT)
And base gravable = $7.360.000 - $1.840.000 = $5.520.000
And convierte a UVT: $5.520.000 / $52.374 = 105.39 UVT
And aplica tabla Art. 383: rango correspondiente con tarifa marginal
And convierte resultado a pesos y redondea ROUND_CEILING
And el concepto aparece como deducción en el detalle normalizado

Given el empleado tiene dependientes registrados y declarados
When el motor calcula la retención
Then aplica deducción por dependientes: 10% del ingreso bruto hasta máximo 32 UVT/mes ($1.675.968)
And reduce la base gravable antes de aplicar la tabla
```

### US-043: Calcular FSP escalonado desde tabla parametrizable
**Como** P1 Gloria (Jefe nómina), **quiero** que el motor calcule el Fondo de Solidaridad Pensional según la tabla escalonada vigente, **para que** los empleados con salarios altos aporten correctamente.

**Acceptance Criteria:**
```gherkin
Given el empleado CC 72.345.678 tiene IBC pensión = $12.000.000 (entre 4 y 16 SMLMV)
When el motor calcula el FSP
Then aplica: 1% solidaridad = $120.000
And no aplica aporte adicional de subsistencia (solo desde 16 SMLMV)
And total FSP = $120.000

Given el empleado tiene IBC pensión = $35.000.000 (equivale a ~20 SMLMV)
When el motor calcula el FSP
Then aplica: 1% solidaridad = $350.000
And aplica 2% subsistencia (rango >20 SMLMV) = $700.000
And total FSP = $1.050.000
And la tabla de rangos es parametrizable por vigencia (RF-41)
```

### US-044: Calcular ARL por clase de riesgo del cargo
**Como** P1 Gloria (Jefe nómina), **quiero** que el motor calcule el aporte a ARL según la clase de riesgo del cargo de cada empleado, **para que** el costo patronal sea correcto.

**Acceptance Criteria:**
```gherkin
Given el empleado CC 72.345.678 tiene cargo "Profesional Universitario" clase riesgo I (0.522%)
And IBC = $4.500.000
When el motor calcula el aporte ARL
Then calcula: ARL = $4.500.000 × 0.522% = $23.490
And el aporte es 100% a cargo del empleador (no aparece como deducción del empleado)
And el valor se incluye en la planilla PILA

Given un empleado tiene cargo clase riesgo V (6.960%) y está encargado en un cargo clase riesgo I
When el motor calcula el aporte ARL
Then usa la clase de riesgo del cargo encargado (clase I = 0.522%)
And no usa la clase del cargo titular (clase V)

Given la ARL notifica cambio de tarifa para la empresa (siniestralidad alta)
When Fernando actualiza la tabla de tarifas con la nueva vigencia
Then las liquidaciones futuras usan la tarifa actualizada
And las liquidaciones de períodos anteriores conservan la tarifa que tenían (inmutabilidad)
```

---

# Journey 19: Autorización de Nómina

## Epic J19 — Flujo de autorización del ordenador del gasto

### US-045: Autorizar nómina antes del cierre definitivo
**Como** P8 Autorizador (Ordenador del gasto), **quiero** revisar y autorizar la nómina después de la revisión del jefe de nómina y antes del cierre definitivo, **para que** valide que el gasto está dentro del presupuesto.

**Acceptance Criteria:**
```gherkin
Given el período 2026-01 está en estado EN_REVISION (aprobado por Gloria)
When el Autorizador accede al período
Then ve el resumen ejecutivo: total devengos, total deducciones, neto, variación vs período anterior
And ve comparativo presupuestal: presupuesto asignado vs ejecutado vs proyectado
And puede aprobar (transición a AUTORIZADA) o devolver con observaciones (regresa a EN_REVISION)

Given el Autorizador aprueba el período
When confirma con verificación 2FA
Then el estado cambia a AUTORIZADA
And se bloquean modificaciones (solo avanzar a CERRADO o devolver a EN_REVISION)
And Gloria puede proceder al cierre definitivo con 2FA

Given la empresa no requiere paso de autorización (configuración de empresa)
When Gloria envía a revisión y aprueba
Then el flujo es directo: EN_REVISION → CERRADO (sin paso AUTORIZADA)
And la configuración es parametrizable por empresa por Fernando (Admin)
```

---

# Journey 20: Retroactivos

## Epic J20 — Gestión de pagos retroactivos por incrementos y correcciones

### US-046: Liquidar retroactivos por incremento salarial
**Como** P1 Gloria (Jefe nómina), **quiero** liquidar retroactivos cuando se aprueba un incremento salarial que aplica a períodos ya cerrados, **para que** los empleados reciban la diferencia correctamente.

**Acceptance Criteria:**
```gherkin
Given el decreto de incremento salarial 2026 se publica en marzo con vigencia retroactiva desde enero
And el empleado CC 72.345.678 tenía AB = $4.500.000 y la nueva AB = $4.927.500
When Gloria registra el retroactivo referenciando el decreto y los períodos enero-febrero
Then el sistema recalcula cada período de origen:
  - Enero: nuevo salario $4.927.500 - pagado $4.500.000 = diferencia $427.500
  - Febrero: nueva salario $4.927.500 - pagado $4.500.000 = diferencia $427.500
And acumula: total retroactivo = $855.000 como devengo en el período de marzo
And recalcula diferencias de SS, retención en la fuente y FSP sobre los nuevos valores
And genera detalle mes a mes, concepto por concepto con diferencias

Given el retroactivo genera diferencias en aportes SS
When el sistema calcula el impacto
Then genera notas de ajuste PILA para los períodos de enero y febrero
And genera notas de ajuste de nómina electrónica DIAN referenciando los CUNE originales
And cada retroactivo tiene trazabilidad: acto administrativo, períodos afectados, usuario, aprobación
```

---

# Resumen de Stories Ampliadas (US-030 a US-046)

| Journey | Epic | Stories | Persona primaria |
|---|---|---|---|
| J10 Convenios y Costos | Convenios y centros de costo | US-030 a US-031 (2) | P3 Fernando (Admin) |
| J11 Novedades | Suspensiones y horas extras | US-032 a US-033 (2) | P2 Carlos (Auxiliar) |
| J12 Migración | Migración con IA | US-034 (1) | P3 Fernando (Admin) |
| J13 DIAN | Nómina electrónica | US-035 (1) | P1 Gloria (Jefe nómina) |
| J14 Prestaciones | Prima y cesantías | US-036 a US-037 (2) | P1 Gloria (Jefe nómina) |
| J15 Dashboard | KPIs ejecutivos | US-038 (1) | P5 Directivo |
| J16 Detalle | Liquidación normalizada | US-039 (1) | P4 Diana (Auditora) |
| J17 DSL | Motor conceptos y asistente | US-040 a US-041 (2) | P3 Fernando (Admin) |
| J18 Retención/Aportes | Retención, FSP, ARL | US-042 a US-044 (3) | P1 Gloria (Jefe nómina) |
| J19 Autorización | Flujo autorización | US-045 (1) | P8 Autorizador |
| J20 Retroactivos | Pagos retroactivos | US-046 (1) | P1 Gloria (Jefe nómina) |
| **Total ampliación** | **11 Epics** | **17 Stories** | |

## Mapeo Stories Ampliadas → Requisitos RF-30 a RF-45

| RF | Stories |
|---|---|
| RF-30 Convenios | US-030 |
| RF-31 Centros de costo | US-031 |
| RF-32 Novedades integradas | US-032, US-033 |
| RF-33 Migración IA | US-034 |
| RF-34 Nómina electrónica DIAN | US-035 |
| RF-35 Prima semestral | US-036 |
| RF-36 Cesantías anuales | US-037 |
| RF-37 Dashboard ejecutivo | US-038 |
| RF-38 Detalle normalizado | US-039 |
| RF-39 DSL conceptos | US-040 |
| RF-40 Retención fuente | US-042 |
| RF-41 FSP escalonado | US-043 |
| RF-42 Tarifas ARL | US-044 |
| RF-43 Autorización nómina | US-045 |
| RF-44 Retroactivos | US-046 |
| RF-45 Asistente fórmulas | US-041 |
