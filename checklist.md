A continuación te detallo el flujo completo que debería ejecutar y validar un software de nómina en Colombia al liquidar la nómina de un empleado.

1. Validación inicial del empleado

Antes de calcular, el sistema debe verificar que el empleado tenga información completa y vigente:

Datos personales

* Tipo y número de identificación.
* Nombres y apellidos.
* Fecha de nacimiento.
* Dirección, ciudad, correo, teléfono.
* Estado activo/inactivo.
* Fecha de ingreso.
* Fecha de retiro, si aplica.

Datos laborales

* Tipo de contrato: indefinido, fijo, obra labor, aprendizaje, temporal, etc.
* Cargo.
* Centro de costo.
* Sede.
* Área.
* Tipo de salario: ordinario, integral, variable, mixto.
* Salario básico mensual.
* Jornada laboral.
* Periodicidad de pago: mensual, quincenal, semanal.
* Banco y cuenta para pago.

Afiliaciones

* EPS.
* Fondo de pensión.
* ARL.
* Caja de compensación.
* Fondo de cesantías.
* Nivel de riesgo ARL.

Validación clave: el sistema no debería permitir liquidar si faltan datos obligatorios de contrato, salario, afiliaciones o fechas laborales.

⸻

2. Validación del período de nómina

El sistema debe identificar correctamente:

* Fecha inicial del período.
* Fecha final del período.
* Días calendario del período.
* Días laborales del período.
* Días efectivamente trabajados.
* Si el período es mensual, quincenal o proporcional.
* Si el empleado ingresó o se retiró dentro del período.
* Si hubo suspensión, licencia, incapacidad o vacaciones.

Validaciones importantes:

* Que el empleado no se liquide dos veces en el mismo período.
* Que no se liquide un empleado retirado después de su fecha de retiro.
* Que no existan períodos cerrados reabiertos sin autorización.
* Que las fechas de novedades estén dentro del período de nómina.

⸻

3. Cálculo de días base

El sistema debe determinar cuántos días se pagan.

Casos típicos:

* Empleado activo todo el mes: 30 días.
* Ingreso durante el mes: desde fecha de ingreso hasta fin del período.
* Retiro durante el mes: desde inicio del período hasta fecha de retiro.
* Ingreso y retiro en el mismo mes: días efectivamente laborados.
* Licencias no remuneradas: se descuentan.
* Suspensiones: se descuentan.
* Ausencias injustificadas: se descuentan.
* Incapacidades: se liquidan según tipo y reglas aplicables.
* Vacaciones: se pagan como vacaciones, no como salario ordinario.

Validación clave: la suma de días trabajados, incapacidades, vacaciones, licencias, suspensiones y ausencias debe cuadrar con los días del período.

⸻

4. Captura y validación de novedades

El software debe recibir todas las novedades antes de liquidar:

Novedades de tiempo

* Horas extras diurnas.
* Horas extras nocturnas.
* Recargos nocturnos.
* Dominicales.
* Festivos.
* Trabajo suplementario.
* Turnos.
* Permisos remunerados.
* Permisos no remunerados.
* Ausencias.
* Suspensiones.
* Licencias.

Novedades económicas

* Bonificaciones salariales.
* Bonificaciones no salariales.
* Comisiones.
* Viáticos salariales.
* Viáticos no salariales.
* Auxilios.
* Préstamos.
* Libranzas.
* Embargos.
* Anticipos.
* Descuentos autorizados.
* Retención en la fuente.
* Reintegros.
* Ajustes de períodos anteriores.

Validaciones:

* Que cada novedad tenga soporte.
* Que esté aprobada.
* Que no esté duplicada.
* Que esté dentro del período.
* Que tenga concepto asociado.
* Que el concepto esté marcado correctamente como salarial o no salarial.
* Que afecte o no afecte seguridad social, prestaciones y retención según corresponda.

⸻

5. Cálculo del salario básico

El sistema debe calcular el salario básico del período:

Salario básico período = Salario mensual / 30 × días pagados

Validaciones:

* El salario no puede ser inferior al mínimo legal proporcional, salvo casos permitidos por jornada parcial.
* Si el salario cambió dentro del período, debe liquidar proporcionalmente cada tramo.
* Si el empleado tiene salario integral, debe aplicar reglas especiales.
* Si es salario variable, debe calcular promedios cuando corresponda.

