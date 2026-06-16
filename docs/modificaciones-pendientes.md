# Modificaciones Pendientes — Sistema de Nomina

**Fecha**: 2026-04-24
**Solicitado por**: Jorge Herrera

---

## 0. Persistencia de conceptos liquidados por empleado

**Descripcion**: Crear la tabla de detalle de liquidacion donde se guarde cada concepto liquidado por empleado en cada periodo de nomina. Cada registro contiene: periodo, empleado, codigo concepto, tipo (devengo/deduccion), base, valor calculado, etc.

**Critico**: Esta tabla es prerrequisito para:
- Estado de cuenta de embargos (#9)
- Estado de cuenta real de libranzas
- Libro de vacaciones consolidado (#16)
- Provisiones automaticas (#14)
- Reportes contables por centro de costo (#11)
- Cualquier consulta historica de nomina

**Complejidad**: Alta — se debe integrar con el motor de conceptos (M02) y el cierre de periodo (M17).

---

## 1. Parametrizacion de descuentos quincenales

**Descripcion**: Cuando las nominas son quincenales, poder parametrizar en cual quincena se realizan los descuentos (primera o segunda).

**Aplica a**: Descuentos generales, libranzas, convenios y cualquier deduccion recurrente.

---

## 2. Incapacidades — Periodo de liquidacion

**Descripcion**: Al registrar una incapacidad, especificar en que periodo de nomina se va a liquidar.

---

## 3. Incapacidades — Parametro de pago 100% o porcentajes de ley

**Descripcion**: Parametro configurable **por tipo de incapacidad** que indique si se paga al 100% del salario o se aplican los porcentajes de ley (66.67% EPS dias 1-90, 50% EPS dias 91-180, etc.).

**Aclaracion**: No es global ni por empleado, es por tipo de incapacidad (enfermedad general, accidente laboral, maternidad, etc.).

---

## 4. Libranzas — Quincena de descuento

**Descripcion**: Al registrar una libranza, especificar si el descuento se realiza en la primera o segunda quincena.

---

## 5. Embargos — Descuento sobre primas y liquidacion final

**Descripcion**: Al momento de registrar un embargo, especificar si los descuentos incluyen las primas de servicios y/o la liquidacion definitiva del empleado.

---

## 6. Embargos — Tabla de juzgados

**Descripcion**: Crear una tabla maestra de juzgados para seleccionar al registrar un embargo, en lugar de texto libre.

---

## 7. Embargos — Informacion del demandante

**Descripcion**: Al registrar un embargo, guardar la informacion del demandante (nombre, identificacion, datos de contacto).

---

## 8. Embargos — Minimo vital

**Descripcion**: En la liquidacion de embargos, tener en cuenta el minimo vital del empleado como proteccion legal.

**Marco legal**:
- **CST Art. 154-156**: Inembargabilidad del salario minimo.
- **Ley 1527/2012 Art. 3**: Proteccion del 50% del salario neto.
- **Embargos por alimentos (menores)**: Se puede embargar hasta el 50% del salario total (incluido el SMLMV). No aplica proteccion de minimo vital.
- **Embargos ordinarios (cooperativas, deudas civiles)**: Solo se puede embargar la quinta parte (20%) de lo que exceda el SMLMV. El SMLMV es inembargable.
- **Orden de prelacion**: Alimentos menores > Alimentos otros > Cooperativas > Ordinarios.

---

## 9. Embargos — Estado de cuenta

**Descripcion**: Generar estado de cuenta del embargo con historico de valores descontados por periodo.

**Aclaracion**: Los pagos a embargos quedan registrados en los detalles de la nomina (liquidacion por periodo). El estado de cuenta se construye consultando esos detalles.

---

## 10. Convenios — Quincena de descuento

**Descripcion**: Al registrar un convenio, especificar en que quincena se realiza el descuento (primera o segunda).

---

## 11. Centros de costo

**Descripcion**: Manejar centros de costo y poder asignar a cada empleado un porcentaje de asignacion a uno o varios centros de costo. La sumatoria de porcentajes debe ser 100%.

**Aclaraciones**:
- Los centros de costo son fijos por empleado pero se pueden actualizar.
- Solo afectan reportes y asientos contables, no cambian el calculo de la nomina.

---

## 12. Aumentos de salario — Masivos por % e individuales por valor

**Descripcion**:
- **Masivos**: Se aplican por porcentaje (%) a un grupo de empleados.
- **Individuales**: Se aplican por valor fijo a un empleado especifico.

---

## 13. Control de autorizacion de nomina

**Descripcion**: Agregar un paso adicional de control: una vez la nomina esta aprobada, debe pasar por una etapa de **autorizacion** antes de poder cerrarse.

**Aclaraciones**:
- Se necesita un rol especifico: **AUTORIZADOR**.
- Flujo: ABIERTO → PRE_NOMINA → APROBADA → **AUTORIZADA** → CERRADA.
- Solo usuarios con rol AUTORIZADOR pueden ejecutar este paso.

---

## 14. Cierre de periodo — Generar provisiones y parafiscales

**Descripcion**: Cuando se cierre el periodo de nomina, automaticamente debe:
- Calcular provisiones (cesantias, intereses, prima, vacaciones)
- Generar parafiscales (aportes a EPS, pension, ARL, CCF, SENA, ICBF)

**Aclaracion**: Se generan automaticamente, no requieren revision previa.

---

## 15. Mejora de liquidacion definitiva

**Descripcion**: Mejorar el proceso de liquidacion definitiva del empleado:
- Tener en cuenta si se le han pagado dias por adelantado en **todos los tipos de nomina** (quincenal y mensual).
- Ejemplo quincenal: Se pago quincena 1-15, se retira el dia 14 → descontar 1 dia.
- Ejemplo mensual: Se pago mes completo, se retira el dia 20 → descontar 10 dias.

---

## 16. Liquidacion de vacaciones por periodo

**Descripcion**: En cada nomina (periodo), se deben ir liquidando/causando las vacaciones para mantener un consolidado actualizado de dias de vacaciones pendientes por empleado.

**Aclaraciones**:
- Debe actualizar el saldo de dias del empleado en el libro de vacaciones.
- Debe generar el registro contable (provision de vacaciones).
- Ambas cosas en cada cierre de periodo.

---

## Resumen de areas impactadas

| # | Modificacion | Modulos impactados | Complejidad |
|---|---|---|---|
| **0** | **Persistencia conceptos liquidados** | **M02, M17, nuevo** | **Alta (prerrequisito)** |
| 1 | Parametrizacion quincena descuentos | M05, M17, Motor | Media |
| 2 | Incapacidad - periodo liquidacion | M09 | Baja |
| 3 | Incapacidad - pago por tipo | M09, Parametros | Media |
| 4 | Libranza - quincena descuento | M10 | Baja |
| 5 | Embargo - primas/liquidacion | M11 | Media |
| 6 | Embargo - tabla juzgados | M11, Maestros | Media |
| 7 | Embargo - datos demandante | M11 | Baja |
| 8 | Embargo - minimo vital | M11, Motor | Media |
| 9 | Embargo - estado de cuenta | M11, M17 | Baja |
| 10 | Convenio - quincena descuento | M30 | Baja |
| 11 | Centros de costo | Nuevo, M01 | Alta |
| 12 | Aumentos % masivo / valor individual | M21 | Media |
| 13 | Autorizacion de nomina | M17, Auth | Alta |
| 14 | Cierre genera provisiones + parafiscales | M17, M24, M13 | Alta |
| 15 | Mejora liquidacion definitiva | M12 | Alta |
| 16 | Vacaciones por periodo | M08, M17 | Alta |

## Orden sugerido de implementacion

### Fase 0 — Fundamento (prerrequisito de todo lo demas)
**0**: Persistencia de conceptos liquidados por empleado/periodo

### Fase 1 — Campos y parametros (baja complejidad)
2, 4, 7, 10

### Fase 2 — Logica de negocio puntual (media)
1, 3, 5, 6, 8, 12

### Fase 3 — Modulos estructurales (alta)
11, 13

### Fase 4 — Orquestacion y cierre (alta, dependen de Fase 0)
9, 16, 14, 15
