
* pruebas funcionales
* pruebas integrales
* pruebas UAT
* casos para QA
* checklist de salida a producción

⸻

PLAN MAESTRO DE PRUEBAS – SISTEMA DE NÓMINA

1. Objetivo

Validar que el sistema de nómina liquide correctamente los períodos de pago de los empleados, aplicando salario, novedades, deducciones, aportes, retroactivos, prestaciones, validaciones legales, generación de pago, contabilización y trazabilidad, bajo distintos escenarios operativos y excepcionales.

⸻

2. Alcance

Este plan cubre:

* creación y parametrización del empleado
* definición de salario
* liquidación mensual y quincenal
* aumentos de sueldo
* retroactivos
* novedades
* incapacidades
* vacaciones
* licencias
* suspensiones
* deducciones
* embargos
* préstamos
* seguridad social
* parafiscales
* prestaciones sociales
* liquidación final
* comprobantes
* archivo bancario
* asientos contables
* auditoría
* reapertura y reliquidación

⸻

3. Tipos de prueba a ejecutar

3.1 Pruebas funcionales

Validan que cada proceso haga lo que debe hacer.

3.2 Pruebas de integración

Validan interacción entre nómina, seguridad social, contabilidad, tesorería y archivo bancario.

3.3 Pruebas de regresión

Validan que cambios nuevos no dañen procesos ya existentes.

3.4 Pruebas de datos

Validan consistencia de cálculos, acumulados, históricos y parametrización.

3.5 Pruebas de seguridad

Validan perfiles, permisos, cierres, aprobaciones y trazabilidad.

3.6 Pruebas de rendimiento

Validan tiempos de liquidación para nóminas masivas.

3.7 Pruebas UAT

Validación del usuario final.

⸻

4. Estructura sugerida del caso de prueba

Cada caso debe tener:

* Código
* Nombre
* Objetivo
* Precondiciones
* Datos de entrada
* Pasos
* Resultado esperado
* Resultado obtenido
* Estado: aprobado / fallido / bloqueado
* Evidencia
* Observaciones

⸻

5. MATRIZ DE CASOS DE USO Y PLANES DE PRUEBA

⸻

MÓDULO A. PARAMETRIZACIÓN GENERAL

Caso A1. Crear concepto de nómina salarial

Objetivo: Validar creación de concepto salarial.
Precondición: Usuario con permisos de parametrización.
Pasos:

1. Crear concepto “Retroactivo salarial”.
2. Marcarlo como devengo.
3. Mararlo como salarial.
4. Indicar que afecta seguridad social, prestaciones y retención.

Resultado esperado:

* El concepto se guarda correctamente.
* Queda disponible en novedades y liquidación.
* El sistema lo usa como base salarial.

⸻

Caso A2. Crear concepto no salarial

Resultado esperado:

* El sistema no lo incluya como base de seguridad social ni prestaciones, salvo parametrización especial.

⸻

Caso A3. Modificar porcentaje de salud, pensión o parafiscales

Resultado esperado:

* La nueva parametrización aplique solo desde la vigencia definida.
* No altere liquidaciones ya cerradas.

⸻

Caso A4. Parametrizar salario mínimo, auxilio de transporte y UVT

Resultado esperado:

* Los cálculos nuevos usen el valor vigente.
* Liquidaciones anteriores mantengan histórico.

⸻

Caso A5. Parametrización incompleta

Resultado esperado:

* El sistema bloquee la liquidación y muestre error claro.

⸻

MÓDULO B. MAESTRO DE EMPLEADOS

Caso B1. Crear empleado completo

Resultado esperado:

* El empleado quede listo para liquidación.

Caso B2. Crear empleado sin EPS

Resultado esperado:

* El sistema no permita liquidar o al menos deje alerta crítica.

Caso B3. Crear empleado sin fondo de pensión

Resultado esperado:

* Bloqueo o alerta según reglas del negocio.

Caso B4. Empleado con salario integral

Resultado esperado:

* Se aplique tratamiento correcto de bases.

