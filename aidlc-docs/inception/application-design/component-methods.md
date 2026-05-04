# Component Methods — Sistema de Nómina Colombia MVP

> **Note**: Method signatures only. Detailed business rules will be defined in Functional Design (per-unit, CONSTRUCTION phase).

## C-AUTH

```python
class AuthService:
    async def login(email: str, password: str) -> TokenPair
    async def refresh(refresh_token: str) -> TokenPair
    async def logout(access_token: str) -> None
    async def verify_password(plain: str, hashed: str) -> bool

class TokenManager:
    def issue_access_token(user_id: UUID, tenant_id: UUID, claims: dict) -> str
    def issue_refresh_token(user_id: UUID) -> str
    def verify_token(token: str) -> TokenClaims
    def revoke_token(token_id: str) -> None

class MFAService:
    async def setup_totp(user_id: UUID) -> MFASetup  # returns secret + QR
    async def verify_totp(user_id: UUID, code: str) -> bool
    async def require_2fa(user_id: UUID, operation: str) -> None  # raises if not verified

class RoleGuard:
    def require_role(required: Role) -> Callable  # decorator
    def require_permission(permission: str) -> Callable
```

## C-TENANT

```python
class TenantContext:
    @classmethod
    def current() -> TenantInfo
    @classmethod
    def set(tenant_id: UUID, empresa_id: UUID, nomina_id: UUID | None) -> None
    @classmethod
    def clear() -> None

class RLSPolicyManager:
    async def apply_policy(table: str, tenant_id: UUID) -> None
    async def verify_isolation(query: str) -> bool

class TenantMiddleware:
    async def __call__(request: Request, call_next: Callable) -> Response
    # Extracts tenant_id from JWT, sets TenantContext, validates
```

## C-AUDIT

```python
class AuditLogger:
    async def log(
        tabla: str,
        registro_id: UUID,
        accion: AuditAction,  # INSERT|UPDATE|DELETE|CONFIRM
        valores_antes: dict | None,
        valores_despues: dict | None,
    ) -> AuditEntry

class AuditQueryService:
    async def find_by_period(periodo_id: UUID) -> list[AuditEntry]
    async def find_by_user(user_id: UUID, since: datetime) -> list[AuditEntry]
    async def find_by_record(tabla: str, registro_id: UUID) -> list[AuditEntry]
```

## C-LLM (stub MVP)

```python
class LLMClient(ABC):
    @abstractmethod
    async def complete(prompt: str, context: dict) -> LLMResponse
    @abstractmethod
    async def stream(prompt: str, context: dict) -> AsyncIterator[str]

class OpenAIClient(LLMClient):
    async def complete(prompt: str, context: dict) -> LLMResponse
    async def stream(prompt: str, context: dict) -> AsyncIterator[str]

class AnthropicClient(LLMClient):
    async def complete(prompt: str, context: dict) -> LLMResponse
    async def stream(prompt: str, context: dict) -> AsyncIterator[str]

class OllamaClient(LLMClient):
    async def complete(prompt: str, context: dict) -> LLMResponse
    async def stream(prompt: str, context: dict) -> AsyncIterator[str]
```

## C-EMPRESA

```python
class EmpresaService:
    async def crear(data: EmpresaCreateDTO) -> Empresa
    async def actualizar(id: UUID, data: EmpresaUpdateDTO) -> Empresa
    async def obtener(id: UUID) -> Empresa
    async def listar(filters: EmpresaFilter) -> Page[Empresa]
    async def configurar_calendario(id: UUID, calendario: CalendarioConfig) -> None

class ParametroNormativoService:
    async def crear_version(parametro: ParametroDTO, vigencia_desde: date) -> Parametro
    async def obtener_vigente(codigo: str, fecha: date) -> Parametro
    async def listar_historial(codigo: str) -> list[Parametro]
```

## C-PERSONA

