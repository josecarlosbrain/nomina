# Component Methods — Ciclo 2: Gestion Humana

> Method signatures only. Detailed business rules in Functional Design (per-unit, CONSTRUCTION phase).

## C-STORAGE (transversal)

```python
class StorageService:
    async def upload(
        prefix: str,          # "fotos", "expedientes", "evidencias", "constancias", "logos"
        tenant_id: UUID,
        filename: str,
        content: bytes,
        content_type: str,    # "application/pdf", "image/jpeg", "image/png"
        max_size_mb: int = 10
    ) -> StorageResult        # {key, url, size, content_type}

    async def generate_presigned_url(
        key: str,
        expiration_seconds: int = 3600
    ) -> str

    async def delete(key: str) -> None

    def validate_file(
        content: bytes,
        content_type: str,
        allowed_types: list[str],
        max_size_mb: int
    ) -> None  # raises ValidationError
```

## C-HOJA-VIDA

```python
class HojaVidaService:
    async def registrar_formacion(persona_id: UUID, data: FormacionAcademicaDTO) -> FormacionAcademica
    async def actualizar_formacion(formacion_id: UUID, data: FormacionAcademicaDTO) -> FormacionAcademica
    async def eliminar_formacion(formacion_id: UUID) -> None
    async def listar_formacion(persona_id: UUID) -> list[FormacionAcademica]

    async def registrar_experiencia(persona_id: UUID, data: ExperienciaLaboralDTO) -> ExperienciaLaboral
    async def actualizar_experiencia(experiencia_id: UUID, data: ExperienciaLaboralDTO) -> ExperienciaLaboral
    async def eliminar_experiencia(experiencia_id: UUID) -> None
    async def listar_experiencia(persona_id: UUID) -> list[ExperienciaLaboral]
    async def calcular_meses_experiencia(persona_id: UUID, tipo: TipoExperiencia | None) -> int

    async def registrar_tarjeta_profesional(persona_id: UUID, data: TarjetaProfesionalDTO) -> TarjetaProfesional
    async def registrar_competencia(persona_id: UUID, data: CompetenciaEmpleadoDTO) -> CompetenciaEmpleado
    async def registrar_certificacion(persona_id: UUID, data: CertificacionDTO) -> Certificacion

    async def subir_foto(persona_id: UUID, foto: bytes, content_type: str) -> str  # returns S3 URL
    async def obtener_hoja_vida_completa(persona_id: UUID) -> HojaVidaCompleta
    async def generar_pdf(persona_id: UUID) -> bytes

    async def validar_cumplimiento_cargo(
        persona_id: UUID,
        cargo_id: UUID
    ) -> ResultadoCumplimiento  # {cumple, parcial, brechas[]}
```

## C-SELECCION

```python
class SeleccionService:
    async def crear_convocatoria(data: ConvocatoriaDTO) -> Convocatoria
    async def actualizar_convocatoria(convocatoria_id: UUID, data: ConvocatoriaDTO) -> Convocatoria
    async def cambiar_estado(convocatoria_id: UUID, nuevo_estado: EstadoConvocatoria) -> Convocatoria
    async def obtener_convocatoria(convocatoria_id: UUID) -> Convocatoria

    async def registrar_postulante(convocatoria_id: UUID, data: PostulanteDTO) -> Postulante
    async def listar_postulantes(convocatoria_id: UUID) -> list[Postulante]

    async def configurar_criterios(convocatoria_id: UUID, criterios: list[CriterioDTO]) -> list[Criterio]
    async def evaluar_postulante(postulante_id: UUID, evaluaciones: list[EvaluacionCriterioDTO]) -> EvaluacionPostulante
    async def obtener_ranking(convocatoria_id: UUID) -> list[RankingPostulante]

    async def seleccionar_postulante(convocatoria_id: UUID, postulante_id: UUID) -> Postulante
    async def declarar_desierta(convocatoria_id: UUID, motivo: str) -> Convocatoria
    async def vincular_seleccionado(convocatoria_id: UUID) -> UUID  # returns vinculacion_id

    async def generar_acta_pdf(convocatoria_id: UUID) -> bytes
```

## C-SITUACION-ADMIN (extension M03)