Caso B5. Empleado con salario variable

Resultado esperado:

* El sistema permita promedios donde corresponda.

Caso B6. Empleado retirado

Resultado esperado:

* No aparezca en liquidación ordinaria posterior a retiro.

Caso B7. Empleado con ingreso en mitad del período

Resultado esperado:

* Liquidación proporcional por días.

⸻

MÓDULO C. APERTURA Y CONTROL DE PERÍODOS

Caso C1. Crear período mensual

Resultado esperado: Período abierto y disponible para liquidar.

Caso C2. Crear período quincenal

Resultado esperado: Se distingan Q1 y Q2.

Caso C3. Intentar liquidar período cerrado

Resultado esperado: El sistema bloquee.

Caso C4. Intentar crear período duplicado

Resultado esperado: El sistema no permita duplicidad.

Caso C5. Reabrir período con permisos

Resultado esperado: Quede trazabilidad de reapertura.

Caso C6. Reabrir período sin permisos

Resultado esperado: Bloqueo por seguridad.

⸻

MÓDULO D. LIQUIDACIÓN BÁSICA DEL SALARIO

Caso D1. Empleado activo todo el período

Resultado esperado: Pago completo de 30 días o quincena completa.

Caso D2. Empleado ingresó a mitad de mes

Resultado esperado: Pago proporcional.

Caso D3. Empleado se retiró a mitad de mes

Resultado esperado: Pago proporcional hasta fecha de retiro.

Caso D4. Cambio de salario dentro del período

Resultado esperado: Liquidación proporcional por tramo salarial.

Caso D5. Empleado con jornada parcial

Resultado esperado: Cálculo según reglas parametrizadas.

Caso D6. Empleado sin días laborados

Resultado esperado: Cero salario o solo conceptos aplicables.

⸻

MÓDULO E. NOVEDADES

Caso E1. Registrar horas extras diurnas

Resultado esperado: Liquidación correcta según porcentaje.

Caso E2. Registrar horas extras nocturnas

Resultado esperado: Recargo correcto.

Caso E3. Registrar dominicales

Resultado esperado: Liquidación correcta.

Caso E4. Registrar festivos

Resultado esperado: Aplicación correcta.

Caso E5. Registrar bonificación salarial

Resultado esperado: Afecte bases salariales.

Caso E6. Registrar bonificación no salarial

Resultado esperado: No afecte bases salariales según parametrización.

Caso E7. Registrar novedad duplicada

Resultado esperado: El sistema la detecte o alerte.

Caso E8. Registrar novedad fuera del período

Resultado esperado: Bloqueo o advertencia.

Caso E9. Registrar novedad no aprobada

Resultado esperado: No se incluya en liquidación.

Caso E10. Registrar ausencia injustificada

Resultado esperado: Descuento de días.

Caso E11. Registrar licencia no remunerada

Resultado esperado: Descuento y ajuste de aportes.

Caso E12. Registrar licencia remunerada

Resultado esperado: Pago sin descuento salarial.

⸻

MÓDULO F. AUMENTOS DE SUELDO

Caso F1. Aumento con vigencia futura

Resultado esperado: No afecta período actual.

Caso F2. Aumento con vigencia en el período actual

Resultado esperado: Se aplique proporcionalmente o desde fecha definida.

Caso F3. Aumento con vigencia retroactiva

Resultado esperado: Se generen retroactivos pendientes.

Caso F4. Cambio de aumento antes de pagar retroactivo

Resultado esperado: Recalcular retroactivo.

Caso F5. Aumento duplicado sobre mismo rango de fechas

Resultado esperado: Bloqueo o alerta.

Caso F6. Aumento que deja salario menor al mínimo

Resultado esperado: Bloqueo.

⸻

MÓDULO G. RETROACTIVOS

Caso G1. Retroactivo salarial programado para esta quincena

Resultado esperado: El sistema lo detecta, calcula e incluye.

Caso G2. Retroactivo salarial programado para otra quincena

Resultado esperado: No se incluya en el período actual.

