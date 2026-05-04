# Code Summary — Unit-G1S3: Selección + Dotación

## Selección (6 stories)
- Domain: Convocatoria (state machine 6 states), Postulante, CriterioEvaluacion, EvaluacionPostulante, RankingPostulante
- ORM: 4 models (convocatoria, postulante, criterio_evaluacion, evaluacion_postulante)
- Repository: ConvocatoriaRepository, PostulanteRepository, CriterioRepository, EvaluacionRepository
- Service: SeleccionService (crear convocatoria, registrar postulantes, configurar criterios con peso=100%, evaluar, ranking ponderado, seleccionar, declarar desierta)
- API: 9 endpoints under /api/v1/seleccion/*
- Tests: 7 tests (state machine, fechas)

## Dotación (7 stories)
- Domain: Articulo, TallaEmpleado, Proveedor, OrdenCompra + LineaOrdenCompra, EntregaDotacion, CumplimientoDotacion
- ORM: 6 models (articulo_dotacion, talla_empleado, proveedor_dotacion, orden_compra, linea_orden_compra, entrega_dotacion)
- Repository: ArticuloRepository, TallaRepository, ProveedorRepository, OrdenCompraRepository, EntregaRepository
- Service: DotacionService (catálogo, tallas, proveedores, órdenes compra, entregas, cumplimiento legal 3/año)
- API: 11 endpoints under /api/v1/dotacion/*
- Tests: 7 tests (orden compra valor total, entregas esperadas, artículo)

## Migration
- `0025_g1s3_seleccion_dotacion.py` — 10 tables + RLS + indexes

## Story Coverage: 13/13
SEL-01..SEL-06 [x], DOT-01..DOT-07 [x]