```python
class SituacionAdminService:
    async def crear_situacion(vinculacion_id: UUID, data: SituacionDTO) -> SituacionAdministrativa
    async def cambiar_estado(situacion_id: UUID, nuevo_estado: EstadoSituacion, motivo: str) -> SituacionAdministrativa
    async def obtener_situacion(situacion_id: UUID) -> SituacionAdministrativa
    async def listar_por_empleado(vinculacion_id: UUID, filtros: FiltroSituacion | None) -> list[SituacionAdministrativa]
    async def listar_activas(filtros: FiltroSituacion | None) -> list[SituacionAdministrativa]

    async def validar_decreto_1083(tipo: TipoSituacion, duracion_dias: int, vinculacion_id: UUID) -> ValidacionDecreto
    async def obtener_alertas_vencimiento(dias_anticipacion: int = 15) -> list[AlertaVencimiento]
    async def calcular_impacto_nomina(situacion_id: UUID) -> ImpactoNomina  # {tipo_deduccion, dias, monto_estimado}

    async def obtener_vista_unificada(vinculacion_id: UUID) -> list[SituacionUnificada]
    # Incluye encargos (M03), vacaciones (M08) y situaciones admin en una sola vista

    async def generar_historial_pdf(vinculacion_id: UUID) -> bytes
```

## C-EXPEDIENTE

```python
class ExpedienteService:
    async def subir_documento(
        vinculacion_id: UUID,
        tipo: TipoDocumento,
        nombre: str,
        descripcion: str,
        fecha_documento: date,
        archivo: bytes,
        content_type: str
    ) -> DocumentoExpediente

    async def obtener_documento(documento_id: UUID) -> DocumentoExpediente
    async def obtener_url_descarga(documento_id: UUID, expiration: int = 3600) -> str
    async def listar_documentos(vinculacion_id: UUID, filtros: FiltroDocumento | None) -> list[DocumentoExpediente]
    async def buscar_documentos(query: str, filtros: FiltroDocumento | None) -> list[DocumentoExpediente]
    async def eliminar_documento(documento_id: UUID) -> None

    async def vincular_con_entidad(documento_id: UUID, entidad_tipo: str, entidad_id: UUID) -> None
    async def listar_vinculaciones(documento_id: UUID) -> list[VinculacionDocumento]
```

## C-DOTACION

```python
class DotacionService:
    # Catalogo
    async def crear_articulo(data: ArticuloDTO) -> Articulo
    async def listar_articulos(activos_only: bool = True) -> list[Articulo]

    # Tallas
    async def registrar_tallas(vinculacion_id: UUID, tallas: list[TallaDTO]) -> list[TallaEmpleado]
    async def obtener_tallas(vinculacion_id: UUID) -> list[TallaEmpleado]

    # Proveedores
    async def crear_proveedor(data: ProveedorDTO) -> Proveedor
    async def listar_proveedores() -> list[Proveedor]

    # Ordenes de compra
    async def crear_orden(data: OrdenCompraDTO) -> OrdenCompra
    async def cambiar_estado_orden(orden_id: UUID, estado: EstadoOrden) -> OrdenCompra
    async def registrar_recepcion(orden_id: UUID, lineas: list[RecepcionLineaDTO]) -> OrdenCompra

    # Entregas
    async def registrar_entrega(data: EntregaDTO) -> EntregaDotacion
    async def listar_entregas(vinculacion_id: UUID, anio: int | None) -> list[EntregaDotacion]
    async def obtener_cumplimiento_legal(anio: int) -> list[CumplimientoDotacion]
    # {vinculacion_id, entregas_requeridas: 3, entregas_realizadas: int, estado: verde/amarillo/rojo}

    async def generar_reporte_entregas(anio: int, periodo: int | None) -> bytes  # PDF
    async def generar_reporte_inventario() -> bytes  # PDF
    async def generar_reporte_costos(dependencia_id: UUID | None) -> bytes  # PDF
```

## C-CATALOGO-COMPETENCIA

```python
class CompetenciaService:
    async def crear(data: CompetenciaDTO) -> Competencia
    async def actualizar(competencia_id: UUID, data: CompetenciaDTO) -> Competencia
    async def eliminar(competencia_id: UUID) -> None
    async def listar(tipo: TipoCompetencia | None, nivel: str | None) -> list[Competencia]
    async def obtener(competencia_id: UUID) -> Competencia
```

## C-EVALUACION

