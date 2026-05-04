# Sistema de Liquidación de Nómina Colombia
**PRD versión 8.0 — Informática y Tributos S.A.S. — Barranquilla, Colombia**
*Abril 2026 — Documento confidencial — Uso interno*

---


---


# 1. Propósito y Alcance del Documento

Este Producto de Requerimientos de Producto (PRD) define de manera completa y estructurada los requerimientos funcionales (RF) y no funcionales (RNF) para el diseño, desarrollo e implementación de un Sistema de Liquidación de Nómina para el contexto colombiano, aplicable tanto al sector público como al sector privado.


El documento está fundamentado en el marco normativo colombiano vigente, validado contra el procedimiento GTH-PRC02 de la Contaduría General de la Nación (versión 03, 12/02/2026), la Guía de Régimen Prestacional de la Función Pública 2019 y el Manual de Administración de Nómina.


## 1.1 Alcance del sistema

| En alcance | Fuera de alcance |
| --- | --- |
| Liquidación nómina sector público y privado — todos los órdenes | Contabilidad general (integración vía API) |
| Múltiples tipos de nómina paralelas por entidad | Presupuesto general (integración vía API) |
| Convenciones y pactos colectivos — conceptos extralegales sindicalizados | Gestión de contratistas OPS — módulo separado |
| Vacaciones anticipadas, colectivas y proporcionales | Nómina de docentes régimen especial (Decreto 2277/79) |
| Motor de libranzas con ciclo completo y reportes a operadoras | Régimen especial Fuerzas Militares y Policía |
| Motor de embargos judiciales con prelación legal | Portal de autogestión del empleado (módulo v2) |
| Liquidación definitiva por fecha exacta de retiro | App móvil (fase posterior) |
| Sustitución pensional para nómina de pensionados |  |
| Nómina electrónica DIAN — UBL 2.1 |  |
| Asistente IA conversacional de nómina (M15) |  |


---


# 2. Marco Normativo

| Norma | Materia | Módulos afectados |
| --- | --- | --- |
| CST Arts. 127-131, 154-156 | Definición de salario, factores salariales, inembargabilidad | Motor conceptos, embargos |
| CST Arts. 467-481 | Convenciones y pactos colectivos — negociación colectiva | M16 Convenciones colectivas |
| Ley 50/1990 Arts. 68-70 | Extensión conv. colectiva — cuota solidaridad no sindicalizados | M16 Convenciones colectivas |
| Decreto 1042/1978 Art. 42 | Factores salariales empleados públicos orden nacional | Maestro cargos, conceptos |
| Decreto 1045/1978 | Prestaciones sociales empleados públicos sector nacional | Prestaciones, liquidación |
| Decreto 1045/1978 Art. 19 | Vacaciones colectivas anticipadas — autorización descuento retiro | M08 Vacaciones |
| Ley 100/1993 | Sistema General de SS en Salud y Pensión | SS, parafiscales, PILA |
| Ley 50/1990 | Régimen de cesantías — consignación anual a fondos | Cesantías, liquidación |
| Ley 1071/2006 | Cesantías definitivas — 15 días hábiles — sanción moratoria | Liquidación definitiva |
| Ley 1527/2012 mod. Ley 1902/2018 | Marco general libranza o descuento directo (RUNEOL) | M10 Libranzas |
| Ley 1098/2006 Art. 134 | Prelación absoluta embargos alimentos menores de edad | M11 Embargos |
| Ley 2114/2021 | Licencia paternidad ampliada, parental compartida y flexible | Licencias, incapacidades |
| Ley 2388/2024 | Familia de crianza — efectos en licencias y beneficios | Licencias |
| Ley 1635/2013 | Licencia de luto 5 días hábiles servidores públicos | Licencias |
| Ley 2101/2021 | Reducción gradual jornada: 44h (jul/2025) → 42h (jul/2026) | Horas extras, jornada |
| Ley 2466/2025 | Nómina electrónica obligatoria — reforma laboral | M14 Nómina electrónica |
| Resolución DIAN 000013/2021 | Nómina electrónica — documento soporte UBL 2.1 | M14 Nómina electrónica |
| Decreto 1427/2022 | Prestaciones económicas en salud — IBC incapacidades | M09 Incapacidades |
| Decreto 648/2017 | Situaciones administrativas (encargos, comisiones) | M03 Encargos |
| Decreto 1083/2015 Arts. 2.2.31.* | Embargos, inembargabilidad salario mínimo, deducciones | M11 Embargos |
| Ley 995/2005 | Compensación en dinero de vacaciones sector público y privado | M08 Vacaciones |
| Circular MinTrabajo 078/2022 | Pactos colectivos — lineamientos coexistencia con conv. colectivas | M16 Convenciones |


> **Valores 2026 parametrizados en el sistema**
> SMLMV: $1.750.905  |  Auxilio de transporte: $249.095  |  Salario integral mínimo: $22.761.765
> UVT: $49.799  |  Tope exoneración parafiscal SENA/ICBF: < 10 SMLMV ($17.509.050)
> Tope auxilio de transporte: < 2 SMLMV ($3.501.810)  |  Tope cotización máxima SS: 25 SMLMV


---


# 3. Arquitectura Funcional — Módulos del Sistema

| Módulo | Código | Descripción general |
| --- | --- | --- |
| Maestro de entidades, cargos y empleados | M01 | Parametrización de la estructura organizacional e historial de vinculaciones |
| Motor de conceptos parametrizables | M02 | Definición, jerarquía y fórmulas de todos los devengos, deducciones y prestaciones |
| Gestión de encargos y situaciones administrativas | M03 | Encargos temporales/definitivos con salario del cargo encargado y cupo del titular |
| Historia laboral discontinua | M04 | N vinculaciones por persona con modos de cómputo de tiempo configurables |
| Tipos de nómina paralelas | M05 | Planta, pensionados, ESE, temporal, aprendices SENA — régimen y calendario propios |
| Sustitución pensional | M07 | Distribución mesada entre beneficiarios, acrecimiento automático, condiciones extinción |
| Vacaciones y compensatorios | M08 | Cuenta corriente saldo, anticipadas, colectivas, interrupción por incapacidad |
| Incapacidades y licencias | M09 | Clasificación origen, IBC mixto, flujo cobro EPS/ARL, transcripción |
| Libranzas | M10 | Ciclo completo: registro, autorización cupo, descuento por quincena, reporte operadora |
| Embargos judiciales | M11 | Prelación legal, coexistencia múltiple, responsabilidad solidaria, comprobantes juzgado |
| Liquidación definitiva | M12 | Liquidación por fecha exacta de retiro con todos los conceptos y deducciones |
| Seguridad social y PILA | M13 | Liquidación SS, parafiscales, ARL, generación PILA, gestión novedades |
| Nómina electrónica DIAN | M14 | Generación XML UBL 2.1, firma digital, transmisión DIAN, gestión CUNE |
| Asistente IA conversacional | M15 | Operaciones por lenguaje natural, confirmación explícita, auditoría completa |
| Convenciones y pactos colectivos | M16 | Conceptos extralegales sindicalizados, extensión a no sindicalizados, vigencias |


---


# 4. Requerimientos Funcionales

## 4.1 M01 — Maestro de Entidades, Cargos y Empleados

### 4.1.1 Maestro de entidades

El sistema soporta múltiples entidades pagadoras independientes con aislamiento total de datos. Cada entidad se configura con su NIT, razón social, naturaleza jurídica, régimen de nómina, calendario de pagos y banco pagador.

- RF-01.1: Configurar naturaleza jurídica de la entidad (pública nacional, departamental, municipal, privada) como determinante del régimen salarial y prestacional aplicable.
- RF-01.2: Parametrizar el calendario de nómina: mensual, quincenal, catorcenal o semanal, con configuración del día de corte y día de pago.
- RF-01.3: Configurar exoneración automática de aportes al SENA e ICBF para empleados con salario inferior a 10 SMLMV (Ley 1607/2012).
- RF-01.4: Gestionar simultáneamente múltiples tipos de nómina por entidad (planta permanente, trabajadores oficiales, ESE, pensionados, planta temporal, aprendices SENA) con régimen legal, conceptos disponibles, tratamiento contable y calendario propios.


### 4.1.2 Maestro de cargos
- RF-01.5: Registrar cada cargo con código único, denominación, nivel jerárquico, grado salarial, asignación básica mensual vigente, clase de riesgo ARL y fecha de vigencia.
- RF-01.6: Asociar a cada cargo los conceptos que le aplican por defecto con tres niveles de herencia: global entidad → por cargo → individual por acto administrativo. El nivel más específico prevalece.
- RF-01.7: Registrar historial completo de cambios de grado, denominación y asignación básica de cada cargo con fechas de vigencia, para que reliquidaciones de períodos anteriores usen los valores correctos.


### 4.1.3 Maestro de empleados y vinculaciones
- RF-01.8: Separar el concepto de persona (registro permanente por cédula — nunca se elimina) del concepto de vinculación (instancia laboral con fechas de inicio y retiro).
- RF-01.9: En el proceso de reingreso, el sistema busca obligatoriamente por cédula antes de crear un registro nuevo. Si hay historia previa, recupera contadores de tiempo y alerta sobre conceptos reactivados.
- RF-01.10: Registrar el régimen pensional del empleado (RPM-Colpensiones, RAIS-AFP privada, régimen de transición) con la AFP específica, para el cálculo correcto del IBC pensional.
- RF-01.11: Registrar la afiliación sindical del empleado (sindicato, fecha de afiliación, fecha de desafiliación si aplica) como determinante de los conceptos convencionales que le corresponden.


## 4.2 M02 — Motor de Conceptos Parametrizables

El motor de conceptos es el núcleo del sistema. Cada concepto se define una sola vez con su fórmula, sus referencias a otros conceptos o parámetros del sistema, y sus reglas de aplicación. Las fórmulas se evalúan en orden topológico para evitar referencias circulares.


### 4.2.1 Devengos salariales

| Concepto | Base de cálculo | Notas |
| --- | --- | --- |
| Salario básico (asignación básica) | (AB/30) × días laborados | Incluye diferencial de encargo si corresponde |
| Hora extra diurna (HED) | Valor hora ordinaria × 1.25 | Jornada diurna 6am-9pm. Jornada máx. 44h sem. desde jul/2025 |
| Hora extra nocturna (HEN) | Valor hora ordinaria × 1.75 | Recargo nocturno 35% + extra 25% |
| Hora extra dominical/festivo diurna | Valor hora ordinaria × 1.75 | Domingo o festivo, jornada diurna |
| Hora extra dominical/festivo nocturna | Valor hora ordinaria × 2.10 | Domingo o festivo, jornada nocturna |
| Recargo nocturno ordinario | Valor hora ordinaria × 0.35 | Trabajo nocturno sin ser tiempo extra |
| Recargo dominical/festivo ordinario | Valor hora ordinaria × 0.75 | Trabajo en dom./festivo en jornada normal |
| Prima técnica salarial | Hasta 50% AB — factor salarial (por formación) | Máx. 1 prima técnica por empleado |
| Gastos de representación | % AB según norma del cargo | Niveles directivo, asesor y profesional |
| Bonificación servicios prestados | 50% o 35% de (AB + antigüedad + GR + PT salarial) | Por año cumplido de servicio |
| Bonificación de dirección | 4× (AB + GR) — pagadera 30 jun y 30 dic | Solo para director general o nivel equivalente |
| Subsidio de alimentación | Valor decreto — proporcional días servidos | Se suspende en vacaciones, licencia ordinaria y suspensión del cargo |


### 4.2.2 Devengos no salariales
- RF-02.1: Auxilio de transporte — reconocido a empleados con salario < 2 SMLMV. Valor 2026: $249.095. No constituye salario pero sí entra en base de cesantías y prima.
- RF-02.2: Viáticos ocasionales — no constituyen salario. Se clasifican automáticamente como permanentes o accidentales según frecuencia para determinar su inclusión en el IBC.
- RF-02.3: Prima técnica por evaluación de desempeño — no salarial. Aplica niveles directivo y asesor. No entra en base de prestaciones salariales.
- RF-02.4: Bonificación especial de recreación — 2 días de asignación básica, pagadera al iniciar el disfrute de vacaciones.
- RF-02.5: Prima de vacaciones — 15 días de salario, pagadera 5 días hábiles antes del inicio del disfrute.
- RF-02.6: Conceptos extralegales de convención o pacto colectivo — parametrizables por tipo de acuerdo, cobertura y vigencia (ver M16).


### 4.2.3 Deducciones obligatorias

| Deducción | Tarifa empleado | Tarifa empleador | Base IBC |
| --- | --- | --- | --- |
| Salud | 4% | 8.5% (exonerado < 10 SMLMV) | Salario sin aux. transporte |
| Pensión obligatoria | 4% | 12% | Salario sin aux. transporte |
| Fondo solidaridad pensional | 1% adicional si ≥ 4 SMLMV | N/A | Salario total |
| Fondo subsistencia (≥ 16 SMLMV) | 1% adicional progresivo | N/A | Salario total |
| ARL | N/A — empleador asume | 0.522% a 8.7% según clase riesgo | Salario sin aux. transporte |
| SENA | N/A | 2% (exonerado < 10 SMLMV) | Total nómina |
| ICBF | N/A | 3% (exonerado < 10 SMLMV) | Total nómina |
| Caja de compensación familiar | N/A | 4% — siempre aplica | Total nómina |
| Retención fuente Proc. 1 | Tabla mensual DIAN por rangos UVT | N/A | Pagos gravables del mes |
| Retención fuente Proc. 2 | % semestral fijo — recalculado jun y dic | N/A | Pagos gravables del mes |
| Cuota sindical | Monto pactado en estatutos del sindicato | N/A | Sobre salario — dentro del margen disponible |


- RF-02.7: Salario integral (≥ 10 SMLMV + 30%): el IBC es el 70% del salario integral tanto para SS como para parafiscales.
- RF-02.8: El sistema calcula automáticamente cuándo un empleado supera el tope de 25 SMLMV ($43.772.625 en 2026) para aplicar el tope máximo de cotización a salud y pensión.


---


## 4.3 M03 — Gestión de Encargos

| Tipo de encargo | Plazo máximo | Regla salarial | Cupo endeudamiento |
| --- | --- | --- | --- |
| Vacante temporal | Mientras dure la ausencia | Cargo encargado si mayor al titular | Cargo TITULAR siempre |
| Vacante definitiva | 3 meses + prórroga 3 más (máx. 6) | Cargo encargado si mayor al titular | Cargo TITULAR siempre |
| Interinstitucional | Según convenio interadministrativo | Cargo encargado si mayor | Cargo TITULAR siempre |


- RF-03.1: Principio in dubio pro operario: si el salario del cargo encargado es inferior al del cargo titular, el empleado conserva el del cargo titular.
- RF-03.2: El cupo de endeudamiento para libranzas y el tope de embargos se calculan siempre sobre la asignación básica y factores salariales del cargo del que el empleado es titular.
- RF-03.3: Las prestaciones se calculan con base en el promedio ponderado por días en cada cargo durante el período de causación.
- RF-03.4: Alertas automáticas de vencimiento: a los 75 días de una vacante definitiva (próximo a los 3 meses) y a los 165 días (próximo al máximo de 6 meses).


## 4.4 M04 — Historia Laboral Discontinua

| Modo de cómputo | Descripción | Ejemplo |
| --- | --- | --- |
| Continuo sin interrupción | Solo cuenta si no hay brecha entre vinculaciones | Reconocimiento permanencia Bogotá — 5 años ininterrumpidos |
| Acumulado discontinuo simple | Suma todos los días sin importar brechas | Prima San Andrés — acumula tiempo total en la entidad |
| Acumulado con tolerancia configurable | Brechas < umbral no rompen la cadena | Quinquenios — brecha ≤ 30 días configurable |
| Acumulado sector público total | Suma tiempo en cualquier entidad pública nacional | Pensión Ley 33/1985 |


- RF-04.1: El sistema mantiene un registro único por cédula enlazado con todas sus vinculaciones históricas. El registro nunca se elimina.
- RF-04.2: Al registrar el reingreso, el sistema busca obligatoriamente por cédula y presenta el historial completo para confirmar la continuidad de los contadores.
- RF-04.3: El sistema valida que la liquidación anterior haya sido completamente procesada antes de activar la nueva vinculación, para evitar doble pago de prestaciones.


## 4.5 M05 — Tipos de Nómina Paralelas

Una misma entidad puede operar simultáneamente múltiples tipos de nómina, cada uno con su propio régimen legal, conjunto de conceptos disponibles, calendario de pago, tratamiento de SS y fuente contable. El sistema garantiza aislamiento total entre tipos de nómina.


| Tipo de nómina | Régimen | Conceptos diferenciales | Particularidades |
| --- | --- | --- | --- |
| Planta permanente | CST / Ley 4/1992 / D.1042 | Todos los factores salariales, prestaciones, vacaciones, horas extras | Régimen base — todos los módulos aplican |
| Trabajadores oficiales | CST Art. 5 — vinculación contractual | Primas extralegales vía convención colectiva frecuentes | Pueden tener convención colectiva propia diferente a la de empleados públicos |
| Nómina ESE (salud) | Régimen especial ESE | Médicos y personal salud — primas especiales, guardias, turnos | Jornada especial 36-48h con guardias; horas extras nocturnas frecuentes |
| Nómina de pensionados | Ley 100/1993 | Sin aporte pensión; salud solo 4%; mesada 14 en junio; reajuste IPC/SMLMV | Módulo sustitución pensional (M07) activo; sin parafiscales |
| Planta temporal | Ley 909/2004 | Igual a planta pero sin derecho a carrera administrativa | Plazo máximo del cargo temporal determinado |
| Aprendices SENA | Ley 119/1994 | Apoyo de sostenimiento — no salario — 50% o 75% SMLMV | Sin SS en etapa lectiva; SS completo en etapa productiva |
| Nómina adicional | CST / régimen aplicable | Mismos conceptos del tipo de nómina al que pertenece el empleado | Para posesiones y retiros fuera del ciclo normal de cierre |


- RF-05.1: Las nóminas adicionales se generan cuando hay posesiones (ingresos) o retiros extemporáneos fuera del ciclo normal de cierre del período. Procesan los días proporcionales del empleado sin afectar la nómina principal ya cerrada.
- RF-05.2: Cada tipo de nómina tiene configurado su propio calendario de corte y pago, su propio conjunto de conceptos disponibles y sus propias reglas de exoneración parafiscal.
- RF-05.3: La nómina de aprendices SENA gestiona automáticamente el cambio de tarifas entre etapa lectiva y etapa productiva, y el reconocimiento del 75% del SMLMV durante huelga.


## 4.6 M07 — Sustitución Pensional

| Orden | Beneficiarios | Condición de reconocimiento | Condición de extinción |
| --- | --- | --- | --- |
| 1° | Cónyuge/CP + hijos menores e inválidos | Convivencia mín. 5 años o hijos reconocidos | Mayoría edad hijo / recuperación invalidez / fallecimiento / matrimonio posterior |
| 2° | Padres dependientes económicamente | Dependencia demostrada al momento del fallecimiento | Fallecimiento del beneficiario |
| 3° | Hermanos inválidos | Invalidez y dependencia económica demostradas | Recuperación capacidad / fallecimiento |


- RF-07.1: La suma de todas las cuotas activas debe ser siempre igual al 100% de la mesada. El sistema valida este invariante en cada modificación.
- RF-07.2: Acrecimiento automático al extinguirse el derecho de un beneficiario dentro del mismo orden de prelación.
- RF-07.3: Convivencia simultánea de cónyuge y compañero(a) permanente: distribución proporcional al tiempo de convivencia certificado.
- RF-07.4: Cuota en suspenso durante controversias judiciales con provisión contable separada hasta fallo ejecutoriado.
- RF-07.5: Reajuste anual automático por IPC o SMLMV (el mayor de los dos) al inicio de cada año.


---


## 4.7 M08 — Vacaciones y Compensatorios

### 4.7.1 Cuenta corriente de vacaciones
- RF-08.1: El saldo de vacaciones es una cuenta corriente: días causados − días disfrutados − días compensados = saldo pendiente expresado en días hábiles.
- RF-08.2: Causación: 1.25 días hábiles por mes completo laborado (15 días hábiles por año). Se causa automáticamente al cierre de cada mes.
- RF-08.3: La base de liquidación es el salario vigente en el momento del pago, no en el momento de causación. Si hay incremento salarial entre la causación y el pago, se liquida con el salario nuevo.


### 4.7.2 Vacaciones anticipadas

Las vacaciones anticipadas son aquellas que el empleador concede antes de que el empleado haya completado el año de servicio que genera formalmente el derecho a disfrutarlas.


> **Reglas jurídicas de las vacaciones anticipadas (sector privado — CST)**
> El CST no prohíbe las vacaciones anticipadas, por lo que su otorgamiento depende de la voluntad del empleador.
> Una vez otorgadas, el trabajador NO puede exigir un nuevo período al cumplir el año de servicio, ya que las anticipadas cubren ese lapso.
> El empleador puede descontar de la liquidación final los días anticipados que superen las vacaciones proporcionales causadas al momento del retiro.
> No puede exigirse reintegro del valor recibido si el empleado se retira antes; el descuento opera sobre prestaciones de la liquidación.


> **Regla especial sector público — vacaciones colectivas anticipadas (Decreto 1045/1978 Art. 19)**
> En el sector público, las vacaciones anticipadas solo proceden como COLECTIVAS por decisión de la entidad.
> La Función Pública ha conceptuado (Concepto 123481/2024) que no es procedente concederlas individualmente de forma anticipada en el sector público.
> Para vacaciones colectivas anticipadas: los empleados que no hayan cumplido el año suscriben autorización escrita para que, en caso de retiro antes de cumplir el año, se descuente de sus emolumentos y prestaciones el valor recibido.
> La entidad puede decretar vacaciones colectivas aunque algunos empleados no hayan cumplido el año de servicio.


- RF-08.4: El sistema gestiona cuatro modalidades de vacaciones: ordinarias (año cumplido), anticipadas individuales (sector privado), colectivas (todos los empleados o un grupo simultáneamente), y proporcionales (al momento del retiro sin año cumplido).
- RF-08.5: Vacaciones anticipadas individuales — sector privado: el sistema registra la fecha de otorgamiento, los días adelantados, y calcula automáticamente el saldo neto. Si al momento del retiro los días disfrutados superan los causados, el excedente se descuenta de la liquidación definitiva.
- RF-08.6: Vacaciones colectivas: al decretar vacaciones colectivas, el sistema identifica automáticamente qué empleados ya cumplieron el año (vacaciones causadas) y cuáles no (vacaciones anticipadas). Para los segundos, genera automáticamente la autorización escrita de descuento en caso de retiro y registra el saldo negativo en la cuenta corriente.
- RF-08.7: Saldo negativo de vacaciones: cuando el empleado ha disfrutado más días de los causados (por anticipadas o colectivas), el sistema muestra el saldo como negativo y lo gestiona como un crédito de la entidad sobre el empleado. Este saldo negativo no impide el procesamiento de la nómina.
- RF-08.8: Vacaciones proporcionales al retiro: cuando el empleado se retira sin haber cumplido el año, el sistema calcula automáticamente los días proporcionales causados (tiempo desde el inicio del último período de causación hasta la fecha de retiro), descuenta los días ya disfrutados en ese período y liquida el saldo restante en dinero.
- RF-08.9: Al momento del retiro con saldo negativo: el sistema calcula el valor a descontar de la liquidación definitiva (días anticipados − días causados al retiro × salario/30), respetando los límites de inembargabilidad de prestaciones para los embargos, pero aplicando el descuento sobre prestaciones con la autorización previa firmada por el empleado.


### 4.7.3 Reglas de compensación

| Aspecto | Sector público | Sector privado (CST) |
| --- | --- | --- |
| Quién autoriza compensación | Jefe del organismo — necesidad del servicio | Acuerdo empleado-empleador |
| Límite de compensación | Máximo 1 año por autorización | Máximo 8 de 15 días hábiles |
| Mínimo a disfrutar | El remanente después de la compensación | Mínimo 7 días hábiles continuos |
| Soporte requerido | Acto administrativo — resolución motivada | Acuerdo escrito firmado |
| Vacaciones anticipadas | Solo colectivas — concepto Función Pública 123481/2024 | Por acuerdo — facultad del empleador |


- RF-08.10: En el sector público, al iniciar el disfrute de vacaciones se generan automáticamente tres conceptos: prima de vacaciones (15 días de salario), bonificación especial de recreación (2 días de AB) y el disfrute en sí.
- RF-08.11: Interrupción por incapacidad: el sistema interrumpe las vacaciones desde el mismo día de expedición de la incapacidad y las reanuda automáticamente al finalizar, extendiendo el período por los días de incapacidad.
- RF-08.12: Compensatorios sector público: 1 día por cada 8 horas de trabajo suplementario autorizado. Se reconocen en dinero al retiro. El sistema los marca como prescritos automáticamente a los 3 años.


---


## 4.8 M09 — Incapacidades y Licencias

### 4.8.1 Responsabilidades por origen y día

| Días | Origen común — pagador | % IBC | Origen laboral | % IBC |
| --- | --- | --- | --- | --- |
| 1-2 | Empleador (no recobra a EPS) | 66.67% | ARL (desde día 1) | 100% |
| 3-90 | EPS (empleador anticipa y recobra) | 66.67% | ARL | 100% |
| 91-180 | EPS | 50% | ARL | 100% |
| 181-540 | AFP (concepto rehab. antes día 120/150) | 50% | ARL (hasta alta médica) | 100% |
| 541+ | EPS — condicionado a concepto previo | 50% | Depende concepto invalidez | Variable |


- RF-09.1: IBC en período mixto: para SS = salario días trabajados + auxilio incapacidad. Para parafiscales y ARL = solo días efectivamente trabajados.
- RF-09.2: El auxilio de incapacidad no puede ser inferior a 1 SMLMV proporcional al período.
- RF-09.3: Alertas automáticas en los días 120, 150, 180 y 540 de incapacidad acumulada.
- RF-09.4: Transcripción de incapacidad: estado 'pendiente de transcripción' bloquea el pago hasta recibir el certificado oficial de la EPS.
- RF-09.5: Flujo de cobro a EPS/ARL/AFP: radicación, seguimiento y alerta de prescripción a los 3 años.


### 4.8.2 Tipos de licencia

| Tipo | Duración | Base legal | Con pago |
| --- | --- | --- | --- |
| Maternidad | 18 semanas (126 días) | Art. 236 CST | Sí — EPS |
| Paternidad ampliada | 2 semanas (14 días hábiles) | Ley 2114/2021 | Sí — EPS |
| Parental compartida | Traslado semanas maternidad al padre | Ley 2114/2021 | Sí — EPS |
| Parental flexible tiempo parcial | Media jornada — duplica días | Ley 2114/2021 | Sí — proporcional |
| Familia de crianza | Equiparada a biológica en derechos | Ley 2388/2024 | Según concepto aplicable |
| Luto servidores públicos | 5 días hábiles | Ley 1635/2013 | Sí — empleador |
| Ordinaria no remunerada | Hasta 6 meses | CST Art. 51 | No |
| Licencia sindical (permiso sindical) | Según clausulado convencional o reglamento | CST Art. 395-396 | Sí — con pago salario normal |


---


## 4.9 M10 — Libranzas (Descuento Directo)

### 4.9.1 Registro de libranza

| Campo | Descripción | Obligatorio |
| --- | --- | --- |
| N° libranza operadora | Identificador único en el sistema de la operadora | Sí |
| Código RUNEOL | Código del Registro Único Nacional de Entidades Operadoras de Libranza | Sí |
| Empleado beneficiario | Identificado por cédula — vinculación activa | Sí |
| Tipo de cuota | Fija en pesos o variable (indexada a índice o UVC) | Sí |
| Valor cuota | Valor mensual a descontar (o mínimo si es variable) | Sí |
| N° cuotas totales | Número de cuotas del crédito | Sí |
| Fecha primera cuota | Día exacto en que inicia el descuento | Sí |
| Periodicidad | Mensual o quincenal — con indicación de en cuál quincena aplica | Sí |
| Cuenta bancaria destino | Cuenta de la operadora a la que se gira el descuento | Sí |
| Autorización del empleado | Documento escrito e irrevocable — adjunto digital obligatorio | Sí |


- RF-10.1: El límite legal es que después de aplicar deducciones de ley y la nueva cuota, el empleado no reciba menos del 50% de su salario neto.
- RF-10.2: El cupo se calcula en tiempo real antes de aprobar cualquier nueva libranza. En encargo, el cupo usa el salario del cargo titular.
- RF-10.3: Suspensión automática si el neto del empleado cae por debajo del límite; se suspende la libranza más reciente con notificación a la operadora.
- RF-10.4: Libranzas sobre incapacidades: el auxilio de incapacidad no puede ser objeto de descuento. Solo el salario de días laborados.
- RF-10.5: Al retiro, las libranzas NO se descuentan de prestaciones sociales. El sistema notifica automáticamente a cada operadora con saldo pendiente.
- RF-10.6: El sistema genera al cierre de cada período un reporte por operadora con: cédula, nombre, N° libranza, valor descontado, N° cuota, acumulado, estado. Formatos: plano, CSV, XML, API REST.


## 4.10 M11 — Embargos Judiciales

> **Prerequisito absoluto**
> Ningún embargo puede activarse sin el registro del auto judicial: número de proceso, despacho, fecha del auto, fecha de notificación al empleador y copia digital del oficio.
> El empleador tiene responsabilidad solidaria si no aplica un embargo de alimentos notificado (CST Art. 156 + Ley 75/1968).


| Categoría | Tipo de deuda | Tope salario | Tope prestaciones | Prelación |
| --- | --- | --- | --- | --- |
| A — Alimentos menores (Ley 1098/06 Art. 134) | Pensión alimentaria menores de edad | 50% salario total (incluye SMLMV) | 50% de cada prestación | 1° — Máxima y absoluta |
| B — Alimentos otros (Art. 411 CC) | Cónyuge, padres, ascendientes, hermanos inválidos | 50% salario total (incluye SMLMV) | 50% de cada prestación | 2° |
| C — Cooperativas (Art. 156 CST) | Cooperativas legalmente autorizadas | 50% salario total (incluye SMLMV) | 50% de cada prestación | 3° |
| D — Ordinario (Arts. 154-155 CST) | Bancos, DIAN, particulares | Solo 20% del excedente sobre el SMLMV | INEMBARGABLES | 4° — La más baja |


- RF-11.1: Algoritmo de aplicación: SS obligatorios → Alimentos menores → Alimentos otros → Cooperativas → Ordinarios → Libranzas → Otros autorizados.
- RF-11.2: Coexistencia de múltiples embargos: la ley no limita el número, solo los topes. Si el monto total cabe dentro del tope, se aplican todos.
- RF-11.3: El módulo de embargos es el de máxima prioridad en el cierre de nómina. No puede completarse el cierre si hay embargos de alimentos registrados sin procesar.
- RF-11.4: El sistema genera comprobantes de consignación judicial por cada embargo aplicado con número de proceso, monto y cuenta de destino.


## 4.11 M12 — Liquidación Definitiva

| Concepto | Fórmula | Base salarial |
| --- | --- | --- |
| Salario último período | (Salario/30) × días trabajados | Salario ordinario + horas extras + recargos |
| Cesantías definitivas | (Salario base × días) / 360 | Último salario si estable; promedio último año si variable |
| Intereses sobre cesantías | (Cesantías × días × 0.12) / 360 | Sobre el valor de cesantías del año |
| Prima de servicios proporcional | (Promedio semestre × días) / 360 | Promedio real del semestre — incluye aux. transporte |
| Vacaciones acumuladas | (Salario × días pendientes) / 720 | Último salario ordinario — sin aux. transporte |
| Vacaciones anticipadas (descuento) | (Días anticipados − días causados) × (Salario/30) | Se descuenta si saldo negativo de vacaciones al retiro |
| Prima navidad proporcional (púb.) | (Salario × meses año) / 12 | Salario a fecha retiro — si se retira antes del 30 nov. |
| Bonif. servicios prestados (púb.) | 50% o 35% de (AB+GR+PT) × fracción año | AB + antigüedad + GR + prima técnica salarial |
| Compensatorios pendientes (púb.) | Días pendientes × (salario/30) | Salario ordinario — solo si no han prescrito (< 3 años) |
| Indemnización (si aplica) | Indefinido <1 año: 30 días. >1 año: 30+20 días c/año adicional | Salario ordinario — solo despido sin justa causa |


- RF-12.1: Plazos sector público: cesantías definitivas en 15 días hábiles desde solicitud (Ley 1071/2006). Sanción por mora: 1 día de salario por cada día de retardo.
- RF-12.2: Deducciones en la liquidación: SS sobre salario del último período; embargos dentro de topes; anticipos con soporte. NO libranzas sobre prestaciones sociales.
- RF-12.3: Documentos generados: documento de liquidación firmado, XML nómina electrónica DIAN, planilla PILA novedad retiro, reporte a operadoras libranza, reporte a juzgados con embargos activos.


## 4.12 M13 — Seguridad Social y PILA

El módulo de seguridad social gestiona el ciclo completo de aportes: cálculo del IBC por empleado y tipo de aporte, generación del archivo PILA, transmisión al operador de información y seguimiento al pago.

- RF-13.1: Generación del archivo plano PILA al cierre de cada período, con todos los empleados activos, sus IBCs diferenciados por tipo de aporte (salud, pensión, ARL, parafiscales) y las novedades del período.
- RF-13.2: Gestión de novedades PILA: ingresos (novedad IGN), retiros (novedad RET), traslados de EPS y AFP, suspensiones, incapacidades (novedad ING), licencias de maternidad (novedad MAT), variaciones de salario (novedad VSP).
- RF-13.3: Para períodos con incapacidades de origen común días 3 en adelante: el IBC para parafiscales y ARL excluye los días incapacitados. El sistema calcula automáticamente el IBC diferenciado del período mixto.
- RF-13.4: Para aprendices SENA: en etapa lectiva no se liquida SS; en etapa productiva se liquida SS completo sobre el 75% del SMLMV.
- RF-13.5: Trazabilidad de pagos PILA: el sistema registra el número de planilla generada, la fecha de transmisión al operador y la fecha de pago efectivo. Alerta si el pago no se confirma dentro del plazo del operador.
- RF-13.6: El sistema verifica que no haya mora en aportes antes de cerrar cada período. Si hay mora en aportes anteriores, alerta al área de nómina y calcula el impacto en incapacidades (el empleador asume el costo sin recobro en caso de mora).


---


## 4.13 M14 — Nómina Electrónica DIAN
- RF-14.1: Generación de documento soporte de pago de nómina en formato XML UBL 2.1, uno por empleado por período, con todos los devengos y deducciones codificados según el catálogo DIAN.
- RF-14.2: Firma digital del XML mediante certificado XML-DSig reconocido por la DIAN. El sistema gestiona la vigencia del certificado y alerta con 30 días de anticipación a su vencimiento.
- RF-14.3: Transmisión a la DIAN dentro de los primeros 10 días calendario del mes siguiente al período liquidado, con reintentos automáticos en caso de falla.
- RF-14.4: Almacenamiento del CUNE por cada documento transmitido. Archivo de documentos por 5 años en formato inmutable.
- RF-14.5: Gestión de correcciones mediante documento de ajuste dentro de los 3 días hábiles siguientes, con referencia al documento original.


## 4.14 M15 — Asistente IA Conversacional de Nómina

El asistente IA permite al jefe de nómina ejecutar operaciones mediante instrucciones en lenguaje natural colombiano, sin necesidad de navegar menús ni ingresar datos manualmente en formularios.


> **Propuesta de valor central**
> El jefe de nómina puede escribir: "Liquida la nómina de pensionados de la primera quincena de enero" o "Retira a José Herrera CC 8888 a partir del 5 de marzo" y el sistema interpreta, calcula y ejecuta tras confirmación explícita.
> No se requiere capacitación extensa en la navegación del sistema para operaciones rutinarias.


| Módulo | Ejemplos de instrucciones aceptadas |
| --- | --- |
| M05 — Tipos de nómina | "Liquida la nómina de pensionados de la primera quincena de enero" / "Genera la nómina adicional para los posesionados del 15 de marzo" |
| M08 — Vacaciones | "Programa vacaciones para Ana García CC 55555 del 3 al 21 de febrero" / "Decreta vacaciones colectivas para toda la entidad del 24 al 31 de diciembre" |
| M09 — Incapacidades | "Registra incapacidad de origen común para CC 44444 del 20 al 27 de enero, EPS Sura" / "¿Cuántos días lleva acumulados de incapacidad este año la CC 12345?" |
| M10 — Libranzas | "Registra libranza del Banco de Bogotá para CC 77777, cuota $350.000, 36 cuotas, primera cuota 1 de febrero" / "¿Cuánto cupo le queda disponible a CC 8888?" |
| M11 — Embargos | "Activa el embargo del Juzgado 3 de Barranquilla para CC 99001, proceso 2026-00123, alimentos $400.000 mensuales" |
| M12 — Liquidación | "Retira al empleado José Herrera CC 8888 a partir del 5 de marzo" / "¿Cuánto le corresponde de liquidación a CC 33001?" |
| M16 — Convenciones | "¿Qué conceptos convencionales le aplican a CC 12345?" / "Registra que el empleado CC 77001 se afilió al sindicato hoy" |


- RF-15.1: El asistente interpreta instrucciones en español colombiano coloquial incluyendo denominaciones informales como pensionados, planta, temporales, primera quincena, fin de mes.
- RF-15.2: Mantiene contexto conversacional durante la sesión para seguimiento en múltiples turnos.
- RF-15.3: Las operaciones irreversibles (retiro, cierre de período, activación de embargo, aprobación de liquidación definitiva) siempre requieren confirmación explícita del usuario. Esta restricción es infranqueable.
- RF-15.4: Toda interacción queda registrada en el log de auditoría: usuario, fecha/hora, instrucción original, parámetros interpretados, acción ejecutada o cancelada.
- RF-15.5: El asistente rechaza instrucciones que violarían la normativa, explicando el motivo: por ejemplo, 'No es posible descontar libranzas de las prestaciones sociales (Ley 1527/2012)'.


---


## 4.15 M16 — Convenciones y Pactos Colectivos

Las convenciones colectivas son acuerdos celebrados entre empleadores y sindicatos que establecen condiciones de trabajo y beneficios adicionales a los legales para los trabajadores sindicalizados. Los pactos colectivos son acuerdos equivalentes con trabajadores no sindicalizados. El sistema gestiona el ciclo completo de parametrización, cobertura, vigencia y liquidación de los conceptos pactados.


### 4.15.1 Tipos de acuerdos colectivos

| Tipo | Partes | Cobertura legal | Requisito vigencia |
| --- | --- | --- | --- |
| Convención colectiva | Empleador(es) + sindicato(s) | Todos los afiliados al sindicato suscriptor | Depósito en MinTrabajo dentro de 15 días hábiles de firma |
| Convención colectiva — extensión automática (Art. 471 CST) | Sindicato mayoritario (> 1/3 de trabajadores) | Se extiende a TODOS los trabajadores sin excepción | El no sindicalizado beneficiado paga cuota sindical ordinaria |
| Pacto colectivo (Art. 481 CST) | Empleador + trabajadores no sindicalizados | Solo aplica a quienes lo suscriban o se adhieran posteriormente | Depósito en MinTrabajo. No puede superar beneficios de la convención vigente |
| Laudo arbitral | Tribunal de arbitramento | Vinculante para las partes del conflicto colectivo | Ejecutoriado — misma naturaleza que convención |


> **Regla de coexistencia convención — pacto colectivo (Circular MinTrabajo 078/2022)**
> El pacto colectivo NO puede otorgar beneficios iguales, equivalentes o superiores a los de la convención colectiva vigente en la misma empresa.
> Si la empresa tiene sindicato mayoritario (> 1/3 de trabajadores), no proceden pactos colectivos.
> El sistema alerta si se intenta parametrizar un concepto de pacto que iguale o supere el valor del concepto equivalente en la convención colectiva.


### 4.15.2 Maestro de convenciones
- RF-16.1: Registrar cada convención o pacto colectivo con: tipo de acuerdo, sindicato(s) parte, fecha de suscripción, período de vigencia (las convenciones son por períodos de 1 a 2 años renovables), fecha de depósito en MinTrabajo y número de radicado.
- RF-16.2: Parametrizar los conceptos convencionales de cada acuerdo: nombre del concepto, base de cálculo (salario básico, IBC, días laborados, valor fijo por escalas), periodicidad de pago (mensual, semestral, anual, al cumplir hitos), y si el concepto constituye salario o no.
- RF-16.3: Gestionar múltiples convenciones simultáneas en una misma entidad cuando hay más de un sindicato, con sus respectivos conjuntos de conceptos y coberturas independientes.
- RF-16.4: Alertas automáticas de vencimiento: 90 días antes del vencimiento de la convención para activar el proceso de renegociación y 30 días para escalar la alerta.


### 4.15.3 Cobertura y afiliación
- RF-16.5: El sistema determina automáticamente qué empleados son beneficiarios de cada convención o pacto, basándose en: afiliación sindical activa (campo RF-01.11), sindicato al que pertenece el empleado, y si el sindicato es mayoritario (extensión automática a todos los empleados).
- RF-16.6: Cuando el sindicato supera el umbral del 33.3% de los trabajadores, el sistema activa la extensión automática de los beneficios convencionales a todos los empleados y genera la alerta de cobro de cuota sindical a los no sindicalizados beneficiados.
- RF-16.7: Los empleados no sindicalizados que se beneficien de la convención por extensión deben pagar la cuota sindical ordinaria. El sistema calcula y deduce esta cuota automáticamente de su nómina.
- RF-16.8: La adhesión voluntaria de un empleado no sindicalizado a una convención o pacto queda registrada con fecha, documento de adhesión y versión del acuerdo al que se adhiere.


### 4.15.4 Conceptos extralegales más frecuentes en convenciones

| Concepto convencional | Descripción típica | ¿Constituye salario? |
| --- | --- | --- |
| Prima extralegal semestral | Días adicionales de salario por semestre (p.ej. 15 a 30 días extra) | Depende del texto convencional |
| Prima de antigüedad convencional | Porcentaje adicional del salario por años de servicio (puede diferir de la legal) | Generalmente salarial |
| Auxilio de alimentación extralegal | Valor adicional al subsidio de alimentación legal | No salarial si así lo pactan |
| Auxilios por calamidad doméstica | Valor fijo o días de salario por muerte de familiar, enfermedad grave, etc. | No salarial |
| Auxilio de estudio | Subsidio para el empleado o sus hijos para educación | No salarial |
| Auxilio de calzado y vestido extralegal | Entregas adicionales a las 3 dotaciones legales o su equivalente en dinero | No salarial |
| Prima de vacaciones extralegal | Días adicionales de salario al iniciar vacaciones, por encima de los 15 días legales | Depende del texto |
| Permiso sindical remunerado | Días pagados para actividades del sindicato — presidentes, dignatarios | Salarial |
| Auxilio de transporte extralegal | Valor adicional al auxilio de transporte legal | No salarial habitualmente |
| Bonificación por productividad o eficiencia | Pago condicionado a metas — frecuente en trabajadores oficiales | Depende del texto convencional |


- RF-16.9: Cada concepto convencional tiene parametrizado si constituye salario o no, ya que esto determina si entra en la base de cesantías, prima de servicios, vacaciones e IBC de SS.
- RF-16.10: El motor de conceptos (M02) procesa los conceptos convencionales exactamente igual que los legales, con sus fórmulas, bases de cálculo, vigencias y condiciones de aplicación. La única diferencia es que su origen es el acuerdo colectivo y su cobertura está restringida a los beneficiarios del acuerdo.
- RF-16.11: Si un concepto convencional coincide en nombre con un concepto legal (p.ej. prima de servicios extralegal además de la prima de servicios legal), el sistema los gestiona como conceptos separados, ambos visibles en el desprendible de pago con sus respectivas denominaciones.


### 4.15.5 Vigencias y retroactivos
- RF-16.12: Las convenciones colectivas tienen efectos retroactivos desde la fecha de presentación del pliego de peticiones si la negociación supera el período inicial pactado. El sistema calcula automáticamente los retroactivos correspondientes a los empleados beneficiarios desde la fecha de retroactividad pactada.
- RF-16.13: El cálculo de retroactivos genera una nómina adicional con la diferencia entre lo pagado y lo que debió pagarse según la nueva convención, con todos los impactos en SS, retención en la fuente y nómina electrónica DIAN.
- RF-16.14: Al vencer una convención y antes de que se suscriba la nueva, los conceptos extralegales se mantienen vigentes en las condiciones de la última convención suscrita (ultraactividad convencional — Corte Suprema de Justicia).


---


## 4.16 M17 — Ciclo de Pre-nómina y Aprobación

El ciclo de pre-nómina permite al área de talento humano calcular la nómina de un período tantas veces como sea necesario, revisar los resultados, realizar ajustes en novedades y volver a calcular, antes de que el jefe de nómina apruebe definitivamente el período. Una vez aprobado, el período queda bloqueado y no puede ser reliquidado.


> **Principio fundamental del ciclo**
> Un período en estado ABIERTO puede ser pre-liquidado N veces. Cada pre-liquidación genera un snapshot comparativo con la anterior para identificar diferencias.
> Una vez el jefe de nómina aprueba la pre-nómina, el período pasa a CERRADO. En estado CERRADO no se puede reliquidar ni modificar novedades. Cualquier corrección posterior requiere una nómina de ajuste en el período siguiente.


### 4.16.1 Estados del período de nómina

| Estado | Quién lo activa | Acciones permitidas | Acciones bloqueadas |
| --- | --- | --- | --- |
| ABIERTO | Sistema al inicio del período | Ingreso de novedades, pre-liquidación (N veces), ajustes, comparativos | Ninguna |
| EN REVISIÓN | Jefe de nómina al lanzar la última pre-liquidación | Revisión de la pre-nómina, generación de reportes comparativos, aprobación o rechazo | Modificación de novedades sin reabrir al estado ABIERTO |
| APROBADO / CERRADO | Jefe de nómina — acción irreversible con doble confirmación | Consultas históricas, generación de desprendibles, exportación de archivos PILA y DIAN | Modificación de cualquier dato, nueva liquidación, cambio de novedades |
| AJUSTE PENDIENTE | Sistema — cuando se detecta error post-cierre | Creación de nómina de ajuste en el período siguiente | Modificación del período original cerrado |


- RF-17.1: Pre-liquidación ilimitada — el sistema permite ejecutar el motor de cálculo sobre el período activo tantas veces como el usuario requiera, sin restricción de número de intentos.
- RF-17.2: Snapshot comparativo — cada nueva pre-liquidación genera automáticamente un reporte de diferencias respecto a la pre-liquidación anterior, mostrando empleado por empleado qué cambió, en qué concepto y por cuánto. Esto facilita identificar el impacto de cada ajuste de novedades.
- RF-17.3: Historial de pre-liquidaciones — el sistema conserva todas las versiones de pre-liquidación del período con su fecha, hora, usuario que la ejecutó y el resumen de totales. El usuario puede consultar cualquier versión anterior para comparar.
- RF-17.4: Proceso de aprobación — el jefe de nómina revisa la última pre-liquidación, y si está de acuerdo ejecuta la aprobación. El sistema solicita doble confirmación explícita antes de cerrar el período, advirtiendo que la operación es irreversible.
- RF-17.5: Nómina de ajuste post-cierre — si se detecta un error después del cierre (p.ej. una novedad que no se ingresó a tiempo), el sistema permite crear una nómina de ajuste asociada al período original. La nómina de ajuste se procesa en el período siguiente, con referencia explícita al período que corrige. Genera nómina electrónica DIAN de ajuste y planilla N de corrección PILA.
- RF-17.6: Alertas de consistencia pre-cierre — antes de permitir la aprobación, el sistema ejecuta un checklist de validación: todos los empleados activos tienen novedades procesadas, no hay incapacidades pendientes de transcripción, no hay embargos activos sin procesar, los valores de SS están dentro de rangos esperados, y la variación vs. el período anterior no supera umbrales configurables (p.ej. alerta si la nómina total varía más de 15% sin justificación).
- RF-17.7: Reapertura controlada — en casos excepcionales, el administrador del sistema puede reabrir un período cerrado, pero solo con doble autorización (jefe de nómina + administrador) y con registro obligatorio en el log de auditoría de la justificación. La reapertura revierte el período a estado EN REVISIÓN.


---


## 4.17 M18 — Portal de Operadoras de Libranza

El portal de operadoras es un módulo de acceso externo controlado que permite a los bancos, cooperativas y fondos de empleados que operan libranzas con la entidad gestionar el ciclo completo de sus descuentos: ingreso de nuevas libranzas, consulta de estado de descuentos, conciliación de pagos mensuales y reporte de novedades, sin necesidad de intervención manual del área de nómina para cada operación rutinaria.


### 4.17.1 Acceso y autenticación del portal
- RF-18.1: Cada entidad operadora registrada (banco, cooperativa, fondo) tiene un acceso independiente al portal, identificada por su código RUNEOL y autenticada mediante usuario/contraseña + token OTP. El acceso es estrictamente read/write sobre los datos de sus propias libranzas — no puede consultar datos de otras operadoras ni datos generales de nómina de la entidad pagadora.
- RF-18.2: El portal está disponible en modo web y vía API REST documentada, para que las operadoras con capacidad tecnológica puedan automatizar el intercambio de información sin intervención manual.


### 4.17.2 Funcionalidades del portal

| Funcionalidad | Descripción | Flujo de aprobación |
| --- | --- | --- |
| Registro de nueva libranza | La operadora carga los datos de la libranza (empleado, cuota, cuotas totales, fecha inicio, cuenta destino) con la autorización firmada del empleado como adjunto | El sistema valida automáticamente el cupo disponible. Si hay cupo, queda en estado PENDIENTE DE ACTIVACIÓN para revisión del área de nómina. El jefe de nómina aprueba o rechaza con justificación. |
| Consulta de estado de descuentos | La operadora consulta en tiempo real el estado de cada libranza activa: cuotas pagadas, cuotas pendientes, último período descontado, saldo estimado | Sin flujo de aprobación — solo lectura |
| Reporte mensual de descuentos | Al cierre de cada período, la operadora descarga el reporte de descuentos aplicados a sus empleados en ese período, con el detalle para aplicar en su sistema de cartera | Generado automáticamente al cierre del período — disponible para descarga inmediata |
| Conciliación de pagos | La operadora registra los pagos recibidos de la entidad (giros bancarios) y los concilia contra los descuentos reportados por el sistema. Las diferencias quedan en un módulo de gestión de discrepancias | Las discrepancias > umbral configurado requieren revisión y aprobación de la entidad pagadora |
| Ingreso de novedades | La operadora reporta novedades sobre sus libranzas: cancelación anticipada (paz y salvo), cambio de cuota (si aplica por la naturaleza variable del crédito), cambio de cuenta destino | Todas las novedades quedan en estado PENDIENTE hasta ser validadas y aprobadas por el área de nómina antes del próximo cierre de período |
| Solicitud de suspensión temporal | La operadora puede solicitar la suspensión temporal de una libranza por razones pactadas en el convenio (p.ej. período de gracia pactado en el crédito) | Requiere aprobación explícita del jefe de nómina. Si se aprueba, se suspende sin penalidad para la entidad pagadora. |


- RF-18.3: Panel de conciliación mensual — al cierre de cada período, el sistema genera automáticamente un estado de cuenta por operadora con: total descuentos aplicados, número de empleados afectados, monto total girado, y listado de libranzas suspendidas ese período con el motivo. La operadora confirma la recepción del giro y marca la conciliación como reconciliada o con discrepancia.
- RF-18.4: Gestión de discrepancias — cuando hay diferencia entre el monto girado por la entidad y el monto reconocido por la operadora, se abre automáticamente un caso de discrepancia con un número de radicado. Cada parte puede agregar documentos soporte. El caso cierra cuando ambas partes confirman el monto correcto o escalan a resolución manual.
- RF-18.5: Notificaciones automáticas a la operadora — el sistema notifica por correo electrónico y/o API push cuando: se activa o rechaza una nueva libranza, se suspende una cuota (con motivo), el empleado se retira de la entidad (con saldo pendiente), y al cierre de cada período con el resumen de descuentos aplicados.


---


## 4.18 M19 — Módulo de Conciliación y Ajuste Manual de Parafiscales

Uno de los problemas operativos más frecuentes en la gestión de nómina colombiana es la diferencia entre los valores de SS y parafiscales calculados por el sistema de nómina y los valores que resultan al cargar el archivo en las plataformas de los operadores PILA. Estas diferencias se originan principalmente en criterios de redondeo distintos, tratamiento de novedades y la aproximación del IBC al múltiplo de 100 superior que aplican los operadores.


> **Causas principales de discrepancia nómina vs. PILA**
> 1. Redondeo del IBC: el operador PILA aproxima el IBC al múltiplo de 100 superior más cercano; el sistema de nómina puede calcularlo al peso exacto.
> 2. Redondeo del aporte: los operadores redondean cada aporte al múltiplo de 100 superior; la nómina puede calcular sin redondeo o con redondeo al peso.
> 3. Novedades de período parcial: incapacidades, ingresos y retiros generan IBCs diferenciados que el operador puede interpretar de forma distinta.
> 4. Diferencia en la base de parafiscales vs. base de SS: algunos conceptos entran en la base total de nómina (parafiscales) pero no en el IBC individual (SS).
> 5. Exoneraciones: empleados que cruzan el umbral de 10 SMLMV en el período generan inconsistencias si el operador aplica la exoneración con criterio distinto al del sistema.


### 4.18.1 Flujo de conciliación
1. El sistema de nómina genera el archivo PILA al cierre del período con los valores calculados por el motor de nómina.
1. El responsable carga el archivo en el operador PILA. Si el operador rechaza el archivo o genera una prefactura con valores diferentes, descarga el reporte de diferencias del operador.
1. El responsable accede al módulo de conciliación PILA del sistema, ingresa los valores reportados por el operador para cada empleado y tipo de aporte (salud, pensión, ARL, SENA, ICBF, caja).
1. El sistema calcula automáticamente la diferencia empleado por empleado, concepto por concepto, y muestra un reporte de conciliación con las discrepancias identificadas y su causa probable.
1. Para cada discrepancia, el responsable puede: aceptar el valor del operador (y el sistema registra el ajuste con justificación), o mantener el valor del sistema (y documentar la razón del rechazo del ajuste del operador).
1. El sistema regenera el archivo PILA con los valores ajustados y lo marca como versión conciliada. Este archivo es el que se carga definitivamente al operador para el pago.


### 4.18.2 Ajuste manual de IBC y aportes
- RF-19.1: El módulo permite ajustar manualmente el IBC de cualquier empleado para cualquier tipo de aporte (salud, pensión, ARL, parafiscales) en el período actual, antes del cierre definitivo de la planilla PILA.
- RF-19.2: El ajuste manual requiere obligatoriamente: usuario que lo realiza, fecha y hora, tipo de ajuste (redondeo, novedad especial, criterio de exoneración diferente, otro), valor original del sistema, valor ajustado, y observación libre de justificación. Este registro es inmutable y forma parte del log de auditoría del período.
- RF-19.3: El sistema distingue entre el valor liquidado en nómina (base para el desprendible del empleado, la contabilidad y la retención en la fuente) y el valor ajustado para PILA (base para el pago al operador). Ambos valores quedan registrados y son trazables.
- RF-19.4: El módulo soporta ajustes masivos por regla: por ejemplo, redondear todos los IBCs al múltiplo de 100 superior (simulando el criterio del operador) y aplicar ese redondeo de forma global antes de generar el archivo PILA. Esta regla es configurable por período y no afecta los valores de nómina.
- RF-19.5: Reporte de diferencias acumuladas — el sistema lleva un histórico de las diferencias entre valores de nómina y valores PILA por período, por tipo de aporte y por empleado. Este reporte permite identificar patrones recurrentes (p.ej. siempre hay diferencia de $X en pensión para empleados con salario variable) y ajustar la parametrización del motor de cálculo para reducirlas estructuralmente.
- RF-19.6: Planilla N de corrección — cuando se detectan errores en períodos ya pagados a través del operador PILA, el sistema genera automáticamente el archivo de planilla N de corrección con las diferencias a pagar o compensar, siguiendo el formato de la Resolución 2388 de 2016.


## 4.19 M20 — Liquidación de Mesada Pensional Dividida

Cuando un pensionado tiene más de un beneficiario de sustitución pensional activo, la mesada total se divide entre los beneficiarios según las cuotas asignadas. Cada beneficiario recibe su parte y las prestaciones que se causen sobre esa parte (retención en la fuente, deducciones autorizadas) se calculan sobre el valor individual de su cuota, no sobre la mesada total del pensionado.


> **Principio fundamental**
> La mesada del pensionado es el valor total reconocido. Si hay sustitución pensional activa, ese valor se divide entre los beneficiarios según las cuotas del M07.
> Cada beneficiario es tratado como un receptor independiente: su desprendible, su retención en la fuente, sus deducciones autorizadas y su certificado de ingresos se calculan sobre su cuota individual.
> El pensionado original deja de ser el 'pagado' — los beneficiarios son los nuevos titulares del pago.


### 4.19.1 Estructura de la mesada dividida

| Escenario | Cuotas | Cálculo de prestaciones | Generación de desprendibles |
| --- | --- | --- | --- |
| Pensionado vivo — sin sustitución | 100% pensionado | Retención, deducciones y SS sobre la mesada completa | Un desprendible al pensionado |
| Sustitución total — pensionado fallecido, 2 beneficiarios | 50% cónyuge + 50% hijo menor | Retención de cada uno sobre su cuota individual. Si el hijo es menor, quien lo representa cobra su cuota sin retención autónoma | Un desprendible por beneficiario |
| Sustitución parcial — cuotas en % | Ej: 60% cónyuge + 40% hijo con invalidez | Retención calculada individualmente sobre la cuota de cada uno | Un desprendible por beneficiario activo |
| Cuotas en valor fijo | Ej: $800.000 cónyuge + saldo hijo | Retención sobre el valor fijo individual de cada uno | Un desprendible por beneficiario activo |
| Cuota en suspenso (controversia judicial) | Ej: 50% activo + 50% en suspenso | Se calcula y provisiona el valor en suspenso — no se paga hasta fallo | Un desprendible al beneficiario activo; comprobante de provisión por el valor en suspenso |