Para 2026, el salario mínimo mensual en Colombia fue reportado en fuentes laborales como $1.750.905, con auxilio de transporte de $162.000, aunque conviene que el sistema tenga estos valores parametrizados por año y no quemados en código.  

⸻

6. Cálculo del auxilio de transporte

El sistema debe validar si el empleado tiene derecho al auxilio de transporte.

Debe verificar:

* Salario base del trabajador.
* Tope legal vigente.
* Días trabajados.
* Si estuvo en vacaciones.
* Si estuvo incapacitado.
* Si trabajó remoto o presencial, según política aplicable.
* Si recibe transporte suministrado por la empresa.
* Si tiene salario integral.

Validación importante: el auxilio de transporte normalmente no se paga por días no laborados, vacaciones, incapacidades o licencias no remuneradas.

⸻

7. Cálculo de horas extras y recargos

El software debe calcular:

* Hora ordinaria.
* Hora extra diurna.
* Hora extra nocturna.
* Recargo nocturno.
* Dominical ordinario.
* Dominical nocturno.
* Extra dominical diurna.
* Extra dominical nocturna.
* Festivos.

Validaciones:

* Que las horas no superen topes legales.
* Que estén autorizadas.
* Que no se crucen con vacaciones, incapacidades o licencias.
* Que correspondan a turnos reales.
* Que el valor hora se calcule con el salario correcto.
* Que el recargo aplicado corresponda al tipo de hora.

⸻

8. Clasificación de conceptos salariales y no salariales

Este punto es crítico.

El sistema debe clasificar cada concepto como:

Salarial

* Salario básico.
* Horas extras.
* Recargos.
* Comisiones.
* Bonificaciones habituales salariales.
* Viáticos permanentes salariales.
* Pagos asociados directamente al servicio.

No salarial

* Auxilios no constitutivos de salario.
* Bonificaciones ocasionales no salariales.
* Viáticos accidentales no salariales.
* Reembolsos.
* Herramientas de trabajo.
* Beneficios extralegales pactados como no salariales, dentro de los límites legales.

Validación clave: esta clasificación determina seguridad social, prestaciones sociales, parafiscales, vacaciones y retención en la fuente.

⸻

9. Cálculo del total devengado

El sistema suma todos los valores a favor del empleado:

Total devengado =
Salario básico
+ auxilio de transporte
+ horas extras
+ recargos
+ comisiones
+ bonificaciones
+ incapacidades
+ vacaciones
+ licencias remuneradas
+ otros pagos

Debe separar:

* Devengado salarial.
* Devengado no salarial.
* Devengado prestacional.
* Devengado no prestacional.
* Devengado base de seguridad social.
* Devengado base de parafiscales.
* Devengado base de retención.

⸻

10. Cálculo del IBC de seguridad social

El software debe calcular el Ingreso Base de Cotización — IBC.

Debe validar:

* Conceptos salariales.
* Pagos no salariales que excedan límites permitidos.
* Días cotizados.
* Salario integral.
* Incapacidades.
* Licencias.
* Vacaciones.
* Suspensiones.
* Tope mínimo.
* Tope máximo.
* Novedades PILA.

La UGPP tiene herramientas oficiales para orientar el cálculo del IBC y exige que los empleadores liquiden correctamente aportes, paguen vía PILA y reporten novedades.  

Validaciones críticas:

* IBC no puede ser inferior al salario mínimo proporcional a días cotizados, salvo excepciones legales.
* IBC no debe superar el tope máximo legal.
* El IBC de salud, pensión, ARL y parafiscales puede variar según la novedad.
* En salario integral, la base suele calcularse sobre el 70 % del salario integral.

⸻

11. Cálculo de aportes a salud

Para trabajadores dependientes, normalmente se calcula sobre el IBC:

* Trabajador: 4 %.
* Empleador: 8,5 %, salvo exoneraciones aplicables.

Validaciones:

* Si el empleador está exonerado de salud por ciertos trabajadores, no debe calcular el 8,5 % patronal.
* El trabajador sí conserva su descuento del 4 %.
* No descontar salud en casos donde legalmente no corresponda.
* Reportar correctamente novedades de ingreso, retiro, incapacidad, licencia o suspensión.