```python
class PersonaService:
    async def buscar_por_cedula(cedula: str) -> Persona | None
    async def crear(data: PersonaCreateDTO) -> Persona
    async def obtener_historial(cedula: str) -> HistorialPersona  # all vinculaciones

class VinculacionService:
    async def crear(persona_id: UUID, data: VinculacionCreateDTO) -> Vinculacion
    async def actualizar(id: UUID, data: VinculacionUpdateDTO) -> Vinculacion
    async def retirar(id: UUID, fecha_retiro: date, motivo: str) -> Vinculacion
    async def reingreso(cedula: str, data: VinculacionCreateDTO) -> Vinculacion
    async def validar_liquidacion_anterior_completa(cedula: str) -> bool
```

## C-CARGO

```python
class CargoService:
    async def crear(data: CargoCreateDTO) -> Cargo
    async def actualizar_ab(id: UUID, nueva_ab: Decimal, vigencia_desde: date) -> Cargo
    async def obtener_vigente(codigo: str, fecha: date) -> Cargo
    async def obtener_historial(codigo: str) -> list[Cargo]

class EscalaSalarialService:
    async def listar_por_nivel(nivel: NivelJerarquico) -> list[Cargo]
```

## C-CONCEPTO

```python
class ConceptoService:
    async def crear(data: ConceptoCreateDTO) -> Concepto
    async def actualizar(id: UUID, data: ConceptoUpdateDTO) -> Concepto
    async def listar_vigentes(tipo: TipoConcepto, fecha: date) -> list[Concepto]
    async def obtener_arbol_dependencias() -> DependencyGraph

class FormulaParser:
    def parse(formula: str) -> AST
    def extract_dependencies(ast: AST) -> set[str]

class FormulaValidator:
    def validar_sintaxis(formula: str) -> ValidationResult
    def validar_dependencias_existen(formula: str) -> ValidationResult
    def detectar_referencia_circular(concepto_id: UUID, dependencias: set[str]) -> bool

class TopologicalSorter:
    def sort(conceptos: list[Concepto]) -> list[Concepto]  # raises if cycle
```

## C-MOTOR

```python
class CalculationEngine:
    async def calcular_periodo(periodo_id: UUID) -> SnapshotResult
    async def calcular_empleado(periodo_id: UUID, vinculacion_id: UUID) -> EmpleadoResult
    async def evaluar_concepto(concepto: Concepto, contexto: ContextoCalculo) -> Decimal

class FormulaEvaluator:
    def evaluate(ast: AST, variables: dict[str, Decimal]) -> Decimal

class DecimalArithmetic:
    @staticmethod
    def round_ceiling(valor: Decimal) -> Decimal  # ROUND_CEILING al peso
    @staticmethod
    def safe_divide(numerator: Decimal, denominator: Decimal) -> Decimal
```

## C-IBC

```python
class IBCCalculator:
    def set_params(smlmv: Decimal, uvt: Decimal, tope_smlmv: int = 25) -> None
        # Configura parámetros normativos para el período de cálculo
    def set_integral_factor(factor: Decimal = Decimal("0.70")) -> None
        # Configura factor de salario integral (default 70% para IBC)
    def calcular_ibc_salud(devengos: list[ConceptoCalculado], integral: bool) -> Decimal
    def calcular_ibc_pension(devengos: list[ConceptoCalculado], integral: bool) -> Decimal
    def calcular_ibc_arl(devengos: list[ConceptoCalculado], dias_trabajados: int) -> Decimal
    def calcular_ibc_parafiscales(devengos: list[ConceptoCalculado]) -> Decimal
    def aplicar_tope_25_smlmv(ibc: Decimal, smlmv: Decimal) -> Decimal

class IBCMixtoCalculator:
    def calcular_periodo_mixto(
        dias_trabajados: int,
        dias_incapacidad: int,
        salario: Decimal,
        auxilio_incapacidad: Decimal,
    ) -> IBCMixtoResult  # diferencia entre IBC SS, parafiscales, ARL
```

