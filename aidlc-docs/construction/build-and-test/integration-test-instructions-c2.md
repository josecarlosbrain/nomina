# Integration Test Instructions — Ciclo 2: Gestión Humana

## Prerequisites
- PostgreSQL 17+ running locally
- S3 bucket or MinIO configured
- All migrations applied (0001-0031)

## Integration Test Scenarios

### IT-C2-01: RLS Isolation (all 42 new tables)
```
GIVEN tenant A y tenant B existen
WHEN tenant A crea formacion_academica, expediente, situacion, etc.
THEN tenant B NO puede ver los datos de tenant A (RLS enforced)
```
**Tables**: All 42 new tables must pass RLS isolation test

### IT-C2-02: S3 Upload + Download Flow
```
GIVEN un empleado con vinculación activa
WHEN se sube un documento PDF al expediente
THEN el archivo se almacena en S3 con key {tenant_id}/expedientes/{vinc_id}/{uuid}.pdf
AND se genera URL pre-firmada válida para descarga
AND URL expira después del tiempo configurado
```

### IT-C2-03: Hoja de Vida Completa (parallel queries)
```
GIVEN un empleado con formación, experiencia, tarjeta, competencias y certificaciones
WHEN se solicita hoja de vida completa
THEN retorna todos los datos consolidados en < 100ms (P95)
AND los totales de experiencia son correctos (con merge de solapamientos)
AND el nivel educativo máximo es correcto
```

### IT-C2-04: Situaciones Admin → Impacto Nómina
```
GIVEN un empleado con vinculación activa
WHEN se crea situación tipo LICENCIA_NO_REMUNERADA y se activa
THEN se genera impacto nómina tipo DEDUCCION_PROPORCIONAL
AND los días afectados son correctos
```

### IT-C2-05: Evaluación de Desempeño Flow Completo
```
GIVEN un periodo de evaluación configurado con escalas
WHEN se concertan compromisos (peso=100%) para un empleado
AND se registra seguimiento
AND se evalúan competencias
AND se califica
THEN puntaje total = ponderado(compromisos * peso + competencias * peso)
AND nivel asignado según escala configurada
```

### IT-C2-06: Validación Cumplimiento HV vs Manual
```
GIVEN un cargo con manual de funciones publicado (requisitos: nivel=Profesional, exp=24 meses)
AND un empleado con formación de Profesional y 30 meses experiencia
WHEN se valida cumplimiento
THEN resultado = CUMPLE
```

### IT-C2-07: Convocatoria Flow Completo
```
GIVEN una convocatoria creada para un cargo
WHEN se registran 3 postulantes, se configuran criterios (peso=100%), se evalúan
THEN el ranking ordena por puntaje ponderado descendente
AND se puede seleccionar al primer postulante y cerrar la convocatoria
```

### IT-C2-08: Calendario Festivos + Días Hábiles
```
GIVEN festivos nacionales cargados para 2026
WHEN se calcula días hábiles entre 2026-01-01 y 2026-01-15
THEN excluye fines de semana y festivo 1 de enero
```

## Run Command
```bash
pytest tests/integration/ -v -m integration --tb=short
```

## Notes
- Integration tests require PostgreSQL with RLS enabled
- S3 tests can use MinIO locally: `docker run -p 9000:9000 minio/minio server /data`
- Set `S3_ENDPOINT_URL=http://localhost:9000` for MinIO