⸻

12. Cálculo de aportes a pensión

La cotización general a pensión es del 16 % del IBC:

* Trabajador: 4 %.
* Empleador: 12 %.  

Validaciones:

* Validar si el trabajador está pensionado.
* Validar si no debe aportar a pensión por edad, estatus o condición.
* Aplicar fondo de solidaridad pensional cuando corresponda.
* Validar subcuentas adicionales para ingresos altos.
* Validar novedades de retiro, ingreso, vacaciones, licencias o incapacidades.

⸻

13. Cálculo del Fondo de Solidaridad Pensional

El sistema debe validar si el empleado supera el umbral legal de ingresos para realizar aporte adicional.

Validaciones:

* Comparar IBC contra salarios mínimos legales vigentes.
* Aplicar porcentaje según rango.
* No aplicar a empleados que no estén obligados.
* Separar el descuento del aporte ordinario de pensión.

⸻

14. Cálculo de ARL

La ARL la paga el empleador.

El sistema debe calcularla según:

* IBC.
* Clase de riesgo.
* Tarifa ARL.
* Centro de trabajo.
* Actividad económica.
* Días cotizados.
* Novedades del período.

Validaciones:

* Cada empleado debe tener nivel de riesgo asignado.
* El riesgo debe corresponder al cargo o centro de trabajo.
* No se debe descontar ARL al empleado.
* El sistema debe permitir diferentes riesgos por centro de trabajo.

⸻

15. Cálculo de parafiscales

Los aportes parafiscales habituales son:

* Caja de compensación: 4 %.
* ICBF: 3 %.
* SENA: 2 %.  

Validaciones:

* Validar exoneración de SENA e ICBF cuando aplique.
* La caja de compensación normalmente se mantiene obligatoria incluso cuando existan exoneraciones sobre SENA e ICBF.  
* Calcular sobre la base correcta.
* Validar salario integral.
* Validar aprendices, pensionados o empleados con condiciones especiales.

⸻

16. Cálculo de deducciones del trabajador

El sistema debe descontar:

Obligatorias

* Salud trabajador.
* Pensión trabajador.
* Fondo de solidaridad pensional.
* Retención en la fuente.
* Embargos judiciales.
* Libranzas autorizadas.

Voluntarias

* Préstamos.
* Anticipos.
* Cooperativas.
* Fondos de empleados.
* Medicina prepagada.
* AFC.
* Aportes voluntarios a pensión.
* Descuentos autorizados por el trabajador.

Validaciones:

* No exceder límites legales de descuento.
* Validar autorización escrita.
* Validar saldo pendiente de préstamos.
* Aplicar prioridad de descuentos: legales primero, voluntarios después.
* Validar embargos según tipo: alimentos, ordinarios, cooperativas, etc.
* Evitar que el neto a pagar quede por debajo de límites protegidos, salvo excepciones legales.

⸻

17. Cálculo de retención en la fuente

El sistema debe calcular retención laboral según:

* Procedimiento 1 o procedimiento 2.
* Ingresos laborales gravados.
* Ingresos no constitutivos de renta.
* Deducciones permitidas.
* Rentas exentas.
* Dependientes.
* Medicina prepagada.
* Intereses de vivienda.
* Aportes voluntarios.
* AFC.
* UVT vigente.
* Promedios, si aplica.

Validaciones:

* Tener parametrizada la UVT del año.
* Validar soportes de deducciones.
* Controlar límites porcentuales y absolutos.
* Aplicar el procedimiento correcto.
* Generar trazabilidad del cálculo.

⸻

18. Cálculo del neto a pagar

El neto se calcula así:

Neto a pagar = Total devengado - Total deducciones

Validaciones:

* Neto no negativo, salvo casos controlados.
* Comparación contra período anterior.
* Alertas por variaciones atípicas.
* Revisión de empleados con neto en cero.
* Revisión de descuentos superiores a cierto porcentaje.
* Validación de cuenta bancaria activa.

⸻

19. Cálculo de prestaciones sociales

El sistema debe provisionar o liquidar:

Prima de servicios

Prima = Salario base × días trabajados / 360

Cesantías

Cesantías = Salario base × días trabajados / 360

Intereses sobre cesantías

Intereses = Cesantías × 12 % × días trabajados / 360

Vacaciones

Vacaciones = Salario base × días trabajados / 720

El Ministerio del Trabajo ofrece herramientas para estimar prestaciones sociales y provisiones mensuales.  

Validaciones:

* Incluir auxilio de transporte en prima y cesantías cuando aplique.
* No incluir auxilio de transporte en vacaciones.
* Validar salario variable con promedios.
* Validar suspensiones y licencias.
* Validar fecha de ingreso y retiro.
* Validar acumulados anteriores.
* Separar provisión mensual de pago real.

⸻

20. Cálculo de vacaciones

El sistema debe controlar:

* Días causados.
* Días disfrutados.
* Días pendientes.
* Días compensados.
* Fecha inicial y final de vacaciones.
* Retorno.
* Interrupciones.
* Vacaciones en dinero al retiro.

Validaciones:

* No permitir vacaciones superiores al saldo.
* No cruzar vacaciones con incapacidades o licencias.
* Liquidar correctamente salario ordinario o promedio.
* No pagar auxilio de transporte durante vacaciones.
* Actualizar saldo histórico.

⸻

21. Incapacidades y licencias

El software debe manejar:

* Incapacidad general.
* Incapacidad laboral.
* Licencia de maternidad.
* Licencia de paternidad.
* Licencia remunerada.
* Licencia no remunerada.
* Suspensión contractual.

Validaciones:

* Entidad responsable del pago: empleador, EPS, ARL.
* Porcentaje de reconocimiento.
* Días asumidos por empresa.
* Días reportados en PILA.
* IBC correcto durante la novedad.
* Soportes médicos.
* Fechas sin cruces con otras novedades.

⸻

22. Liquidación definitiva al retiro

Cuando el empleado se retira, el sistema debe calcular:

* Salario pendiente.
* Horas extras pendientes.
* Comisiones pendientes.
* Prima proporcional.
* Cesantías definitivas.
* Intereses de cesantías.
* Vacaciones pendientes.
* Indemnización, si aplica.
* Descuentos autorizados.
* Préstamos pendientes.
* Retención en la fuente.
* Neto final.

Validaciones:

* Fecha exacta de retiro.
* Causa de retiro.
* Si hay indemnización o no.
* Último período liquidado.
* Prestaciones ya pagadas.
* Vacaciones disfrutadas vs causadas.
* Cesantías consignadas previamente.
* Paz y salvo de préstamos o anticipos.

⸻

23. Generación de PILA

El sistema debe preparar la información para seguridad social:

* Tipo de cotizante.
* Subtipo de cotizante.
* Días cotizados.
* IBC salud.
* IBC pensión.
* IBC ARL.
* IBC caja.
* Novedades: ingreso, retiro, variación salario, incapacidad, licencia, vacaciones, suspensión.
* EPS, AFP, ARL, CCF.
* Tarifas.
* Aportes empleado.
* Aportes empleador.

Validaciones:

* Cuadre entre nómina y PILA.
* IBC consistente con devengos.
* Días PILA consistentes con días de nómina.
* Novedades obligatorias reportadas.
* Entidades de seguridad social activas.
* No generar aportes para empleados retirados fuera de período.

⸻

24. Generación de comprobante de pago

El comprobante debe mostrar:

* Datos del empleado.
* Período liquidado.
* Salario básico.
* Días pagados.
* Devengos detallados.
* Deducciones detalladas.
* Aportes del empleado.
* Neto a pagar.
* Medio de pago.
* Acumulados, si aplica.

Validaciones:

* Que el comprobante cuadre con la liquidación.
* Que no muestre conceptos internos que no correspondan.
* Que esté disponible para consulta.
* Que tenga trazabilidad de generación.

⸻

25. Generación de archivo bancario

El sistema debe generar el archivo para dispersión:

* Banco.
* Tipo de cuenta.
* Número de cuenta.
* Identificación.
* Nombre.
* Valor neto a pagar.
* Referencia.
* Código de empresa.

Validaciones:

* Cuentas válidas.
* Empleados sin cuenta.
* Valores negativos o cero.
* Total archivo banco vs total nómina.
* Duplicidad de cuentas o empleados.
* Formato exigido por cada banco.

⸻

26. Contabilización de la nómina

El sistema debe generar los asientos contables:

Gastos

* Sueldos.
* Horas extras.
* Comisiones.
* Auxilios.
* Prestaciones sociales.
* Seguridad social empleador.
* Parafiscales.
* Provisiones.

Pasivos

* Nómina por pagar.
* Salud por pagar.
* Pensión por pagar.
* ARL por pagar.
* Parafiscales por pagar.
* Retención por pagar.
* Embargos.
* Libranzas.
* Cesantías.
* Intereses.
* Vacaciones.

Validaciones:

* Débitos = créditos.
* Cuentas contables por concepto.
* Centros de costo.
* Terceros contables.
* Documento fuente.
* Integración con contabilidad.
* No contabilizar dos veces.

⸻

27. Validaciones comparativas y de auditoría

Antes de cerrar, el sistema debería ejecutar controles automáticos:

* Comparación contra nómina anterior.
* Variaciones superiores a cierto porcentaje.
* Empleados nuevos.
* Empleados retirados.
* Cambios de salario.
* Cambios de EPS, AFP, ARL o caja.
* Empleados sin seguridad social.
* Empleados sin cuenta bancaria.
* Devengos inusuales.
* Deducciones inusuales.
* Neto negativo.
* Neto en cero.
* IBC inferior al mínimo.
* IBC superior al máximo.
* Horas extras excesivas.
* Conceptos no parametrizados.
* Novedades sin aprobar.
* Diferencias entre nómina, PILA, banco y contabilidad.

⸻

28. Aprobación de nómina

El flujo recomendado debe tener estados:

1. Nómina en preparación.
2. Novedades cargadas.
3. Preliquidada.
4. Validada.
5. Con errores.
6. Corregida.
7. Aprobada por talento humano.
8. Aprobada por financiera.
9. Cerrada.
10. Pagada.
11. Contabilizada.

Validaciones:

* Solo usuarios autorizados pueden aprobar.
* Toda modificación después de aprobación debe dejar auditoría.
* No se puede pagar una nómina no aprobada.
* No se puede modificar una nómina cerrada sin proceso de reversión.

⸻

29. Auditoría y trazabilidad

El sistema debe guardar:

* Quién creó la nómina.
* Quién cargó novedades.
* Quién aprobó.
* Quién modificó.
* Fecha y hora de cada cambio.
* Valores antes y después.
* Motivo del cambio.
* Soportes asociados.
* Versión de parámetros usada.
* Fórmula aplicada.

Esto es fundamental ante auditorías internas, UGPP, Ministerio del Trabajo, DIAN o revisoría fiscal.

⸻

30. Parámetros legales del sistema

El software debe tener tablas parametrizables para:

* Salario mínimo.
* Auxilio de transporte.
* UVT.
* Porcentajes de salud.
* Porcentajes de pensión.
* Fondo de solidaridad.
* ARL por riesgo.
* Parafiscales.
* Prestaciones sociales.
* Recargos.
* Topes de IBC.
* Tipos de cotizante PILA.
* Conceptos salariales/no salariales.
* Fórmulas por concepto.
* Fechas de vigencia.

Validación clave: nunca quemar estos valores directamente en el código. Deben ser administrables por vigencia.

⸻

31. Resultado final esperado

Al terminar la liquidación, el sistema debe producir:

* Liquidación individual por empleado.
* Resumen general de nómina.
* Archivo de pago bancario.
* Archivo o reporte PILA.
* Comprobante de pago.
* Reporte de devengos.
* Reporte de deducciones.
* Reporte de seguridad social.
* Reporte de parafiscales.
* Reporte de prestaciones.
* Asiento contable.
* Alertas de inconsistencias.
* Bitácora de auditoría.

⸻

En resumen, un buen software de nómina no solo debe “sumar y restar”. Debe funcionar como un motor legal, laboral, contable, tributario y de auditoría, capaz de validar cada dato antes de pagar, explicar cada cálculo y dejar evidencia completa de todo lo liquidado.