## C-VACACIONES

```python
class VacacionesService:
    async def causar_mensual(vinculacion_id: UUID, periodo_id: UUID) -> CuentaCorriente
    async def programar(
        vinculacion_id: UUID,
        modalidad: ModalidadVacaciones,  # ORDINARIAS|ANTICIPADAS|COLECTIVAS|PROPORCIONALES
        fecha_inicio: date,
        dias: int,
        sector: SectorEmpleador,  # PUBLICO|PRIVADO — determina reglas aplicables
        autorizacion_descuento: AutorizacionDescuento | None = None,  # requerido para anticipadas/colectivas en sector publico
    ) -> Vacaciones
    async def interrumpir_por_incapacidad(vacaciones_id: UUID, incapacidad_id: UUID) -> None
    async def reanudar(vacaciones_id: UUID) -> None
    async def calcular_proporcionales(vinculacion_id: UUID, fecha_retiro: date) -> Decimal
    async def aplicar_descuento_saldo_negativo(vinculacion_id: UUID) -> Decimal

class CuentaCorrienteVacaciones:
    async def saldo_actual(vinculacion_id: UUID) -> int  # días hábiles (puede ser negativo)
    async def historial(vinculacion_id: UUID) -> list[MovimientoVacaciones]
```

## C-INCAPACIDAD

```python
class IncapacidadService:
    async def registrar(data: IncapacidadCreateDTO) -> Incapacidad
    async def transcribir(id: UUID, certificado: str) -> Incapacidad
    async def calcular_auxilio(incapacidad: Incapacidad, salario: Decimal) -> Decimal
    async def alertar_dias_acumulados(vinculacion_id: UUID, dias: int) -> list[Alerta]
    async def iniciar_cobro_eps(incapacidad_id: UUID) -> CobroEPS

class LicenciaService:
    async def registrar(data: LicenciaCreateDTO) -> Licencia
    async def calcular_duracion(tipo: TipoLicencia, contexto: dict) -> int
```

## C-LIQUIDACION-DEF

```python
class LiquidacionDefinitivaService:
    async def iniciar(vinculacion_id: UUID, fecha_retiro: date) -> LiquidacionDefinitiva
    async def calcular_conceptos(liquidacion_id: UUID) -> ConceptosLiquidacion
    async def aprobar(liquidacion_id: UUID, usuario_id: UUID) -> LiquidacionDefinitiva  # requires 2FA
    async def generar_documentos(liquidacion_id: UUID) -> DocumentosLiquidacion
    async def calcular_sancion_mora(liquidacion_id: UUID, dias_mora: int) -> Decimal
```

## C-PERIODO

```python
class PeriodoService:
    async def abrir(tipo_nomina_id: UUID, fecha_inicio: date, fecha_fin: date) -> Periodo
    async def obtener(id: UUID) -> Periodo
    async def listar_activos() -> list[Periodo]

class PeriodoStateMachine:
    async def transicionar(periodo_id: UUID, evento: PeriodoEvento, contexto: dict) -> Periodo
    async def enviar_a_revision(periodo_id: UUID) -> Periodo
    async def aprobar(
        periodo_id: UUID,
        usuario_id: UUID,
        snapshot_id_aprobado: UUID,  # snapshot exacto que el usuario aprobó (inmutabilidad RNF-02)
        confirmation_token: ConfirmationToken,  # token con TTL ≥ 5s emitido por ConfirmationWindowService
    ) -> Periodo  # requires 2FA + ventana ≥5s entre confirmaciones
    async def rechazar(periodo_id: UUID) -> Periodo
    async def reabrir(periodo_id: UUID, jefe_id: UUID, admin_id: UUID, justificacion: str) -> Periodo

class ConfirmationWindowService:
    async def crear_token(usuario_id: UUID, operacion: str) -> ConfirmationToken
        # Token con timestamp de creación; rechaza segundo uso si edad < 5s
    async def consumir_token(token: ConfirmationToken) -> bool
        # Valida edad ≥ 5s; rechaza con HTTP 429 si menor
```

