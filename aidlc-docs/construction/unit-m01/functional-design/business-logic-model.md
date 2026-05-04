# Unit-M01 — Business Logic Model

## Use Case 1: Alta de Persona con búsqueda previa por cédula

```
Input: PersonaCreateDTO (cedula, tipo_doc, nombres, apellidos, ...)
Output: Persona creada | HTTP 409 con historial

1. Validar formato de cedula según tipo_doc (BR-M01-09)
2. existing = PersonaRepository.find_by_cedula(cedula)
3. IF existing IS NOT None:
     historial = HistoriaLaboralService.obtener_periodos_persona(existing.id)
     return HTTP 409 {
       message: "Persona ya existe. Verifica si es reingreso.",
       persona_id: existing.id,
       historial_url: f"/personas/{cedula}/historial"
     }
4. persona = Persona(id=uuid4(), cedula, tipo_doc, ...)
5. PersonaRepository.save(persona)
6. AuditLogger.log("empleado_persona", persona.id, INSERT, valores_despues=persona.dict)
7. return persona, HTTP 201
```

## Use Case 2: Crear Vinculación (con validación de reingreso)

```
Input: VinculacionCreateDTO (persona_id, cargo_id, tipo_nomina_id, fecha_ingreso, ...)
Output: Vinculacion creada | HTTP 409 si activa

1. tenant_id = TenantContext.current().tenant_id
2. activa = VinculacionRepository.find_activa_by_persona(tenant_id, persona_id)
3. IF activa IS NOT None:
     return HTTP 409 "Persona ya tiene vinculacion activa: {activa.id}"
4. # Validar liquidación anterior completada (RF-04.3)
5. tiene_liquidacion_pendiente = HistoriaLaboralService.validar_liquidacion_anterior_completa(persona_id)
6. IF NOT tiene_liquidacion_pendiente:
     return HTTP 409 "Liquidación anterior no completada"
7. # Validar cargo vigente
8. cargo = CargoRepository.find_vigente(tenant_id, body.cargo_id, fecha_ingreso)
9. IF cargo IS None: return HTTP 422 "Cargo no vigente"
10. # Validar AB >= SMLMV vigente (BR-M01-01)
11. smlmv = ParametroNormativoRepository.obtener_vigente("SMLMV", fecha_ingreso, tenant_id)
12. IF cargo.asignacion_basica < smlmv.valor:
      return HTTP 422 "AB del cargo está por debajo del SMLMV vigente"
13. v = Vinculacion(estado=BORRADOR, ...)
14. VinculacionRepository.save(v)
15. v.activate()  # transición BORRADOR → ACTIVA
16. AuditLogger.log + emit event vinculacion.creada
17. return v, HTTP 201
```

## Use Case 3: Retiro de empleado

```
Input: vinculacion_id, fecha_retiro, motivo
Output: Vinculacion actualizada (estado=EN_LIQUIDACION)

1. v = VinculacionRepository.find_by_id(vinculacion_id)
2. IF v IS None: 404
3. IF v.tenant_id != TenantContext.current().tenant_id: 403 (RLS lo bloquea)
4. AuthService.require_2fa(usuario_id, "retiro_empleado")
5. token = ConfirmationWindowService.crear_token(usuario_id, "retiro_empleado")
6. # Usuario confirma en UI con ventana ≥5s
7. ConfirmationWindowService.consumir_token(token.id, "retiro_empleado")
8. v.retirar(fecha_retiro, motivo)  # cambia a EN_LIQUIDACION
9. VinculacionRepository.save(v)
10. AuditLogger.log("vinculacion", v.id, UPDATE, valores_antes=..., valores_despues=...)
11. emit event vinculacion.retirada → M12 inicia liquidación
12. return v
```

## Use Case 4: Reingreso