Caso G3. Retroactivo ya pagado

Resultado esperado: No se vuelva a incluir.

Caso G4. Retroactivo parcial por días

Resultado esperado: Cálculo proporcional correcto.

Caso G5. Retroactivo de varias quincenas acumuladas

Resultado esperado: Suma correcta de períodos origen.

Caso G6. Retroactivo con empleado retirado

Resultado esperado: Se incluya en liquidación final o en el mecanismo definido.

Caso G7. Retroactivo modificado manualmente

Resultado esperado: Quede auditoría y recálculo correcto.

Caso G8. Retroactivo sin concepto parametrizado

Resultado esperado: Bloqueo.

Caso G9. Retroactivo afecta seguridad social

Resultado esperado: Recalcule descuentos y aportes.

Caso G10. Retroactivo afecta prestaciones

Resultado esperado: Ajuste provisiones o acumulados.

Caso G11. Retroactivo en período cerrado

Resultado esperado: Se pague en período abierto definido, no en uno cerrado.

Caso G12. Retroactivo con división en varias quincenas

Resultado esperado: El sistema pague solo la fracción asignada.

⸻

MÓDULO H. SEGURIDAD SOCIAL

Caso H1. Cálculo normal de salud

Resultado esperado: Descuento trabajador y aporte patronal correctos.

Caso H2. Cálculo normal de pensión

Resultado esperado: Porcentajes correctos.

Caso H3. Empleado con fondo de solidaridad

Resultado esperado: Descuento adicional correcto.

Caso H4. IBC inferior al mínimo

Resultado esperado: Ajuste o alerta según reglas.

Caso H5. IBC superior al tope máximo

Resultado esperado: Aplicación del tope.

Caso H6. Salario integral

Resultado esperado: Base correcta según normatividad parametrizada.

Caso H7. Empleado con incapacidad

Resultado esperado: IBC y aportes coherentes.

Caso H8. Empleado con licencia no remunerada

Resultado esperado: Ajuste de días y aportes.

Caso H9. Empleado pensionado

Resultado esperado: No aporte a pensión si así corresponde.

Caso H10. Error de entidad afiliadora

Resultado esperado: Bloqueo o alerta.

⸻

MÓDULO I. PARAFISCALES

Caso I1. Caja de compensación

Resultado esperado: Cálculo correcto.

Caso I2. SENA e ICBF con exoneración

Resultado esperado: No se liquiden cuando corresponda.

Caso I3. SENA e ICBF sin exoneración

Resultado esperado: Se liquiden correctamente.

Caso I4. Base parafiscal alterada por retroactivo

Resultado esperado: Se ajuste en el período de pago.

⸻

MÓDULO J. PRESTACIONES SOCIALES Y PROVISIONES

Caso J1. Provisión mensual de prima

Resultado esperado: Correcta según días y salario base.

Caso J2. Provisión de cesantías

Resultado esperado: Correcta.

Caso J3. Provisión intereses de cesantías

Resultado esperado: Correcta.

Caso J4. Provisión vacaciones

Resultado esperado: Correcta y sin auxilio de transporte si no corresponde.

Caso J5. Aumento salarial con impacto en provisiones

Resultado esperado: Recalcular acumulados o provisiones.

Caso J6. Retroactivo con impacto en prima

Resultado esperado: Ajuste de base prestacional.

Caso J7. Suspensión o licencia no remunerada

Resultado esperado: Ajuste de días causados.

⸻

MÓDULO K. VACACIONES

Caso K1. Vacaciones normales

Resultado esperado: Pago correcto de días de vacaciones.

Caso K2. Vacaciones con saldo insuficiente

Resultado esperado: Bloqueo.

Caso K3. Vacaciones que cruzan períodos

Resultado esperado: División correcta entre períodos.

Caso K4. Vacaciones con salario variable

Resultado esperado: Promedio correcto.

Caso K5. Vacaciones durante aumento salarial

Resultado esperado: Base correcta según fecha.

Caso K6. Vacaciones compensadas en dinero