```python
class EvaluacionService:
    # Periodos
    async def crear_periodo(data: PeriodoEvalDTO) -> PeriodoEvaluacion
    async def cambiar_estado_periodo(periodo_id: UUID, estado: EstadoPeriodoEval) -> PeriodoEvaluacion
    async def configurar_escala(periodo_id: UUID, escalas: list[EscalaDTO]) -> list[EscalaCalificacion]
    async def configurar_pesos(periodo_id: UUID, peso_compromisos: Decimal, peso_competencias: Decimal) -> None

    # Compromisos
    async def concertar_compromisos(
        periodo_id: UUID,
        vinculacion_id: UUID,
        compromisos: list[CompromisoDTO]
    ) -> list[CompromisoLaboral]  # validates sum(pesos) == 100

    async def registrar_seguimiento(compromiso_id: UUID, avance: Decimal, observaciones: str) -> CompromisoLaboral
    async def registrar_evidencia(compromiso_id: UUID, data: EvidenciaDTO, archivo: bytes | None) -> Evidencia

    # Competencias
    async def evaluar_competencias(
        periodo_id: UUID,
        vinculacion_id: UUID,
        evaluaciones: list[CompetenciaEvalDTO]
    ) -> list[CompetenciaEvaluacion]

    # Calificacion
    async def calificar(
        periodo_id: UUID,
        vinculacion_id: UUID,
        observaciones: str
    ) -> CalificacionDesempeno  # calcula puntaje ponderado, asigna nivel

    async def obtener_calificacion(periodo_id: UUID, vinculacion_id: UUID) -> CalificacionDesempeno

    # Reportes
    async def consolidado_por_dependencia(periodo_id: UUID) -> list[ConsolidadoDependencia]
    async def ranking(periodo_id: UUID) -> list[RankingEvaluado]
    async def no_evaluados(periodo_id: UUID) -> list[EmpleadoNoEvaluado]
    async def generar_pdf_evaluacion(periodo_id: UUID, vinculacion_id: UUID) -> bytes
```

## C-MANUAL-FUNCIONES

```python
class ManualFuncionesService:
    async def crear_manual(cargo_id: UUID, data: ManualDTO) -> ManualFunciones
    async def actualizar_manual(manual_id: UUID, data: ManualDTO) -> ManualFunciones
    async def obtener_vigente(cargo_id: UUID) -> ManualFunciones | None
    async def listar_versiones(cargo_id: UUID) -> list[ManualFunciones]

    async def asignar_competencias(manual_id: UUID, competencias: list[CompetenciaCargoDTO]) -> list[CompetenciaCargo]
    async def definir_requisitos(manual_id: UUID, requisitos: RequisitoCargoDTO) -> RequisitoCargo
    async def configurar_equivalencias(manual_id: UUID, equivalencias: list[EquivalenciaDTO]) -> list[Equivalencia]

    async def versionar(manual_id: UUID, acto_admin: ActoAdministrativoDTO | None) -> ManualFunciones
    # acto_admin obligatorio si tenant es sector publico

    async def comparar_versiones(version_a_id: UUID, version_b_id: UUID) -> DiffManual

    async def validar_empleado_vs_requisitos(
        manual_id: UUID,
        persona_id: UUID
    ) -> ResultadoCumplimiento  # delegates to C-HOJA-VIDA

    async def reporte_cumplimiento(dependencia_id: UUID | None) -> list[CumplimientoRequisito]
    async def generar_pdf(manual_id: UUID) -> bytes
```

## C-CALENDARIO

```python
class CalendarioService:
    async def crear_festivo(data: FestivoDTO) -> CalendarioFestivo
    async def actualizar_festivo(festivo_id: UUID, data: FestivoDTO) -> CalendarioFestivo
    async def eliminar_festivo(festivo_id: UUID) -> None
    async def listar_festivos(anio: int, sede_id: UUID | None) -> list[CalendarioFestivo]
    async def cargar_festivos_nacionales(anio_desde: int, anio_hasta: int) -> int  # returns count

    async def crear_evento(data: EventoDTO) -> EventoInstitucional
    async def listar_eventos(anio: int) -> list[EventoInstitucional]

    async def es_festivo(fecha: date, sede_id: UUID | None) -> bool
    async def dias_habiles_entre(fecha_desde: date, fecha_hasta: date, sede_id: UUID | None) -> int
```

## C-SEDE

```python
class SedeService:
    async def crear(data: SedeDTO) -> Sede
    async def actualizar(sede_id: UUID, data: SedeDTO) -> Sede
    async def desactivar(sede_id: UUID) -> Sede
    async def listar(activas_only: bool = True) -> list[Sede]
    async def obtener(sede_id: UUID) -> Sede
    async def asignar_centro_costo(sede_id: UUID, centro_costo_id: UUID) -> Sede
```

## C-ENTIDAD