- RF-20.1: El sistema calcula la retención en la fuente de forma independiente para cada beneficiario, usando su cuota individual como base del ingreso mensual. Un beneficiario con cuota pequeña puede estar por debajo del umbral de retención aunque la mesada total supere el umbral.
- RF-20.2: Las deducciones autorizadas por escrito (libranzas, fondos de empleados, cuotas voluntarias) de cada beneficiario se gestionan sobre su propia cuota. El límite de endeudamiento del 50% del neto se calcula sobre la cuota individual, no sobre la mesada total.
- RF-20.3: Los embargos judiciales sobre la mesada del pensionado fallecido se aplican al valor total de la mesada antes de dividirla entre beneficiarios, respetando los topes legales sobre el total. El sistema distribuye el impacto del embargo proporcionalmente entre los beneficiarios activos o según lo ordene el auto judicial.
- RF-20.4: El certificado de ingresos y retenciones anual (para declaración de renta) se genera individualmente por cada beneficiario, reflejando exclusivamente su cuota y las retenciones aplicadas sobre ella.
- RF-20.5: Cuando una cuota está expresada en porcentaje, el sistema la convierte automáticamente al valor en pesos en cada período, aplicando el reajuste anual de la mesada. Las cuotas en valor fijo se ajustan según lo que establezca el acto administrativo de reconocimiento.
- RF-20.6: La suma total girada a todos los beneficiarios más la cuota en suspenso si hay controversia debe ser siempre igual al valor total de la mesada reconocida. El sistema valida este invariante antes de cada cierre de período de nómina de pensionados.


---


## 4.20 M21 — Aumentos Salariales, Retroactivos e Histórico de Salarios

El módulo de aumentos salariales gestiona el ciclo completo de los incrementos de remuneración: desde el decreto del porcentaje de aumento (colectivo o individual) hasta la liquidación del retroactivo con todos sus impactos en prestaciones sociales, seguridad social y nómina electrónica DIAN. El histórico de salarios es la columna vertebral que garantiza que cualquier reliquidación de períodos anteriores use siempre el salario correcto para ese período específico.


> **Contexto normativo del retroactivo salarial en Colombia**
> Los decretos salariales anuales del sector público nacional rigen retroactivamente desde el 1 de enero del año correspondiente, aunque se expidan en marzo, mayo o junio (Decretos 293/2024, 611/2025, entre otros).
> Por mandato legal, el retroactivo debe tenerse en cuenta para liquidar: cesantías (reliquidación y giro al fondo en máx. 2 meses), aportes a SS y parafiscales (reliquidaciones mensuales, giro en máx. 2 meses), y todas las prestaciones causadas en el período retroactivo.
> La mora en el pago de SS adicional por retroactivo genera intereses de mora de pleno derecho (Ley 100/1993).


### 4.20.1 Tipos de aumento salarial

| Tipo | Descripción | Cobertura | Fecha efectiva típica |
| --- | --- | --- | --- |
| Decreto anual sector público | Porcentaje único aplicado a todas las asignaciones básicas de la escala vigente. Fórmula: nuevo salario = salario actual × (1 + %) | Todos los empleados públicos según campo de aplicación del decreto | 1 de enero — decreto expedido en marzo-junio |
| Aumento colectivo por convención | Porcentaje o valor fijo pactado en la convención colectiva para todos los sindicalizados (y no sindicalizados si aplica extensión) | Beneficiarios del acuerdo colectivo según M16 | Fecha pactada en la cláusula de la convención |
| Aumento individual por acto administrativo | Modificación puntual del salario de un empleado específico por ascenso, reclasificación, encargo definitivo, o corrección de escala | Un solo empleado | La fecha del acto administrativo |
| Nivelación salarial | Ajuste de empleados que quedaron por debajo del nuevo piso de la escala tras un decreto general | Empleados afectados por el nuevo mínimo | Misma fecha de vigencia del decreto |
| Corrección de error de nómina | Ajuste al salario pagado incorrectamente en períodos anteriores con el salario correcto | Un solo empleado | Desde la fecha del error |


### 4.20.2 Proceso de aplicación del aumento colectivo con retroactivo
1. El administrador registra el aumento en el sistema: tipo de aumento (decreto / convención / individual), porcentaje o valor, fecha de vigencia retroactiva (ej. 1 enero), fecha de decreto o acto que lo ordena, y cobertura (todos los empleados / grupo específico / un empleado).
1. El sistema calcula automáticamente los nuevos salarios para todos los empleados afectados y muestra una tabla de comparación: empleado, salario anterior, salario nuevo, diferencia mensual. El jefe de nómina revisa y aprueba el cambio antes de que se aplique.
1. Una vez aprobado, el sistema actualiza el histórico de salarios de cada empleado con la nueva asignación básica y su fecha de vigencia exacta.
1. El sistema calcula el retroactivo período por período: para cada mes entre la fecha de vigencia retroactiva y el mes actual, calcula la diferencia entre lo pagado con el salario anterior y lo que debió pagarse con el salario nuevo. Esta diferencia es el valor del retroactivo de cada período.
1. Con el retroactivo calculado, el sistema reliquida automáticamente: cesantías adicionales por los meses retroactivos, aportes adicionales a SS y parafiscales por cada mes retroactivo (generando planillas N de corrección PILA por cada período), y retención en la fuente adicional si aplica.
1. El sistema genera la nómina de retroactivo como una nómina adicional del período corriente, con referencia a los períodos que cubre. Esta nómina genera su propio XML de nómina electrónica DIAN con los valores de retroactivo discriminados.
1. El jefe de nómina revisa el resumen del retroactivo (total a pagar por concepto, total de reliquidaciones SS, impacto en cesantías) y confirma para ejecutar el pago.

- RF-21.1: La fórmula del retroactivo mensual es: (salario nuevo − salario anterior) / 30 × días laborados en ese período, más el impacto proporcional en todos los conceptos que tienen como base el salario (horas extras, gastos de representación, bonificaciones salariales).
- RF-21.2: El sistema reliquida las cesantías causadas en los períodos retroactivos y calcula la diferencia que debe girarse al fondo de cesantías. Genera la instrucción de giro al fondo dentro del plazo legal de 2 meses.
- RF-21.3: Para cada período retroactivo, el sistema genera una planilla N de corrección PILA con los IBCs adicionales por el diferencial de salario, permitiendo el pago del mayor aporte a SS y parafiscales al operador.
- RF-21.4: Empleados retirados con retroactivo pendiente: si un empleado se retiró después de la fecha de vigencia retroactiva pero antes de la expedición del decreto, el sistema identifica el caso y calcula el retroactivo que le corresponde, notificando al área de nómina para procesar el pago adicional a ese ex-empleado.


### 4.20.3 Historial de salarios

El historial de salarios es un registro cronológico e inmutable de todos los cambios de remuneración de cada empleado. Es el único registro autorizado para reliquidar prestaciones de períodos anteriores.


| Campo del historial | Descripción |
| --- | --- |
| Fecha de vigencia desde | Fecha exacta desde la cual aplica el salario (día/mes/año) |
| Fecha de vigencia hasta | Fecha hasta la cual aplica — nulo si es el salario vigente actual |
| Asignación básica mensual | Valor de la AB en ese período de vigencia |
| Factores salariales vigentes | Lista de factores salariales activos y sus valores en ese período |
| Tipo de cambio | Decreto anual / aumento convención / acto administrativo individual / corrección |
| Documento soporte | Número y fecha del decreto, resolución o acto administrativo que ordenó el cambio |
| Usuario que lo registró | Trazabilidad del operador que ingresó el cambio al sistema |
| Retroactivo aplicado | Si el cambio generó retroactivo: los períodos cubiertos, el total pagado y la fecha de pago |


- RF-21.5: El historial de salarios es de solo lectura una vez que el período al que pertenece está cerrado. No puede modificarse retroactivamente sin un proceso de corrección con doble autorización y log de auditoría.
- RF-21.6: Cualquier liquidación de prestaciones sociales (prima, cesantías, vacaciones, liquidación definitiva) consulta automáticamente el historial de salarios para determinar qué salario usar en cada período de causación, sin requerir intervención manual del usuario.
- RF-21.7: El sistema emite una alerta cuando detecta que el salario vigente de un empleado está por debajo del salario mínimo legal vigente del año en curso, para que el área de nómina gestione la nivelación.
- RF-21.8: Aumento individual por acto administrativo: el sistema permite modificar el salario de un empleado específico con una fecha de vigencia exacta, un número de acto administrativo como soporte, y una justificación. El cambio impacta solo a ese empleado y desde la fecha indicada.


---


## 4.21 M22 — Módulo de Reportes, Análisis y Experiencia de Usuario

El módulo de reportes cubre toda la necesidad de información gerencial, operativa y de auditoría del sistema de nómina. El diseño de la experiencia de usuario parte de un principio central: el proceso de liquidación de nómina debe ser lo más sencillo posible para el responsable, con el mínimo de pasos manuales, máxima asistencia del sistema y flujos guiados para cada operación crítica.


### 4.21.1 Catálogo de reportes

| Reporte | Descripción | Agrupación disponible | Formato de salida |
| --- | --- | --- | --- |
| Nómina consolidada | Totales de devengos, deducciones y neto por período para todos los empleados o un grupo | Centro de costo, dependencia, tipo de nómina, cargo, nivel | Excel, PDF, pantalla |
| Nómina detallada por concepto | Valor de cada concepto (salario, horas extras, prima, cesantías, SS, etc.) por empleado y por período | Empleado, concepto, centro de costo, dependencia | Excel, PDF |
| Desprendible de pago individual | Comprobante detallado de devengos y deducciones de un empleado en un período específico | Un empleado — un período | PDF imprimible, envío por correo electrónico |
| Desprendibles masivos | Generación y envío masivo de desprendibles a todos los empleados activos de un período | Todos o por grupo | PDF por lote, correo masivo con adjunto individual |
| Análisis de variaciones | Comparativo período a período de los totales de nómina, destacando variaciones porcentuales y en valores absolutos por concepto y por empleado | Período anterior vs. actual, por concepto, por centro de costo | Excel con semáforo visual, PDF |
| Reporte de novedades del período | Lista de todas las novedades ingresadas en el período: incapacidades, vacaciones, libranzas activadas, embargos aplicados, ingresos y retiros | Tipo de novedad, empleado, centro de costo | Excel, PDF |
| Costos laborales por centro de costo | Costo total del empleado (salario + SS empleador + parafiscales + prestaciones provisionadas) por dependencia o proyecto | Centro de costo, dependencia, cargo, período | Excel, PDF |
| Reporte de prestaciones provisionadas | Saldo acumulado de cesantías, prima, vacaciones e intereses pendientes de pago, con proyección al siguiente vencimiento | Por empleado, por tipo de prestación, global entidad | Excel, PDF |
| Reporte de embargos activos | Estado de todos los embargos vigentes: tipo, valor, acumulado descontado, saldo pendiente, juzgado | Por empleado, por categoría de embargo | Excel, PDF |
| Reporte de libranzas por operadora | Estado de libranzas de cada operadora: activas, suspendidas, canceladas, cuotas pagadas, saldo estimado | Por operadora, por empleado | Excel, API, plano |
| Histórico de salarios | Trazabilidad de todos los cambios salariales de un empleado o de todos los empleados en un rango de fechas | Por empleado, por tipo de cambio, por período | Excel, PDF |
| Reporte PILA conciliado | Comparativo valores de nómina vs. valores ajustados para PILA, con diferencias y justificaciones | Por empleado, por tipo de aporte, por período | Excel, PDF |
| Reporte de nómina electrónica DIAN | Estado de transmisión de documentos: transmitidos, pendientes, rechazados, con CUNE por empleado | Por período, por estado de transmisión | Pantalla, Excel |
| Reporte de retroactivos | Detalle de retroactivos pagados por empleado, período cubierto, valor de salario anterior vs. nuevo, conceptos reliquidados | Por empleado, por período cubierto | Excel, PDF |
| Presupuesto de gastos de personal | Proyección mensual del costo de nómina para el año, con comparativo ejecución vs. presupuesto | Por rubro presupuestal, por centro de costo | Excel, PDF |


### 4.21.2 Análisis de variaciones

El reporte de análisis de variaciones es una herramienta gerencial de primer nivel. Compara automáticamente dos períodos consecutivos y genera un semáforo de alertas:

- Variación verde: cambio dentro del rango esperado (configurable, p.ej. ±5% para nóminas estables).
- Variación amarilla: cambio entre el umbral verde y un umbral superior (p.ej. entre 5% y 15%), que requiere revisión pero no es necesariamente un error.
- Variación roja: cambio que supera el umbral superior o que contradice expectativas (p.ej. salario de un empleado bajó sin justificación, o el total de embargos aumentó un 200%).
- RF-22.1: El análisis de variaciones está disponible a nivel de concepto individual (¿por qué subió la nómina de este empleado?), a nivel de centro de costo (¿qué dependencia tiene la mayor variación?), y a nivel global de la entidad.
- RF-22.2: El usuario puede hacer clic en cualquier variación para ver el detalle: qué novedades la explican, qué empleados la generan, y si hay un registro de auditoría que la justifique.


### 4.21.3 Diseño de la experiencia de usuario

El sistema está diseñado para que el proceso de liquidación mensual sea fluido, guiado y con el mínimo de fricción posible. La filosofía de diseño se resume en tres principios:


> **Principios de diseño UX del sistema**
> 1. GUIADO: El sistema lleva al usuario por el flujo correcto. En lugar de formularios vacíos, el usuario ve wizards de pasos con indicadores de progreso, validaciones en tiempo real y sugerencias contextuales.
> 2. CONVERSACIONAL: El asistente IA (M15) está disponible en todo momento como el camino más rápido para cualquier operación. El usuario puede hablar con el sistema en lugar de buscar menús.
> 3. PREVENTIVO: El sistema valida y alerta antes, no después. Los errores se detectan al ingresar la novedad, no al cerrar la nómina.


### 4.21.4 Flujo guiado de liquidación mensual

El dashboard principal del sistema de nómina muestra al jefe de nómina el estado del período activo con un checklist visual del progreso:


| Paso | Nombre | Estado posible | Descripción |
| --- | --- | --- | --- |
| 01 | Apertura del período | Pendiente / Completado | El sistema abre automáticamente el nuevo período al día siguiente del cierre del anterior |
| 02 | Ingreso de novedades | En progreso / Completo con alertas | Incapacidades, vacaciones, ingresos, retiros, libranzas nuevas, embargos nuevos — con validación en tiempo real |
| 03 | Pre-liquidación inicial | Pendiente / Ejecutada | Primera ejecución del motor de cálculo — genera snapshot base |
| 04 | Revisión de alertas | Alertas pendientes / Sin alertas | El sistema presenta todas las alertas: variaciones anómalas, embargos sin procesar, incapacidades pendientes, cupos excedidos |
| 05 | Ajustes y re-preliquidación | N/A | El usuario corrige las alertas y reliquida tantas veces como necesite |
| 06 | Revisión pre-nómina | Pendiente / Revisada | El jefe de nómina revisa el reporte de variaciones y el consolidado del período |
| 07 | Aprobación y cierre | Pendiente / Cerrado | Cierre definitivo con doble confirmación — genera desprendibles, PILA y DIAN automáticamente |
| 08 | Conciliación PILA | Pendiente / Conciliada | Carga al operador, recepción de prefactura, conciliación de diferencias (M19) |
| 09 | Transmisión DIAN | Pendiente / Transmitida | Firma y envío automático del XML de nómina electrónica |
| 10 | Cierre financiero | Pendiente / Completado | Generación de asientos contables, reporte al sistema contable, PAC |


- RF-22.3: El dashboard muestra en tiempo real el estado de cada uno de los 10 pasos con indicador visual (círculo gris = pendiente, amarillo = en progreso, verde = completado, rojo = con error). El jefe de nómina ve de un vistazo en qué paso está el proceso y qué falta.
- RF-22.4: Cada paso tiene un botón de acción directo desde el dashboard: no es necesario navegar a otro módulo para ejecutar la siguiente acción. El flujo guiado lleva al usuario de un paso al siguiente.
- RF-22.5: El ingreso de novedades tiene validación en tiempo real: al registrar una incapacidad, el sistema valida inmediatamente que el empleado está activo, que las fechas son coherentes, y que no hay conflicto con vacaciones programadas. Si hay un problema, lo muestra antes de guardar.
- RF-22.6: Los desprendibles de pago se generan automáticamente al cierre del período y quedan disponibles en el portal de autogestión del empleado. El sistema puede configurarse para enviarlos automáticamente por correo electrónico al cerrar el período.
- RF-22.7: El asistente IA (M15) está integrado en el flujo guiado: en cada paso, el sistema sugiere acciones conversacionales. Por ejemplo, en el paso de novedades, el sistema muestra: "¿Quiere ingresar novedades de este período? Puede decirme directamente qué novedades tiene."


### 4.21.5 Portal de autogestión del empleado
- RF-22.8: Cada empleado tiene acceso a un portal individual donde puede consultar: sus desprendibles de pago históricos, su saldo de vacaciones en tiempo real, el estado de sus libranzas activas (cuotas pagadas, saldo estimado), sus incapacidades del año, y su certificado de ingresos y retenciones.
- RF-22.9: El empleado puede solicitar desde el portal: programación de vacaciones (queda como solicitud pendiente de aprobación por su jefe), consulta de su cupo de endeudamiento disponible, y descarga de certificados laborales y de ingresos.
- RF-22.10: El portal del empleado está diseñado para dispositivos móviles. El empleado no necesita instalar una app — accede desde el navegador del celular con su usuario y contraseña.


---


## 4.22 Actualización M15 — Casos de Uso del Asistente IA para Aumentos y Reportes

Con los módulos M21 y M22 incorporados, el asistente IA amplía su cobertura a las operaciones de aumentos salariales, retroactivos y generación de reportes. Estos son los comandos adicionales que el sistema debe interpretar y ejecutar:


| Categoría | Ejemplos de instrucciones en lenguaje natural |
| --- | --- |
| Aumentos salariales colectivos | "Aplica el decreto salarial 2026 con un aumento del 9.5% retroactivo desde el 1 de enero" / "Aplica el aumento de convención del 8% para todos los sindicalizados vigente desde el 15 de febrero" |
| Aumentos individuales | "Actualiza el salario del empleado CC 12345 a $4.200.000 a partir del 1 de marzo por resolución de ascenso 045" / "¿Cuál es el salario histórico del empleado CC 8888 en el último año?" |
| Cálculo de retroactivos | "Calcula el retroactivo del decreto 2026 para todos los empleados" / "¿Cuánto le corresponde de retroactivo al empleado CC 55500 desde enero hasta hoy?" / "Muéstrame el retroactivo de cesantías que hay que reliquidar" |
| Reportes de nómina | "Genera el consolidado de nómina de enero por centro de costo" / "Dame el detallado de concepto de horas extras de la segunda quincena" / "Envía los desprendibles de pago de todos los empleados por correo electrónico" |
| Análisis de variaciones | "Compara la nómina de enero contra la de diciembre y muéstrame qué cambió" / "¿Por qué subió tanto la nómina del área de sistemas este mes?" / "Quién tuvo la mayor variación salarial este mes" |
| Estado del período | "¿En qué paso está el proceso de nómina de este mes?" / "¿Qué alertas tiene pendientes la pre-nómina de la primera quincena?" / "¿Cuántos empleados tienen novedades sin procesar?" |
| Presupuesto y proyecciones | "¿Cuánto va a costar la nómina del primer trimestre con el nuevo salario?" / "Proyecta el impacto del aumento del 9% en el presupuesto de gastos de personal del año" |


- RF-22.11: El asistente IA puede generar y mostrar reportes directamente en el chat, sin necesidad de abrir un módulo separado. El usuario puede pedir un reporte, recibirlo en la conversación como tabla o resumen, y luego pedir exportarlo a Excel o PDF.
- RF-22.12: El asistente IA puede ejecutar el proceso completo de aumento salarial colectivo con retroactivo guiando al usuario paso a paso: primero muestra el resumen del impacto (cuánto sube cada empleado, cuánto es el retroactivo total, cuántas planillas PILA de corrección se generan), espera la confirmación, y luego ejecuta todo el proceso.
- RF-22.13: Si el usuario intenta aplicar un aumento que generaría salarios por debajo del SMLMV, el asistente rechaza la operación y explica el motivo antes de proceder, sugiriendo la corrección necesaria.


---


## 4.23 M23 — Arquitectura Multi-Agente de Nómina

El motor de procesamiento del sistema de nómina está diseñado como un sistema de agentes de IA especializados, cada uno con una función específica y bien delimitada, orquestados por un agente central que interpreta las instrucciones del usuario, descompone las tareas y coordina los resultados. Esta arquitectura permite paralelismo, especialización, auditabilidad de cada decisión y escalabilidad horizontal.


> **Principio de diseño de la arquitectura multi-agente**
> Cada agente tiene una sola responsabilidad, un contexto acotado y herramientas específicas. Ningún agente toma decisiones fuera de su dominio.
> El agente orquestador nunca ejecuta operaciones directamente — delega siempre a los agentes especializados y consolida sus resultados para presentarlos al usuario.
> Toda operación irreversible requiere confirmación humana explícita, independientemente de qué agente la proponga. Los agentes pueden recomendar pero no ejecutar sin aprobación del usuario autenticado.


### 4.23.1 Catálogo de agentes

| Código | Nombre | Responsabilidad principal | Herramientas disponibles |
| --- | --- | --- | --- |
| A0 | Orquestador | Recibe lenguaje natural del usuario, interpreta la intención, descompone en tareas, enruta a los agentes especializados, consolida resultados y presenta resumen al usuario | Todos los agentes especializados como herramientas. Historial de conversación. Parámetros del sistema activo. |
| A1 | Agente de Novedades | Gestión de todas las novedades del período: incapacidades, vacaciones, ingresos, retiros, libranzas nuevas, embargos nuevos, cambios de EPS/AFP, nóminas adicionales | API de novedades. Validación de reglas de negocio. Calendario laboral. Registro de empleados activos. |
| A2 | Agente Preliquidador | Ejecuta el motor de cálculo sobre el período activo, genera el snapshot de resultados, compara contra la preliquidación anterior y genera el reporte de diferencias | Motor de cálculo. Historial de snapshots. Reglas de cada módulo (M01-M22). Parámetros normativos vigentes. |
| A3 | Agente Validador | Ejecuta el checklist de validación pre-cierre: embargos sin procesar, incapacidades pendientes de transcripción, empleados sin IBC, variaciones anómalas, cupos excedidos | Reglas de validación configurables. Umbrales de alerta. Log de embargos activos. Estado de novedades del período. |
| A4 | Agente Auditor | Analiza las nóminas cerradas en busca de anomalías: valores estadísticamente inusuales, conceptos aplicados incorrectamente, patrones de error recurrentes, inconsistencias entre módulos | Histórico de nóminas. Modelos estadísticos de detección de anomalías. Reglas de auditoría configurables. Acceso de solo lectura a todas las tablas. |
| A5 | Agente Aprobador | Gestiona el flujo de aprobación y cierre definitivo del período: verifica que el validador haya dado OK, solicita confirmación al jefe de nómina, ejecuta el cierre y desencadena la generación de documentos | Estado del período. Motor de cierre. Generador de desprendibles. Transmisión DIAN. Generación PILA. |
| A6 | Agente de Reportes | Genera todos los reportes del catálogo (M22): consolidados, detallados, análisis de variaciones, desprendibles masivos, proyecciones, históricos | Motor de reportes. Catálogo de plantillas. Exportadores Excel/PDF. API de correo masivo. |
| A7 | Agente de Aumentos | Gestiona los ciclos de aumento salarial: aplica decretos colectivos, calcula retroactivos período por período, reliquida cesantías y SS, genera planillas N de corrección | Historial de salarios. Motor de retroactivos. Generador planillas N. Parámetros de decreto vigente. |
| A8 | Agente de Migración | Procesa los archivos de carga de nóminas históricas (Excel, TXT, exportaciones de otros sistemas), extrae y mapea conceptos, valida empleados, depura inconsistencias | Parser de Excel/TXT. Mapeador de conceptos. Validador de empleados. Motor de historización. |


### 4.23.2 Flujo de orquestación
- RF-23.1: El orquestador A0 recibe la instrucción del usuario en lenguaje natural y determina qué agentes deben activarse y en qué orden. Para tareas simples activa un solo agente; para tareas complejas (ej. cierre de período) activa una secuencia: A1 → A2 → A3 → A4 → A5.
- RF-23.2: Los agentes se comunican a través de un bus de mensajes con cola de tareas. Cada tarea tiene un estado: pendiente, en progreso, completada, bloqueada. El orquestador monitorea el estado de todas las tareas activas y actúa cuando alguna se bloquea o falla.
- RF-23.3: Los agentes pueden operar en paralelo cuando sus tareas son independientes. Por ejemplo, A6 puede generar reportes de un período ya cerrado mientras A1 procesa novedades del período siguiente, sin interferencia.
- RF-23.4: Cada agente genera un registro de su ejecución: qué tarea recibió, qué datos consultó, qué reglas aplicó, qué resultado produjo, y si encontró alguna excepción. Este registro forma parte del log de auditoría inmutable del sistema.
- RF-23.5: Si un agente no puede completar su tarea (datos insuficientes, regla ambigua, excepción no manejada), escala al orquestador con una descripción del problema. El orquestador puede resolver la ambigüedad consultando al usuario o puede activar un agente secundario de diagnóstico.
- RF-23.6: El agente auditor A4 opera de forma continua en segundo plano, no solo al cierre. Puede generar alertas sobre anomalías en cualquier momento del período, incluyendo durante el ingreso de novedades.


### 4.23.3 Modelo de confirmación humana

Los agentes pueden recomendar, calcular y preparar, pero nunca ejecutan operaciones irreversibles sin confirmación explícita del usuario autenticado en la interfaz de chat o en el dashboard:


| Tipo de operación | Agente que la propone | Confirmación requerida |
| --- | --- | --- |
| Pre-liquidación (reversible) | A2 Preliquidador | No requiere confirmación — se ejecuta automáticamente cuando el usuario lo solicita o cuando el período está listo |
| Ingreso de novedad estándar | A1 Novedades | Confirmación simple (un clic) para novedades individuales; confirmación con resumen para cargas masivas |
| Cierre definitivo del período | A5 Aprobador | Doble confirmación explícita: primera confirmación inicia el proceso, segunda confirmación irreversible ejecuta el cierre |
| Aplicación de aumento salarial colectivo | A7 Aumentos | Confirmación con resumen de impacto: N empleados afectados, retroactivo total, reliquidaciones SS |
| Carga masiva de migración | A8 Migración | Confirmación por etapa: extracción, validación, y carga definitiva son tres pasos independientes con confirmación en cada uno |
| Generación y envío masivo de desprendibles | A6 Reportes | Confirmación con lista de destinatarios y período antes de ejecutar el envío masivo |


---


## 4.24 M24 — Arquitectura Multi-Empresa (Multi-Tenant)

El sistema gestiona simultáneamente las nóminas de múltiples empresas en una única base de datos, con aislamiento total de datos entre empresas y parametrización independiente por empresa y por tipo de nómina. Esta arquitectura permite a I&T operar como un proveedor SaaS de nómina para múltiples clientes con una sola instancia del sistema.


### 4.24.1 Modelo de datos multi-tenant

> **Principio de aislamiento total**
> Cada empresa tiene un Tenant ID único. Todos los datos (empleados, nóminas, parámetros, reportes, logs) están etiquetados con este ID.
> Un usuario autenticado en la Empresa A no puede bajo ninguna circunstancia consultar, modificar ni ejecutar operaciones sobre datos de la Empresa B.
> El aislamiento es a nivel de base de datos (Row Level Security), a nivel de API (JWT con claim de tenant) y a nivel de agentes (cada agente recibe en su contexto solo los datos del tenant del usuario activo).


- RF-24.1: Cada empresa (tenant) tiene su propio conjunto de parámetros: tipo de empresa, régimen aplicable (público/privado/mixto), calendario de nómina, banco pagador, configuración de exoneraciones parafiscales, y conexiones a sistemas externos propios (SIIF, sistema contable, etc.).
- RF-24.2: Dentro de cada empresa, los tipos de nómina son independientes entre sí: planta, pensionados, ESE, temporal. Cada tipo de nómina tiene su propio conjunto de conceptos activos, período corriente, estado del flujo de liquidación y configuración de agentes.
- RF-24.3: Los agentes de IA operan con scope de tenant: cuando el orquestador recibe una instrucción, inyecta automáticamente el Tenant ID y el tipo de nómina activo en el contexto de todos los agentes que activa, garantizando que los resultados sean exclusivamente de esa empresa y esa nómina.
- RF-24.4: El administrador del sistema (I&T) tiene un rol super-admin que puede consultar métricas agregadas de todos los tenants (para operaciones de soporte) pero nunca puede ver datos individuales de empleados o valores de nómina de un tenant sin autorización expresa del cliente.
- RF-24.5: Cada empresa tiene su propia tabla de parametrización normativa: si la Empresa A aplica el decreto salarial del orden nacional y la Empresa B aplica una convención colectiva con escala diferente, ambas coexisten en el mismo sistema con sus propias reglas sin interferencia.
- RF-24.6: Los reportes y análisis de variaciones son siempre dentro del scope del tenant. El sistema nunca mezcla datos de diferentes empresas en un reporte, ni siquiera para comparaciones de benchmarking (esto requeriría anonimización explícita y autorización expresa).