## C-PRELIQUIDADOR

```python
class PreliquidadorService:
    async def ejecutar(periodo_id: UUID) -> Snapshot
    async def listar_snapshots(periodo_id: UUID) -> list[Snapshot]
    async def calcular_diff(snapshot_a_id: UUID, snapshot_b_id: UUID) -> DiffReport
    async def alertas_consistencia(periodo_id: UUID) -> list[Alerta]

class SnapshotService:
    async def crear(periodo_id: UUID, datos: dict) -> Snapshot
    async def obtener(id: UUID) -> Snapshot

class DiffService:
    def calcular(snapshot_a: Snapshot, snapshot_b: Snapshot) -> DiffReport
    def clasificar_variacion(pct: Decimal) -> Semaforo  # VERDE|AMARILLO|ROJO
```

## C-NOVEDAD

```python
class NovedadService:
    async def registrar(data: NovedadCreateDTO) -> Novedad
    async def listar_periodo(periodo_id: UUID) -> list[Novedad]
    async def invalidar_snapshots(periodo_id: UUID) -> None  # post-novedad

class NovedadValidator:
    def validar_empleado_activo(vinculacion_id: UUID) -> ValidationResult
    def validar_fechas_coherentes(novedad: Novedad) -> ValidationResult
    def validar_no_conflicto(novedad: Novedad) -> ValidationResult
```

## C-ENCARGO

```python
class EncargoService:
    async def activar(vinculacion_id: UUID, cargo_encargado_id: UUID, fecha_inicio: date) -> Encargo
    async def finalizar(encargo_id: UUID, fecha_fin: date) -> Encargo
    async def alertas_vencimiento() -> list[Alerta]  # 75 días, 165 días

class SalarioEfectivoResolver:
    def resolver(vinculacion_id: UUID, fecha: date) -> Decimal  # in dubio pro operario
```

## C-SUSTITUCION

```python
class SustitucionService:
    async def crear(pensionado_id: UUID, beneficiarios: list[BeneficiarioDTO]) -> Sustitucion
    async def agregar_beneficiario(sustitucion_id: UUID, data: BeneficiarioDTO) -> None
    async def extinguir_beneficiario(beneficiario_id: UUID, motivo: MotivoExtincion) -> None
    async def suspender_por_controversia(beneficiario_id: UUID, proceso: str) -> None
    async def validar_invariante_100pct(sustitucion_id: UUID) -> bool

class MesadaDistributor:
    def distribuir(mesada_total: Decimal, beneficiarios: list[Beneficiario]) -> list[CuotaResult]
    def acrecimiento_automatico(beneficiarios: list[Beneficiario], extincion_id: UUID) -> list[Beneficiario]
```

## C-HISTORIA

```python
class HistoriaLaboralService:
    async def obtener(persona_id: UUID) -> HistoriaLaboral
    async def recuperar_contadores(persona_id: UUID, fecha_reingreso: date) -> Contadores

class ComputadorTiempo:
    def computar_continuo(vinculaciones: list[Vinculacion]) -> int  # días
    def computar_acumulado_simple(vinculaciones: list[Vinculacion]) -> int
    def computar_con_tolerancia(vinculaciones: list[Vinculacion], tolerancia_dias: int) -> int
    def computar_sector_publico_total(persona_id: UUID) -> int
```

## C-TIPO-NOMINA

```python
class TipoNominaService:
    async def crear(empresa_id: UUID, data: TipoNominaCreateDTO) -> TipoNomina
    async def listar(empresa_id: UUID) -> list[TipoNomina]
    async def obtener_conceptos_disponibles(tipo_id: UUID) -> list[Concepto]

class CalendarioNominaService:
    async def configurar(tipo_id: UUID, calendario: CalendarioConfig) -> None
    async def proximo_periodo(tipo_id: UUID) -> tuple[date, date]
```