Resultado esperado: Liquidación correcta si aplica.

⸻

MÓDULO L. INCAPACIDADES Y LICENCIAS

Caso L1. Incapacidad general corta

Resultado esperado: Pago según parametrización.

Caso L2. Incapacidad larga

Resultado esperado: Distribución correcta del responsable de pago.

Caso L3. Incapacidad laboral por ARL

Resultado esperado: Manejo correcto.

Caso L4. Licencia de maternidad

Resultado esperado: Cálculo correcto.

Caso L5. Licencia de paternidad

Resultado esperado: Cálculo correcto.

Caso L6. Licencia no remunerada

Resultado esperado: Sin pago salarial y con ajustes de aportes.

Caso L7. Cruce entre incapacidad y vacaciones

Resultado esperado: El sistema detecte conflicto.

Caso L8. Cruce entre incapacidad y horas extras

Resultado esperado: Bloqueo o corrección.

⸻

MÓDULO M. DEDUCCIONES, PRÉSTAMOS Y EMBARGOS

Caso M1. Descuento por préstamo interno

Resultado esperado: Se descuente cuota correcta.

Caso M2. Descuento por libranza

Resultado esperado: Aplicación correcta.

Caso M3. Embargo judicial ordinario

Resultado esperado: Tope legal respetado.

Caso M4. Embargo por alimentos

Resultado esperado: Prioridad y cálculo correctos.

Caso M5. Concurrencia de embargo + libranza + préstamo

Resultado esperado: Orden de prioridad correcto.

Caso M6. Deducción que deja neto negativo

Resultado esperado: Bloqueo o ajuste.

Caso M7. Deducción sin autorización

Resultado esperado: No se aplique.

⸻

MÓDULO N. RETENCIÓN EN LA FUENTE

Caso N1. Empleado sin retención

Resultado esperado: Valor cero.

Caso N2. Empleado con retención procedimiento 1

Resultado esperado: Cálculo correcto.

Caso N3. Empleado con procedimiento 2

Resultado esperado: Aplicación correcta.

Caso N4. Con AFC

Resultado esperado: Disminución correcta de base.

Caso N5. Con deducción por dependientes

Resultado esperado: Aplicación correcta.

Caso N6. Con medicina prepagada

Resultado esperado: Aplicación correcta dentro de topes.

Caso N7. Retroactivo con efecto en retención

Resultado esperado: Recalcular base del período.

⸻

MÓDULO O. LIQUIDACIÓN FINAL

Caso O1. Retiro sin indemnización

Resultado esperado: Pago de salario, prestaciones y vacaciones pendientes.

Caso O2. Retiro con indemnización

Resultado esperado: Inclusión correcta.

Caso O3. Retiro a mitad de quincena

Resultado esperado: Proporcional correcto.

Caso O4. Retiro con retroactivos pendientes

Resultado esperado: Inclusión en la liquidación final.

Caso O5. Retiro con préstamo pendiente

Resultado esperado: Aplicación según política.

Caso O6. Retiro con vacaciones pendientes

Resultado esperado: Liquidación correcta.

Caso O7. Retiro con incapacidades en curso

Resultado esperado: Tratamiento correcto según reglas definidas.

⸻

MÓDULO P. COMPROBANTES Y PAGO

Caso P1. Generación de comprobante individual

Resultado esperado: Mostrar todos los conceptos con valores correctos.

Caso P2. Comprobante con retroactivo

Resultado esperado: Mostrar retroactivo separado.

Caso P3. Archivo bancario correcto

Resultado esperado: Total del archivo igual al total neto de la nómina.

Caso P4. Empleado sin cuenta bancaria

Resultado esperado: Bloqueo o exclusión controlada.

Caso P5. Archivo bancario con empleado duplicado

Resultado esperado: Detección de inconsistencia.

⸻

MÓDULO Q. CONTABILIZACIÓN

Caso Q1. Generación de asiento contable de nómina

Resultado esperado: Débitos y créditos cuadrados.

Caso Q2. Integración por centro de costo

Resultado esperado: Distribución correcta.

