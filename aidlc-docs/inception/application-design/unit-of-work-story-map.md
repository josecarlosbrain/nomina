# Unit of Work — Story Map

## Stories assigned to Units

| Story | Unit Primary | Unit Secondary | Journey | Persona |
|---|---|---|---|---|
| US-001 Crear empresa multi-tenant | Unit-M24 | Unit-M01 | J0 | P3 Fernando |
| US-002 Parámetros normativos por vigencia | Unit-M02 | Unit-M01 | J0 | P3 Fernando |
| US-003 Registrar cargos con vigencia | Unit-M01 | — | J0 | P3 Fernando |
| US-004 Configurar motor de conceptos | Unit-M02 | — | J0 | P3 Fernando |
| US-005 Registrar empleados (persona/vinculación) | Unit-M01 | Unit-M04 | J0 | P2 Carlos |
| US-006 Configurar tipos de nómina paralelas | Unit-M05 | — | J0 | P3 Fernando |
| US-007 Registrar incapacidad con validación | Unit-M09 | Unit-M17 | J1 | P2 Carlos |
| US-008 Programar vacaciones (4 modalidades) | Unit-M08 | Unit-M17 | J1 | P2 Carlos |
| US-009 Registrar licencias por tipo | Unit-M09 | Unit-M17 | J1 | P2 Carlos |
| US-010 Gestionar encargos (in dubio pro operario) | Unit-M03 | Unit-M17 | J1 | P2 Carlos |
| US-011 Ejecutar preliquidación del período | Unit-M17 | Unit-M02 | J2 | P1 Gloria |
| US-012 Comparar snapshots entre preliquidaciones | Unit-M17 | — | J2 | P1 Gloria |
| US-013 Revisar alertas de consistencia | Unit-M17 | — | J2 | P1 Gloria |
| US-014 Aprobar período con 2FA + ventana 5s | Unit-M17 | Unit-M24 | J3 | P1 Gloria |
| US-015 Generar archivo PILA al cierre | Unit-M13 | Unit-M17 | J3 | P1 Gloria |
| US-016 Generar desprendibles masivos | Unit-M22-min | Unit-M17 | J3 | P1 Gloria |
| US-017 Crear nómina de ajuste post-cierre | Unit-M17 | — | J3 | P1 Gloria |
| US-018 Beneficiarios sustitución pensional | Unit-M07 | Unit-M05 | J4 | P2 Carlos |
| US-019 Cuota en suspenso por controversia | Unit-M07 | — | J4 | P1 Gloria |
| US-020 Iniciar liquidación definitiva | Unit-M12 | Unit-M08, Unit-M09 | J5 | P1 Gloria |
| US-021 Aprobar liquidación con plazos | Unit-M12 | Unit-M24 | J5 | P1 Gloria |
| US-022 Dashboard de cierre 10 pasos | Unit-M22-min | — | J6 | P1 Gloria |
| US-023 Portal empleado: desprendibles | Unit-M22-min | Unit-M24 | J6 | P6 Ana Lucía |
| US-024 Reapertura con doble autorización | Unit-M17 | Unit-M24 | J6 | P1 Gloria |
| US-025 Consultar audit log inmutable | Unit-M24 | — | J7 | P4 Diana |
| US-026 Verificar aislamiento multi-tenant | Unit-M24 | — | J7 | P4 Diana |
| US-027 Actualizar parámetros normativos | Unit-M02 | Unit-M01 | J8 | P3 Fernando |
| US-028 Historia laboral discontinua | Unit-M04 | Unit-M01 | J8 | P2 Carlos |
| US-029 Monitorear plataforma agregada | Unit-M24 | — | J9 | P7 Super-Admin |

**Total**: 29 stories distributed across 13 Units

## Stories per Unit

| Unit | # Stories | Stories |
|---|---|---|
| Unit-M24 | 5 | US-001, US-014, US-025, US-026, US-029 |
| Unit-M01 | 4 | US-001, US-003, US-005, US-027 |
| Unit-M02 | 4 | US-002, US-004, US-011, US-027 |
| Unit-M03 | 1 | US-010 |
| Unit-M04 | 2 | US-005, US-028 |
| Unit-M05 | 2 | US-006, US-018 |
| Unit-M07 | 2 | US-018, US-019 |
| Unit-M08 | 1 | US-008 |
| Unit-M09 | 2 | US-007, US-009 |
| Unit-M12 | 2 | US-020, US-021 |
| Unit-M13 | 1 | US-015 |
| Unit-M17 | 9 | US-007, US-008, US-009, US-011, US-012, US-013, US-014, US-017, US-024 |
| Unit-M22-min | 3 | US-016, US-022, US-023 |

**Note**: Algunas stories aparecen como secondary en múltiples Units porque requieren coordinación. La Unit Primary es responsable de la lógica de negocio principal; las Units Secondary aportan datos o servicios.

## Stories per Persona (priority validation)

| Persona | # Stories | % | MVP Priority |
|---|---|---|---|
| P1 Gloria (Jefe nómina) | 13 | 45% | PRIMARY |
| P2 Carlos (Auxiliar) | 8 | 28% | SECONDARY |
| P3 Fernando (Admin) | 6 | 21% | SECONDARY |
| P4 Diana (Auditora) | 2 | 7% | TERTIARY |
| P5 Roberto (Directivo) | 0 | 0% | NOT IN MVP |
| P6 Ana Lucía (Empleada) | 1 | 3% | TERTIARY |
| P7 Super-Admin I&T | 1 | 3% | OPERATIONS |

**Validación**: P1 Gloria (jefe de nómina) es la persona prioritaria con 45% de las stories, alineado con la respuesta a Q4 del story plan. P5 Roberto (directivo) sin stories en MVP — es funcionalidad post-MVP (M22 completo).

## Coverage of Critical Test Cases (requirements.md §13)

| Test Category | Unit responsable | Stories que validan |
|---|---|---|
| TC-01 a TC-08 Aritmética | Unit-M02 | US-004, US-011 |
| TC-09 a TC-12 Prelación | Unit-M17 (slots reservados MVP) | US-013 |
| TC-13 a TC-16 State Machine | Unit-M17 | US-014, US-017, US-024 |
| TC-17 a TC-20 Vacaciones | Unit-M08 | US-008 |
| TC-21 a TC-23 IBC mixto | Unit-M13, Unit-M09 | US-015, US-007 |
| TC-24 a TC-26 Multi-tenant | Unit-M24 | US-001, US-026 |
| TC-27 a TC-30 Liquidación | Unit-M12 | US-020, US-021 |

**Cobertura**: Los 30 test cases críticos del §13 están asignados a Units específicas para implementación TDD.