### 4.24.2 Gestión de múltiples períodos simultáneos
- RF-24.7: El sistema puede tener simultáneamente períodos activos en diferentes estados para diferentes empresas y tipos de nómina: la Empresa A puede estar cerrando su nómina de planta de enero mientras la Empresa B está procesando novedades de la primera quincena de febrero.
- RF-24.8: El dashboard del jefe de nómina muestra el estado de todos los períodos activos de su empresa (si gestiona más de un tipo de nómina), con indicación clara de cuáles están en preliquidación, cuáles en revisión y cuáles cerrados.


---


## 4.25 M25 — Módulo de Migración de Nóminas Históricas

El módulo de migración permite cargar al sistema la información de nóminas liquidadas en sistemas anteriores, tanto para mantener el historial de prestaciones y salarios como para garantizar la continuidad en el cálculo de conceptos que dependen de tiempo acumulado. La carga se gestiona en tres etapas independientes: extracción y mapeo, validación y depuración, y carga definitiva.


### 4.25.1 Formatos de entrada soportados

| Formato | Descripción | Proceso de extracción |
| --- | --- | --- |
| Excel (.xlsx / .xls) | Archivo de nómina exportado desde el sistema anterior o construido manualmente según plantilla de migración | El agente A8 detecta automáticamente la estructura del archivo (encabezados, filas de empleado, columnas de concepto) y propone un mapeo inicial de conceptos |
| Texto plano (.txt / .csv) | Archivo de ancho fijo o delimitado por coma/punto y coma, típico de exportaciones de sistemas legacy colombianos (sistemas AS/400, COBOL, etc.) | El agente A8 analiza el formato del archivo, detecta el tipo de delimitador, identifica registros de cabecera y de detalle, y construye el modelo de datos |
| Exportación estructurada del sistema anterior | XML, JSON o formato propietario del sistema que se reemplaza, si el proveedor anterior puede generar una exportación | Importación directa con validación de esquema. El mapeador de conceptos cruza los códigos del sistema anterior con los códigos del sistema nuevo |
| Plantilla estándar de migración I&T | Archivo Excel con estructura predefinida por I&T para estandarizar la carga cuando no hay exportación automática del sistema anterior | Importación directa sin necesidad de mapeo — la plantilla ya usa la estructura interna del sistema |


### 4.25.2 Etapa 1 — Extracción y mapeo de conceptos
- RF-25.1: El agente A8 extrae del archivo cargado todos los conceptos que encuentra (identificados por nombre de columna, código o descripción) y los presenta al usuario en una tabla de mapeo con tres columnas: concepto detectado en el archivo, concepto equivalente propuesto por el sistema, y estado (mapeado/sin mapear/ambiguo).
- RF-25.2: Para conceptos comunes (salario básico, auxilio de transporte, horas extras, salud, pensión, prima de servicios, cesantías, etc.), el sistema propone el mapeo automáticamente con alta confianza. Para conceptos extralegales o específicos del cliente, solicita que el usuario confirme o asigne manualmente el concepto correspondiente.
- RF-25.3: El usuario puede ajustar cualquier mapeo propuesto antes de proceder. El sistema guarda este mapeo como una configuración reutilizable para futuros archivos del mismo cliente, de forma que la segunda carga no requiere volver a mapear los mismos conceptos.
- RF-25.4: Si el archivo contiene conceptos que no tienen equivalente en el sistema (conceptos de un acuerdo extralegal que el cliente no declaró o conceptos de un régimen especial no soportado), el agente los marca como NO MAPEADOS y presenta un resumen antes de continuar. El usuario puede decidir ignorarlos (se pierden en la migración), crearlos como conceptos nuevos, o detener la carga para resolver el mapeo primero.


### 4.25.3 Etapa 2 — Validación y depuración de empleados
- RF-25.5: Antes de cargar los registros históricos, el sistema valida cada empleado del archivo contra el maestro de empleados: verifica que la cédula exista, que los datos básicos (nombre, fecha de ingreso, cargo) coincidan, y que no haya duplicados.
- RF-25.6: Los empleados del archivo histórico que no existen en el maestro se presentan en una lista de discrepancias con tres opciones: crear el empleado en el maestro (para empleados activos que aún no habían sido ingresados), asociar el registro histórico a un empleado existente con diferente identificación (por ejemplo, cambio de cédula por extranjerización), o marcar como empleado retirado sin registros activos (para historiales de empleados ya desvinculados).
- RF-25.7: El sistema detecta y reporta inconsistencias frecuentes en archivos históricos: salarios negativos, fechas fuera de rango, conceptos con valor cero para todos los empleados (posible columna vacía), empleados que aparecen duplicados en el mismo período, y períodos con fechas que se solapan.
- RF-25.8: El usuario puede corregir las discrepancias directamente en la interfaz de migración, descargando el archivo de discrepancias en Excel, corrigiéndolo y volviendo a cargarlo, o marcando las filas problemáticas para excluirlas de esta carga y procesarlas manualmente después.


### 4.25.4 Etapa 3 — Carga definitiva e historización
- RF-25.9: Una vez que el usuario confirma que el mapeo de conceptos es correcto y que las discrepancias de empleados han sido resueltas (o marcadas como aceptadas conscientemente), el sistema ejecuta la carga definitiva. Esta operación es irreversible y requiere confirmación explícita.
- RF-25.10: Los registros históricos cargados se almacenan en un esquema diferenciado del de nóminas activas. El sistema los marca como HISTÓRICO-MIGRADO con la fecha de carga, el nombre del archivo fuente y el usuario que ejecutó la migración, para mantener la trazabilidad del origen de los datos.
- RF-25.11: Los valores históricos de salario se incorporan al historial de salarios de cada empleado (M21), con la fecha de vigencia correcta según el período de la nómina histórica. Esto garantiza que los cálculos de prestaciones que dependen del promedio de salarios del último año o del salario al momento de causación sean correctos desde el primer día de operación del nuevo sistema.
- RF-25.12: Los tiempos de servicio históricos se incorporan a la historia laboral de cada empleado (M04), actualizando los contadores de tiempo acumulado que determinan el derecho a quinquenios, prima de antigüedad, reconocimiento por permanencia y similares.
- RF-25.13: Después de la carga, el sistema genera un reporte de migración con: total de registros procesados, total de empleados migrados, conceptos mapeados y conceptos excluidos, valor total de nómina histórica por período, y discrepancias resueltas vs. pendientes. Este reporte sirve como constancia de la migración para efectos de auditoría.


### 4.25.5 Carga de archivos históricos para consulta
- RF-25.14: Adicionalmente a la migración funcional (que afecta los cálculos), el sistema permite cargar archivos históricos como documentos de referencia. Esto es útil cuando el cliente no quiere que los datos históricos afecten los cálculos actuales pero sí quiere poder consultar y comparar nóminas anteriores desde la misma interfaz.
- RF-25.15: Los archivos históricos de referencia se almacenan en formato normalizado y son accesibles mediante el agente de reportes A6. El jefe de nómina puede pedir al asistente IA: "Muéstrame la nómina de planta de marzo de 2023 del sistema anterior" y el sistema recupera el historial sin mezclarlo con los datos del sistema actual.


---


## 4.26 M26 — Dispersión de Pagos Bancarios

El módulo de dispersión genera los archivos planos bancarios para acreditar los valores netos de nómina en las cuentas de los empleados y para girar los descuentos de terceros a sus cuentas destino. Produce un archivo específico por banco pagador y tipo de pago, compatible con los portales de banca empresarial colombianos y con los sistemas ACH Colombia / Bre-B para pagos inmediatos.


### 4.26.1 Dispersión de netos a empleados

> **Principio del proceso**
> Al cierre y aprobación del período, el sistema conoce el valor neto a pagar a cada empleado. Con los datos bancarios registrados en el maestro de empleados, genera automáticamente un archivo de dispersión por banco origen.
> Si los empleados tienen cuentas en diferentes bancos, el sistema genera un archivo por cada banco de destino (inter-bancario vía ACH) o un único archivo consolidado según el convenio que tenga la entidad con su banco pagador.


| Banco | Formato soportado | Canal de carga | Observaciones |
| --- | --- | --- | --- |
| Bancolombia | PAB (portal SAT Bancolombia) / SAP (Sucursal Virtual Empresas) | Portal SAT o Sucursal Virtual Empresas | PAB para carga directa al portal; SAP para integración vía ERP. El sistema detecta cuál usar según la configuración del convenio. |
| Banco de Bogotá | Archivo plano TXT ancho fijo — layout Banco de Bogotá | Portal Empresarial Banco de Bogotá — dispersión de fondos | Permite abonos a cuentas de cualquier entidad financiera vía ACH |
| Davivienda | CSV/TXT formato Davivienda Empresas | DaviPlata Empresas / Davivienda Empresas | Acepta pagos a cuentas Davivienda y a otras entidades vía ACH |
| BBVA Colombia | TXT cifrado PGP para transmisión segura — BBVA Net Cash | BBVA Net Cash — módulo de nómina | Requiere configuración del certificado PGP para cifrado end-to-end |
| Banco Agrario | TXT ancho fijo — layout Banca Virtual Empresas | Banca Virtual Empresas — pagos masivos | Banco de referencia para entidades públicas territoriales |
| Banco Popular / Itaú | TXT formato ACH Colombia | Portal empresarial respectivo | Dispersión inter-bancaria vía ACH Colombia |
| ACH Colombia / Transfiya | XML PAIN.001 ISO 20022 o CSV Transfiya | API ACH Colombia o portal Transfiya | Para pagos inmediatos a cualquier entidad — liquidación en segundos vía Bre-B desde oct/2025 |
| Otros bancos | TXT genérico ACH Colombia ancho fijo | Portal del banco | El sistema usa el layout estándar ACH si no hay convenio específico con el banco |


- RF-26.1: El sistema genera el archivo de dispersión automáticamente al aprobar y cerrar el período. El tesorero lo descarga, lo carga en el portal bancario y confirma el envío en el sistema. Esta confirmación desencadena el registro contable del pago.
- RF-26.2: Cada línea del archivo de dispersión contiene: número de identificación del empleado, nombre, tipo de cuenta (ahorros/corriente), número de cuenta, código del banco de destino (código Banco de la República), valor a acreditar, fecha de pago, y referencia (número de nómina del período). El sistema valida que ningún valor sea cero ni negativo antes de incluir el registro.
- RF-26.3: El sistema alerta sobre empleados sin cuenta bancaria registrada o con datos bancarios incompletos antes de generar el archivo, para que el área de nómina gestione la información faltante. Los empleados sin cuenta se listan en un reporte de pagos pendientes.
- RF-26.4: El sistema genera un comprobante de dispersión por empleado (extractable individualmente) que muestra: período, valor bruto devengado, total deducciones desglosadas, valor neto acreditado, banco y últimos 4 dígitos de la cuenta destino.


### 4.26.2 Dispersión de descuentos a terceros
- RF-26.5: Al cierre del período, el sistema genera archivos de pago separados por cada tipo de tercero: operadoras de libranza (uno por operadora), administradoras de embargos judiciales (por juzgado y número de proceso), fondos de empleados y cooperativas, y UGPP para aportes parafiscales y SS (complementario a la planilla PILA).
- RF-26.6: El archivo de pago a operadoras de libranza incluye por registro: NIT de la operadora, código RUNEOL, valor total descontado en el período, número de empleados afectados, y desagregado por empleado (cédula, N° libranza, cuota descontada). El portal de operadoras (M18) recibe esta información automáticamente para la conciliación.
- RF-26.7: Los comprobantes de consignación judicial para embargos incluyen el número del proceso, el despacho judicial, el valor consignado, y la cuenta bancaria de la autoridad judicial (registrada en el maestro de embargos). El sistema los genera como documentos PDF firmados digitalmente para su envío al juzgado.
- RF-26.8: El sistema mantiene un estado de dispersión por período y por tipo de pago: GENERADO, ENVIADO AL BANCO, CONFIRMADO POR BANCO, RECHAZADO PARCIAL. Los rechazos parciales (p.ej. cuenta inexistente) quedan en una cola de reproceso con la causa del rechazo reportada por el banco.


---


## 4.27 M27 — Integración con Sistema Financiero Presupuestal

El módulo de integración presupuestal gestiona el ciclo completo de compromisos y pagos de nómina frente al sistema financiero y presupuestal de la entidad: solicitud del Certificado de Disponibilidad Presupuestal (CDP), expedición del Registro Presupuestal (RP), generación de órdenes de pago, e imputaciones contables automáticas por concepto y rubro según la parametrización de la entidad.


> **Aplicabilidad por tipo de entidad**
> Las entidades del orden nacional usan SIIF Nación (Sistema Integrado de Información Financiera del Ministerio de Hacienda). La integración es vía API REST del SIIF.
> Las entidades territoriales (municipios, departamentos, ESE) usan sistemas CHIP/SISFUT o sus propios sistemas financieros. La integración es por archivo plano o API según el sistema de cada entidad.
> Las entidades privadas usan su sistema contable (SAP, Siesa, World Office, etc.). La integración es por archivo de asientos contables en el formato que requiera el sistema de destino.
> La parametrización es por empresa-tenant: cada entidad configura su propio sistema financiero de destino, sus rubritos presupuestales y su plan de cuentas contable.


### 4.27.1 Ciclo CDP → RP → Orden de pago
1. Previo al cierre del período, el sistema calcula el valor total proyectado de la nómina (salarios, prestaciones a pagar en el período, parafiscales empleador). Con este valor solicita automáticamente o asiste al tesorero en la solicitud del CDP al sistema financiero.
1. El sistema financiero responde con el número del CDP y la confirmación de disponibilidad. El sistema de nómina registra el número del CDP en el período activo y lo asocia al cierre que se está preparando.
1. Al aprobar el cierre del período, el sistema genera automáticamente la solicitud del Registro Presupuestal (RP) al sistema financiero, con el valor exacto liquidado y el número del CDP como soporte. El RP compromete los recursos de forma definitiva.
1. Con el RP expedido, el sistema genera la(s) orden(es) de pago: una para el giro de netos a empleados, una para el pago de SS y parafiscales, y una por cada tipo de tercero (operadoras de libranza, juzgados, fondos). Cada orden de pago referencia el RP correspondiente.
1. Las órdenes de pago aprobadas por el ordenador del gasto desencadenan la generación de los archivos de dispersión bancaria (M26) y el registro de los asientos contables en el sistema financiero.

- RF-27.1: La integración con SIIF Nación opera vía API REST del Ministerio de Hacienda. El sistema de nómina actúa como sistema externo registrado en SIIF, con credenciales OAuth2 por entidad. Las transacciones viajan cifradas con TLS 1.3.
- RF-27.2: Para entidades territoriales sin API disponible, la integración opera por archivo plano: el sistema genera el archivo de interface según el formato del sistema financiero del cliente (CHIP, Helisa, Seven, Sap, World Office, etc.), que el tesorero carga en el sistema financiero. Los formatos son parametrizables y nuevos formatos pueden agregarse sin modificar el código base.
- RF-27.3: El sistema controla el estado de cada documento presupuestal generado: CDP (solicitado / aprobado / vencido), RP (generado / aprobado / liberado), orden de pago (generada / aprobada por ordenador / ejecutada / anulada). El cierre definitivo del período está condicionado a que el RP esté aprobado.
- RF-27.4: Si una orden de pago es rechazada o anulada después de que el período ya fue cerrado, el sistema abre automáticamente un caso de ajuste: registra la situación como PAGO PENDIENTE, notifica al jefe de nómina y al tesorero, y asiste en la generación de la orden de pago sustituta sin tener que reliquidar la nómina.


### 4.27.2 Imputaciones contables automáticas

El sistema genera los asientos contables de la nómina automáticamente al cierre del período, usando la parametrización de imputación contable definida por concepto de nómina y rubro presupuestal:


| Concepto de nómina | Cuenta débito típica | Cuenta crédito típica | Observaciones |
| --- | --- | --- | --- |
| Salarios y asignaciones básicas | Gastos de personal — salarios (cta. de gasto) | Sueldos por pagar (cta. por pagar) | Una línea por centro de costo si está configurado así |
| Horas extras y recargos | Gastos de personal — horas extras | Sueldos por pagar | Segregado del salario básico para control presupuestal |
| Prestaciones sociales (causación) | Gastos de personal — prestaciones sociales | Provisión prestaciones sociales (pasivo) | Se causan mensualmente aunque se paguen semestralmente o al retiro |
| Aportes empleador SS y parafiscales | Gastos de personal — cargas sociales | SS por pagar / Parafiscales por pagar | Separado por subsistema: salud, pensión, ARL, SENA, ICBF, caja |
| Cesantías consignadas al fondo | Provisión cesantías | Bancos (cuando se gira) | Diferencia entre la provisión acumulada y el valor girado |
| Retención en la fuente | Sueldos por pagar (reducción) | Retención en la fuente por pagar (pasivo) | Se paga a la DIAN mensualmente en el formulario 350 |
| Libranzas descontadas | Sueldos por pagar (reducción) | Libranzas por pagar a operadora | Una cuenta por operadora o una cuenta genérica con subcuentas |
| Embargos retenidos | Sueldos por pagar (reducción) | Embargos por pagar a juzgados | Una cuenta por proceso judicial activo |


- RF-27.5: La parametrización contable es por empresa-tenant y por plan de cuentas propio de cada entidad. El administrador configura la cuenta débito y crédito por concepto de nómina. Esta configuración puede ser global por tipo de concepto o específica por concepto individual.
- RF-27.6: El sistema soporta centros de costo: si la entidad tiene múltiples dependencias o proyectos, los asientos contables se generan segregados por centro de costo, imputando cada peso de gasto de personal a la dependencia correspondiente del empleado.
- RF-27.7: Los asientos contables generados se exportan en el formato requerido por el sistema contable de destino (archivo plano, XML, CSV, JSON) y se envían automáticamente a través de la API de integración o se ponen disponibles para descarga.


---


## 4.28 M28 — Certificados de Retención en la Fuente (Formulario 220)

El módulo genera el Certificado de Ingresos y Retenciones (Formulario 220) para cada empleado o pensionado al que se le hayan practicado retenciones en la fuente durante el año gravable, cumpliendo la obligación del artículo 378 del Estatuto Tributario. El plazo legal es el 31 de marzo del año siguiente al año gravable (Art. 667 E.T. sanciona el incumplimiento con el 5% sobre los valores no certificados).


> **Consistencia nómina electrónica ↔ Formulario 220**
> Los valores del Formulario 220 deben ser exactamente consistentes con la nómina electrónica transmitida a la DIAN durante el año gravable. La DIAN cruza ambas fuentes automáticamente — cualquier diferencia activa un proceso de fiscalización.
> El sistema garantiza esta consistencia porque genera el F220 directamente de los mismos datos que originaron los XML de nómina electrónica, sin recálculo manual.
> Atención: el F220 del año gravable 2025 (entregado antes del 31/03/2026) usa la UVT de 2025 ($49.799), NO la de 2026 ($52.374). El sistema aplica la UVT del año gravable automáticamente.


### 4.28.1 Contenido del Formulario 220

| Sección | Campos principales |
| --- | --- |
| Identificación del agente retenedor | NIT, razón social, dirección, ciudad, año gravable |
| Identificación del trabajador / pensionado | Número y tipo de documento, nombre completo, dirección |
| Ingresos brutos laborales | Salarios, comisiones, honorarios, viáticos permanentes, gastos de representación, bonificaciones salariales, horas extras, y demás pagos laborales gravados |
| Ingresos no constitutivos de renta | Aportes obligatorios a salud y pensión del empleado, indemnizaciones, pagos en especie no salariales |
| Deducciones y rentas exentas | Aportes voluntarios AFP/AFC, intereses crédito de vivienda (tope 100 UVT/mes), salud prepagada (tope 16 UVT/mes), dependientes (tope 10% / 32 UVT/mes), renta exenta 25% (tope 790 UVT/año) |
| Retenciones en la fuente practicadas | Total anual de retenciones practicadas mes a mes durante el año gravable |
| Prestaciones sociales | Prima de servicios, cesantías pagadas/consignadas, intereses de cesantías, vacaciones compensadas en dinero |
| Información para no obligados a declarar | Bloque de seis condiciones (patrimonio, ingresos, consumos, compras, consignaciones) que el empleado debe marcar para determinar si queda exonerado de declarar renta |


- RF-28.1: El sistema genera el F220 para todos los empleados que hayan recibido pagos en el año gravable, incluyendo los retirados durante el año. La obligación aplica incluso si el empleado trabajó solo un mes.
- RF-28.2: Generación masiva: el sistema genera todos los F220 del año gravable con un solo comando, los empaqueta en un ZIP organizado por empleado (un PDF por persona) y los deja disponibles para descarga masiva o envío automático por correo electrónico a cada empleado.
- RF-28.3: El F220 está disponible en el portal de autogestión del empleado para descarga inmediata en cualquier momento posterior al 1 de enero del año siguiente, sin necesidad de solicitarlo al área de nómina.
- RF-28.4: Para empleados con más de una vinculación en el mismo año gravable (reingreso), el sistema consolida todos los períodos en un único F220 anual, sumando los valores de cada vinculación.
- RF-28.5: El sistema emite una alerta el 1 de marzo de cada año recordando la obligación de generar y entregar el F220 antes del 31 de marzo, con el número de empleados pendientes de certificar.
- RF-28.6: Si después de generar el F220 se detecta un error en la nómina del año gravable (p.ej. un retroactivo que no se aplicó), el sistema permite generar un F220 corregido con el sufijo 'C' (corrección) y notifica al empleado de la versión actualizada.


---


## 4.29 M29 — Portal de Deducciones Tributarias del Empleado

El portal de deducciones permite que los empleados aporten los documentos soporte que les permiten disminuir la base de cálculo de la retención en la fuente mensual. El área de nómina revisa y valida los documentos, y el sistema recalcula automáticamente la base gravable del empleado con las deducciones aprobadas.


### 4.29.1 Deducciones configurables (valores 2026, UVT = $52.374)

| Deducción / Renta exenta | Tope legal | Soporte requerido | Vigencia del soporte |
| --- | --- | --- | --- |
| Salud prepagada / seguro de salud | Hasta 16 UVT/mes ($838.000) | Certificado de la empresa de medicina prepagada o póliza de seguro de salud con valor anual pagado | Vigente hasta el 15 de abril del año siguiente al gravable (el sistema lo acepta para el año en curso si fue emitido en el año anterior y no ha expirado) |
| Intereses crédito hipotecario / leasing habitacional | Hasta 100 UVT/mes ($5.237.400) | Certificado del banco o entidad financiera con los intereses y corrección monetaria pagados en el año | Si el inmueble está a nombre de dos personas, el sistema calcula la proporción correspondiente al empleado según lo declarado |
| Dependientes (hijos, padres, cónyuge) | Hasta 10% ingresos brutos, máx. 32 UVT/mes ($1.675.968) | Declaración juramentada firmada ante notario o registro civil. Hijos 18-23 años: certificado de estudios vigente. Hijos con discapacidad: certificado de Medicina Legal | Anual — la declaración juramentada debe renovarse cada año. El sistema notifica al empleado cuando está próxima a vencer. |
| Aportes voluntarios AFP / AFC | Hasta 30% ingresos laborales, tope 3.800 UVT/año ($198.821.200) | No requiere certificado — el sistema los registra directamente del aporte realizado al fondo/AFC | El empleado declara el monto a aportar voluntariamente; el sistema lo incluye automáticamente en la base |
| Renta exenta 25% (Art. 206 E.T.) | Tope 790 UVT/año ($41.375.460) | No requiere soporte — es automática sobre los pagos laborales | Automática — el sistema la aplica sin intervención del empleado |
| Límite global (Ley 2277/2022) | Deducciones + rentas exentas ≤ 40% del ingreso neto, máximo 1.340 UVT/año ($70.181.200) | No aplica soporte — es una restricción calculada automáticamente | El sistema aplica el límite automáticamente al consolidar todas las deducciones del empleado |


### 4.29.2 Flujo del portal de deducciones
1. El empleado accede al portal de autogestión (M22 RF-22.8), navega a la sección 'Mis deducciones de retención' y selecciona el tipo de deducción que quiere registrar.
1. El sistema le muestra el formulario correspondiente a esa deducción: el monto a deducir, las instrucciones del soporte requerido, y un campo de carga de documento (PDF, imagen). Para las deducciones automáticas (renta exenta 25%, aportes voluntarios ya realizados), el sistema muestra el valor aplicado sin requerir acción del empleado.
1. El empleado carga el documento soporte y confirma el monto declarado. El sistema registra la solicitud en estado PENDIENTE DE VALIDACIÓN.
1. El área de nómina recibe una notificación de la nueva solicitud. El validador revisa el documento: verifica que sea legible, que corresponda al año gravable activo, y que el monto declarado sea consistente con el soporte. Puede aprobar, rechazar con justificación, o solicitar un documento adicional.
1. Una vez aprobada la deducción, el sistema recalcula automáticamente la base gravable del empleado para el mes en curso y para los meses restantes del año, aplicando el procedimiento 1 o procedimiento 2 de retención según la configuración del empleado.
1. El empleado recibe una notificación de que su deducción fue aprobada y puede ver en su portal el impacto en la retención del mes: base gravable anterior, base gravable nueva, y diferencia en la retención mensual.

- RF-29.1: El sistema valida automáticamente que la suma de todas las deducciones aprobadas para el empleado no supere el límite del 40% del ingreso neto ni las 1.340 UVT anuales (Ley 2277/2022). Si la deducción solicitada supera el límite disponible, el sistema informa al empleado cuánto puede aprovechar efectivamente antes de que cargue el documento.
- RF-29.2: Los documentos cargados por el empleado son privados — solo los puede ver el empleado y el área de nómina autorizada. No son accesibles por otros empleados ni por el rol de directivo.
- RF-29.3: El sistema mantiene el historial de deducciones aprobadas de cada empleado por año gravable. Al generar el F220 (M28), las deducciones aprobadas en el portal se incluyen automáticamente en las casillas correspondientes del certificado.
- RF-29.4: Alertas de vencimiento de soportes — el sistema notifica al empleado con 30 días de anticipación cuando un soporte de deducción está próximo a vencer (p.ej. certificado de salud vigente hasta el 15 de abril). Si el soporte vence y el empleado no carga uno nuevo, la deducción se suspende automáticamente y la base gravable se recalcula.
- RF-29.5: El módulo incluye un simulador de retención accesible desde el portal del empleado: el empleado puede ingresar diferentes escenarios de deducciones y ver el impacto estimado en su retención mensual antes de comprometerse a cargar los documentos. Esto facilita que los empleados tomen decisiones informadas sobre sus aportes voluntarios a AFP/AFC.
- RF-29.6: El asistente IA (M15/M23-A1) puede responder preguntas sobre deducciones desde el chat del área de nómina: '¿Cuántos empleados tienen deducciones por vivienda activas este año?', '¿Cuánto es la retención estimada de CC 12345 si apruebo la deducción de salud prepagada que tiene pendiente?'.


---


# 5. Requerimientos No Funcionales

## 5.1 Precisión y exactitud del cálculo
- RNF-01: El motor de cálculo opera con 6 decimales en valores intermedios. El resultado final se redondea al peso inmediatamente superior (techo). No se usa truncamiento.
- RNF-02: Un período de nómina cerrado y aprobado es inmutable. Correcciones posteriores se procesan como documentos de ajuste con trazabilidad completa.
- RNF-03: El sistema produce resultados idénticos en cada recálculo del mismo período con los mismos datos de entrada.


## 5.2 Actualización normativa
- RNF-04: Parámetros normativos actualizables sin modificación de código en máximo 48h después de publicación oficial en el Diario Oficial.
- RNF-05: Historial completo de versiones de cada parámetro con su fecha de vigencia para reliquidaciones correctas de períodos anteriores.


## 5.3 Rendimiento y disponibilidad
- RNF-06: Liquidación completa de 10.000 empleados en menos de 5 minutos en condiciones de carga normal.
- RNF-07: Tiempo de respuesta para consultas individuales < 2 segundos en el P95.
- RNF-08: Disponibilidad del 99.5% mensual excluyendo mantenimientos programados con anticipación mínima de 48h.


## 5.4 Seguridad y privacidad
- RNF-09: Datos de nómina cifrados con AES-256 en reposo. Comunicaciones con TLS 1.3.
- RNF-10: Toda acción sobre datos de nómina genera registro de auditoría inmutable con usuario, fecha/hora, acción y datos antes/después.
- RNF-11: Acciones críticas (cierre período, activación embargo, retiro, aprobación liquidación) requieren doble factor de autenticación y autorización de un segundo usuario con rol supervisor.
- RNF-12: Cumplimiento Ley 1581/2012. Los datos de empleados no pueden usarse para fines distintos a la liquidación de nómina sin autorización explícita.