Caso Q3. Retroactivo con asiento contable

Resultado esperado: Reconocimiento correcto del gasto.

Caso Q4. Provisiones mensuales

Resultado esperado: Registro correcto.

Caso Q5. Error de parametrización contable

Resultado esperado: Bloqueo y mensaje claro.

⸻

MÓDULO R. PILA Y SALIDAS LEGALES

Caso R1. Generación de novedades PILA

Resultado esperado: Ingreso, retiro, incapacidad, vacaciones, licencia correctamente reflejados.

Caso R2. Días cotizados consistentes

Resultado esperado: Cuadre con nómina.

Caso R3. Retroactivo con impacto en PILA

Resultado esperado: Manejo conforme al diseño funcional definido.

Caso R4. Error en tipo de cotizante

Resultado esperado: Bloqueo o alerta crítica.

⸻

MÓDULO S. AUDITORÍA Y SEGURIDAD

Caso S1. Usuario sin permiso intenta aprobar nómina

Resultado esperado: Bloqueo.

Caso S2. Usuario con permiso aprueba nómina

Resultado esperado: Cambio de estado y auditoría.

Caso S3. Modificación posterior a aprobación

Resultado esperado: Requiere reapertura o autorización especial.

Caso S4. Cambio manual en retroactivo

Resultado esperado: Bitácora completa.

Caso S5. Eliminación de novedad liquidada

Resultado esperado: Bloqueo o control de reversión.

⸻

MÓDULO T. REPROCESO Y RELIQUIDACIÓN

Caso T1. Reapertura y reliquidación de nómina

Resultado esperado: Recalcular correctamente sin duplicidades.

Caso T2. Reliquidación por cambio de salario

Resultado esperado: Diferencias claras y trazables.

Caso T3. Reliquidación por cambio de novedad

Resultado esperado: Ajuste correcto.

Caso T4. Reliquidación de retroactivo ya pagado

Resultado esperado: No duplicar; generar ajuste diferencial.

⸻

MÓDULO U. PRUEBAS MASIVAS Y DE ESTRÉS

Caso U1. Liquidar 100 empleados

Resultado esperado: Tiempo aceptable y resultados correctos.

Caso U2. Liquidar 1.000 empleados

Resultado esperado: No degradación crítica.

Caso U3. Liquidar nómina con muchos retroactivos

Resultado esperado: Rendimiento aceptable y sin duplicidad.

Caso U4. Procesar múltiples novedades simultáneas

Resultado esperado: Sin bloqueos ni cálculos erróneos.

⸻

6. ESCENARIOS INTEGRALES DE NEGOCIO

Estos son los más importantes para UAT porque mezclan varios módulos.

⸻

Escenario Integral 1

Empleado nuevo que ingresa el 10 del mes, tiene horas extras y descuento por préstamo
Validar:

* días proporcionales
* horas extras
* préstamo
* salud y pensión
* neto

⸻

Escenario Integral 2

Empleado con aumento retroactivo desde enero pagado en segunda quincena de marzo
Validar:

* nuevo salario
* retroactivo acumulado
* inclusión automática en período de pago
* impacto en seguridad social
* impacto en retención
* comprobante

⸻

Escenario Integral 3

Empleado con incapacidad, vacaciones y cambio salarial
Validar:

* reglas de incompatibilidad
* cálculos por tramo
* bases correctas

⸻

Escenario Integral 4

Empleado retirado con retroactivo pendiente, préstamo y vacaciones acumuladas
Validar:

* liquidación final completa
* retroactivo pendiente
* deducciones
* neto final

⸻

Escenario Integral 5

Nómina masiva con varios empleados, algunos con retroactivos y otros con embargos
Validar:

* rendimiento
* consistencia general
* total banco
* total contable
* trazabilidad

⸻

7. CASOS NEGATIVOS

Estos son obligatorios.

Negativo 1

Liquidar empleado sin salario.

Negativo 2

Liquidar empleado sin afiliaciones.

Negativo 3

Cargar retroactivo sin fecha de vigencia.