```
Input: cedula, VinculacionCreateDTO (sin persona_id)
Output: Nueva vinculacion (recuperando historial)

1. persona = PersonaRepository.find_by_cedula(cedula)
2. IF persona IS None: 404 "Persona no existe, use POST /personas"
3. # Validar que NO haya activa en el tenant actual
4. activa = VinculacionRepository.find_activa_by_persona(tenant_id, persona.id)
5. IF activa: 409
6. # Mostrar historial al operador para confirmación
7. historial = HistoriaLaboralService.obtener_periodos_persona(persona.id)
8. # El operador confirma reingreso (UI muestra historial)
9. # Crear vinculación BORRADOR
10. v = Vinculacion(persona_id=persona.id, estado=BORRADOR, ...)
11. VinculacionRepository.save(v)
12. # Activar después de validar todos los requisitos
13. v.activate()
14. # Recuperar contadores acumulados (M04)
15. dias_publico = HistoriaLaboralService.computar_tiempo(persona.id, ACUMULADO_SECTOR_PUBLICO_TOTAL)
16. AuditLogger.log + emit event vinculacion.creada con metadata={es_reingreso: true, dias_acumulados}
17. return v
```

## Use Case 5: Crear nueva vigencia de Cargo (cambio salarial)

```
Input: cargo_codigo, nueva AB, vigencia_desde, acto_administrativo
Output: Nueva versión del cargo

1. vigente = CargoRepository.find_vigente(tenant_id, codigo, vigencia_desde)
2. IF vigente IS None: 404
3. IF vigente.vigencia_desde >= vigencia_desde:
     422 "Nueva vigencia debe ser posterior a la actual"
4. # Cerrar la vigencia anterior (set vigencia_hasta)
5. vigente.vigencia_hasta = vigencia_desde
6. CargoRepository.save(vigente)  # ahora inmutable
7. # Crear nueva versión
8. nuevo = Cargo(
     codigo=vigente.codigo,
     asignacion_basica=nueva_ab,
     vigencia_desde=vigencia_desde,
     ...
   )
9. CargoRepository.save(nuevo)
10. # Snapshot en historia_cargo
11. historia = HistoriaCargo(
      cargo_id=nuevo.id,
      asignacion_basica=nueva_ab,
      vigencia_desde=vigencia_desde,
      creado_por=usuario_id,
    )
12. HistoriaCargoRepository.save(historia)
13. AuditLogger.log + emit event cargo.salario_actualizado [POST-MVP en M21]
14. return nuevo
```

## Use Case 6: Carga inicial de parámetros normativos

```
Input: lista de ParametroNormativoDTO (SMLMV, UVT, AUX_TRANSPORTE, tarifas SS)
Output: Versiones creadas

1. AuthService.require_role(ADMIN)
2. FOR cada parametro:
     existing = ParametroNormativoRepository.obtener_vigente(codigo, vigencia_desde, tenant_id)
     IF existing AND existing.vigencia_desde == vigencia_desde:
       422 "Parámetro ya existe para esa fecha"
     IF existing:
       existing.vigencia_hasta = vigencia_desde  # cerrar anterior
       repo.save(existing)
     nuevo = ParametroNormativo.crear(...)
     repo.save(nuevo)
3. AuditLogger.log batch
4. # Invalidar caché de parámetros (Redis)
5. await redis.delete_pattern(f"param:{tenant_id}:*")
```

## Error Scenarios

| Scenario | Response | Audit |
|---|---|---|
| Cédula duplicada | 409 + historial_url | INSERT_REJECTED |
| Vinculación activa existente | 409 | INSERT_REJECTED |
| Liquidación anterior pendiente | 409 | INSERT_REJECTED |
| Cargo no vigente en fecha | 422 | VALIDATION_FAILED |
| AB cargo < SMLMV | 422 | VALIDATION_FAILED |
| Vigencias solapadas | 422 (constraint exclusion) | DB_CONSTRAINT |
| Cross-tenant access | 404 (RLS) | RLS_BLOCKED |
| Retiro sin 2FA | 403 | MFA_REQUIRED |
| Confirmación retiro < 5s | 429 | CONFIRMATION_REJECTED |