## 5.5 Trazabilidad y auditoría
- RNF-13: El módulo de embargos registra para cada período y empleado: orden de aplicación, montos calculados, suspensiones y sus causas.
- RNF-14: El módulo de libranzas mantiene log histórico de cada cálculo de cupo: salario base, deducciones, libranzas activas, cupo resultante, decisión.
- RNF-15: El historial laboral de cada persona es inmutable. No se pueden eliminar vinculaciones anteriores, solo marcarlas como inactivas con su fecha de retiro y acto administrativo.
- RNF-16: El módulo de convenciones colectivas mantiene historial de todas las versiones de cada acuerdo, sus beneficiarios activos en cada período, y los conceptos liquidados bajo cada versión.


## 5.6 Integración con sistemas externos

| Sistema | Dirección | Datos intercambiados | Frecuencia |
| --- | --- | --- | --- |
| PILA — Operadores de información | Salida | Archivo plano PILA con IBCs, novedades y aportes por empleado | Cada cierre de período |
| DIAN — Nómina electrónica | Salida | XML UBL 2.1 firmado digitalmente, uno por empleado por período | Primeros 10 días del mes siguiente |
| SIGEP — Sistema información empleado público | Bidireccional | Datos de vinculación, tiempo de servicio, planta de cargos | En tiempo real por eventos |
| SIIF Nación — MinHacienda | Salida | Solicitud PAC, registro presupuestal, comprobante de pago | Mensual — entidades orden nacional |
| Operadoras de libranza | Bidireccional | Recepción detalles de libranza; envío de reportes de descuento aplicado | Cada cierre de período |
| Sistema contable de la entidad | Salida | Asientos contables por concepto, tipo de nómina y fuente de financiación | Automático al cierre de período |
| API REST OpenAPI 3.0 | Bidireccional | Todos los módulos exponen endpoints documentados para integración | Tiempo real bajo demanda |


- RNF-17: El sistema expone una API REST documentada (OpenAPI 3.0) para integración con sistemas contables, presupuestales y de gestión documental.
- RNF-18: Para entidades del orden nacional que operan con SIIF Nación, el sistema genera automáticamente la solicitud de PAC y los datos de registro presupuestal.


## 5.7 Roles y permisos de usuario

| Rol | Permisos principales | Restricciones |
| --- | --- | --- |
| Administrador del sistema | Parametrización de entidades, cargos, tipos de nómina, parámetros normativos, convenciones colectivas | No puede ejecutar liquidaciones ni aprobar operaciones de nómina |
| Jefe de nómina | Cierre de períodos, aprobación de liquidaciones, activación de embargos, retiros de empleados, confirmación de operaciones del asistente IA | Requiere segundo factor de autenticación para operaciones irreversibles |
| Auxiliar de nómina | Ingreso de novedades, registro de libranzas, registro de incapacidades, consultas de estado | No puede cerrar períodos ni aprobar liquidaciones definitivas |
| Revisor / auditor | Acceso de solo lectura a todos los módulos, logs de auditoría, reportes comparativos | Sin acceso a datos de salarios individuales de directivos si así lo configura el administrador |
| Directivo | Acceso al resumen de nómina de su área, aprobación de programación de vacaciones de su equipo | Sin acceso a datos individuales de otros empleados |
| Asistente IA (M15) | Opera bajo el rol del usuario autenticado que lo invoca — hereda sus permisos y restricciones | No puede realizar operaciones que el usuario humano no pueda realizar |


---


# 6. Orden Global de Prelación de Descuentos

El siguiente orden es de obligatorio cumplimiento y no puede ser modificado por configuración ni por instrucción de ningún usuario del sistema.


| Prioridad | Concepto | Límite máximo | Base legal |
| --- | --- | --- | --- |
| 1° | Aportes SS obligatorios del empleado (salud + pensión + FSP) | Tarifas legales — sin límite de descuento | Ley 100/1993 |
| 2° | Embargo alimentos menores de edad | Hasta 50% salario total — incluye SMLMV | Ley 1098/2006 Art. 134 |
| 3° | Embargo alimentos otros beneficiarios | Hasta 50% salario total — incluye SMLMV | Art. 411 Código Civil |
| 4° | Embargo cooperativas legalmente autorizadas | Hasta 50% salario total — incluye SMLMV | Art. 156 CST |
| 5° | Embargo ordinario (bancos, DIAN, particulares) | Solo 20% del excedente sobre el SMLMV | Arts. 154-155 CST |
| 6° | Libranzas (descuento directo) | Hasta completar el 50% del neto — por antigüedad | Ley 1527/2012 |
| 7° | Cuota sindical | Monto pactado en estatutos — dentro del margen disponible | CST Art. 400 |
| 8° | Cuotas a fondos de empleados autorizados por escrito | Sin límite sobre cesantías/primas si es asociado | CST + estatutos del fondo |
| 9° | Otros descuentos autorizados por escrito | Dentro del margen disponible — sin afectar mínimo vital | Art. 149 CST |


> **Regla de protección del mínimo vital**
> En ningún caso — bajo ninguna combinación de descuentos — el empleado puede recibir menos del:
> • Salario mínimo legal: para embargos ordinarios (inembargabilidad absoluta del SMLMV para deudas con bancos y particulares).
> • 50% del salario: para embargos de alimentos y cooperativas.
> El sistema valida este invariante al final del algoritmo y ajusta automáticamente el descuento de menor prelación si es necesario.


---


# 7. Glosario de Términos Clave

| Término | Definición |
| --- | --- |
| Asignación básica mensual (AB) | Valor mensual básico señalado para cada cargo, sin considerar otros factores. Base de la mayoría de los cálculos prestacionales. |
| Factor salarial | Conceptos que por ley constituyen salario y sirven de base para el cálculo de prestaciones sociales (Art. 42 Decreto 1042/1978). |
| Factor no salarial | Conceptos expresamente excluidos del concepto de salario: prima técnica por evaluación, prima de coordinación, viáticos accidentales. |
| IBC | Ingreso Base de Cotización. Salario sobre el cual se calculan los aportes al sistema de SS. Excluye el auxilio de transporte. |
| Libranza | Descuento directo autorizado por el empleado para que el empleador deduzca de su salario cuotas de un crédito con una entidad operadora registrada en el RUNEOL. |
| Embargo | Medida cautelar decretada por autoridad judicial que ordena al empleador retener parte del salario o prestaciones del empleado para cubrir una deuda. |
| Prelación | Orden de prioridad legal en el que se aplican los diferentes descuentos cuando el salario no alcanza para todos. Determinado por la ley — no configurable. |
| Encargo | Situación administrativa en que un empleado ejerce temporalmente funciones de un cargo distinto al suyo, generalmente de mayor nivel jerárquico. |
| Convención colectiva | Acuerdo celebrado entre empleadores y sindicatos que establece condiciones de trabajo y beneficios adicionales a los legales (CST Arts. 467-481). |
| Pacto colectivo | Acuerdo similar a la convención pero celebrado con trabajadores no sindicalizados. No puede superar los beneficios de la convención colectiva vigente. |
| Extensión automática | Cuando el sindicato agrupa más de 1/3 de los trabajadores, los beneficios convencionales se extienden a todos los empleados sean o no sindicalizados (CST Art. 471). |
| Vacaciones anticipadas | Vacaciones otorgadas antes de que el empleado haya completado el año de servicio que genera formalmente el derecho. En sector público, solo proceden de forma colectiva. |
| Vacaciones colectivas | Vacaciones otorgadas simultáneamente a todos o un grupo de empleados por decisión del empleador, pudiendo ser anticipadas para quienes no hayan cumplido el año. |
| SMLMV | Salario Mínimo Legal Mensual Vigente. 2026: $1.750.905. |
| RUNEOL | Registro Único Nacional de Entidades Operadoras de Libranza. Administrado por el Ministerio de Hacienda. Requisito para operar descuentos por libranza. |
| CUNE | Código Único de Nómina Electrónica. Identificador asignado por la DIAN a cada documento de nómina electrónica transmitido correctamente. |
| Sustitución pensional | Transmisión del derecho pensional a los beneficiarios del pensionado fallecido, distribuida según órdenes de prelación legal. |
| Vigencia expirada | Mecanismo para pagar obligaciones laborales legalmente contraídas que no pudieron atenderse durante la vigencia presupuestal correspondiente. |
| Cuota sindical | Aporte ordinario que pagan los miembros activos de un sindicato. También aplica a no sindicalizados que se beneficien de una convención colectiva por extensión automática. |


---


---


# Apéndice A — Guía de Implementación con AI-DLC y Claude Code

Este apéndice convierte el PRD en insumos listos para Claude Code bajo la metodología AI-DLC (AI-Driven Development Lifecycle). Contiene el stack tecnológico definitivo, el grafo de dependencias entre módulos (DAG), la plantilla CLAUDE.md, y los quality gates por tipo de módulo. El objetivo es que Claude Code pueda trabajar de forma autónoma sobre cada Unit con criterios verificables y sin ambigüedad.


## A.1 Stack Tecnológico Definido

> **Principio AI-DLC: stack explícito = código sin ambigüedad**
> Claude Code genera código de mayor calidad cuando conoce el stack exacto. Un PRD que dice 'API REST' sin especificar el framework obliga al Builder a adivinar, lo que genera inconsistencias entre Units.
> El stack siguiente es la definición canónica del proyecto. Cualquier desviación requiere una decisión documentada en el PRD antes de ejecutar un Unit afectado.


### A.1.1 Backend

| Capa | Tecnología | Versión objetivo | Justificación |
| --- | --- | --- | --- |
| Lenguaje | Python | 3.12+ | Ecosistema maduro para finanzas, tipado fuerte con mypy, excelente soporte Claude Code |
| Framework API | FastAPI | 0.115+ | Async nativo, generación automática OpenAPI 3.1, tipado con Pydantic v2, rendimiento alto |
| Motor de cálculo de nómina | Python puro con Decimal | stdlib | Aritmética exacta obligatoria — sin float para valores monetarios. Decimal con precisión 6 decimales |
| ORM | SQLAlchemy | 2.0+ (async) | Soporte Row Level Security PostgreSQL, migraciones con Alembic, compatible con multi-tenant |
| Base de datos | PostgreSQL | 16+ | RLS nativo para multi-tenant, JSONB para parámetros variables, particionamiento por tenant |
| Cola de mensajes / bus de agentes | Redis + Celery | Redis 7 / Celery 5 | Cola de tareas para agentes, estados TTL, pub/sub para notificaciones en tiempo real |
| Autenticación | JWT + OAuth2 | JWT RS256 | Claims: tenant_id, empresa_id, nomina_id, rol. Refresh token rotativo. 2FA con TOTP |
| Caché | Redis | 7+ | Caché de parámetros normativos, sesiones de agentes IA, resultados de preliquidación |
| Generación de documentos | WeasyPrint + Jinja2 | — | PDFs: desprendibles, F220, comprobantes. Plantillas HTML → PDF de alta fidelidad |
| Generación XML DIAN | lxml + xmlsig | — | XML UBL 2.1 firmado con xmlsig (XML-DSig) para nómina electrónica |
| Archivos Excel/TXT dispersión | openpyxl + csv stdlib | — | Generación de archivos planos bancarios (PAB, TXT ancho fijo, CSV) |


### A.1.2 Frontend

| Capa | Tecnología | Versión | Justificación |
| --- | --- | --- | --- |
| Framework | Next.js (App Router) | 14+ | SSR para reportes pesados, RSC para dashboard, rutas tipadas, Turbopack |
| UI Components | shadcn/ui + Tailwind CSS | — | Componentes accesibles, tema configurable por empresa, dark mode nativo |
| Estado global | Zustand | 4+ | Liviano, sin boilerplate, compatible con RSC, persistencia de sesión de agentes |
| Formularios | React Hook Form + Zod | — | Validación isomórfica con los esquemas Pydantic del backend |
| Tablas / grids de nómina | TanStack Table v8 | — | Virtualización para nóminas de 10.000+ empleados, filtrado y agrupación client-side |
| Gráficos / variaciones | Recharts | 2+ | Semáforo de variaciones, histogramas de nómina, treemaps por centro de costo |
| Chat asistente IA | Vercel AI SDK + streaming | — | Streaming de respuestas del orquestador A0, historial de conversación persistente |


### A.1.3 Infraestructura y DevOps

| Capa | Tecnología | Notas |
| --- | --- | --- |
| Contenedores | Docker + Docker Compose (dev) / Kubernetes (prod) | Un pod por agente IA para escala independiente. Sidecar para logging. |
| CI/CD | GitHub Actions | Pipeline: lint → mypy → pytest → build → deploy. Quality gates automatizados. |
| Infraestructura como código | Terraform + AWS / GCP | Multi-region para alta disponibilidad. Backup automático PostgreSQL cada 6h. |
| Secretos | HashiCorp Vault o AWS Secrets Manager | Claves de firma DIAN, certificados bancarios, tokens JWT por tenant. |
| Monitoreo | OpenTelemetry + Grafana + Prometheus | Trazas distribuidas de cada llamada de agente. Alertas sobre latencia y errores. |
| Logs de auditoría | PostgreSQL + S3 (immutable) | Logs de nómina escritos en BD + archivados en S3 con object lock para inmutabilidad legal. |


---


## A.2 Grafo de Dependencias — DAG por Fase de Entrega

El DAG determina el orden en que Claude Code debe construir los módulos. Un módulo solo puede iniciarse cuando todos sus predecesores están en estado DONE y sus tests de integración pasan. Este grafo es el insumo directo para el comando /ai-dlc:execute.


> **Instrucción para Claude Code al ejecutar /ai-dlc:execute**
> Lee este DAG antes de construir cualquier Unit. Respeta el orden de fases. Dentro de la misma fase, los módulos sin dependencias entre sí pueden construirse en paralelo.
> Cada módulo es un Unit independiente con su propia rama git, sus propios tests, y su propio PR. El Integrator valida que funcionen juntos al cerrar cada fase.


| Fase | Módulos (Units) | Depende de | Puede paralelizarse con |
| --- | --- | --- | --- |
| Fase 0 — Fundamentos | M24 Multi-tenant BD + RLS\nM01 Maestro entidades y empleados\nM02 Motor de conceptos | Ninguno — arranque | M24, M01 y M02 son independientes entre sí |
| Fase 1 — Motor core | M04 Historia laboral\nM03 Encargos\nM05 Tipos de nómina paralelas | M01, M02, M24 | M04, M03 y M05 son independientes entre sí |
| Fase 2 — Ciclo de liquidación | M17 Pre-nómina y aprobación\nM13 Seguridad social y PILA\nM07 Sustitución pensional | M01, M02, M04, M05 | M17 y M13 son independientes. M07 requiere M01 |
| Fase 3 — Prestaciones y novedades | M08 Vacaciones\nM09 Incapacidades y licencias\nM12 Liquidación definitiva | M02, M04, M13, M17 | M08 y M09 son independientes. M12 requiere M08, M09, M13 |
| Fase 4 — Descuentos y terceros | M10 Libranzas\nM11 Embargos judiciales\nM20 Mesada pensional dividida | M01, M02, M12 | M10 y M11 son independientes. M20 requiere M07 |
| Fase 5 — Integraciones externas | M14 Nómina electrónica DIAN\nM26 Dispersión bancaria\nM27 Integración presupuestal | M12, M13, M17 | M14, M26 y M27 son independientes entre sí |
| Fase 6 — Salariales y tributario | M21 Aumentos y retroactivos\nM28 Formulario 220\nM29 Portal deducciones tributarias | M02, M12, M13, M14 | M21, M28 y M29 son independientes entre sí |
| Fase 7 — Colectivos y portal B2B | M16 Convenciones colectivas\nM18 Portal operadoras libranza\nM19 Conciliación parafiscales | M10, M13, M16* | M16 es prerequisito de M18. M19 requiere M13 |
| Fase 8 — Agentes IA y UX | M15 Asistente IA (A0)\nM23 Arquitectura multi-agente (A1-A8)\nM22 Reportes y UX\nM25 Migración histórica | Todas las fases 0-7 completadas | M22 y M25 son independientes. M23 envuelve a M15 |


- Nota sobre M16*: M16 Convenciones colectivas puede construirse en paralelo desde la Fase 5, pero M18 Portal operadoras depende de M16 y M10 en combinación.


## A.3 Plantilla CLAUDE.md — Contexto Persistente de Claude Code

El archivo CLAUDE.md se coloca en la raíz del repositorio y es leído por Claude Code al inicio de cada sesión. Proporciona el contexto de dominio, las convenciones del proyecto y las reglas de calidad que todos los agentes deben respetar. Es el equivalente al AGENTS.md de la metodología AI-DLC 2026.


> **Instrucciones de uso**
> Copia el contenido de esta sección en el archivo CLAUDE.md de la raíz del repositorio.
> Actualiza la sección 'Estado actual' al inicio de cada sesión de trabajo.
> Los agentes hatted (Builder, Reviewer, Red Team) leen este archivo automáticamente al ser instanciados.


| Sección CLAUDE.md | Contenido a incluir |
| --- | --- |
| # Proyecto | Sistema de Liquidación de Nómina Colombiana — I&T Barranquilla. SaaS multi-empresa para sector público y privado. Stack: FastAPI + PostgreSQL + Next.js. 29 módulos (M01-M29). Ver PRD v6.0 completo en docs/PRD_Nomina_Colombia_v8.0.md. |
| ## Dominio crítico | Nómina colombiana: CST + Decreto 1042/1978 + Ley 100/1993 + Ley 1527/2012 + Resolución DIAN 000013/2021. SMLMV 2026: $1.750.905. UVT 2026: $52.374. Toda aritmética monetaria usa Decimal(6). Nunca float para valores de nómina. |
| ## Convenciones de código | Python: snake_case, tipado estricto con mypy strict, docstrings en español para lógica de negocio. FastAPI: endpoints REST versionados /api/v1/. Modelos Pydantic con validators. SQLAlchemy async. Tests: pytest con fixtures por tenant. |
| ## Multi-tenant OBLIGATORIO | Toda consulta a BD incluye WHERE tenant_id = :tenant_id. RLS habilitado en PostgreSQL. JWT claims: {tenant_id, empresa_id, nomina_id, rol, sub}. Ningún endpoint omite la validación de tenant. |
| ## Aritmética de nómina | from decimal import Decimal, ROUND_CEILING. Precisión intermedia: 6 decimales. Redondeo final: ROUND_CEILING al peso. Nunca usar round() nativo de Python para valores monetarios. |
| ## Quality gates por Unit | 1) mypy --strict sin errores. 2) pytest -x con cobertura > 85%. 3) Ningún endpoint sin test de autenticación y tenant_id. 4) Reglas de negocio con test de caso límite (valor cero, valor máximo, período mixto). |
| ## Estado actual | [ACTUALIZAR al inicio de cada sesión] Fase actual: X. Último Unit completado: MXX. Rama activa: feature/MXX-nombre. PRs pendientes de review: [listar]. |
| ## Archivos de referencia | docs/PRD_Nomina_Colombia_v8.0.md — PRD completo. docs/domain-model.md — Glosario y entidades. docs/api-contracts/ — Specs OpenAPI por módulo. migrations/ — Migraciones Alembic por fase. |


## A.4 Quality Gates por Tipo de Módulo

Los quality gates son los criterios verificables que el hat Reviewer valida automáticamente antes de aprobar un Unit. Están diseñados para que Claude Code los ejecute sin intervención humana. Un Unit que no pase todos sus quality gates no puede avanzar a PR.


| Tipo de módulo | Quality gates obligatorios |
| --- | --- |
| Módulos de motor de cálculo (M02, M08, M12, M13, M21) | 1) Test de precisión decimal: resultado idéntico en 3 recálculos consecutivos. 2) Test de valor mínimo: salario = SMLMV produce IBC correcto. 3) Test de tope máximo: salario > 25 SMLMV aplica tope. 4) Test de período parcial: empleado con 15 días laborados produce proporcional correcto. 5) Ningún valor monetario usa float — mypy strict fuerza Decimal. |
| Módulos de integración externa (M13-PILA, M14-DIAN, M26, M27) | 1) Test con mock del sistema externo: respuesta OK, respuesta de error, timeout. 2) Archivo generado pasa validación de esquema (XSD para DIAN, layout bancario para dispersión). 3) Test de reintento automático tras fallo. 4) Ningún dato sensible en logs. |
| Módulos de acceso a datos (M01, M04, M24) | 1) Test de aislamiento de tenant: consulta de Empresa A no devuelve datos de Empresa B. 2) Test de RLS: query sin tenant_id genera error 403. 3) Test de inmutabilidad: UPDATE en tabla de historial genera error. 4) Índices definidos en migración — EXPLAIN ANALYZE < 50ms en dataset de 10.000 empleados. |
| Módulos de agentes IA (M15, M23) | 1) Test de confirmación HITL: operación irreversible sin confirmación retorna 'awaiting_confirmation'. 2) Test de scope de tenant en contexto del agente. 3) Test de log de auditoría: toda acción del agente genera registro con usuario, fecha, acción. 4) Test de rechazo de instrucción fuera de dominio del agente. |
| Módulos de UI / portal (M22, M29) | 1) WCAG AA: contraste > 4.5:1 en todos los textos. 2) Tabla de 10.000 filas renderiza en < 100ms (virtualización activa). 3) Formularios con validación Zod isomórfica con backend. 4) Responsive: funcional en 375px, 768px, 1280px. |
| Módulos de migración (M25) | 1) Test con archivo de 1.000 empleados: procesado en < 60 segundos. 2) Test de idempotencia: cargar el mismo archivo dos veces produce cero duplicados. 3) Test de rollback: fallo en etapa 3 no deja datos parciales en BD. 4) Test de aislamiento: migración de Empresa A no contamina datos de Empresa B. |


## A.5 Hat Workflows Recomendados por Tipo de Módulo

| Tipo de módulo | Hat workflow AI-DLC | Justificación |
| --- | --- | --- |
| Motor de cálculo (M02, M08, M12, M13, M21) | TDD: Test Writer → Implementer → Refactorer → Reviewer | La lógica de nómina colombiana es densa y normativa. TDD garantiza que cada regla tenga su test antes de que el código exista, evitando que el Builder adivine el comportamiento correcto de casos límite. |
| Módulos de seguridad (M24 RLS, autenticación, roles) | Adversarial: Planner → Builder → Red Team → Blue Team → Reviewer | La seguridad multi-tenant es crítica. Red Team busca inyecciones de tenant_id, acceso cross-tenant, y elevación de privilegios. Blue Team cierra cada vulnerabilidad encontrada antes de que el Reviewer apruebe. |
| Integraciones externas (M13, M14, M26, M27) | Default + mocks: Planner → Builder → Reviewer | Usar mocks detallados de PILA, DIAN y bancos definidos en docs/api-contracts/. El Builder implementa contra los mocks; los tests de integración real se ejecutan en un ambiente separado con credenciales reales. |
| Módulos de agentes IA (M15, M23) | Adversarial — con foco en HITL | Red Team intenta hacer que los agentes ejecuten operaciones irreversibles sin confirmación, salten la validación de tenant, o accedan a datos fuera de su scope. Blue Team refuerza las barreras. |
| UI / portales (M22, M29) | Design: Planner → Designer → Reviewer | El Designer produce wireframes y tokens de diseño antes de que el Builder escriba JSX. La plantilla de diseño del proyecto (shadcn/ui + Tailwind) se inyecta en el contexto del Designer. |
| Módulos de migración (M25) | Hypothesis para debugging de datos | Para cada archivo de cliente real con datos sucios, usar Observer → Hypothesizer → Experimenter → Analyst para diagnosticar y corregir problemas de mapeo sin tocar el código base. |


---


---


# Apéndice B — Auditoría Integral para Generación de Código con AI-DLC

Este apéndice es el resultado de la auditoría integral del PRD v7.0 como Chief Product Architect, Lead Software Architect y AI Systems Engineer. Su propósito es transformar el PRD en insumo de precisión máxima para generación autónoma de código productivo con Claude Code bajo AI-DLC, eliminando toda ambigüedad que obligue al Builder a hacer suposiciones.


## B.1 Hallazgos de Auditoría y Correcciones

| Área auditada | Hallazgo | Severidad | Corrección en este apéndice |
| --- | --- | --- | --- |
| Arquitectura técnica | Stack definido en Apéndice A pero falta el patrón arquitectónico formal: bounded contexts, eventos de dominio, circuit breakers, scheduler | ALTA | Sección B.2: Arquitectura técnica objetivo |
| Motor de reglas M02 | RF bien descritos pero sin DSL formal, sin JSON Schema de conceptos, sin definición de evaluación topológica | ALTA | Sección B.3: Especificación técnica del Rule Engine |
| Modelo de datos | Entidades descritas en prosa pero sin DDL, sin cardinalidades formales, sin índices explícitos | ALTA | Sección B.4: Modelo canónico de dominio |
| State machines | M17 define estados del período pero sin máquinas de estado formales para libranza, embargo, incapacidad, DIAN | MEDIA | Sección B.5: State machines y workflows |
| Criterios de aceptación | 195 RF sin criterios Given/When/Then — el Builder no puede generar tests autónomamente | ALTA | Sección B.6: Criterios de aceptación BDD |
| Test Master Suite | Sin suite de pruebas maestras con inputs/outputs esperados para escenarios críticos | ALTA | Sección B.7: Test Master Suite |
| API Contracts | OpenAPI mencionado como RNF pero sin endpoints, schemas ni códigos HTTP definidos | ALTA | Sección B.8: API Contracts |
| Análisis de riesgo IA | Sin clasificación de riesgo de generación automática por módulo | MEDIA | Sección B.9: Mapa de riesgo IA |
| Circuit breaker / retry | Integraciones externas (DIAN, PILA, bancos) sin políticas de retry ni circuit breaker | MEDIA | Sección B.2.4: Resiliencia |
| Eventos de dominio | Bus de agentes mencionado pero sin catálogo de eventos de dominio formal | MEDIA | Sección B.2.3: Catálogo de eventos |


---


## B.2 Arquitectura Técnica Objetivo

### B.2.1 Patrón arquitectónico: Monolito Modular con preparación para extracción

El sistema adopta el patrón de Monolito Modular (Modular Monolith) en fase inicial, con límites de dominio (bounded contexts) bien definidos que permiten extraer microservicios en fases posteriores sin rediseño. Esta decisión optimiza la velocidad de desarrollo con AI-DLC manteniendo la cohesión del modelo de nómina, que es inherentemente transaccional y requiere consistencia fuerte.


| Bounded Context | Módulos incluidos | Tipo de consistencia | Comunicación |
| --- | --- | --- | --- |
| Payroll Core | M01 Maestros, M02 Conceptos, M04 Historia, M05 Tipos nómina | Fuerte — ACID | Síncrona — llamadas directas dentro del monolito |
| Calculation Engine | M08 Vacaciones, M09 Incapacidades, M12 Liquidación, M13 PILA, M21 Aumentos | Fuerte — ACID | Síncrona — motor de reglas |
| Period Lifecycle | M17 Pre-nómina, M03 Encargos, M07 Sustitución, M16 Convenciones | Fuerte — ACID + State Machine | Síncrona + eventos internos |
| Deductions & Third Parties | M10 Libranzas, M11 Embargos, M20 Mesada dividida | Fuerte — ACID | Síncrona |
| External Integrations | M13 PILA, M14 DIAN, M26 Dispersión, M27 Presupuestal | Eventual — saga pattern | Asíncrona — cola de tareas Celery |
| Tax & Reporting | M22 Reportes, M28 F220, M29 Deducciones tributarias | Lectura eventual | Asíncrona — jobs batch |
| AI Agents | M15 Asistente, M23 Multi-agente | Autónoma con HITL | Asíncrona — bus Redis + confirmación humana |
| Multi-tenant & Security | M24 Multi-tenant, roles, RLS | Fuerte — ACID | Transversal — middleware en toda la API |
| Migration | M25 Migración histórica | Eventual — procesamiento por lotes | Asíncrona — Celery Beat |
| Operations | M18 Portal operadoras, M19 Conciliación PILA | Eventual | Asíncrona + webhooks |


### B.2.2 Diagrama lógico de flujo de datos

> **Flujo principal de liquidación**
> MAESTROS (M01/M02/M04) → MOTOR REGLAS (M02) → PRE-NÓMINA (M17) → VALIDADOR (A3) → CIERRE (A5)
>                                                               ↓
> DEDUCTIONS ENGINE (M10/M11/M20) ──────────────────────────────┘
>                                                               ↓
> PILA (M13) → DIAN (M14) → DISPERSIÓN (M26) → PRESUPUESTAL (M27)
>                                                               ↓
> REPORTES (M22) → F220 (M28) → PORTAL EMPLEADO (M22/M29) → AUDIT LOG


### B.2.3 Catálogo de eventos de dominio

