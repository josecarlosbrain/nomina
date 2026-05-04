# Requirements Verification Questions — Sistema de Nómina Colombia

El PRD v8.0 es extremadamente completo. Las siguientes preguntas buscan clarificar decisiones de implementación no cubiertas en el PRD.

## Question 1
¿En qué proveedor de nube se desplegará la solución en producción?

A) AWS (Amazon Web Services)
B) Azure (Microsoft Azure)
C) OCI (Oracle Cloud Infrastructure)
D) Multi-cloud (despliegue en más de un proveedor)
E) On-premises (servidores propios)
X) Other (please describe after [Answer]: tag below)

[A]:

## Question 2
¿Se deben enforcer las reglas de seguridad (SECURITY-01 a SECURITY-15) como constraints bloqueantes en todo el ciclo de desarrollo?

A) Yes — enforce all SECURITY rules as blocking constraints (recommended for production-grade applications)
B) No — skip all SECURITY rules (suitable for PoCs, prototypes, and experimental projects)
X) Other (please describe after [Answer]: tag below)

[A]:

## Question 3
¿Cuál es el alcance del MVP (Minimum Viable Product) que se construirá primero? El PRD define 9 fases en el DAG (Fase 0 a Fase 8).

A) Fase 0 + Fase 1 — Fundamentos y motor core (M24, M01, M02, M04, M03, M05)
B) Fases 0 a 2 — Hasta ciclo de liquidación completo (incluye M17 pre-nómina, M13 PILA, M07 sustitución)
C) Fases 0 a 3 — Hasta prestaciones y novedades (incluye M08, M09, M12 liquidación definitiva)
D) Fases 0 a 5 — Hasta integraciones externas (incluye DIAN, dispersión bancaria, presupuestal)
E) Todas las fases (0-8) — Sistema completo desde el inicio
X) Other (please describe after [Answer]: tag below)

[C]:

## Question 4
¿Qué proveedor de identidad se usará para la autenticación de usuarios internos (jefes de nómina, auxiliares, administradores)?

A) Autenticación propia del sistema (JWT + OAuth2 interno con registro propio de usuarios)
B) Azure Active Directory / Entra ID (SSO corporativo)
C) AWS Cognito
D) Keycloak (self-hosted)
X) Other (please describe after [Answer]: tag below)

[A]:

## Question 5
¿El sistema debe soportar múltiples idiomas o solo español colombiano?

A) Solo español colombiano
B) Español colombiano + inglés (para reportes exportables o interfaces administrativas)
X) Other (please describe after [Answer]: tag below)

[A]:

## Question 6
¿Cuál es el volumen esperado de tenants (empresas clientes) en el primer año de operación?

A) 1-5 empresas (piloto controlado)
B) 6-20 empresas (adopción temprana)
C) 21-50 empresas (escala media)
D) 50+ empresas (escala masiva desde el inicio)
X) Other (please describe after [Answer]: tag below)

[C]:

## Question 7
¿Se requiere un ambiente de staging/QA separado del de desarrollo y producción desde el inicio?

A) Solo desarrollo + producción (2 ambientes)
B) Desarrollo + staging + producción (3 ambientes)
C) Desarrollo + staging + pre-producción + producción (4 ambientes)
X) Other (please describe after [Answer]: tag below)

[A]:

## Question 8
Para el módulo M15 (Asistente IA Conversacional) y M23 (Arquitectura Multi-Agente), ¿qué proveedor de LLM se usará?

A) Claude (Anthropic) — vía API directa
B) OpenAI GPT-4o / GPT-4.1
C) AWS Bedrock (acceso a múltiples modelos incluyendo Claude)
D) Azure OpenAI Service
E) Modelo propio / self-hosted (Llama, Mistral, etc.)
X) Other (please describe after [Answer]: tag below)

[C]:

## Question 9
¿La generación de código debe incluir tests automatizados desde la primera fase, o se agregarán después?

A) TDD estricto — tests antes del código de producción en cada fase
B) Tests unitarios simultáneos con el código en cada fase
C) Tests al final de cada fase como paso de validación
D) Tests solo en las fases finales (Fase 6-7 del plan del usuario)
X) Other (please describe after [Answer]: tag below)

[A]:

## Question 10
¿Existe un sistema de nómina actual del cual se necesite migrar datos históricos para el primer cliente?

A) Sí — hay datos históricos que migrar (se usará M25 desde el inicio)
B) No — se inicia sin datos históricos (M25 se implementa después)
C) No estoy seguro — se evaluará cuando se onboardee el primer cliente
X) Other (please describe after [Answer]: tag below)

[A]:

## Question 11
¿El portal de autogestión del empleado (RF-22.8 a RF-22.10) debe incluirse en el MVP o es una funcionalidad posterior?

A) Incluir en el MVP — es crítico para la operación
B) Fase posterior — no es necesario para el primer lanzamiento
C) Solo consulta de desprendibles en el MVP, funcionalidad completa después
X) Other (please describe after [Answer]: tag below)

[A]:

## Question 12
¿Se requiere integración con un sistema contable específico desde el inicio, o la interfaz contable será genérica (archivo plano/API)?

A) Integración específica con SIIF Nación (entidades del orden nacional)
B) Integración específica con un ERP (SAP, Siesa, World Office — especificar cuál)
C) Solo exportación genérica (archivos CSV/Excel/JSON) — integración específica después
D) API REST genérica que el cliente configura a su sistema contable
X) Other (please describe after [Answer]: tag below)

[D]:

## Question 13
Para la dispersión bancaria (M26), ¿cuáles bancos son prioritarios para el primer cliente?

A) Bancolombia (formato PAB/SAP)
B) Banco de Bogotá (archivo plano TXT)
C) Davivienda
D) Formato genérico ACH Colombia para todos los bancos
X) Other (please describe after [Answer]: tag below)

[D]:
