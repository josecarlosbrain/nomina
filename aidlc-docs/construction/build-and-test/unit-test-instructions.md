# Unit Test Instructions

## Ejecución

```bash
cd nomina-backend && source .venv/bin/activate && PYTHONPATH=src python -m pytest tests/unit/ -q
```

No requiere Postgres. **505 tests** cubriendo todos los módulos:

| Módulo | Archivo | Cobertura clave |
|---|---|---|
| M24 | `test_m24_auth_domain.py` | Entities, value objects, exceptions auth |
| M24 | `test_m24_services.py` | AuthService, TokenManager, MFAService, password policy |
| M24 | `test_m24_infra.py` | JWT provider, password hasher, TOTP, HIBP, rate limiter |
| M24 | `test_m24_tenant_audit_llm.py` | TenantContext, AuditLogger outbox, NoOpLLMClient |
| M01 | `test_m01_domain.py` | EmpleadoPersona, Cargo, Vinculacion (state machine), HistoriaCargo, INV-VIN-03 |
| M01 | `test_m01_services.py` | PersonaService, CargoService, VinculacionService, smlmv_checker |
| M02 | `test_m02_dsl.py` | FormulaEvaluator (parser sin eval) |
| M02 | `test_m02_engine.py` | TC-01,04,05,06,07,08; topological sort; circular detection; CRIT-02 IBC cap; LEGAL-02 parafiscal |
| M03 | `test_m03_encargos.py` | Encargo state machine; in dubio pro operario; alertas 75/165 |
| M04 | `test_m04_historia.py` | ComputadorTiempo 4 modos; HistoriaLaboralService |
| M05 | `test_m05_tipos_nomina.py` | TipoNomina factories (PENSIONADOS, APRENDICES_SENA, PLANTA); CalendarioNomina |
| M07 | `test_m07_sustitucion.py` | Elegibilidad; reparto cónyuge+otros; LEGAL-09 salud pensionado; LEGAL-10 mesada 14 |
| M08 | `test_m08_vacaciones.py` | Días causados (360); días hábiles; LEGAL-05 no-regresión; prescripción 4 años |
| M09 | `test_m09_incapacidades.py` | Tramos EG/AT/MAT/PAT; piso IBC 1 SMLMV |
| M12 | `test_m12_liquidacion_definitiva.py` | LEGAL-12 in dubio pro operario; cesantías; intereses; vacaciones; indemnización moratoria; DIAN CUNE; LEGAL-06 |
| M13 | `test_m13_pila.py` | AportesService LEGAL-01/02; PilaService consolidación |
| M17 | `test_m17_periodo.py` | Estados ABIERTO→PRE_NOMINA→APROBADO→CERRADO; BR-M02-09; LEGAL-01 sentinel period-level; RNF-03 input_hash |
| M17×M13 | `test_m17_m13_integracion.py` | PreNominaService + AportesService end-to-end |
| M22 | `test_m22_portal.py` | Tenant isolation; LEGAL-07 POST_RETIREMENT_ACCESS; ventana 10 años |
| Shared | `test_decimal_arithmetic.py` | TC-05 round_ceiling_peso; rechazo de float |

**Estado actual**: **505 tests unit verde**, cubriendo todos los módulos (M01..M22, M24, M30, M31, M33 + shared).

## Convenciones

- TDD estricto: cada caso de uso fija primero un test rojo.
- `Decimal` obligatorio en todo cálculo monetario; `float` está prohibido y
  los dataclasses lo bloquean en `__post_init__`.
- Los tests con `@pytest.mark.asyncio` requieren `pytest-asyncio>=0.23`.
