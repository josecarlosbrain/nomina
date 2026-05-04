# Personas — Sistema de Nómina Colombia

## P1 — Gloria Martínez — Jefe de Nómina (Persona Primaria)

| Atributo | Valor |
|---|---|
| **Rol** | Jefe de Nómina |
| **Edad** | 45 años |
| **Experiencia** | 18 años en nómina del sector público colombiano |
| **Entidad** | Alcaldía de Barranquilla — 2.500 empleados de planta + 180 pensionados |
| **Educación** | Contadora Pública, especialista en Derecho Laboral |
| **Herramientas actuales** | Excel avanzado, sistema legacy AS/400, calculadora de mano para verificar |
| **Motivación principal** | Cerrar la nómina a tiempo, sin errores, sin sanciones legales |
| **Frustraciones** | Reliquidar manualmente cuando hay decreto retroactivo, no poder comparar preliquidaciones, dependencia del área de sistemas para cualquier ajuste |
| **Objetivo con el nuevo sistema** | Un flujo guiado donde pueda cerrar la nómina con confianza, comparar snapshots y detectar errores antes del cierre |
| **Permisos** | Cierre de períodos, aprobación de liquidaciones, activación de embargos, retiros. 2FA para operaciones irreversibles |
| **Frecuencia de uso** | Diario — 6-8 horas/día durante cierre de período |

## P2 — Carlos Mendoza — Auxiliar de Nómina

| Atributo | Valor |
|---|---|
| **Rol** | Auxiliar de Nómina |
| **Edad** | 28 años |
| **Experiencia** | 3 años como auxiliar, primer empleo en nómina pública |
| **Motivación principal** | Ingresar novedades correctamente y rápido para que Gloria pueda cerrar a tiempo |
| **Frustraciones** | Errores de digitación que descubre Gloria en la preliquidación, no saber si una incapacidad ya fue transcrita, tener que recalcular cupos de libranza manualmente |
| **Permisos** | Ingreso de novedades, registro de incapacidades, vacaciones, consultas. NO puede cerrar períodos ni aprobar liquidaciones |
| **Frecuencia de uso** | Diario — todo el mes, intenso los 5 días antes del cierre |

## P3 — Fernando Ruiz — Administrador del Sistema

| Atributo | Valor |
|---|---|
| **Rol** | Administrador del Sistema (I&T) |
| **Edad** | 35 años |
| **Experiencia** | Ingeniero de sistemas, 8 años en implementación de software empresarial |
| **Motivación principal** | Parametrizar correctamente cada cliente para que el motor de cálculo produzca resultados precisos |
| **Frustraciones** | Clientes que no entienden la diferencia entre factor salarial y no salarial, decretos que salen un viernes y hay que parametrizar el lunes |
| **Permisos** | Parametrización de entidades, cargos, tipos de nómina, conceptos, parámetros normativos. NO puede ejecutar liquidaciones ni aprobar operaciones |
| **Frecuencia de uso** | Semanal en operación normal, diario durante onboarding de nuevo cliente o actualización normativa |

## P4 — Diana Ospina — Revisora / Auditora

| Atributo | Valor |
|---|---|
| **Rol** | Revisora / Auditora de Control Interno |
| **Edad** | 40 años |
| **Experiencia** | 12 años en control interno de entidades públicas |
| **Motivación principal** | Verificar que la nómina cumple la normatividad y que no hay anomalías |
| **Frustraciones** | No poder rastrear quién cambió qué y cuándo, reportes que no cuadran con el cierre, falta de trazabilidad en ajustes manuales |
| **Permisos** | Solo lectura en todos los módulos, acceso a logs de auditoría, reportes comparativos |
| **Frecuencia de uso** | Mensual post-cierre, trimestral para auditorías profundas |

## P5 — Roberto Herrera — Directivo (Jefe de Dependencia)

| Atributo | Valor |
|---|---|
| **Rol** | Directivo — Jefe de la Oficina de Sistemas |
| **Edad** | 50 años |
| **Experiencia** | 20 años en gestión pública |
| **Motivación principal** | Ver cuánto cuesta la nómina de su dependencia y aprobar vacaciones de su equipo |
| **Permisos** | Resumen de nómina de su área, aprobación de vacaciones de su equipo. Sin acceso a datos individuales de otros empleados |
| **Frecuencia de uso** | Quincenal — revisa costos y aprueba solicitudes |

## P6 — Ana Lucía Vargas — Empleada

| Atributo | Valor |
|---|---|
| **Rol** | Empleada — Profesional Universitaria de la Oficina Jurídica |
| **Edad** | 32 años |
| **Experiencia** | 4 años como servidora pública |
| **Motivación principal** | Consultar su desprendible de pago, verificar su saldo de vacaciones, descargar certificados |
| **Frustraciones** | Tener que pedirle al auxiliar de nómina cada desprendible por correo |
| **Permisos** | Portal de autogestión: sus propios desprendibles, saldo de vacaciones |
| **Frecuencia de uso** | Mensual — después de cada pago |

## P7 — Super-Admin I&T

| Atributo | Valor |
|---|---|
| **Rol** | Super-administrador del sistema (equipo I&T) |
| **Edad** | N/A — rol técnico |
| **Motivación principal** | Monitorear la salud del sistema, métricas agregadas, soporte a clientes |
| **Permisos** | Métricas agregadas de todos los tenants. NUNCA datos individuales de empleados sin autorización expresa |
| **Frecuencia de uso** | Diario — monitoreo de plataforma |

## Mapeo Persona → Módulos MVP

| Persona | Módulos principales | Journey principal |
|---|---|---|
| P1 Gloria (Jefe nómina) | M17, M12, M13, M22 | Ciclo mensual: preliquidar → revisar → cerrar |
| P2 Carlos (Auxiliar) | M01, M08, M09, M17 | Novedades: incapacidades, vacaciones, ingresos, retiros |
| P3 Fernando (Admin) | M24, M01, M02, M05 | Parametrización: entidades, cargos, conceptos, tipos nómina |
| P4 Diana (Auditora) | M17, M13, audit_log | Post-cierre: verificar trazabilidad, comparar períodos |
| P5 Roberto (Directivo) | M22 | Consulta: costos de su dependencia, aprobar vacaciones |
| P6 Ana Lucía (Empleada) | M22 portal | Autogestión: desprendibles, saldo vacaciones |
| P7 Super-Admin I&T | M24, observabilidad | Monitoreo: salud del sistema, métricas, soporte |