| Evento | Origen | Consumidores | Payload mínimo |
| --- | --- | --- | --- |
| nomina.periodo.abierto | M17 — inicio del período | A1 Agente Novedades, M22 Dashboard | tenant_id, empresa_id, nomina_id, periodo_id, fecha_inicio, fecha_fin |
| nomina.novedad.registrada | M17/A1 — ingreso de novedad | A2 Preliquidador (invalida snapshot), M22 Dashboard | periodo_id, empleado_id, tipo_novedad, valor, usuario_id, timestamp |
| nomina.preliquidacion.completada | A2 Preliquidador | A3 Validador, M22 Dashboard | periodo_id, snapshot_id, total_devengos, total_deducciones, total_neto, diff_vs_anterior_pct |
| nomina.validacion.fallida | A3 Validador | A0 Orquestador, jefe_nomina (notif.) | periodo_id, errores: [{tipo, empleado_id, descripcion}], bloqueante: bool |
| nomina.periodo.cerrado | A5 Aprobador | M14 DIAN, M13 PILA, M26 Dispersión, M22 Desprendibles, AUDIT LOG | periodo_id, usuario_aprobador_id, timestamp, hash_nomina |
| empleado.salario.actualizado | M21 Aumentos | A7 Agente Aumentos (retroactivo), M22 Histórico | empleado_id, salario_anterior, salario_nuevo, vigencia_desde, decreto_soporte |
| dispersion.lote.generado | M26 Dispersión | Tesorería (notif.), M27 Presupuestal | lote_id, banco_id, monto_total, num_registros, archivo_path |
| pila.planilla.enviada | M13 PILA | M19 Conciliación, AUDIT LOG | planilla_id, operador_id, periodo_id, monto_total, timestamp_envio |
| dian.documento.transmitido | M14 DIAN | AUDIT LOG, M22 Estado transmisión | documento_id, cune, empleado_id, periodo_id, estado, timestamp |
| agente.accion.confirmada | M15/M23 — confirmación HITL | AUDIT LOG, bus de agentes | agente_id, accion, parametros, usuario_confirmador_id, timestamp |
| migracion.lote.completado | M25 Migración | M22 Progreso, AUDIT LOG | lote_id, empresa_id, registros_procesados, registros_con_error, etapa |


### B.2.4 Políticas de resiliencia (circuit breaker y retry)

| Integración externa | Retry policy | Circuit breaker | Fallback |
| --- | --- | --- | --- |
| DIAN — transmisión XML | 3 intentos, backoff exponencial 1s/4s/16s, timeout 30s por intento | Abre tras 5 fallos en 2 min. Medio-abierto tras 60s. Cierra con 2 éxitos consecutivos | Cola de transmisión pendiente — el sistema marca el documento como PENDIENTE y reintenta en el siguiente job batch (cada 10 min) |
| Operadores PILA | 2 intentos, backoff lineal 5s/10s, timeout 60s | Abre tras 3 fallos en 5 min. Medio-abierto tras 120s | Guardar planilla localmente, alertar al responsable, reintentar manualmente desde el módulo M19 |
| Bancos — dispersión bancaria | 1 intento síncrono (generación del archivo), sin retry — el archivo se genera localmente | No aplica — la generación es local; el envío lo hace el tesorero manualmente | El archivo queda en estado GENERADO indefinidamente hasta que el tesorero lo descargue y confirme el envío |
| SIIF Nación / sistemas financieros | 3 intentos, backoff 2s/8s/32s, timeout 45s | Abre tras 4 fallos en 3 min | Modo offline: el sistema genera el archivo de interface para carga manual y notifica al tesorero |
| Correo masivo (desprendibles/F220) | 3 intentos por destinatario, intervalo 30s, timeout 15s | No aplica — envío es asíncrono y no bloquea | Fallidos quedan en cola de reenvío. El empleado puede descargarlo del portal en cualquier momento |


### B.2.5 Jobs batch y scheduler

| Job | Trigger | Frecuencia | Timeout máximo |
| --- | --- | --- | --- |
| Transmisión DIAN pendientes | Celery Beat | Cada 10 minutos | 5 minutos por lote |
| Generación desprendibles masivos | Post evento nomina.periodo.cerrado | Una vez por cierre | 15 minutos |
| Causación mensual de prestaciones | Celery Beat — último día hábil del mes | Mensual | 10 minutos |
| Intereses de cesantías anuales | Celery Beat — 31 diciembre | Anual | 20 minutos |
| Alerta vencimiento soportes deducciones | Celery Beat | Diario a las 7am | 2 minutos |
| Alerta vencimiento convenciones colectivas | Celery Beat | Diario a las 7am | 1 minuto |
| Reporte variaciones automático post-cierre | Post evento nomina.periodo.cerrado | Una vez por cierre | 5 minutos |
| Archivado inmutable logs en S3 | Celery Beat | Cada 24 horas a las 2am | 30 minutos |
| Conciliación PILA automática | Post evento pila.planilla.enviada | Una vez por planilla enviada | 10 minutos |


---


## B.3 Especificación Técnica del Motor de Reglas

### B.3.1 JSON Schema canónico de un concepto de nómina

Todo concepto de nómina (devengo, deducción, prestación) se define como un objeto con el siguiente esquema. Este esquema es el insumo que el Builder usa para generar el modelo SQLAlchemy y los endpoints de parametrización:


> **JSON Schema — Concepto de Nómina**
> concept_code
> SAL_BASICO
> concept_name
> Salario básico
> type
> DEVENGO_SALARIAL
> formula
> (AB / 30) * dias_laborados
> depends_on
> AB / dias_laborados
> priority
> rounding_rule
> CEILING_PESO
> is_salary_factor
> enters_ibc
> enters_parafiscal_base
> is_taxable
> legal_basis
> Decreto 1042/1978 Art. 42 lit. a
> vigencia_desde
> 2026-01-01
> vigencia_hasta
> applies_to_nomina_types
> PLANTA / TEMPORAL / TRABAJADORES_OFICIALES
> overridable_by
> EMPLOYEE
> requires_employee_auth


### B.3.2 Variables de sistema disponibles en fórmulas

| Variable | Tipo | Descripción | Ejemplo de uso en fórmula |
| --- | --- | --- | --- |
| AB | Decimal | Asignación básica mensual vigente del cargo/encargo | AB * 0.5 |
| dias_laborados | int | Días efectivamente trabajados en el período (excluye incapacidades, licencias sin sueldo) | (AB/30) * dias_laborados |
| dias_periodo | int | Días totales del período de nómina (28, 29, 30 o 31) | (AB / dias_periodo) * dias_laborados |
| IBC_salud | Decimal | Ingreso base de cotización para salud — calculado por el sistema | IBC_salud * 0.04 |
| IBC_pension | Decimal | Ingreso base de cotización para pensión | IBC_pension * 0.04 |
| SMLMV | Decimal | Salario mínimo legal mensual vigente del año activo | SMLMV * 0.5 |
| UVT | Decimal | Unidad de valor tributario del año gravable activo | UVT * 16 |
| factor_promedio_6m | Decimal | Promedio salario últimos 6 meses — para liquidación definitiva | factor_promedio_6m * dias_vacaciones / 30 |
| convencion_valor_X | Decimal | Valor del concepto X de la convención colectiva activa del empleado | convencion_valor_prima_extralegal |
| horas_extras_diurnas | Decimal | Total de horas extras diurnas del período — ingresadas como novedad | (AB / 240) * 1.25 * horas_extras_diurnas |


### B.3.3 Orden de evaluación topológica

El Rule Engine evalúa los conceptos en el siguiente orden estricto. Un concepto solo puede acceder a conceptos de prioridad menor. El sistema detecta referencias circulares y las rechaza en tiempo de parametrización, no en tiempo de ejecución.

1. Prioridad 0–99 — Variables de sistema (AB, SMLMV, UVT, dias_laborados, IBCs): calculadas por el sistema antes de evaluar cualquier concepto de nómina.
1. Prioridad 100–199 — Devengos salariales base (salario básico, asignación básica, gastos de representación, prima técnica salarial). Sin dependencias entre ellos.
1. Prioridad 200–299 — Devengos no salariales (auxilio de transporte, subsidio alimentación, viáticos ocasionales). Pueden depender de devengos 100-199.
1. Prioridad 300–399 — Conceptos de horas extras y recargos. Dependen de AB y dias_laborados.
1. Prioridad 400–499 — Conceptos extralegales de convención colectiva. Dependen de AB y pueden depender de devengos 100-399.
1. Prioridad 500–599 — IBC calculado: el motor calcula IBC_salud, IBC_pension, IBC_parafiscal con los devengos 100-499.
1. Prioridad 600–699 — Deducciones obligatorias (SS empleado, FSP, fondo subsistencia). Dependen de IBCs (500-599).
1. Prioridad 700–799 — Deducciones autorizadas (libranzas, cuota sindical, fondos empleados). Dependen del neto parcial.
1. Prioridad 800–899 — Embargos judiciales. Aplican el algoritmo de prelación sobre el neto post-deducciones 600-799.
1. Prioridad 900–999 — Retención en la fuente. Calculada sobre la base gravable post-deducciones 600-899, con las deducciones tributarias del M29 ya aplicadas.
1. Prioridad 1000 — NETO A PAGAR: suma algebraica de todos los conceptos anteriores. Este valor es el que va al archivo de dispersión bancaria.


---


## B.4 Modelo Canónico de Dominio y Persistencia

### B.4.1 Entidades principales con campos y tipos

| Entidad | Campos clave | PK / UK | Índices recomendados |
| --- | --- | --- | --- |
| empresa (tenant) | id UUID PK, nit VARCHAR(15) UK, razon_social VARCHAR(200), naturaleza_juridica ENUM, regimen_nomina ENUM, created_at TIMESTAMPTZ | id \| nit | nit, naturaleza_juridica |
| empleado_persona | id UUID PK, cedula VARCHAR(20) UK, tipo_doc ENUM, nombres VARCHAR(100), apellidos VARCHAR(100), fecha_nacimiento DATE | id \| cedula | cedula — búsqueda frecuente por cédula |
| vinculacion | id UUID PK, empresa_id FK, persona_id FK, cargo_id FK, fecha_ingreso DATE, fecha_retiro DATE nullable, estado ENUM, tipo_nomina_id FK, regimen_pensional ENUM, afp_id FK, eps_id FK, sindicato_id FK nullable, cuenta_bancaria_numero VARCHAR(30), banco_codigo VARCHAR(10) | id | (empresa_id, persona_id, estado), fecha_ingreso, fecha_retiro — para búsquedas de activos en período |
| cargo | id UUID PK, empresa_id FK, codigo VARCHAR(20), denominacion VARCHAR(100), nivel ENUM, grado_salarial VARCHAR(10), asignacion_basica_mensual DECIMAL(15,6), clase_riesgo_arl ENUM, vigencia_desde DATE, vigencia_hasta DATE nullable | id \| (empresa_id, codigo, vigencia_desde) | (empresa_id, vigencia_desde) — para escalas históricas |
| periodo_nomina | id UUID PK, empresa_id FK, tipo_nomina_id FK, fecha_inicio DATE, fecha_fin DATE, estado ENUM('ABIERTO','EN_REVISION','CERRADO','AJUSTE'), cerrado_por UUID nullable FK, cerrado_at TIMESTAMPTZ nullable, hash_nomina VARCHAR(64) nullable | id \| (empresa_id, tipo_nomina_id, fecha_inicio) | (empresa_id, estado) — dashboard, (empresa_id, fecha_inicio DESC) — histórico |
| concepto | id UUID PK, empresa_id FK, concept_code VARCHAR(50), concept_name VARCHAR(100), type ENUM, formula TEXT, depends_on JSONB, priority INT, is_salary_factor BOOL, enters_ibc BOOL, legal_basis VARCHAR(200), vigencia_desde DATE | id \| (empresa_id, concept_code, vigencia_desde) | (empresa_id, type, vigencia_desde) |
| novedad | id UUID PK, empresa_id FK, periodo_id FK, vinculacion_id FK, tipo_novedad ENUM, fecha_inicio DATE, fecha_fin DATE nullable, valor DECIMAL(15,6) nullable, observacion TEXT, estado ENUM, usuario_id FK, created_at TIMESTAMPTZ | id | (periodo_id, vinculacion_id) — preliquidación, (tipo_novedad, estado) — procesamiento |
| liquidacion_empleado | id UUID PK, empresa_id FK, periodo_id FK, vinculacion_id FK, snapshot_version INT, estado ENUM, conceptos_calculados JSONB, total_devengos DECIMAL(15,6), total_deducciones DECIMAL(15,6), neto DECIMAL(15,6), created_at TIMESTAMPTZ | id \| (periodo_id, vinculacion_id, snapshot_version) | (periodo_id, estado) — cierre, (vinculacion_id, created_at DESC) — historial empleado |
| historial_salario | id UUID PK, empresa_id FK, vinculacion_id FK, asignacion_basica DECIMAL(15,6), vigencia_desde DATE, vigencia_hasta DATE nullable, tipo_cambio ENUM, acto_soporte VARCHAR(100), usuario_id FK, inmutable BOOL DEFAULT true | id \| (vinculacion_id, vigencia_desde) | (vinculacion_id, vigencia_desde DESC) — consulta frecuente de salario vigente |
| libranza | id UUID PK, empresa_id FK, vinculacion_id FK, operadora_id FK, num_libranza_operadora VARCHAR(50), cuota_valor DECIMAL(15,6), num_cuotas_total INT, cuota_actual INT, fecha_primera_cuota DATE, estado ENUM, cuenta_bancaria_operadora VARCHAR(30), autorizacion_empleado_url VARCHAR(500) | id \| (vinculacion_id, num_libranza_operadora) | (vinculacion_id, estado), (operadora_id, estado) — reportes operadora |
| embargo_judicial | id UUID PK, empresa_id FK, vinculacion_id FK, juzgado VARCHAR(200), num_proceso VARCHAR(50), categoria ENUM('A_ALIMENTOS_MENORES','B_ALIMENTOS_OTROS','C_COOPERATIVAS','D_ORDINARIO'), valor_mensual DECIMAL(15,6), cuenta_judicial VARCHAR(50), estado ENUM, fecha_auto DATE | id \| (vinculacion_id, num_proceso) | (vinculacion_id, estado, categoria) — algoritmo de prelación |
| audit_log | id UUID PK, tenant_id UUID, tabla_afectada VARCHAR(100), registro_id UUID, accion ENUM('INSERT','UPDATE','DELETE','CONFIRM'), usuario_id UUID, timestamp TIMESTAMPTZ, valores_antes JSONB, valores_despues JSONB | id | (tenant_id, tabla_afectada, timestamp DESC) — consultas de auditoría — particionado por mes |


### B.4.2 Principios de persistencia
- RLS obligatorio: todas las tablas tienen tenant_id (o empresa_id que lo deriva). La política RLS de PostgreSQL bloquea cualquier SELECT/INSERT/UPDATE/DELETE que no lleve el tenant correcto en el JWT.
- Inmutabilidad de historial: historial_salario, audit_log y liquidacion_empleado (estado=CERRADO) son append-only. No se admiten UPDATE ni DELETE. Cualquier corrección genera un nuevo registro.
- JSONB para flexibilidad: conceptos_calculados en liquidacion_empleado almacena el snapshot completo de cada concepto calculado (código, valor, base, fórmula usada) como JSONB. Esto permite reconstruir cualquier liquidación histórica sin depender de la parametrización vigente.
- Particionado por fecha: audit_log y liquidacion_empleado se particionan por RANGE en created_at mensual para mantener performance en tablas que crecen ilimitadamente.


---


## B.5 Máquinas de Estado y Workflows

### B.5.1 Período de nómina

> **Estado del período — transiciones válidas**
> ABIERTO ──(preliquidar)──► EN_PRELIQUIDACION
> EN_PRELIQUIDACION ──(snapshot_ok)──► ABIERTO [puede reliquidar N veces]
> ABIERTO ──(enviar_a_revision)──► EN_REVISION
> EN_REVISION ──(rechazar)──► ABIERTO
> EN_REVISION ──(aprobar_jefe_nomina)──► CERRADO
> CERRADO ──(error_detectado)──► AJUSTE_PENDIENTE
> AJUSTE_PENDIENTE ──(nomina_ajuste_procesada)──► CERRADO
> CERRADO / AJUSTE_PENDIENTE ──(doble_auth_admin)──► EN_REVISION [reapertura excepcional]


| Transición | Guardas obligatorias | Acciones automáticas post-transición |
| --- | --- | --- |
| ABIERTO → EN_REVISION | Validador A3 con resultado OK sin alertas bloqueantes | Congela novedades del período. Genera snapshot final. Notifica al jefe de nómina. |
| EN_REVISION → CERRADO | Confirmación doble del jefe de nómina (2 clics separados por 5s mínimo). JWT con rol=JEFE_NOMINA o superior. | Emite evento nomina.periodo.cerrado. Inicia jobs: desprendibles, PILA, DIAN, dispersión, asientos contables. |
| CERRADO → AJUSTE_PENDIENTE | Detección automática de error post-cierre O solicitud manual con justificación | Bloquea generación de nuevos documentos del período. Abre una nómina_ajuste como hija del período. |
| Reapertura excepcional | Requiere JWT de dos usuarios distintos: jefe_nomina + admin_sistema en ventana de 10 minutos | Registra en audit_log con campo requerido: motivo_reapertura. Revierte estado a EN_REVISION. |


### B.5.2 Libranza

> **Estados de libranza**
> PENDIENTE_ACTIVACION ──(validacion_cupo_ok + aprobacion_jefe)──► ACTIVA
> PENDIENTE_ACTIVACION ──(sin_cupo | rechazo_jefe)──► RECHAZADA
> ACTIVA ──(descuento_aplicado_N_veces)──► ACTIVA [ciclo mensual]
> ACTIVA ──(cuotas_completadas)──► CANCELADA_PAZ_SALVO
> ACTIVA ──(neto_insuficiente)──► SUSPENDIDA_TEMPORAL
> ACTIVA ──(retiro_empleado)──► NOTIFICADA_OPERADORA
> SUSPENDIDA_TEMPORAL ──(neto_recuperado)──► ACTIVA
> ACTIVA ──(novedad_cancelacion_operadora)──► CANCELADA_PAZ_SALVO


### B.5.3 Documento DIAN (nómina electrónica)

> **Estados del documento XML DIAN**
> GENERADO ──(firma_digital)──► FIRMADO
> FIRMADO ──(transmision_ok)──► TRANSMITIDO_OK [almacena CUNE]
> FIRMADO ──(transmision_error)──► ERROR_TRANSMISION [retry automático]
> ERROR_TRANSMISION ──(max_retries)──► PENDIENTE_MANUAL
> TRANSMITIDO_OK ──(error_detectado_en_nomina)──► AJUSTE_REQUERIDO
> AJUSTE_REQUERIDO ──(doc_ajuste_generado)──► AJUSTADO [referencia al CUNE original]


### B.5.4 Planilla PILA

> **Estados de planilla PILA**
> CALCULADA ──(archivo_generado)──► GENERADA
> GENERADA ──(cargada_operador)──► ENVIADA_OPERADOR
> ENVIADA_OPERADOR ──(prefactura_recibida)──► EN_CONCILIACION
> EN_CONCILIACION ──(sin_diferencias)──► CONCILIADA
> EN_CONCILIACION ──(diferencias_ajustadas)──► CONCILIADA
> CONCILIADA ──(pago_confirmado)──► PAGADA
> ENVIADA_OPERADOR | PAGADA ──(error_ibc)──► REQUIERE_PLANILLA_N
> REQUIERE_PLANILLA_N ──(planilla_n_pagada)──► CORREGIDA


---


## B.6 Criterios de Aceptación (BDD) — Módulos Críticos

Los siguientes criterios de aceptación en formato Given/When/Then son el insumo directo para el hat Test Writer en el workflow TDD de AI-DLC. Cubren los escenarios de mayor riesgo normativo y de generación.


### B.6.1 Motor de cálculo — Liquidación estándar

> **AC-001: Liquidación básica de empleado activo sector público**
> Given: un empleado público activo con AB=$4.200.000, 30 días laborados, sin novedades, en el período enero 2026
> When: el sistema ejecuta la preliquidación del período
> Then:
>   - Salario básico = $4.200.000 (no proporcional — mes completo)
>   - Auxilio transporte = $0 (AB > 2 SMLMV: $3.501.810)
>   - Aporte salud empleado = $4.200.000 × 4% = $168.000
>   - Aporte pensión empleado = $4.200.000 × 4% = $168.000
>   - Fondo solidaridad = $4.200.000 × 1% = $42.000 (AB ≥ 4 SMLMV)
>   - Retención fuente = tabla Art. 383 E.T. sobre base gravable neta
>   - Neto = $4.200.000 - $168.000 - $168.000 - $42.000 - retefuente
>   - Audit log generado con todos los conceptos, fórmula y valor
>   - Todos los valores son Decimal — ningún float en la liquidación


> **AC-002: Período parcial — empleado que ingresa el 15 de enero**
> Given: empleado público que se posesiona el 15 de enero de 2026, AB=$3.500.000
> When: se liquida la nómina de enero (30 días de período)
> Then:
>   - Días laborados = 16 (del 15 al 30 inclusive)
>   - Salario proporcional = ($3.500.000 / 30) × 16 = $1.866.667 (CEILING al peso)
>   - Auxilio transporte proporcional = ($249.095 / 30) × 16 = $132.851 (AB < 2 SMLMV)
>   - SS se calcula sobre IBC = salario proporcional (sin aux. transporte)
>   - La nómina adicional del período de posesión se genera automáticamente


> **AC-003: Embargo de alimentos con inembargabilidad — caso límite**
> Given: empleado con neto calculado de $1.800.000, embargo de alimentos menores por $1.200.000
> When: se aplica el algoritmo de embargos
> Then:
>   - Tope embargo alimentos menores = 50% del neto total (NO hay SMLMV protegido)
>   - 50% de $1.800.000 = $900.000
>   - Sistema descuenta $900.000 (no los $1.200.000 solicitados — ajustado al tope)
>   - Sistema genera alerta: 'Embargo aplicado parcialmente por tope del 50%'
>   - Comprobante judicial indica $900.000 descontados y el saldo pendiente


> **AC-004: Vacaciones anticipadas con retiro antes de cumplir el año (sector privado)**
> Given: empleado sector privado tomó 15 días de vacaciones anticipadas en junio (6 meses de servicio), se retira en agosto (8 meses de servicio)
> When: se procesa la liquidación definitiva
> Then:
>   - Vacaciones causadas al retiro = (8/12) × 15 = 10 días
>   - Vacaciones disfrutadas = 15 días (anticipadas)
>   - Saldo negativo = 15 - 10 = 5 días a descontar
>   - Descuento = 5 × (salario/30) del último salario
>   - El descuento se aplica sobre prestaciones de la liquidación (NO sobre libranzas)
>   - La cuenta corriente de vacaciones muestra saldo -5 días antes del descuento


> **AC-005: Retroactivo salarial — decreto posterior al período ya cerrado**
> Given: entidad con nómina de enero cerrada con AB=$3.000.000. En junio se expide decreto con 7% retroactivo desde 1 enero
> When: A7 calcula el retroactivo
> Then:
>   - Nuevo AB desde enero = $3.000.000 × 1.07 = $3.210.000
>   - Retroactivo mensual enero = $3.210.000 - $3.000.000 = $210.000
>   - Se genera una nómina adicional de retroactivo con 6 líneas (enero a junio)
>   - Se generan 6 planillas N de corrección PILA (una por mes retroactivo)
>   - Se reliquidan las cesantías de enero a junio con el IBC corregido
>   - La instrucción de giro al fondo de cesantías se genera con fecha límite = pago retroactivo + 2 meses


---


## B.7 Test Master Suite

Los siguientes casos de prueba son los escenarios maestros que el hat Test Writer debe implementar en pytest para los módulos de mayor riesgo. Cada caso incluye el input mínimo, el output esperado verificable y la base legal que lo justifica.


| ID | Escenario | Input clave | Output esperado verificable | Base legal |
| --- | --- | --- | --- | --- |
| TM-001 | Liquidación estándar planta pública | AB=4.200.000, dias=30, sin novedades | salario=4200000, salud_emp=168000, pension_emp=168000, fsp=42000, neto_calculado=correcto | D.1042/78, Ley 100/1993 |
| TM-002 | Período parcial — ingreso día 15 | AB=3.500.000, fecha_ingreso=15-ene | salario_prop=1866667, aux_transp=132851, IBC=1866667 | CST Art. 186, D.1042/78 |
| TM-003 | Salario integral — IBC al 70% | AB=22761765 (10 SMLMV + 30%) | IBC=15933236, SS sobre 70% del salario integral | CST Art. 132, Ley 100 Art. 18 |
| TM-004 | Tope 25 SMLMV cotización SS | salario=50000000 | IBC_max=43772625 (25 SMLMV), aporte_max_correcto | Ley 100/1993 Art. 18 |
| TM-005 | Exoneración parafiscal <10 SMLMV | AB=8000000 (<10 SMLMV) | SENA=0, ICBF=0, salud_emp=320000, caja=320000 | Ley 1607/2012 Art. 25 |
| TM-006 | Prelación embargos — caso A+D simultáneos | embargo_alimentos=800000, embargo_ordinario=200000, neto=1500000 | alimentos=750000 (50% neto), ordinario=0 (neto restante < 1 SMLMV) | CST Arts. 154-155, Ley 1098 Art. 134 |
| TM-007 | Cupo libranza — encargo | AB_titular=3000000, AB_encargo=4000000, libranza_nueva=500000 | cupo calculado sobre AB_titular=3000000 (no sobre encargo) | Ley 1527/2012 |
| TM-008 | Período mixto incapacidad — IBC diferenciado | incapacidad días 4-15, dias_trab=16, AB=4000000 | IBC_SS=salario_proporcional_total, IBC_parafiscal=solo_dias_laborados | Decreto 1427/2022 |
| TM-009 | Vacaciones anticipadas con saldo negativo al retiro | dias_anticipados=15, dias_causados_retiro=10 | descuento_liquidacion=5 * (salario/30), cuenta_corriente_vacaciones=-5 | CST Art. 187, CSJ sent. labor. |
| TM-010 | Retroactivo 7% — reliquidación cesantías | nominas_cerradas=[ene-jun], decreto=7%_retroactivo | 6_planillas_N, cesantias_adicionales=(IBC_nuevo-IBC_ant)*6/12, plazo_fondo=pago+60_dias | Decreto 611/2025 Art. 59 |
| TM-011 | Sustitución pensional — cuotas deben sumar 100% | beneficiario_1=60%, beneficiario_2=40% | suma_cuotas=100%, mesada_total=mesada_original | Ley 100/1993 Art. 47 |
| TM-012 | Multi-tenant — aislamiento de datos | query_empresa_A con JWT empresa_B | HTTP 403 \| 0 registros devueltos de empresa_A | RLS PostgreSQL |
| TM-013 | Cierre período — doble confirmación | primera_confirmacion_ok, espera<5s | HTTP 400: 'debe_esperar_5s_entre_confirmaciones' | RF-17.4 |
| TM-014 | Nómina electrónica DIAN — consistencia con F220 | liquidacion_cerrada_2025, f220_generado | todos los valores del F220 coinciden con la suma de XMLs DIAN del año 2025 (tolerancia=0) | Resolución DIAN 000022/2024 |
| TM-015 | Agente IA — operación irreversible sin confirmación | instruccion='retira empleado CC 12345' | estado='awaiting_confirmation', ningun_cambio_en_bd | RF-23.5, RF-15.3 |


---


## B.8 API Contracts — Endpoints Críticos

