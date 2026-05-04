# Personas — Ciclo 2: Gestion Humana

## Personas Existentes (Ciclo 1 — referencia)

Las siguientes personas del Ciclo 1 participan en los modulos de Gestion Humana:

| ID | Nombre | Rol | Participacion en Ciclo 2 |
|---|---|---|---|
| P1 | Gloria Martinez | Jefe de Nomina | Consulta situaciones admin que impactan nomina |
| P2 | Carlos Mendoza | Auxiliar de Nomina | Registra novedades derivadas de situaciones admin |
| P3 | Fernando Ruiz | Administrador del Sistema | Parametriza catalogos (competencias, escalas, tipos de situacion) |
| P4 | Diana Ospina | Revisora / Auditora | Audita procesos de TH, evaluaciones, expedientes |
| P5 | Roberto Herrera | Directivo (Jefe de Dependencia) | Consulta organigrama, aprueba dotacion de su equipo |
| P6 | Ana Lucia Vargas | Empleada | Consulta su hoja de vida, expediente, evaluacion |
| P7 | Super-Admin I&T | Super-administrador | Monitoreo de nuevos modulos |

---

## Nueva Persona — Ciclo 2

### P8 — Marcela Duarte — Jefe de Talento Humano

| Atributo | Valor |
|---|---|
| **Rol** | Jefe de la Oficina de Talento Humano |
| **Edad** | 42 anios |
| **Experiencia** | 15 anios en gestion de talento humano en sector publico y privado |
| **Entidad** | Alcaldia de Barranquilla — responsable de 2.500 empleados de planta |
| **Educacion** | Psicologa organizacional, especialista en Gestion del Talento Humano, conocimientos en Decreto 1083/2015 y Decreto 785/2005 |
| **Herramientas actuales** | Excel para hojas de vida, carpetas fisicas para expedientes, formatos Word para manuales de funciones, correo electronico para evaluaciones |
| **Motivacion principal** | Tener un sistema integral donde pueda gestionar todo el ciclo de vida del empleado: desde seleccion hasta evaluacion de desempeno, con trazabilidad y cumplimiento normativo |
| **Frustraciones** | Expedientes en carpetas fisicas que se pierden, no poder verificar automaticamente si un empleado cumple requisitos del cargo, evaluaciones de desempeno en papel que se entregan tarde, no tener un consolidado de situaciones administrativas activas |
| **Objetivo con el nuevo sistema** | Un modulo de talento humano integrado con nomina donde pueda: gestionar hojas de vida digitales, controlar situaciones administrativas con alertas de vencimiento, ejecutar ciclos de evaluacion de desempeno completos, mantener manuales de funciones actualizados, y controlar dotacion con cumplimiento legal |
| **Permisos** | CRUD completo en hojas de vida, situaciones administrativas, proceso de seleccion, expediente digital, dotacion. Configuracion de periodos de evaluacion y competencias. Generacion de reportes de TH. NO puede modificar nomina ni cerrar periodos |
| **Frecuencia de uso** | Diario — 6+ horas/dia gestionando empleados, situaciones, evaluaciones |

### Mapeo P8 -> Modulos Ciclo 2

| Modulo | Acciones principales |
|---|---|
| F4.1 Hoja de Vida | Crear, actualizar, validar contra requisitos del cargo |
| F4.2 Seleccion | Crear convocatorias, evaluar postulantes, vincular seleccionados |
| F4.3 Situaciones Admin | Crear, aprobar, monitorear situaciones, alertas de vencimiento |
| F4.5 Expediente Digital | Subir documentos, organizar expediente, buscar |
| F4.6 Dotacion | Planificar entregas, registrar, controlar cumplimiento legal |
| F5 Evaluacion | Configurar periodos, asignar evaluadores, consolidar resultados |
| F6 Manuales | Crear/actualizar fichas de cargo, validar requisitos, versionar |

---

## Mapeo Completo Persona -> Modulos Ciclo 2

| Persona | Modulos Ciclo 2 | Journey principal |
|---|---|---|
| P8 Marcela (Jefe TH) | F4.1, F4.2, F4.3, F4.5, F4.6, F5, F6 | Ciclo completo de gestion de talento humano |
| P5 Roberto (Directivo) | F5 (evaluador), F2 (organigrama) | Evaluar equipo, consultar estructura |
| P6 Ana Lucia (Empleada) | F4.1 (consulta), F4.5 (consulta), F5 (evaluada) | Consultar su hoja de vida, ver evaluacion |
| P3 Fernando (Admin) | F1, F2, F3, catalogos F5/F6 | Parametrizar estructura, catalogos, escalas |
| P4 Diana (Auditora) | Todos (lectura) | Auditar procesos de TH, cumplimiento normativo |
| P1 Gloria (Jefe Nomina) | F4.3 (consulta) | Ver situaciones que impactan nomina |
| P2 Carlos (Auxiliar) | F4.3 (consulta) | Consultar situaciones para novedades |
