# Unit Test Instructions — Ciclo 2: Gestión Humana

## Test Suite Summary

| Test File | Tests | Coverage |
|-----------|-------|----------|
| `test_talento_humano/test_hoja_vida.py` | 27 | FormacionAcademica en_curso, ExperienciaLaboral fechas/meses, merge intervalos solapados, TarjetaProfesional vencida, CertificacionEmpleado vencida |
| `test_talento_humano/test_expediente.py` | 10 | DocumentoExpediente invariants (tipo OTRO, content_type, tamaño), StorageValidation (magic bytes, tamaño) |
| `test_talento_humano/test_situaciones.py` | 18 | State machine (7 transitions), impacto nómina (4 types), Decreto 1083/2015 (4 validations), fechas (3) |
| `test_talento_humano/test_seleccion.py` | 7 | Convocatoria state machine (5 transitions + 2 errors) |
| `test_talento_humano/test_dotacion.py` | 7 | OrdenCompra valor total, entregas esperadas por mes, Articulo |
| `test_evaluacion/test_evaluacion_desempeno.py` | 14 | PeriodoEvaluacion state machine (4), pesos (2), asignar nivel (4), calcular puntaje ponderado (3), fechas (1) |
| `test_evaluacion/test_manuales.py` | 10 | ManualFunciones publicar (5), comparar versiones diff (5) |
| `test_estructura/test_calendario.py` | 8 | Días hábiles (5), es_festivo (3) |
| `test_estructura/test_organigrama.py` | 4 | Construir árbol jerárquico (4) |
| `test_integraciones/test_workflow.py` | 7 | Workflow validación (4), SIGEP export (2), DAFP export (1) |
| **TOTAL** | **102** | |

## Run Commands

```bash
# All Cycle 2 tests
cd nomina-backend
pytest tests/unit/test_talento_humano/ tests/unit/test_evaluacion/ tests/unit/test_estructura/ tests/unit/test_integraciones/ -v

# By module
pytest tests/unit/test_talento_humano/ -v    # 62 tests
pytest tests/unit/test_evaluacion/ -v         # 24 tests
pytest tests/unit/test_estructura/ -v         # 12 tests
pytest tests/unit/test_integraciones/ -v      # 7 tests (incl exporters)

# With coverage
pytest tests/unit/test_talento_humano/ tests/unit/test_evaluacion/ tests/unit/test_estructura/ tests/unit/test_integraciones/ --cov=nomina.modules.talento_humano --cov=nomina.modules.evaluacion --cov=nomina.modules.estructura --cov=nomina.modules.integraciones --cov=nomina.core.storage -v
```

## Key Test Scenarios

### Business Logic
- **Merge intervalos solapados**: experiencias laborales que se solapan no cuentan doble
- **Calificación ponderada**: compromisos * peso_compromisos + competencias * peso_competencias = total
- **Asignación de nivel**: puntaje en límite → nivel superior
- **Decreto 1083/2015**: duración máxima por tipo de situación administrativa
- **Impacto nómina**: licencia no remunerada → deducción proporcional, suspensión → total
- **Cumplimiento legal dotación**: 3 entregas/año (abril, agosto, diciembre)
- **Publicar manual sector público**: requiere acto administrativo obligatorio

### Validaciones
- Magic bytes: content_type declarado debe coincidir con contenido real
- Tamaño archivo: máximo 10MB documentos, 5MB fotos
- Tipo OTRO: descripción obligatoria
- Pesos compromisos: deben sumar 100%
- State machines: transiciones inválidas rechazadas (situaciones, convocatorias, periodos evaluación)