## C-PILA

```python
class PILAGeneratorService:
    async def preview(periodo_id: UUID) -> PILAPreview
    async def generar(periodo_id: UUID) -> PILAPlanilla
    async def descargar_archivo(planilla_id: UUID) -> bytes
    async def listar_novedades(periodo_id: UUID) -> list[NovedadPILA]
```

## C-DESPRENDIBLE

```python
class DesprendibleService:
    async def generar_masivos(periodo_id: UUID) -> list[Desprendible]  # async via Celery
    async def obtener_pdf(desprendible_id: UUID) -> bytes
    async def listar_empleado(vinculacion_id: UUID) -> list[Desprendible]

class PDFGenerator:
    def render(template: str, data: dict) -> bytes  # WeasyPrint + Jinja2
```

## C-XML-DIAN

```python
class XMLDIANBuilder:
    def construir_documento_periodo(liquidacion_empleado: LiquidacionEmpleado) -> str
        # XML UBL 2.1 para liquidación de período mensual normal
    def construir_documento_retiro(liquidacion_definitiva: LiquidacionDefinitiva) -> str
        # XML UBL 2.1 para liquidación definitiva por retiro (incluye cesantías, intereses,
        # vacaciones, prima proporcional, indemnización si aplica)
    def firmar(xml: str, cert: Certificado) -> str  # XML-DSig

class XSDValidator:
    def validar(xml: str, xsd_path: str) -> ValidationResult
```

## C-DASHBOARD

```python
class DashboardService:
    async def obtener_estado_cierre(periodo_id: UUID) -> EstadoCierre  # 10 pasos
    async def kpis_negocio() -> KPIsNegocio
    async def kpis_operativos() -> KPIsOperativos

class AlertasService:
    async def listar_pendientes(periodo_id: UUID) -> list[Alerta]
    async def marcar_resuelta(alerta_id: UUID) -> None
```

## C-PORTAL-EMPLEADO

```python
class PortalEmpleadoService:
    async def mis_desprendibles(vinculacion_id: UUID) -> list[Desprendible]
    async def descargar_desprendible(desprendible_id: UUID, vinculacion_id: UUID) -> bytes
    async def mi_saldo_vacaciones(vinculacion_id: UUID) -> int
    # All methods enforce: vinculacion_id MUST match authenticated user
```

## C-RETENCION

```python
class RetencionService:
    def set_tabla_rangos(rangos: list[RangoUVT]) -> None
        # Carga tabla parametrizable Art. 383 ET (rangos en UVT, tarifa marginal)
    def calcular_retencion(
        ingresos_laborales: Decimal,
        deducciones: Decimal,
        rentas_exentas: Decimal,
        uvt: Decimal,
    ) -> Decimal
        # Procedimiento 1 Art. 383 ET: base gravable → UVT → tarifa marginal → pesos
    def calcular_base_gravable(
        ingresos: Decimal,
        no_constitutivos: Decimal,
        deducciones: Decimal,
        rentas_exentas: Decimal,
    ) -> Decimal
        # Aplica límites: deducciones + rentas exentas <= 40% ingresos, rentas exentas <= 5040 UVT
```

## C-EMBARGO

```python
class EmbargoService:
    def set_embargo_params(smlmv: Decimal) -> None
        # Configura SMLMV vigente para cálculo de mínimo vital
    async def registrar(data: EmbargoCreateDTO) -> Embargo
    async def calcular_cuota(
        vinculacion_id: UUID,
        salario_neto: Decimal,
        tipo: TipoEmbargo,  # ALIMENTOS | OTROS
    ) -> Decimal
        # ALIMENTOS: hasta 50% del salario total
        # OTROS: 1/5 del excedente sobre SMLMV (mínimo vital protegido)
    async def distribuir_entre_embargos(vinculacion_id: UUID, cuota_total: Decimal) -> list[EmbargoDescuento]
        # Prioridad por fecha de radicación judicial
    async def listar_activos(vinculacion_id: UUID) -> list[Embargo]
    async def inactivar(embargo_id: UUID, motivo: str) -> Embargo
```

