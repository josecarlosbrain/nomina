# Unit-M01 — Business Rules

## BR-M01-01: Reajuste automático por SMLMV
Cuando el SMLMV anual sube y un cargo vigente queda con `asignacion_basica < SMLMV nuevo`:
- El sistema **NO ajusta automáticamente** la AB del cargo (sería opaco).
- En su lugar, dispara alerta crítica al admin: "Cargo `{codigo}` con AB ${ab} < SMLMV ${nuevo}. Acción requerida antes de cierre del próximo período."
- La nivelación es decisión administrativa con acto soporte → crea NUEVA versión del cargo (no modifica la anterior).
- El job `daily_smlmv_check` (Celery Beat) corre el 1° de enero y cada actualización de parámetro normativo.
- Bloqueante: si al cierre del período hay cargos por debajo del SMLMV vigente, el cierre falla.

## BR-M01-02: Búsqueda obligatoria por cédula antes de crear persona (RF-01.9)
- `POST /personas` ejecuta primero `find_by_cedula(cedula)`.
- Si encuentra → HTTP 409 con link a `/personas/{cedula}/historial`.
- Esto fuerza al operador a verificar si es reingreso antes de duplicar.
- Aplica también a importación masiva (M25 Migración): cada fila valida cédula contra el maestro global.

## BR-M01-03: Vigencias de cargo no se solapan
- Para mismo `(tenant_id, codigo)`, no pueden existir dos vigencias activas en el mismo instante.
- Constraint a nivel BD: `EXCLUDE USING gist (tenant_id WITH =, codigo WITH =, daterange(vigencia_desde, vigencia_hasta) WITH &&)` (requiere extensión `btree_gist`).
- Al crear nueva vigencia, el sistema cierra automáticamente la vigente: `UPDATE cargo SET vigencia_hasta = nueva.vigencia_desde WHERE id = vigente.id`.
- La versión cerrada queda inmutable (INV-CAR-03).

## BR-M01-04: Reingreso — semántica de "una activa por tenant"
INV-VIN-01 dice "solo UNA activa por tenant excepto reingreso". Aclaración:
- Estados considerados ACTIVOS para este invariante: `ACTIVA`, `EN_ENCARGO`, `SUSPENDIDA`, `EN_LICENCIA_NR`.
- Estados NO activos: `BORRADOR`, `EN_LIQUIDACION`, `RETIRADA`.
- **Excepción reingreso**: durante la transición, el sistema permite `EN_LIQUIDACION + BORRADOR` simultáneos.
- La nueva vinculación NO puede pasar de `BORRADOR → ACTIVA` hasta que la anterior esté en `RETIRADA`.
- Validación bloqueante en `VinculacionService.activar_vinculacion(...)`.

## BR-M01-05: ParametroNormativo — lookup priority
- Lookup: tenant-specific > global I&T (INV-PAR-02 ya documentado).
- Una vez fijado por vigencia, no se modifica — se crea nueva versión.
- El parámetro vigente al **inicio del período de nómina** es el que aplica para todo el período (no el del día del cálculo).

## BR-M01-06: RLS de EmpleadoPersona
La tabla `empleado_persona` es **global por cédula** (sin `tenant_id`). Política especial:
- SELECT permitido a cualquier usuario autenticado (necesario para flujo de reingreso cross-empresa).
- INSERT/UPDATE permitido solo cuando hay tenant context activo (cualquier rol del tenant).
- DELETE bloqueado para todos (INV-PER-02).
- Adicionalmente, los datos sensibles (`fecha_nacimiento`, `genero`) solo son visibles si el usuario tiene una vinculación activa de esa persona en su tenant.
- Esta capa de protección se implementa en `PersonaRepository._sanitize_response_for_user()`.

## BR-M01-07: Cuenta bancaria — protección
- `cuenta_bancaria` no se almacena en plano. Se cifra con AWS KMS al guardar.
- En lectura, solo los últimos 4 dígitos son visibles para roles operativos.
- Solo `JEFE_NOMINA` con 2FA verificado puede ver el número completo.
- `banco_codigo` sí es visible (Banco de la República códigos).
- Auditoría: cada lectura del número completo genera evento en audit_log.

## BR-M01-08: Catálogos soporte (Banco, EPS, AFP, Sindicato)
- Son entidades referenciadas pero gestionadas vía **seed estático** (no CRUD por tenant).
- `Banco`: catálogo nacional Banco de la República (~25 entradas).
- `EPS`: catálogo nacional Minsalud (~30 entradas activas).
- `AFP`: catálogo nacional Superintendencia Financiera (~5 entradas: Colpensiones, Porvenir, Protección, Colfondos, Skandia).
- `Sindicato`: por tenant (cada cliente registra los suyos), tabla `sindicato`.
- Los códigos se validan contra el seed al crear vinculaciones.
- Seed se actualiza vía PR + migration cuando hay cambios oficiales.

## BR-M01-09: Validación de cédula colombiana
- Formato: solo dígitos, longitud 6-10.
- No se valida dígito de chequeo (Colombia no usa).
- Tipos de documento permitidos: CC (cédula ciudadanía), CE (extranjería), TI (tarjeta identidad), PASAPORTE, PEP.
- Si `tipo_doc != CC`, no se aplican validaciones de longitud (pasaportes pueden incluir letras).