Todos los endpoints siguen el patrón /api/v1/{recurso}. Autenticación: JWT Bearer obligatorio en todos los endpoints excepto /auth/*. El claim tenant_id del JWT determina el scope de los datos. Versionado: la versión de API se incluye en la URL para permitir evolución sin romper clientes existentes.


### B.8.1 Endpoints de período y preliquidación

| Método | Endpoint | Request body / params | Response 200 | Errores clave |
| --- | --- | --- | --- | --- |
| POST | /api/v1/periodos/{id}/preliquidar | {}  (sin body — usa el período activo) | { snapshot_id, total_devengos, total_deducciones, total_neto, diff_vs_anterior_pct, alertas: [] } | 404 período no encontrado \| 422 período no en estado ABIERTO \| 409 preliquidación en curso |
| GET | /api/v1/periodos/{id}/snapshots | query: limit, offset | { snapshots: [{ id, version, total_neto, created_at, diff_pct }], total } | 404 \| 403 tenant mismatch |
| POST | /api/v1/periodos/{id}/enviar-revision | { confirmacion: true } | { periodo_id, nuevo_estado: 'EN_REVISION', alertas_bloqueantes_resueltas: bool } | 422 hay alertas bloqueantes sin resolver \| 422 confirmacion != true |
| POST | /api/v1/periodos/{id}/aprobar | { confirmacion_1: true, confirmacion_2: true, timestamp_1: ISO } | { periodo_id, nuevo_estado: 'CERRADO', hash_nomina, jobs_iniciados: [] } | 400 menos de 5s entre confirmaciones \| 403 rol insuficiente \| 422 snapshot no aprobado |
| GET | /api/v1/periodos/{id}/variaciones | query: umbral_alerta_pct (default=5) | { variaciones: [{ empleado_id, concepto, valor_anterior, valor_nuevo, diff_pct, semaforo: 'VERDE\|AMARILLO\|ROJO' }] } | 404 \| 422 período no cerrado ni en revisión |


### B.8.2 Endpoints de nómina electrónica DIAN

| Método | Endpoint | Notas |
| --- | --- | --- |
| POST | /api/v1/dian/documentos/{periodo_id}/generar | Genera todos los XMLs UBL del período. Idempotente si el período ya tiene documentos generados — devuelve los existentes. |
| POST | /api/v1/dian/documentos/{periodo_id}/transmitir | Firma y transmite a la DIAN. Si hay documentos en ERROR_TRANSMISION, los reintenta. Respuesta incluye estado por documento. |
| GET | /api/v1/dian/documentos/{periodo_id}/estado | Lista estado por empleado: { empleado_id, cune, estado, timestamp_transmision, error_dian nullable } |
| POST | /api/v1/dian/documentos/{documento_id}/ajuste | Genera documento de ajuste referenciando el CUNE original. Requiere { motivo, valores_corregidos: {} }. |


### B.8.3 Patrón de error estándar

> **Formato de error HTTP consistente en toda la API**
> error_code
> PERIODO_NO_ABIERTO
> message
> El período está en estado CERRADO y no puede preliquidarse.
> detail
> periodo_id
> ...
> estado_actual
> CERRADO
> timestamp
> 2026-04-06T10:23:45Z
> request_id
> req_abc123


---


## B.9 Mapa de Riesgo para Generación Automática de Código

La siguiente clasificación determina el nivel de supervisión humana requerido al usar Claude Code con AI-DLC en cada módulo. Los módulos CRÍTICO requieren revisión humana por contador o abogado laboral antes de ir a producción, independientemente de que todos los tests pasen.


| Módulo | Riesgo | Motivo | Supervisión requerida | Hat workflow |
| --- | --- | --- | --- | --- |
| M02 Motor de conceptos — fórmulas | CRÍTICO | Un error de fórmula afecta a todos los empleados de todas las empresas del tenant. Impacto masivo y de difícil detección post-producción. | Revisor humano (contador público) valida cada fórmula y su base legal antes de deploy. | TDD con cobertura 100% en ramas del motor de reglas |
| M11 Embargos — algoritmo de prelación | CRÍTICO | Error en prelación puede generar responsabilidad solidaria del empleador ante juzgados. Riesgo legal directo. | Revisor humano (abogado laboral) valida el algoritmo de prelación con los 4 tipos de embargo. | Adversarial: Red Team ataca casos de coexistencia múltiple |
| M12 Liquidación definitiva | CRÍTICO | Errores en liquidación de cesantías, primas y vacaciones al retiro son reclamables judicialmente por años. | Revisor humano valida las 9 fórmulas de la tabla con casos de prueba reales de ex-empleados. | TDD — cada fórmula es un test antes de ser código |
| M21 Retroactivos — reliquidación cesantías | CRÍTICO | La mora en el pago de retroactivo de SS genera intereses de mora de pleno derecho (Ley 100/1993). | Revisor valida que los plazos de 2 meses estén correctamente controlados y alertados. | TDD + jobs batch con alertas de vencimiento plazo |
| M14 Nómina electrónica DIAN | ALTO | Errores en XML o inconsistencias con F220 activan fiscalización. Difícil de corregir post-transmisión. | QA técnico valida con ambiente de pruebas DIAN (habilitación) antes de producción. | Default con test XSD obligatorio |
| M13 PILA — cálculo de IBCs | ALTO | IBCs incorrectos generan sanciones UGPP. Diferencias en subsistemas activan investigación. | QA técnico valida con prefactura real del operador PILA en ambiente de pruebas. | Default con test de conciliación |
| M24 Multi-tenant RLS | ALTO | Una falla de aislamiento expone datos de nómina (PII + datos financieros) de una empresa a otra. | Red Team dedicado durante 1 semana. Pentesting externo antes de producción. | Adversarial — foco exclusivo en cross-tenant |
| M23 Agentes IA — HITL | ALTO | Un agente que ejecute sin confirmación puede cerrar períodos, retirar empleados o aplicar aumentos sin autorización. | Revisor humano valida todos los TM-013 y TM-015 con escenarios de ataque. | Adversarial — foco en bypass de confirmación |
| M08 Vacaciones — sector público | MEDIO | Las reglas de vacaciones anticipadas colectivas del sector público difieren del privado. Error frecuente. | QA verifica AC-004 y el concepto Función Pública 123481/2024 antes de deploy. | TDD |
| M26 Dispersión bancaria | MEDIO | Un archivo con valores o cuentas incorrectas puede generar pagos erróneos no reversibles fácilmente. | QA valida cada formato bancario contra la especificación oficial del banco antes de producción. | Default con test de schema por banco |
| M22 Reportes y UX | BAJO | Errores de presentación son visibles y fáciles de corregir. Impacto no financiero. | Review estándar del Reviewer hat. No requiere supervisor externo. | Design workflow |
| M25 Migración histórica | BAJO | Errores de mapeo se detectan en la etapa de validación antes de la carga definitiva. | Review de QA interno con datos reales del cliente en ambiente de staging. | Default + hypothesis para datos sucios |


---


## B.10 Plan de Implementación AI-DLC — Hoja de Ruta por Fases

| Fase | Nombre | Módulos | Units principales | Semanas estimadas | Criterio de salida |
| --- | --- | --- | --- | --- | --- |
| FASE 0 | Fundamentos y seguridad | M24, M01, M02 | 1) RLS + JWT multi-tenant; 2) Maestro personas/vinculaciones; 3) Motor de conceptos con DSL; 4) Audit log inmutable | 3–4 sem | Red Team sin vulnerabilidades cross-tenant. 100% cobertura motor de reglas. |
| FASE 1 | Motor de cálculo core | M04, M03, M05, M07 | 5) Historia laboral; 6) Encargos + cupo titular; 7) Tipos de nómina paralelas; 8) Sustitución pensional | 2–3 sem | TM-001 a TM-005 pasan. Contador valida fórmulas. |
| FASE 2 | Ciclo de vida del período | M17, M13, M08, M09 | 9) Pre-nómina con state machine; 10) SS y PILA; 11) Vacaciones; 12) Incapacidades y licencias | 3–4 sem | TM-006 a TM-009 pasan. State machine auditada. |
| FASE 3 | Deducciones y terceros | M10, M11, M12, M20 | 13) Libranzas + cupo; 14) Embargos + prelación; 15) Liquidación definitiva; 16) Mesada dividida | 3–4 sem | TM-010 a TM-012 pasan. Abogado valida prelación embargos. |
| FASE 4 | Integraciones externas | M14, M26, M27, M13-PILA | 17) Nómina electrónica DIAN; 18) Dispersión bancaria; 19) SIIF y sistemas financieros; 20) Conciliación PILA | 4–5 sem | Tests en ambiente DIAN habilitación. Archivo bancario validado por cada banco. |
| FASE 5 | Salariales, tributario y colectivos | M21, M28, M29, M16, M18, M19 | 21) Aumentos + retroactivos; 22) F220; 23) Portal deducciones; 24) Convenciones; 25) Portal operadoras | 4–5 sem | TM-013 a TM-014 pasan. Contador valida F220 vs XMLs DIAN. |
| FASE 6 | UX, reportes y migración | M22, M25 | 26) Reportes + dashboard; 27) Migración histórica Excel/TXT | 2–3 sem | Carga exitosa de datos reales de 3 clientes piloto en staging. |
| FASE 7 | IA conversacional y multi-agente | M15, M23 | 28) Asistente IA A0; 29) Agentes A1-A8; 30) Portal empleado | 3–4 sem | TM-015 pasa. Adversarial sin bypass de HITL. Respuesta A0 < 3s p95. |
| FASE 8 | Stress test y hardening legal | Todos | 31) Load test 10.000 empleados < 5 min; 32) Penetration testing externo; 33) Auditoría legal completa | 3–4 sem | Liquidación 10K empleados cumple RNF-06. Pentesting sin CRITICAL/HIGH abiertos. Certificación contador. |


> **Instrucción final para Claude Code**
> Antes de iniciar cualquier fase, ejecuta: cat CLAUDE.md para cargar el contexto del proyecto.
> Para cada Unit usa el hat workflow definido en la tabla de riesgo (Apéndice B.9). Los Units de riesgo CRÍTICO usan TDD o Adversarial — nunca Default.
> Al completar cada Unit, ejecuta el criterio de salida de la fase completa antes de crear el PR. Si el criterio de salida no se cumple, el Unit vuelve al Builder.
> El Integrator se ejecuta al cerrar cada fase (no cada Unit). Su criterio: todos los tests de la fase pasan sobre la rama integrada y el test de aislamiento multi-tenant sigue en verde.


---


---


# Apéndice B — Auditoría Enterprise: Arquitectura, Modelo de Datos, Rule Engine y Contratos

## B.0 Hallazgos de la Auditoría — Resumen Ejecutivo

| Dimensión auditada | Estado | Hallazgo principal | Acción en este apéndice |
| --- | --- | --- | --- |
| Arquitectura objetivo | Brecha crítica | No hay decisión monolito/microservicios, ni circuit breaker, ni scheduler, ni eventos de dominio formales | Sección B.1 — Arquitectura técnica objetivo completa |
| Modelo de datos | Brecha alta | Modelo conceptual sin DDL, sin índices formales, sin JSON schema de entidades | Sección B.2 — Modelo canónico con esquemas |
| Motor de reglas | Brecha crítica | M02 describe el QUÉ pero no el CÓMO computacional: no hay DSL, no hay evaluación topológica, no hay JSON schema de conceptos | Sección B.3 — Especificación técnica del Rule Engine |
| Criterios de aceptación | Brecha alta | 195 RF sin formato Given/When/Then — no son verificables automáticamente por el hat Reviewer | Sección B.4 — AC formales para módulos críticos |
| Test Master Suite | Brecha crítica | Sin casos de prueba con input/output/legal_basis estructurados | Sección B.5 — Test Master Suite |
| API Contracts | Brecha media | OpenAPI mencionado como objetivo pero sin specs concretas de endpoints | Sección B.6 — API Contracts |
| State Machines | Brecha alta | Estados de período descritos en prosa, no como máquinas de estado formales | Sección B.7 — State Machines formales |
| Riesgo de generación IA | No evaluado | Sin clasificación de módulos por riesgo de generación automática | Sección B.8 — Matriz de riesgo AI-DLC |
| Plan de implementación | Parcial | Apéndice A tiene fases pero sin estimaciones, criterios de done ni workflow por fase | Sección B.9 — Plan de implementación AI-DLC refinado |


---


## B.1 Arquitectura Técnica Objetivo

### B.1.1 Decisión arquitectónica: Monolito Modular

> **Decisión: Monolito Modular — no microservicios**
> Justificación: El motor de cálculo de nómina es inherentemente transaccional y acoplado. Dividirlo en microservicios introduce latencia de red en el camino crítico del cálculo, complejidad de transacciones distribuidas (sagas) sin beneficio real en esta etapa, y operaciones multi-tenant que se gestionan mejor con un único pool de conexiones PostgreSQL con RLS.
> El monolito modular es el patrón correcto para v1.0 porque: (1) una sola instancia maneja el 99% de los casos de uso, (2) la escala horizontal del monolito completo es viable hasta ~500 empresas concurrentes, (3) los bounded contexts internos están bien definidos y pueden extraerse como microservicios en v2.0 si el análisis de carga lo justifica.
> Bounded contexts identificados (módulos internos con APIs claras entre sí): PAYROLL-CORE, RULE-ENGINE, PERIOD-MANAGEMENT, SOCIAL-SECURITY, DOCUMENT-GENERATION, AGENT-ORCHESTRATION, MIGRATION, REPORTING.


### B.1.2 Diagrama lógico de flujo

| Capa | Componentes | Comunicación |
| --- | --- | --- |
| API Gateway | FastAPI routers por bounded context, JWT validation middleware, Rate limiter (Redis), Request ID / correlation header | HTTP/2 → Router → Handler |
| PAYROLL-CORE | EmployeeService, ContractService, ConceptRegistry, PeriodManager | Sync — llamadas directas entre servicios del mismo BC |
| RULE-ENGINE | RuleEvaluator (topológico), ConceptResolver, ParamRegistry, RetroactiveCalculator | Sync — llamado por PAYROLL-CORE al pre-liquidar |
| PERIOD-MANAGEMENT | PeriodStateMachine, SnapshotManager, DiffCalculator, ApprovalWorkflow | Sync + eventos de dominio al cambiar estado |
| SOCIAL-SECURITY | PILAGenerator, IBCCalculator, ParafiscalAdjuster, PlanillaNGenerator | Async — worker Celery para generación de archivos |
| DOCUMENT-GENERATION | DIANXMLBuilder, DispersionFileBuilder, Form220Generator, PayslipRenderer | Async — worker Celery, alta CPU |
| AGENT-ORCHESTRATION | OrchestratorA0, AgentBus (Redis pub/sub), AgentRegistry, HITLGate | Async — mensajes Redis, confirmación HITL síncrona |
| REPORTING | ReportEngine, VariationAnalyzer, ExportService | Async — worker Celery de baja prioridad |
| AUDIT-LOG | AuditWriter (append-only), S3Archiver, ImmutableLogStore | Async — fire-and-forget con Celery |
| SCHEDULER | APScheduler + Celery Beat: cierre automático alertas, recordatorios F220, vencimiento libranzas, expiración soportes deducciones | Cron + event-driven |


### B.1.3 Eventos de dominio

| Evento | Publicado por | Suscriptores | Payload mínimo |
| --- | --- | --- | --- |
| period.pre_liquidated | PERIOD-MANAGEMENT | RULE-ENGINE, AUDIT-LOG | tenant_id, empresa_id, nomina_id, periodo_id, snapshot_id, timestamp |
| period.closed | PERIOD-MANAGEMENT | DOCUMENT-GENERATION, SOCIAL-SECURITY, AGENT-ORCHESTRATION, AUDIT-LOG | tenant_id, periodo_id, total_devengado, total_deducciones, total_neto, empleados_count |
| employee.retired | PAYROLL-CORE | PERIOD-MANAGEMENT, SOCIAL-SECURITY, REPORTING, AUDIT-LOG | tenant_id, empleado_id, fecha_retiro, liquidacion_id |
| salary.increased | RULE-ENGINE | RULE-ENGINE (retroactivo), SOCIAL-SECURITY, AUDIT-LOG | tenant_id, empleado_id, salario_anterior, salario_nuevo, vigencia_desde, decreto_ref |
| libranza.suspended | PAYROLL-CORE | AGENT-ORCHESTRATION (notif. operadora), AUDIT-LOG | tenant_id, libranza_id, empleado_id, motivo, periodo_id |
| pila.file_generated | SOCIAL-SECURITY | DOCUMENT-GENERATION, AUDIT-LOG | tenant_id, periodo_id, archivo_path, empleados_count, valor_total |
| dian.transmitted | DOCUMENT-GENERATION | AUDIT-LOG, REPORTING | tenant_id, periodo_id, cune_list, estado, timestamp_respuesta_dian |


### B.1.4 Resiliencia: Circuit Breaker y Retry

| Integración externa | Circuit Breaker | Retry strategy | Fallback |
| --- | --- | --- | --- |
| DIAN — transmisión nómina electrónica | Estado: CLOSED/OPEN/HALF-OPEN. Umbral: 3 errores en 60s → OPEN. Recovery: 120s | Exponential backoff: 30s, 2m, 5m, 15m. Máx 4 intentos en 24h | Guardar XML firmado en cola de reintentos. Alerta al jefe de nómina. No bloquea el cierre del período. |
| PILA — operadores de información | Circuit breaker por operador. Umbral: 2 errores en 30s | Backoff: 1m, 5m, 15m. Máx 3 intentos | Archivo PILA generado en disco. Disponible para carga manual. Alerta tesorero. |
| SIIF Nación / sistemas presupuestales | Umbral: 2 errores en 60s → OPEN. Recovery: 300s | Backoff: 2m, 10m, 30m | Flujo manual: generar archivo para carga manual. CDP/RP no bloquean el cálculo de nómina. |
| Bancos — dispersión ACH | Por banco. Umbral: 3 errores en 60s | Backoff: 5m, 15m, 1h | Archivo generado en disco. Estado dispersión = PENDIENTE_REINTENTO. |
| Correo masivo — desprendibles y F220 | Umbral: 5 errores en 60s | Backoff: 5m, 30m, 2h | Cola de pendientes con registro de fallos. Disponible para reenvío manual desde portal. |


### B.1.5 Scheduler — Jobs programados

| Job | Trigger | Tarea | Compensación en fallo |
| --- | --- | --- | --- |
| reminder_f220 | 1 marzo de cada año — 8am | Generar alerta: N empleados pendientes de certificar antes del 31/03 | Reintento al día siguiente si falla notificación |
| expire_deducciones | Diario 6am | Verificar soportes de deducciones tributarias próximos a vencer (< 30 días). Notificar empleados afectados. | Log de error + alerta admin si falla |
| check_libranza_cupo | Al cerrar cada período | Recalcular cupo disponible de todos los empleados con libranzas activas | Transaccional — rollback si falla |
| archive_audit_logs | 1° de cada mes 2am | Archivar logs de auditoría del mes anterior a S3 con object lock | Retry 3 veces. Alerta crítica si falla (obligación legal) |
| alert_embargo_mora | Diario 7am | Detectar embargos de alimentos no procesados por más de 1 período | Alerta urgente al jefe de nómina — riesgo responsabilidad solidaria |
| sync_pila_status | Cada 4 horas durante días 1-15 del mes | Consultar estado de planillas PILA enviadas — confirmar pago o detectar rechazos | Retry 2 veces. Log si falla consulta. |
| cleanup_migration_temp | Semanal domingo 3am | Eliminar archivos temporales de migraciones completadas hace más de 30 días | Solo elimina si estado = COMPLETADA. Log de lo eliminado. |


---


## B.2 Modelo Canónico de Dominio y Persistencia

### B.2.1 Entidades principales — campos y tipos

| Entidad | Campos clave | PK / FK / Índices |
| --- | --- | --- |
| tenants | id UUID PK, nombre VARCHAR(200), nit VARCHAR(15) UNIQUE, tipo_entidad ENUM, regimen ENUM, activo BOOL, created_at TIMESTAMPTZ | PK: id. UK: nit. IDX: activo |
| empresas | id UUID PK, tenant_id UUID FK→tenants, nombre VARCHAR(200), nit VARCHAR(15), tipo_nomina_default ENUM, banco_pagador_codigo VARCHAR(10), activo BOOL | PK: id. FK: tenant_id. UK: (tenant_id, nit). IDX: tenant_id |
| personas | id UUID PK, tenant_id UUID FK, cedula VARCHAR(20), tipo_documento ENUM, primer_nombre VARCHAR(100), primer_apellido VARCHAR(100), fecha_nacimiento DATE, activo BOOL | PK: id. UK: (tenant_id, cedula). IDX: (tenant_id, cedula) |
| cargos | id UUID PK, tenant_id UUID FK, empresa_id UUID FK, codigo VARCHAR(20), denominacion VARCHAR(200), nivel ENUM, grado SMALLINT, clase_riesgo_arl SMALLINT, activo BOOL | PK: id. UK: (tenant_id, empresa_id, codigo). IDX: empresa_id |
| asignaciones_cargo | id UUID PK, cargo_id UUID FK, asignacion_basica NUMERIC(15,2), vigencia_desde DATE, vigencia_hasta DATE NULLABLE | PK: id. IDX: (cargo_id, vigencia_desde). Historial inmutable. |
| vinculaciones | id UUID PK, persona_id UUID FK, empresa_id UUID FK, cargo_id UUID FK, tipo_nomina ENUM, fecha_inicio DATE, fecha_retiro DATE NULLABLE, regimen_pensional ENUM, afp_id UUID NULLABLE, eps_id UUID NULLABLE, sindicato_id UUID NULLABLE, estado ENUM, acto_administrativo VARCHAR(50) | PK: id. IDX: (empresa_id, estado). IDX: (persona_id, estado). FK: todos los UUID. |
| salarios_historial | id UUID PK, vinculacion_id UUID FK, asignacion_basica NUMERIC(15,2), factores_salariales JSONB, tipo_cambio ENUM, vigencia_desde DATE, vigencia_hasta DATE NULLABLE, decreto_ref VARCHAR(100), usuario_id UUID FK, created_at TIMESTAMPTZ | PK: id. IDX: (vinculacion_id, vigencia_desde). UNIQUE: (vinculacion_id, vigencia_desde). Append-only. |
| periodos_nomina | id UUID PK, empresa_id UUID FK, tipo_nomina ENUM, anio SMALLINT, mes SMALLINT, quincena SMALLINT NULLABLE, fecha_inicio DATE, fecha_fin DATE, estado ENUM, cdp_numero VARCHAR(50) NULLABLE, rp_numero VARCHAR(50) NULLABLE, cerrado_por UUID NULLABLE, cerrado_at TIMESTAMPTZ NULLABLE | PK: id. UK: (empresa_id, tipo_nomina, anio, mes, quincena). IDX: (empresa_id, estado). |
| conceptos | id UUID PK, tenant_id UUID FK, codigo VARCHAR(20), nombre VARCHAR(200), tipo ENUM(devengo\|deduccion\|prestacion), naturaleza ENUM(salarial\|no_salarial), formula TEXT, dependencias UUID[] DEFAULT '{}', factor_ibc BOOL, factor_cesantias BOOL, factor_prima BOOL, activo BOOL, vigencia_desde DATE, vigencia_hasta DATE NULLABLE, base_legal VARCHAR(200) | PK: id. UK: (tenant_id, codigo, vigencia_desde). IDX: tenant_id, activo. |
| liquidaciones_empleado | id UUID PK, periodo_id UUID FK, vinculacion_id UUID FK, estado ENUM, total_devengado NUMERIC(15,2), total_deducciones NUMERIC(15,2), neto NUMERIC(15,2), ibc_salud NUMERIC(15,2), ibc_pension NUMERIC(15,2), ibc_arl NUMERIC(15,2), snapshot_id UUID FK, retried_from UUID NULLABLE | PK: id. UK: (periodo_id, vinculacion_id). IDX: periodo_id, vinculacion_id. |
| lineas_liquidacion | id UUID PK, liquidacion_id UUID FK, concepto_id UUID FK, valor NUMERIC(15,2), base_calculo NUMERIC(15,2), dias_aplica SMALLINT, formula_aplicada TEXT, override_manual BOOL DEFAULT FALSE, override_razon TEXT NULLABLE | PK: id. IDX: liquidacion_id. IDX: (liquidacion_id, concepto_id). |
| novedades | id UUID PK, vinculacion_id UUID FK, periodo_id UUID FK, tipo ENUM, subtipo ENUM NULLABLE, fecha_inicio DATE, fecha_fin DATE NULLABLE, valor NUMERIC(15,2) NULLABLE, estado ENUM, soporte_url TEXT NULLABLE, validado_por UUID NULLABLE, validado_at TIMESTAMPTZ NULLABLE, metadata JSONB DEFAULT '{}' | PK: id. IDX: (vinculacion_id, periodo_id). IDX: (periodo_id, tipo, estado). |
| libranzas | id UUID PK, vinculacion_id UUID FK, operadora_id UUID FK, numero_libranza VARCHAR(50), tipo_cuota ENUM, valor_cuota NUMERIC(15,2), cuotas_totales SMALLINT, cuotas_pagadas SMALLINT DEFAULT 0, fecha_primera_cuota DATE, periodicidad ENUM, cuenta_destino VARCHAR(30), estado ENUM, autorización_url TEXT, created_at TIMESTAMPTZ | PK: id. UK: (vinculacion_id, operadora_id, numero_libranza). IDX: (vinculacion_id, estado). |
| embargos | id UUID PK, vinculacion_id UUID FK, categoria ENUM(A\|B\|C\|D), juzgado VARCHAR(200), numero_proceso VARCHAR(50), fecha_auto DATE, fecha_notif_empleador DATE, valor_mensual NUMERIC(15,2), acumulado NUMERIC(15,2) DEFAULT 0, cuenta_judicial VARCHAR(30), estado ENUM, auto_url TEXT | PK: id. IDX: (vinculacion_id, estado, categoria). UK: (vinculacion_id, numero_proceso). |
| audit_log | id BIGSERIAL PK, tenant_id UUID, usuario_id UUID, accion VARCHAR(100), entidad VARCHAR(100), entidad_id UUID, payload_antes JSONB, payload_despues JSONB, ip_address INET, created_at TIMESTAMPTZ DEFAULT now() | PK: id. IDX: (tenant_id, created_at). IDX: (entidad, entidad_id). Append-only, no UPDATE/DELETE. |


### B.2.2 JSON Schema — Entidad Concepto (Rule Engine)

Esquema canónico de un concepto del motor de reglas. Este esquema es el contrato entre el motor de conceptos (M02) y el Rule Engine (B.3).


| Campo | Tipo | Req | Descripción |
| --- | --- | --- | --- |
| concept_code | string | Si | Código único del concepto. Ej: SAL_BASICO, HE_DIURNA, SS_SALUD_EMP |
| nombre | string | Si | Nombre descriptivo para UI y reportes |
| tipo | enum: devengo\|deduccion\|prestacion\|parafiscal | Si | Clasificación que determina signo en liquidación y tratamiento presupuestal |
| naturaleza | enum: salarial\|no_salarial | Si | Determina inclusión en bases de cesantías, prima, IBC |
| formula | string — expresión evaluable | Si | Expresión Python-like. Variables: AB, DIAS, IBC, UVT, SMLMV, ref(code). Ej: 'AB/30 * DIAS' |
| depends_on | array of concept_code | Si | Lista de conceptos requeridos para evaluar la fórmula. Define el DAG de cálculo. |
| priority | integer 1-999 | Si | Orden de evaluación dentro del mismo nivel topológico. Menor = primero. |
| rounding_rule | enum: CEILING\|FLOOR\|HALF_UP\|NONE | Si | Regla de redondeo del resultado. Nómina colombiana: CEILING (techo al peso). |
| factor_ibc | boolean | Si | True si este concepto entra en la base del IBC de SS |
| factor_cesantias | boolean | Si | True si entra en la base de liquidación de cesantías |
| factor_prima | boolean | Si | True si entra en la base de prima de servicios |
| factor_vacaciones | boolean | Si | True si entra en la base de liquidación de vacaciones |
| tope_mensual_uvt | number\|null | No | Tope máximo mensual en UVT. Null = sin tope. Ej: 16.0 para salud prepagada |
| tope_anual_uvt | number\|null | No | Tope máximo anual en UVT. Ej: 790.0 para renta exenta 25% |
| aplica_a | enum: todos\|sindicalizados\|no_sindicalizados\|cargo\|grupo | Si | Cobertura del concepto. Si es convención, referencia al acuerdo. |
| convenio_ref | uuid\|null | No | ID del acuerdo colectivo que origina este concepto extralegal |
| vigencia_desde | date ISO | Si | Fecha desde la que aplica este concepto o esta versión de la fórmula |
| vigencia_hasta | date\|null | No | Null = vigente. Al actualizar una fórmula, cerrar vigencia anterior y crear nueva. |
| base_legal | string | Si | Referencia normativa: artículo, ley, decreto. Ej: 'Art. 42 D.1042/1978' |
| override_permitido | boolean | Si | Si el jefe de nómina puede anular manualmente el valor calculado para un empleado |


---


## B.3 Especificación Técnica del Rule Engine

### B.3.1 Principios del motor

> **Propiedades invariantes del Rule Engine**
> 1. DETERMINISMO: dado el mismo conjunto de inputs (salario, días, novedades, parámetros del período), el motor produce siempre el mismo output. Sin aleatoriedad, sin dependencia de estado externo.
> 2. EVALUACIÓN TOPOLÓGICA: los conceptos se evalúan en orden topológico sobre su DAG de dependencias. Si A depende de B, B se evalúa antes que A. Ciclos en el DAG son un error de configuración, no un caso de ejecución.
> 3. ARITMÉTICA EXACTA: toda operación monetaria usa Python Decimal con 6 decimales de precisión intermedia. Redondeo solo al final: CEILING al peso para netos y deducciones.
> 4. TRAZABILIDAD COMPLETA: cada valor calculado guarda la fórmula aplicada, los valores de las variables en ese instante, y el resultado antes y después del redondeo.


### B.3.2 Algoritmo de evaluación
1. Cargar todos los conceptos activos para el tenant, empresa y período (vigencia_desde <= fecha_inicio_periodo AND (vigencia_hasta IS NULL OR vigencia_hasta >= fecha_fin_periodo)).
1. Construir el DAG: para cada concepto, agregar aristas desde sus depends_on. Verificar que el grafo es acíclico (topological sort — Kahn's algorithm). Si hay ciclo, lanzar ConceptCircularDependencyError con los nodos del ciclo.
1. Ejecutar topological sort para obtener el orden de evaluación. Conceptos sin dependencias van primero.
1. Para cada empleado en el período, en orden topológico: evaluar cada concepto con su fórmula. Variables del contexto de evaluación: AB (asignación básica), DIAS (días laborados), DIAS_MES (días del mes), UVT (valor UVT del año), SMLMV, IBC_PREV (IBC calculado hasta ese punto), y todos los conceptos ya calculados referenciables con ref('SAL_BASICO').
1. Aplicar overrides manuales si existen y están autorizados (override_permitido = true, override validado por usuario con rol supervisor).
1. Aplicar topes: si tope_mensual_uvt is not None, aplicar min(valor_calculado, tope_mensual_uvt × UVT).
1. Aplicar rounding_rule al resultado de cada concepto.
1. Calcular totales: total_devengado = sum(conceptos tipo devengo), total_deducciones = sum(conceptos tipo deduccion + prestacion + parafiscal empleado), neto = total_devengado - total_deducciones.
1. Guardar lineas_liquidacion con: concepto_id, valor, base_calculo, dias_aplica, formula_aplicada (texto de la fórmula con valores sustituidos).
1. Persistir snapshot del resultado completo como JSONB inmutable para comparaciones de variación y auditoría.


### B.3.3 Ejemplos de fórmulas DSL

| Concepto | Código | Fórmula DSL | Tipo redondeo |
| --- | --- | --- | --- |
| Salario básico proporcional | SAL_BASICO | AB / 30 * DIAS | CEILING |
| Hora extra diurna | HE_DIURNA | (AB / 30 / 8) * 1.25 * horas_extra_diurnas | CEILING |
| Hora extra nocturna | HE_NOCTURNA | (AB / 30 / 8) * 1.75 * horas_extra_nocturnas | CEILING |
| Aporte salud empleado | SS_SALUD_EMP | round_ceiling(ibc_salud * Decimal('0.04')) | CEILING |
| Aporte pensión empleado | SS_PENSION_EMP | round_ceiling(ibc_pension * Decimal('0.04')) | CEILING |
| Fondo solidaridad pensional (>4 SMLMV) | FSP | round_ceiling(ibc_pension * Decimal('0.01')) if ibc_pension > SMLMV * 4 else Decimal('0') | CEILING |
| Retención fuente procedimiento 1 | RETFUENTE_P1 | calcular_retencion_tabla_383(base_gravable_mensual, UVT) | CEILING |
| Prima servicios (causación mensual) | PRIMA_CAUS | round_ceiling((ref('SAL_BASICO') + ref('AUX_TRANS') + devengos_variables) / 12) | CEILING |
| Cesantías (causación mensual) | CESANTIAS_CAUS | round_ceiling(salario_base_cesantias * DIAS / 360) | CEILING |
| Renta exenta 25% | RENTA_EX_25 | min(round_ceiling(pagos_laborales * Decimal('0.25')), UVT * Decimal('790') / 12) | CEILING |


---


## B.4 Criterios de Aceptación Formales — Módulos Críticos

Formato Given/When/Then para los módulos de mayor riesgo. Estos AC son directamente ejecutables como docstrings de pytest con el framework pytest-bdd o como comentarios de especificación en los tests.


### B.4.1 M02 — Motor de conceptos / Rule Engine

| AC | Given | When | Then |
| --- | --- | --- | --- |
| AC-M02-01 Cálculo determinístico | Un período abierto con 1 empleado activo, AB=$3.000.000, 30 días laborados, sin novedades | Se ejecuta la preliquidación 3 veces consecutivas | Los 3 resultados son idénticos al peso. Total devengado = $3.000.000. Línea SAL_BASICO = $3.000.000. |
| AC-M02-02 Proporcional por días | Un empleado con AB=$2.000.000 que laboró 15 días en el período | Se ejecuta la preliquidación | SAL_BASICO = ceiling(2.000.000/30*15) = $1.000.000. Total devengado refleja solo los 15 días. |
| AC-M02-03 Tope IBC pensión 25 SMLMV | Un empleado con AB=$50.000.000 (> 25 SMLMV = $43.772.625) | Se calcula el aporte a pensión | IBC pensión = $43.772.625. Aporte pensión empleado = ceiling(43.772.625 * 0.04) = $1.750.905. |
| AC-M02-04 Exoneración parafiscal | Un empleado con IBC < 10 SMLMV ($17.509.050) en empresa privada | Se calculan parafiscales SENA e ICBF | Líneas SENA (2%) e ICBF (3%) = $0. Solo Caja de compensación (4%) aplica. |
| AC-M02-05 Salario integral | Un empleado con salario integral = $22.800.000 (> 10 SMLMV + 30%) | Se calcula IBC para SS | IBC = 22.800.000 * 0.70 = $15.960.000. Base SS y parafiscales = $15.960.000. |
| AC-M02-06 Ciclo en DAG | Se registra un concepto X con depends_on=[Y] y concepto Y con depends_on=[X] | Se intenta ejecutar la preliquidación | El sistema lanza ConceptCircularDependencyError indicando los conceptos X e Y. Nómina no se procesa. |


### B.4.2 M11 — Embargos judiciales

| AC | Given | When | Then |
| --- | --- | --- | --- |
| AC-M11-01 Prelación absoluta alimentos menores | Un empleado con salario neto de $2.000.000 con embargo de alimentos menores ($800.000) y embargo ordinario DIAN ($300.000) activos | Se procesa la nómina del período | Embargo alimentos menores = $800.000. Embargo ordinario DIAN = min(300.000, max(0, (2.000.000-800.000) * 0.20 - 0)) si excede el SMLMV. El SMLMV ($1.750.905) es inembargable para la deuda ordinaria. |
| AC-M11-02 Inembargabilidad SMLMV | Un empleado con salario = $1.900.000. Embargo ordinario banco = $500.000 | Se procesa la nómina | Excedente sobre SMLMV = 1.900.000 - 1.750.905 = $149.095. 20% = $29.819. Embargo aplicado = $29.819, no $500.000. |
| AC-M11-03 Bloqueo sin embargo de alimentos procesado | Un período con embargo de alimentos activo y estado = ACTIVO sin procesar en el período en curso | Se intenta cerrar definitivamente el período | El sistema bloquea el cierre con error EMBARGO_ALIMENTOS_SIN_PROCESAR. El cierre no puede ejecutarse hasta que el embargo esté aplicado. |


### B.4.3 M17 — Ciclo de pre-nómina y cierre

| AC | Given | When | Then |
| --- | --- | --- | --- |
| AC-M17-01 Preliquidación ilimitada | Un período en estado ABIERTO | Se ejecuta la preliquidación N veces (N ≥ 1) | Cada ejecución genera un snapshot con ID único, timestamp, y diferencias vs. snapshot anterior. El estado del período permanece ABIERTO. |
| AC-M17-02 Bloqueo de cierre sin validación | Un período en estado EN_REVISION con 2 alertas activas: 1 embargo sin procesar y 1 incapacidad sin transcribir | El jefe de nómina intenta ejecutar el cierre definitivo | El sistema rechaza el cierre con lista de alertas pendientes. Estado permanece EN_REVISION. |
| AC-M17-03 Irreversibilidad del cierre | Un período en estado CERRADO | Cualquier usuario intenta ejecutar una preliquidación o modificar una novedad | El sistema retorna HTTP 409 CONFLICT con mensaje PERIODO_CERRADO_INMUTABLE. La operación no se ejecuta. |
| AC-M17-04 Reapertura con doble autorización | Un período CERRADO con error detectado post-cierre | El administrador intenta reabrir sin segunda firma | El sistema rechaza con DOBLE_AUTORIZACION_REQUERIDA. Requiere aprobación adicional de usuario con rol supervisor distinto del que solicitó la reapertura. |


---


## B.5 Test Master Suite

Casos de prueba estructurados con input, output esperado y base legal. Formato compatible con pytest fixtures y con el hat Test Writer de AI-DLC.


| Escenario | Input | Output esperado | Base legal |
| --- | --- | --- | --- |
| TS-001 Liquidación estándar quincenal sector público | Empleado: AB=$3.500.000, 15 días laborados, afiliado EPS Sura, AFP Porvenir, Caja COMBARRANQUILLA, clase riesgo ARL 1 (0.522%). Sin novedades. | SAL_BASICO=$1.750.000. AUX_TRANS=0 (> 2 SMLMV). SS_SALUD_EMP=$70.000. SS_PENSION_EMP=$70.000. ARL=$0 (empleador). SENA=$0 (empleador, < 10 SMLMV). Neto=$1.610.000. Log auditoría generado. | CST Art. 127. D.1042/1978 Art. 42. Ley 1607/2012 (exoneración parafiscal). Ley 100/1993 tarifas. |
| TS-002 Empleado con auxilio de transporte | Empleado: AB=$1.700.000 (< 2 SMLMV = $3.501.810), 30 días, sin novedades | AUX_TRANS=$249.095. SAL_BASICO=$1.700.000. IBC_SS=$1.700.000 (no incluye aux. trans.). Base cesantías = $1.700.000 + $249.095 = $1.949.095. | CST Art. 128. Circular MinTrabajo: auxilio transporte no es salario pero sí factor cesantías/prima. |
| TS-003 Incapacidad origen común días 1-2 | Empleado AB=$2.800.000. Incapacidad 2 días en el período. Días laborados=28. | Días 1-2 pagados por empleador al 66.67%. Valor incapacidad = ceiling(2.800.000/30 * 0.6667 * 2) = $124.587. IBC para parafiscales = solo sobre 28 días trabajados, no incluye el auxilio de incapacidad. | D.1427/2022. Ley 100/1993 Art. 227. |
| TS-004 Embargo alimentos + libranza coexistentes | Empleado AB=$4.000.000. Embargo alimentos=$1.200.000. Libranza cuota=$800.000. Sin otras deducciones. | SS obligatorias primero: SS_total_emp = $320.000. Neto pre-embargo = $3.680.000. Embargo alimentos (cat. A, tope 50%) = min(1.200.000, 3.680.000*0.50) = $1.200.000. Neto post-embargo = $2.480.000. Libranza = min(800.000, max(0, 2.480.000 - SMLMV)) si está dentro del cupo 50%. Cupo = 2.480.000*0.50 = $1.240.000. Libranza aplicada = $800.000. Neto final = $1.480.000. | Ley 1098/2006 Art. 134. CST Arts. 154-156. Ley 1527/2012. |
| TS-005 Retroactivo salarial 6 meses | Empleado AB=$3.000.000 enero-junio. Decreto aplica 7% retroactivo desde enero. AB nuevo=$3.210.000. Liquidado en julio. | Retroactivo por mes = ceiling((3.210.000 - 3.000.000)/30 * días_laborados_ese_mes) para cada uno de los 6 meses. Total retroactivo salario = suma de 6 períodos. Reliquidación cesantías: diferencia IBC×días×tarifa por cada mes. Planilla N por cada mes retroactivo. | D.611/2025 Art. 59. D.1042/1978. Ley 1071/2006. |
| TS-006 Vacaciones anticipadas con retiro antes del año | Empleado sector privado con 8 meses laborados. Se otorgaron 15 días de vacaciones anticipadas. Se retira antes de cumplir el año. | Vacaciones causadas al retiro = 15 días × (8/12) = 10 días. Días anticipados que exceden lo causado = 15 - 10 = 5 días. Descuento en liquidación = ceiling(5 × (AB/30)). Liquidación final resta este valor de las prestaciones. | CST Art. 187. Sentencia CSJ ratio sobre vacaciones anticipadas. |
| TS-007 Mesada pensional dividida — 2 beneficiarios | Mesada total = $2.500.000. Beneficiario 1 (cónyuge): 60% = $1.500.000. Beneficiario 2 (hijo menor): 40% = $1.000.000. | Liquidación genera 2 registros separados. Retención fuente B1: calculada sobre $1.500.000 base mensual. Retención fuente B2 (menor): $0 (ingreso < umbral). Desprendibles separados. F220 individuales al 31/03 del año siguiente. | Ley 100/1993. CST Art. 251. D.1045/1978. |
| TS-008 Nómina electrónica DIAN — validación XML | Período cerrado con 1 empleado, neto=$1.610.000, retención=$0 | XML generado pasa validación XSD DIAN UBL 2.1. XML firmado con certificado válido. CUNE presente. Valores del XML coinciden exactamente con la liquidación del empleado (test de reconciliación). | Resolución DIAN 000013/2021. Ley 2466/2025. |


---


## B.6 API Contracts — Endpoints Críticos

Contratos OpenAPI 3.1 para los endpoints de mayor criticidad. Todos los endpoints requieren header Authorization: Bearer {JWT} con claims tenant_id, empresa_id, rol.


### B.6.1 Endpoints del ciclo de nómina

| Método | Path | Request body (Pydantic) | Response 200 | Errores |
| --- | --- | --- | --- | --- |
| POST | /api/v1/periodos/{periodo_id}/preliquidar | {}  (sin body — usa datos del período activo) | PreLiquidacionResponse: {snapshot_id, total_devengado, total_deducciones, total_neto, empleados_count, alertas: [], diferencias_vs_anterior: {}} | 401 JWT inválido. 403 rol insuficiente o tenant mismatch. 404 período no encontrado. 409 período no en estado ABIERTO o EN_REVISION. |
| POST | /api/v1/periodos/{periodo_id}/cerrar | CierreRequest: {confirmacion_1: bool, confirmacion_2: bool, observacion: str} | CierreResponse: {periodo_id, estado: 'CERRADO', cerrado_at, documentos_generados: [pila_path, dian_queue_id, dispersión_ids]} | 400 confirmaciones faltantes. 409 PERIODO_CON_ALERTAS_PENDIENTES (lista de alertas). 422 período no en estado EN_REVISION. |
| GET | /api/v1/periodos/{periodo_id}/variaciones | — | VariacionesResponse: {periodo_id, periodo_anterior_id, variacion_total_pct, variacion_por_concepto: [], variacion_por_empleado: [], alertas_rojas: [], alertas_amarillas: []} | 404 período no encontrado. 400 no hay período anterior para comparar. |
| POST | /api/v1/empleados/{vinculacion_id}/novedades | NovedadRequest: {tipo, subtipo, fecha_inicio, fecha_fin, valor, metadata: {}} | NovedadResponse: {novedad_id, estado: 'PENDIENTE_VALIDACION', alertas: []} | 400 fechas inválidas o conflicto con otra novedad activa. 404 vinculación no encontrada. 409 período cerrado. |
| GET | /api/v1/empleados/{vinculacion_id}/cupo-libranza | — | CupoLibranzaResponse: {vinculacion_id, salario_base, deducciones_actuales, cupo_disponible, cupo_porcentaje, libranzas_activas: []} | 404 vinculación no encontrada. |
| POST | /api/v1/aumentos/colectivo | AumentoColectivoRequest: {tipo, porcentaje, vigencia_desde, decreto_ref, cobertura: todos\|grupo, grupo_ids: []} | AumentoPreviewResponse: {empleados_afectados, total_retroactivo_estimado, impacto_ss_estimado, confirmacion_requerida: true} | 400 porcentaje inválido o vigencia futura incorrecta. 409 ya existe aumento para ese período. |
| POST | /api/v1/aumentos/colectivo/confirmar | ConfirmacionAumentoRequest: {aumento_preview_id, confirmado: true} | AumentoEjecutadoResponse: {empleados_actualizados, retroactivos_generados, planillas_n_generadas: []} | 404 preview no encontrado o expirado. 403 usuario distinto al que solicitó el preview. |


### B.6.2 Webhooks hacia sistemas externos

| Webhook | Evento disparador | Payload | Receptor |
| --- | --- | --- | --- |
| periodo.cerrado | Cierre definitivo del período | {tenant_id, empresa_id, periodo_id, tipo_nomina, total_neto, empleados_count, fecha_pago_estimada} | Sistema contable de la entidad (si tiene webhook configurado) |
| dispersion.confirmada | Banco confirma pago de nómina | {tenant_id, empresa_id, periodo_id, banco_codigo, valor_total, empleados_pagados, empleados_rechazados} | Sistema presupuestal (para confirmar orden de pago ejecutada) |
| dian.transmitida | DIAN acepta el XML de nómina electrónica | {tenant_id, empresa_id, periodo_id, cune_list, timestamp_dian} | Sistema contable (para registro contable del documento DIAN) |
| novedad.aprobada | Área de nómina aprueba novedad del empleado | {tenant_id, vinculacion_id, novedad_id, tipo, impacto_retencion_estimado} | Portal del empleado (push notification) |


---


## B.7 State Machines Formales

### B.7.1 Máquina de estado — Período de nómina

| Estado | Transición | Trigger | Guard | Acción al entrar |
| --- | --- | --- | --- | --- |
| ABIERTO | → EN_REVISION | preliquidar() | Período vigente y empleados activos > 0 | Generar snapshot S0, iniciar diff vs. período anterior |
| EN_REVISION | → ABIERTO | rechazar_preliquidacion() | Jefe de nómina rechaza con justificación | Registrar motivo de rechazo en log. Borrar alertas previas. |
| EN_REVISION | → CERRADO | cerrar(conf1=true, conf2=true) | 0 alertas críticas pendientes, confirmaciones explícitas | Ejecutar cierre: snapshots inmutables, generar cola DIAN, PILA, dispersión, asientos contables |
| CERRADO | → AJUSTE_PENDIENTE | detectar_error_post_cierre() | Error normativo o novedad omitida detectada | Registrar caso de ajuste, notificar jefe de nómina y admin |
| AJUSTE_PENDIENTE | → CERRADO | aplicar_nomina_ajuste() | Nómina de ajuste aprobada y procesada en período siguiente | Cerrar caso de ajuste, actualizar acumulados del empleado afectado |
| CERRADO | → EN_REVISION | reabrir(auth1, auth2) | Doble autorización: jefe de nómina + admin. Justificación obligatoria. | Log de reapertura inmutable, notificación a auditoría, resetear estado DIAN si aplica |


### B.7.2 Máquina de estado — Libranza

| Estado | Transición | Trigger | Guard |
| --- | --- | --- | --- |
| PENDIENTE_ACTIVACION | → ACTIVA | activar() | Cupo disponible suficiente, autorización del empleado adjunta, validado por jefe de nómina |
| PENDIENTE_ACTIVACION | → RECHAZADA | rechazar() | Cupo insuficiente o documentación incompleta — con justificación |
| ACTIVA | → SUSPENDIDA | suspender() | Neto del empleado cayó por debajo del límite 50% o solicitud aprobada de la operadora |
| SUSPENDIDA | → ACTIVA | reactivar() | Neto volvió a ser suficiente o período de gracia terminó |
| ACTIVA | → CANCELADA | cancelar(paz_y_salvo) | Paz y salvo emitido por la operadora, saldo = 0 |
| ACTIVA | → CANCELADA_RETIRO | retiro_empleado() | Empleado se retiró — notificación automática a la operadora con saldo pendiente |


### B.7.3 Máquina de estado — Documento DIAN (nómina electrónica)

| Estado | Siguiente | Trigger | Acción |
| --- | --- | --- | --- |
| GENERADO | → FIRMADO | firmar_xml() | Aplicar xmlsig con certificado del tenant |
| FIRMADO | → TRANSMITIDO | transmitir_dian() | POST a API DIAN. Guardar respuesta. |
| TRANSMITIDO | → ACEPTADO | recibir_cune() | DIAN devuelve CUNE. Persiste en documento. |
| TRANSMITIDO | → RECHAZADO | recibir_rechazo_dian() | DIAN devuelve error. Registrar código de error. Activar retry. |
| RECHAZADO | → CORREGIDO | generar_ajuste() | Generar XML de ajuste referenciando el documento original. Sufijo _C. |
| CORREGIDO | → FIRMADO | firmar_xml() | Volver al flujo de firma y transmisión del documento corregido |


---


## B.8 Matriz de Riesgo para Generación Automática con Claude Code

Clasificación de módulos por nivel de riesgo en generación automática. Los módulos CRÍTICOS requieren revisión humana obligatoria por un experto en nómina colombiana antes de ir a producción, independientemente de que los tests pasen.


| Riesgo | Módulo | Razón del riesgo | Mitigación |
| --- | --- | --- | --- |
| CRÍTICO | M02 Rule Engine — fórmulas de cálculo | Un error en la fórmula de un concepto puede afectar miles de empleados simultáneamente sin que los tests sintácticos lo detecten. El error puede ser legalmente correcto en el contexto general pero incorrecto para el contexto colombiano específico. | Hat TDD obligatorio. Test TS-001 a TS-008 deben pasar. Revisión por contador/abogado laboral colombiano antes de merge a main. Firmar checklist de validación legal. |
| CRÍTICO | M11 Embargos judiciales — prelación | Un error en el algoritmo de prelación puede generar responsabilidad solidaria penal para el representante legal. La inembargabilidad del SMLMV es un límite absoluto. | Test AC-M11-01 a AC-M11-03 obligatorios. Revisión legal por abogado laboral antes de producción. Modo shadow run: ejecutar el módulo en paralelo con el sistema anterior durante 2 períodos antes del cutover. |
| CRÍTICO | M14 DIAN — nómina electrónica | XML firmado incorrectamente o con valores incorrectos puede generar sanciones de la DIAN. El CUNE es irrevocable. | XSD validation en CI antes de cada deploy. Test con XML de producción del período anterior. Ambiente de certificación DIAN obligatorio antes de producción. |
| CRÍTICO | M12 Liquidación definitiva — retiro | Un error en la liquidación de retiro genera litigios laborales. Los plazos de la Ley 1071/2006 (15 días hábiles) tienen sanción de mora automática. | Test TS-006. Revisión manual de la primera liquidación real de cada cliente antes de confirmarla. |
| ALTO | M13 PILA — generación planilla | Error en el formato del archivo PILA genera rechazo del operador y mora en SS con intereses. Afecta a todos los empleados del período. | Test de validación del layout por banco de pruebas del operador antes de producción. Test de idempotencia: generar el mismo archivo 2 veces produce bytes idénticos. |
| ALTO | M21 Retroactivos — reliquidación | El retroactivo mal calculado genera diferencias en cesantías que deben girarse al fondo en plazo. El incumplimiento tiene sanción de mora. | Test TS-005. Validar que los valores de planillas N de corrección coinciden con la diferencia entre los snapshots de preliquidación. |
| ALTO | M24 Multi-tenant — aislamiento RLS | Una brecha de tenant contamina datos confidenciales de nómina entre clientes. Es el peor escenario de seguridad del sistema. | Hat Adversarial obligatorio. 100% de los endpoints deben tener test de cross-tenant que esperan 403. Penetration test externo antes de primer cliente productivo. |
| MEDIO | M08 Vacaciones — saldo y anticipadas | Error en el saldo de vacaciones puede generar pago doble o retenciones indebidas en la liquidación. El impacto es por empleado. | Test TS-006. Verificar invariante: días_causados - días_disfrutados - días_compensados = saldo_actual, en cada período. |
| MEDIO | M19 Conciliación parafiscales | El ajuste manual incorrecto puede generar mora en SS. Riesgo acotado al período en cuestión. | Log inmutable de cada ajuste. Reporte de diferencias disponible para auditoría. Límite de ajuste: máximo 5% del valor calculado requiere segunda firma. |
| BAJO | M22 Reportes y UX | Error en un reporte no afecta el cálculo. Solo afecta la visualización. | Tests de renderizado y de totales (suma de líneas = total del encabezado). Revisión visual del equipo de UX. |
| BAJO | M25 Migración histórica | Error en migración de datos históricos no afecta nóminas futuras si se valida correctamente. Rollback disponible. | Test de idempotencia. Ambiente de staging con datos reales anonimizados del cliente antes de la migración productiva. |


---


## B.9 Plan de Implementación AI-DLC — Refinado con Estimaciones y Criterios de Done


| Fase | Módulos | Duración estimada | Criterio de done | Workflow AI-DLC |
| --- | --- | --- | --- | --- |
| FASE 0 — Fundamentos | Infraestructura: PostgreSQL + RLS + migraciones Alembic. M24 Multi-tenant. Autenticación JWT. CLAUDE.md. Estructura de proyecto. | 2 semanas | Tenant A y Tenant B aislados: query de empleados de A retorna 403 para token de B. mypy strict 0 errores. Docker Compose funcional. | Default — 4 Units paralelos |
| FASE 1 — Maestros | M01 Personas/Empleados/Cargos. M04 Historia laboral. M05 Tipos de nómina. Endpoints CRUD con validación Zod. | 2 semanas | CRUD completo con tests de tenant isolation. API docs generadas (OpenAPI). Cobertura > 85%. | TDD para entidades con historial inmutable |
| FASE 2 — Rule Engine | M02 Rule Engine: DSL, evaluación topológica, JSON schema conceptos, parámetros normativos 2026. Conceptos estándar precargados. | 3 semanas | TS-001 y TS-002 pasan. Test de ciclo en DAG detectado correctamente. Performance: 10.000 empleados liquidados en < 5 minutos. | TDD — Test Writer define TS-001 a TS-005 antes de Build |
| FASE 3 — Ciclo de liquidación | M17 Pre-nómina y aprobación. M07 Sustitución pensional. M20 Mesada dividida. M03 Encargos. | 3 semanas | AC-M17-01 a AC-M17-04 pasan. State machine período completa. Cierre irreversible verificado. | TDD + state machine tests |
| FASE 4 — Prestaciones y novedades | M08 Vacaciones (anticipadas + colectivas). M09 Incapacidades y licencias. M12 Liquidación definitiva. | 3 semanas | TS-006 pasa. Invariante de saldo de vacaciones verificado. Liquidación definitiva genera todos los documentos requeridos. | TDD para casos límite |
| FASE 5 — Descuentos y SS | M10 Libranzas + state machine. M11 Embargos + prelación. M13 PILA. M19 Conciliación parafiscales. | 3 semanas | AC-M11-01 a AC-M11-03 pasan. TS-004 pasa. Archivo PILA válido en banco de pruebas del operador. Hat Adversarial en M11 y M13. | Adversarial para M11 y M13 |
| FASE 6 — Integraciones externas | M14 DIAN (UBL 2.1 + firma + transmisión). M26 Dispersión bancaria (8 bancos). M27 Integración presupuestal. | 4 semanas | TS-008 pasa. XML DIAN acepta en ambiente de certificación. Archivo dispersión válido en portal de pruebas de cada banco. Circuit breakers activos. | Default + mocks de cada sistema externo |
| FASE 7 — Salariales y tributario | M21 Retroactivos + historial. M16 Convenciones colectivas. M28 F220. M29 Portal deducciones. | 3 semanas | TS-005 pasa. F220 generado coincide con nómina electrónica (test de reconciliación). Límite global deducciones 40% verificado. | TDD para retroactivos |
| FASE 8 — Agentes IA y UX | M15 Asistente IA A0. M23 Agentes A1-A8. M22 Reportes y variaciones. M25 Migración histórica. | 4 semanas | Confirmación HITL verificada (AC). Scope de tenant en contexto de agentes verificado. Dashboard 10 pasos funcional. Hat Adversarial en agentes. | Adversarial para agentes IA |
| FASE 9 — Portal B2B y hardening | M18 Portal operadoras de libranza. Stress test: 500 empresas × 10.000 empleados concurrentes. Penetration test externo. Hardening legal. | 3 semanas | Load test: P95 < 5 minutos para 10.000 empleados. 0 vulnerabilidades críticas en pentest. Revisión legal de módulos CRÍTICOS por abogado laboral. Runbook de rollback documentado. | Hypothesis para debugging de performance |


# 8. Control de Versiones y Aprobación

| Versión | Fecha | Autor | Cambios principales |
| --- | --- | --- | --- |
| 1.0 | Abril 2026 | José Carlos Herrera Reyes | Versión inicial — PRD completo con RF y RNF. Validado contra GTH-PRC02 CGN v03, Guía Régimen Prestacional FP 2019 y Manual de Administración de Nómina. |
| 2.0 | Abril 2026 | José Carlos Herrera Reyes | Corrección numeración secciones. M16 Convenciones Colectivas. M05 y M13 completos. Vacaciones anticipadas/colectivas. Roles y permisos. Integraciones. |
| 3.0 | Abril 2026 | José Carlos Herrera Reyes | M17-M20: Pre-nómina, Portal Operadoras, Conciliación PILA, Mesada dividida. |
| 4.0 | Abril 2026 | José Carlos Herrera Reyes | M21 Aumentos y Retroactivos. M22 Reportes y UX. Flujo guiado 10 pasos. Portal empleado. |
| 5.0 | Abril 2026 | José Carlos Herrera Reyes | M23-M25: Multi-agente, multi-tenant, migración histórica. |
| 6.0 | Abril 2026 | José Carlos Herrera Reyes | M26-M29: Dispersión bancaria, integración presupuestal, F220, portal deducciones tributarias. |
| 7.0 | Abril 2026 | José Carlos Herrera Reyes | Apéndice A: Stack, DAG 9 fases, CLAUDE.md, quality gates, hat workflows. |
| 8.0 | Abril 2026 | José Carlos Herrera Reyes | Apéndice B — Auditoría maestra AI-DLC: Arquitectura técnica objetivo (bounded contexts, eventos de dominio, circuit breakers, jobs batch), modelo canónico de dominio con DDL y JSON Schema, Rule Engine con DSL y evaluación topológica, state machines formales para 5 entidades, criterios BDD Given/When/Then para 5 escenarios críticos, Test Master Suite 15 casos, API Contracts OpenAPI con error estándar, mapa de riesgo IA por módulo, plan de implementación 9 fases con criterios de salida. PRD enterprise listo para generación autónoma de código productivo. |


| Rol | Nombre | Firma | Fecha |
| --- | --- | --- | --- |
| Autor y responsable del producto | José Carlos Herrera Reyes |  | Abril 2026 |
| Revisor técnico |  |  |  |
| Revisor legal/normativo |  |  |  |
| Aprobador |  |  |  |