## C-PRESTACIONES

```python
class ProvisionService:
    async def calcular_provision_mensual(periodo_id: UUID) -> list[ProvisionResult]
        # Provisión mensual de prima, cesantías e intereses para todos los empleados
    async def obtener_provision_acumulada(vinculacion_id: UUID, concepto: TipoPrestacion) -> Decimal

class PrimaService:
    async def liquidar_semestral(
        semestre: int,  # 1 (jun) o 2 (dic)
        año: int,
        vinculacion_ids: list[UUID],
    ) -> list[PrimaResult]
        # 30 días de salario por año → 15 días por semestre, proporcional a días trabajados

class CesantiasService:
    async def liquidar_anual(año: int, vinculacion_ids: list[UUID]) -> list[CesantiaResult]
        # 30 días de salario por año, proporcional. Consignación a fondo antes de 14 feb
    async def calcular_intereses(año: int, vinculacion_ids: list[UUID]) -> list[InteresesResult]
        # 12% anual sobre cesantías, proporcional. Pago a empleado antes de 31 ene
```

## C-CONVENIO

```python
class ConvenioRepository:
    async def crear(data: ConvenioCreateDTO) -> Convenio
    async def obtener(id: UUID) -> Convenio
    async def listar(filters: ConvenioFilter) -> Page[Convenio]
    async def actualizar(id: UUID, data: ConvenioUpdateDTO) -> Convenio
    async def desactivar(id: UUID) -> Convenio

class SuscripcionRepository:
    async def suscribir(vinculacion_id: UUID, convenio_id: UUID, valor: Decimal, fecha_inicio: date) -> Suscripcion
    async def cancelar(suscripcion_id: UUID, fecha_fin: date) -> Suscripcion
    async def listar_por_empleado(vinculacion_id: UUID) -> list[Suscripcion]
    async def listar_por_convenio(convenio_id: UUID) -> list[Suscripcion]
    async def obtener_activas_periodo(periodo_id: UUID) -> list[Suscripcion]
```

## C-CENTRO-COSTO

```python
class CentroCostoRepository:
    async def crear(data: CentroCostoCreateDTO) -> CentroCosto
    async def obtener(id: UUID) -> CentroCosto
    async def listar_jerarquia(empresa_id: UUID) -> list[CentroCosto]  # árbol jerárquico
    async def actualizar(id: UUID, data: CentroCostoUpdateDTO) -> CentroCosto

class AsignacionRepository:
    async def asignar(vinculacion_id: UUID, centro_id: UUID, porcentaje: Decimal) -> Asignacion
    async def listar_por_empleado(vinculacion_id: UUID) -> list[Asignacion]
    async def validar_100pct(vinculacion_id: UUID) -> bool
        # Invariante: suma de porcentajes por empleado DEBE ser exactamente 100%
    async def distribuir_costo(vinculacion_id: UUID, concepto_valor: Decimal) -> list[CostoDistribuido]
```

## C-NOVEDAD-EXT

