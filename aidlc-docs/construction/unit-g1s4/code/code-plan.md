# Code Summary — Unit-G1S4: Evaluación + Competencias

## Catálogo Competencias (compartido F5/F6)
- Domain: Competencia (5 tipos: común, comportamental, técnica, nivel jerárquico, área funcional)
- ORM + Repository + API (CRUD 4 endpoints)

## Evaluación de Desempeño
- Domain: PeriodoEvaluacion (state machine 5 estados: configuración→concertación→seguimiento→calificación→cerrado), EscalaCalificacion, CompromisoLaboral, EvidenciaCompromiso, CompetenciaEvaluacion, CalificacionDesempeno
- calcular_puntaje_total: promedio ponderado compromisos*peso + competencias*peso
- asignar_nivel: mapeo puntaje→escala (en límite → nivel superior)
- ORM: 7 models
- Repository: PeriodoEvalRepository, CompromisoRepository, EvidenciaRepository, CompetenciaEvalRepository, CalificacionRepository
- Service: EvaluacionService (crear periodo, cambiar estado, concertar compromisos peso=100%, seguimiento, evidencias, evaluar competencias, calificar con puntaje auto)
- API: 10 endpoints under /api/v1/evaluacion/*

## Migration
- `0026_g1s4_evaluacion_competencias.py` — 7 tables + RLS + indexes

## Tests: 14 (state machine 4, pesos 2, asignar nivel 4, calcular puntaje 3, fechas 1)

## Story Coverage: 8/8 (ED-01..ED-08)