```python
class EntidadService:
    async def crear(data: EntidadDTO) -> Entidad
    async def actualizar(entidad_id: UUID, data: EntidadDTO) -> Entidad
    async def obtener(entidad_id: UUID) -> Entidad
    async def listar() -> list[Entidad]
    async def subir_logo(entidad_id: UUID, logo: bytes, content_type: str) -> str  # returns URL
```

## C-ORGANIGRAMA

```python
class OrganigramaService:
    async def crear_dependencia(data: DependenciaDTO) -> Dependencia
    async def actualizar_dependencia(dep_id: UUID, data: DependenciaDTO) -> Dependencia
    async def eliminar_dependencia(dep_id: UUID) -> None
    async def obtener_arbol() -> list[DependenciaArbol]  # tree structure
    async def obtener_hijos(dep_id: UUID) -> list[Dependencia]
    async def buscar(query: str) -> list[Dependencia]

    async def asignar_responsable(dep_id: UUID, vinculacion_id: UUID) -> Dependencia
    async def asignar_centro_costo(dep_id: UUID, centro_costo_id: UUID) -> Dependencia

    async def reporte_estructura_pdf() -> bytes
    async def reporte_distribucion() -> list[DistribucionNivel]
    async def dependencias_sin_responsable() -> list[Dependencia]
```

## C-PLANTA-CARGOS

```python
class PlantaCargosService:
    # Grados salariales
    async def crear_grado(data: GradoSalarialDTO) -> GradoSalarial
    async def listar_grados(vigencia: date | None) -> list[GradoSalarial]
    async def cargar_decreto_1042(anio: int) -> int  # pre-load, returns count

    # Clasificacion
    async def listar_clasificaciones() -> list[ClasificacionEmpleo]

    # Nomenclatura DAFP
    async def cargar_catalogo_dafp(datos: list[NomenclaturaDafpDTO]) -> int
    async def listar_nomenclatura() -> list[NomenclaturaDafp]

    # Planta
    async def planta_global() -> PlantaGlobal  # resumen por clasificacion
    async def planta_estructural(dependencia_id: UUID | None) -> list[PlantaEstructural]  # por dependencia
    async def vacantes() -> list[CargoVacante]  # cargos sin vinculacion activa
    async def generar_reporte_planta_pdf() -> bytes
```

## C-INTEGRACION

```python
class SigepExporter:
    async def exportar(formato: str = "csv") -> bytes
    async def validar_datos() -> list[ErrorValidacion]

class DafpExporter:
    async def exportar_planta() -> bytes
    async def validar_datos() -> list[ErrorValidacion]

class WorkflowEngine:
    async def crear_definicion(data: WorkflowDefDTO) -> WorkflowDefinicion
    async def instanciar(definicion_id: UUID, entidad_tipo: str, entidad_id: UUID) -> WorkflowInstancia
    async def transicionar(instancia_id: UUID, accion: str, usuario_id: UUID) -> WorkflowInstancia
    async def obtener_estado(instancia_id: UUID) -> WorkflowInstancia

class NotificacionService:
    async def crear(destinatario_id: UUID, tipo: TipoNotificacion, mensaje: str, referencia: str | None) -> Notificacion
    async def listar_pendientes(usuario_id: UUID) -> list[Notificacion]
    async def marcar_leida(notificacion_id: UUID) -> None
    async def enviar_email(destinatario_email: str, asunto: str, cuerpo: str) -> bool  # SMTP
```

## C-REPORTES-BI

```python
class ReporteOperacionalService:
    async def listado_empleados(filtros: FiltroEmpleado) -> list[EmpleadoResumen]
    async def exportar_pdf(filtros: FiltroEmpleado) -> bytes
    async def exportar_excel(filtros: FiltroEmpleado) -> bytes

class ReporteGerencialService:
    async def costo_por_dependencia(periodo_id: UUID | None) -> list[CostoDependencia]
    async def comparativo_periodos(periodo_a: UUID, periodo_b: UUID) -> ComparativoPeriodos
    async def tendencias(ultimos_n_periodos: int = 12) -> list[TendenciaCosto]

class ReporteLegalService:
    async def reporte_ley_617(anio: int) -> ReporteLey617
    async def certificacion_contraloria() -> bytes  # PDF
    async def estructura_entes_control() -> bytes  # PDF

class MediosMagneticosService:
    async def generar_formato_2276(anio_fiscal: int) -> bytes
    async def validar_datos(anio_fiscal: int) -> list[ErrorValidacion]
```