```python
class NovedadModel:
    # Extiende el modelo base de novedad con campos adicionales
    tipo: TipoNovedadExt  # SUSPENSION | LICENCIA | AUSENCIA | HORAS_EXTRA | RECARGO
    metadata_json: dict  # Estructura variable según tipo:
        # HORAS_EXTRA: {"tipo": "DIURNA|NOCTURNA|DOMINICAL|FESTIVO", "cantidad": float, "factor": float}
        # SUSPENSION: {"motivo": str, "dias": int, "con_sueldo": bool}
        # LICENCIA: {"tipo_licencia": str, "dias": int, "remunerada": bool}
        # AUSENCIA: {"justificada": bool, "motivo": str}

class NovedadExtService:
    async def registrar_horas_extra(
        vinculacion_id: UUID,
        periodo_id: UUID,
        tipo: TipoHoraExtra,
        cantidad: Decimal,
        fecha: date,
    ) -> Novedad
    async def registrar_suspension(vinculacion_id: UUID, data: SuspensionDTO) -> Novedad
    async def registrar_licencia(vinculacion_id: UUID, data: LicenciaExtDTO) -> Novedad
    async def registrar_ausencia(vinculacion_id: UUID, data: AusenciaDTO) -> Novedad
    async def listar_por_tipo(periodo_id: UUID, tipo: TipoNovedadExt) -> list[Novedad]
```

## C-MIGRACION-IA

```python
class AgenteMigracion:
    async def crear_sesion(usuario_id: UUID, nombre_sistema: str) -> SesionMigracion
    async def chat(sesion_id: UUID, mensaje: str) -> RespuestaChat
        # Envía mensaje al LLM con contexto de la sesión (archivos analizados, mapeos parciales)
    async def confirmar_mapeo(sesion_id: UUID, mapeo: list[MapeoConcepto]) -> None
    async def ejecutar_migracion(sesion_id: UUID) -> ResultadoMigracion
    async def obtener_historial_chat(sesion_id: UUID) -> list[MensajeChat]

class FileAnalyzer:
    async def analizar_archivo(sesion_id: UUID, archivo: UploadFile) -> EstructuraDetectada
        # Detecta columnas, tipos de dato, muestras de valores, posibles conceptos
    async def preview_datos(sesion_id: UUID, archivo_id: UUID, filas: int = 10) -> list[dict]

class FormulaSuggester:
    async def inferir_formulas(
        columnas_origen: list[ColumnaInfo],
        conceptos_destino: list[Concepto],
    ) -> list[SugerenciaFormula]
        # Usa LLM para sugerir mapeo y fórmulas de conversión
    async def variables_disponibles() -> list[VariableInfo]
        # Endpoint GET /formulas/variables: catálogo completo de variables con tipos y descripciones
```

## C-DETALLE-LIQ

```python
class DetalleLiquidacionService:
    async def guardar_detalle(
        vinculacion_id: UUID,
        periodo_id: UUID,
        conceptos: list[ConceptoCalculado],
    ) -> list[DetalleLiquidacion]
        # Guarda una fila por concepto calculado en tabla normalizada
    async def obtener_detalle(periodo_id: UUID, vinculacion_id: UUID) -> list[DetalleLiquidacion]
    async def obtener_por_concepto(periodo_id: UUID, concepto_id: UUID) -> list[DetalleLiquidacion]
        # Para análisis transversal: un concepto en todos los empleados
    async def resumen_periodo(periodo_id: UUID) -> ResumenPeriodo
        # Totales por tipo de concepto (devengado, deducción, aporte)
```

## C-XML-DIAN (actualizado — Nómina Electrónica)

```python
class NominaElectronicaRouter:
    async def generar_xml_periodo(periodo_id: UUID, vinculacion_id: UUID) -> XMLDocumento
        # Genera XML UBL 2.1 de nómina electrónica individual
    async def generar_masivo(periodo_id: UUID) -> list[XMLDocumento]
        # Genera XMLs para todos los empleados del período
    async def descargar_xml(documento_id: UUID) -> bytes
    async def listar_documentos(periodo_id: UUID) -> list[XMLDocumento]

class PrestacionesRouter:
    async def generar_xml_prima(semestre: int, año: int, vinculacion_id: UUID) -> XMLDocumento
        # XML UBL para prima semestral
    async def generar_xml_cesantias(año: int, vinculacion_id: UUID) -> XMLDocumento
        # XML UBL para cesantías anuales
```