Negativo 4

Cargar dos aumentos sobre el mismo período.

Negativo 5

Pagar retroactivo ya pagado.

Negativo 6

Liquidar período cerrado.

Negativo 7

Modificar nómina aprobada sin permisos.

Negativo 8

Generar archivo bancario con netos negativos.

Negativo 9

Registrar novedad fuera del período.

Negativo 10

Crear deducción superior al permitido.

Resultado esperado general: el sistema debe bloquear o advertir de forma clara.

⸻

8. CRITERIOS DE ACEPTACIÓN

El sistema se considera aprobado si:

* los cálculos coinciden con reglas de negocio definidas
* no hay duplicidad de retroactivos
* los netos son correctos
* los aportes y deducciones cuadran
* la contabilización cuadra
* el archivo bancario cuadra
* la trazabilidad existe
* los perfiles de seguridad funcionan
* los errores son claros y controlados

⸻

9. CHECKLIST DE SALIDA A PRODUCCIÓN

Antes de salir a producción validar:

* conceptos parametrizados
* porcentajes legales vigentes
* salarios mínimos vigentes
* UVT vigente
* cuentas contables asignadas
* entidades de seguridad social configuradas
* formatos de archivo bancario configurados
* usuarios y perfiles creados
* secuencia de aprobación definida
* históricos salariales migrados
* retroactivos pendientes migrados
* pruebas unitarias aprobadas
* pruebas integrales aprobadas
* UAT firmada

⸻

10. RECOMENDACIÓN DE ORGANIZACIÓN DE LOS CASOS

Te recomiendo agruparlos así en tu repositorio o herramienta de QA:

* CP-001 a CP-020: parametrización
* CP-021 a CP-050: empleado y período
* CP-051 a CP-100: liquidación básica
* CP-101 a CP-150: novedades
* CP-151 a CP-200: aumentos y retroactivos
* CP-201 a CP-240: seguridad social y parafiscales
* CP-241 a CP-280: prestaciones
* CP-281 a CP-320: vacaciones e incapacidades
* CP-321 a CP-360: deducciones y retención
* CP-361 a CP-390: retiro
* CP-391 a CP-420: pago y contabilidad
* CP-421 a CP-450: seguridad, auditoría y reproceso

⸻

11. EJEMPLO DE CASO DE PRUEBA DETALLADO

Código

CP-168

Nombre

Liquidar retroactivo salarial en quincena programada

Objetivo

Validar que el sistema detecte e incluya automáticamente un retroactivo programado para el período actual.

Precondiciones

* Empleado activo
* Nómina quincenal
* Cambio salarial con vigencia retroactiva
* Retroactivo en estado pendiente
* Período de pago del retroactivo = período actual

Datos de entrada

* Salario anterior: 2.000.000
* Salario nuevo: 2.200.000
* Vigencia: 2026-01-01
* Período actual: 2026-03-Q2

Pasos

1. Crear histórico salarial.
2. Registrar aumento.
3. Generar retroactivo con período de pago marzo Q2.
4. Ejecutar liquidación de marzo Q2.
5. Revisar devengos.
6. Revisar seguridad social.
7. Revisar comprobante.
8. Revisar estado del retroactivo.

Resultado esperado

* El sistema detecta retroactivo pendiente.
* Lo calcula correctamente.
* Lo incluye en devengos.
* Recalcula aportes.
* Marca retroactivo como incluido o pagado según estado del proceso.
* Deja trazabilidad.

⸻

12. RECOMENDACIÓN FINAL

Para que este plan sea realmente útil en tu proyecto, lo ideal es convertirlo en tres entregables separados:

1. Plan maestro de pruebas
2. Matriz detallada de casos de prueba
3. Escenarios UAT por proceso de negocio

Y, para tu sistema, te recomiendo además agregar un cuarto:

4. Matriz de validaciones del motor de cálculo
    * qué valida antes de liquidar
    * qué valida durante el cálculo
    * qué valida antes de aprobar
    * qué valida antes de pagar

