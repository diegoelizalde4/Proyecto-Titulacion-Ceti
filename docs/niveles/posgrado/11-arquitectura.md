# La arquitectura de CardioDetect: análisis de posgrado

> **Nivel 3 de 3: posgrado.** Para lectores con formación de posgrado en ingeniería de software o
> sistemas distribuidos. Da por leído el **nivel 2**, `docs/estudio/02-arquitectura.md`, y analiza la
> arquitectura con el vocabulario de atributos de calidad, tácticas, puntos de sensibilidad y erosión
> arquitectónica. El **nivel 1** está en `docs/niveles/basico/11-arquitectura.md`. Estado al 6 de
> noviembre de 2026.

## 1. La arquitectura como conjunto de invariantes

La forma más útil de leer esta arquitectura no es por sus cajas sino por las invariantes que hace
cumplir y dónde las hace cumplir. Hay cuatro que definen el sistema:

| Invariante | Dónde se hace cumplir | Qué la rompería |
|---|---|---|
| I1. Ningún diagnóstico llega al paciente sin validación médica | Serialización del backend (`patientStudyView`): el dato no sale del servidor | Cualquier ruta nueva que serialice `predictions` hacia el rol paciente |
| I2. Un médico sólo accede a sus pacientes | Una consulta única (`canAccessPatient`) invocada por cada ruta clínica | Una ruta que la omita; no hay segunda barrera en la base (sin RLS) |
| I3. Entrenamiento y servicio usan la misma extracción | Una sola función y el lector registrado en el artefacto del modelo | Un cambio en el lector sin reentrenar |
| I4. La inferencia no es alcanzable desde fuera | Ingreso interno del entorno de Container Apps y clave de servicio | Cambiar el ingreso a externo |

I1 es la decisión arquitectónica más importante del proyecto: el paradigma humano en el ciclo se
implementa como una propiedad del **modelo de datos expuesto**, no de la interfaz. Esto la hace robusta
ante clientes modificados, que es el modelo de amenaza correcto para una app instalada en teléfonos de
terceros. I2, en cambio, se hace cumplir en un solo punto del código sin defensa en profundidad: es el
punto de sensibilidad de seguridad más claro de la arquitectura.

## 2. Estilo y descomposición

El sistema combina tres estilos:

1. **Cliente-servidor con un backend como frontera de confianza única.** Los dos clientes sólo hablan
   con el backend; el backend es el único que habla con la base, el almacenamiento y la inferencia.
2. **Un servicio de inferencia separado, sin estado.** Responde a una función pura
   $f(\text{foto}, \text{distribución opcional}) \to \text{JSON}$, lo que lo hace reemplazable,
   escalable horizontalmente y cacheable en principio.
3. **Puertos y adaptadores dentro del backend.** Las interfaces `Store` (unos 70 métodos) y
   `ObjectStorage` desacoplan el dominio de la persistencia, con dos adaptadores cada una (memoria y
   PostgreSQL; disco y Blob Storage). Es el patrón de repositorio de Fowler (2002) en su forma
   hexagonal.

La separación de la inferencia está justificada por heterogeneidad (Python frente a TypeScript), por
perfil de recursos (2 GiB frente a 1 GiB), por superficie de ataque (sin ingreso público) y por
ausencia de estado. Es una descomposición por **volatilidad y por perfil de ejecución**, no por
subdominio de negocio, y por eso no es un sistema de microservicios en sentido estricto: el resto del
dominio (pacientes, estudios, recetas, citas, mensajes) vive en un monolito modular, lo cual es la
elección adecuada para un equipo pequeño y un dominio cohesionado.

## 3. Atributos de calidad y tácticas

Se enuncian como escenarios de atributo de calidad (estímulo, respuesta y medida), en el sentido de Bass,
Clements y Kazman.

| Atributo | Escenario | Táctica aplicada | Medida actual |
|---|---|---|---|
| Rendimiento | Llega una foto en carga nominal | Inferencia en CPU con modelo de árboles; lectura determinista | 3.1 s de media; requisito menor a 5 s |
| Disponibilidad | La inferencia falla o excede 20 s | Persistir la foto antes de inferir; estado «no procesado» reintentable | Sin pérdida de datos; sin redundancia |
| Disponibilidad | Una revisión nueva no arranca | Revisiones inmutables de Container Apps; la anterior sigue sirviendo | Observado en el despliegue con la extensión faltante |
| Seguridad | Cliente modificado pide datos ajenos | Autorización por recurso en el servidor | 403; un solo punto de verificación |
| Seguridad | Cliente modificado intenta ver el prediagnóstico | Filtrado en la serialización (I1) | El dato no existe en la respuesta |
| Modificabilidad | Cambiar de almacenamiento | Puertos y adaptadores con prueba de contrato | 25 pruebas contra ambos adaptadores |
| Verificabilidad | Cambiar una regla de dominio | Pruebas en memoria sin infraestructura | 222 pruebas del backend en segundos |
| Escalabilidad | Doble de médicos concurrentes | Ninguna en el backend; la inferencia sí escala | Backend limitado a una réplica |

### 3.1 El punto de sensibilidad del estado en memoria

El backend guarda en memoria dos cosas: el contador de intentos fallidos (para el bloqueo) y las
conexiones de Server-Sent Events. Ambas atan la disponibilidad y la escalabilidad a una réplica. Es un
compromiso consciente: con una réplica, el bloqueo es exacto y la difusión de eventos es trivial; con
$n$ réplicas, el bloqueo sería por réplica (un atacante obtendría $5n$ intentos por ventana) y un evento
emitido en una réplica no llegaría a los clientes conectados a otra. La solución estándar es externalizar
ambos estados: el contador a la base (con la misma técnica de actualización condicional que ya usa el
anti-replay del TOTP) y la difusión a un canal compartido (`LISTEN/NOTIFY` de PostgreSQL o un bus).
`LISTEN/NOTIFY` tiene la ventaja de no agregar componentes y la desventaja de no persistir eventos ni
garantizar entrega.

### 3.2 Tiempo real: SSE frente a las alternativas

| Opción | A favor | En contra |
|---|---|---|
| Server-Sent Events (elegida) | Unidireccional, sobre HTTP/1.1 normal, reconexión nativa del navegador, atraviesa nginx con `X-Accel-Buffering: no` | Conexión por pestaña; estado en el proceso |
| WebSocket | Bidireccional | Complejidad de proxy y de autenticación; no hace falta bidireccionalidad |
| Sondeo | Sin estado | Latencia igual al periodo; carga proporcional a clientes por frecuencia |

La arquitectura usa SSE con sondeo de respaldo (30 s), un patrón de entrega «al menos una vez» con
acuse explícito («Enterado») para las alertas urgentes. La semántica de entrega efectiva es la de la
tabla de notificaciones, que sí persiste; SSE sólo reduce la latencia.

## 4. Contratos y deriva

El proyecto practicó diseño por contrato antes de implementar: OpenAPI para el backend y un contrato
JSON para la inferencia. Al 27 de septiembre el OpenAPI documentaba 51 operaciones y el backend tenía 83.
Hay una prueba que valida con Ajv las respuestas reales contra los esquemas del contrato, pero sólo
cubre las operaciones documentadas: la deriva por omisión no se detecta. Una función de aptitud
arquitectónica (*fitness function*) que compare la tabla de rutas de Express con las rutas del OpenAPI
convertiría la deriva en una prueba fallida.

## 5. Erosión arquitectónica

Perry y Wolf (1992) distinguen la deriva (*drift*, insensibilidad a la arquitectura prescrita) de la
erosión (*erosion*, violación de sus restricciones). Entre el diseño de junio y lo construido hay
deriva amplia y documentada:

| Diseño prescrito | Construido | Clasificación |
|---|---|---|
| Laravel, Kotlin | Node.js con TypeScript, React Native con Expo | Sustitución tecnológica con contrato preservado (ADR-006, ADR-007): deriva benigna |
| Entra External ID | TOTP propio en el backend | Sustitución con impacto en seguridad; documentada |
| Key Vault, WAF, cifrado de aplicación | No existen | Erosión: restricciones de seguridad prescritas no implementadas |
| Pipeline por capas con CNN opcional | Lector guiado por la retícula y XGBoost | Rediseño motivado por evidencia de campo |

Lo notable es que la deriva está registrada: el nivel 2 tiene una tabla de diseño contra lo construido y
el análisis de seguridad marca como brecha los documentos que prometían controles inexistentes. La
erosión silenciosa, la que nadie anota, es la que daña; ésta no lo es.

## 6. Decisiones con su alternativa y su costo

| Decisión | Alternativa | Costo asumido |
|---|---|---|
| Esquema idempotente aplicado al arrancar | Herramienta de migraciones | Sin vuelta atrás ni registro de versiones; arranque acoplado al esquema |
| Modelo versionado y copiado a la imagen | Entrenar en el build; registro de modelos | El repositorio contiene un binario de 1.5 MB; la trazabilidad depende de la etiqueta de la imagen |
| Avisos móviles por sondeo, sin Firebase | Push con FCM | Latencia de 15 minutos a horas con la app cerrada |
| Web y API en el mismo origen vía nginx | CORS entre dominios | Acopla el despliegue de la web al del backend; habilita cookies `SameSite` |
| Una réplica del backend | Autoescalado | Sin redundancia; reinicio = corte de segundos y de conexiones |
| Infraestructura por scripts | Infraestructura como código | Recreación manual en otra suscripción |

La elección de la imagen como unidad de trazabilidad del modelo merece una nota. Funciona porque el
modelo se carga durante la construcción (un modelo roto falla al construir) y porque el artefacto
registra con qué lector se entrenó. No hay un registro de modelos con linaje de datos: la pregunta «qué
datos entrenaron el modelo de `cardio-ia:v4`» se responde con el historial de git, no con metadatos del
artefacto.

## 7. La ley de Conway con un solo desarrollador

La documentación reparte los componentes entre tres personas, pero el historial muestra un solo autor
(riesgo R-14 del Charter). La ley de Conway predice que la estructura de un sistema refleja la de la
organización que lo produce. Aquí la estructura de tres componentes con contratos no surgió de la
comunicación entre equipos sino de una decisión de diseño de una persona. La consecuencia práctica es
favorable para la coherencia (una sola visión de los contratos) y desfavorable para la verificación
independiente: no hubo revisión de código por pares, y las fronteras entre componentes nunca se
pusieron a prueba por dos equipos que las interpretaran distinto.

## 8. Escenarios de evolución

Un análisis tipo ATAM se hace con escenarios de cambio. Estos cinco ponen a prueba la arquitectura:

| Escenario | Impacto | Puntos de la arquitectura que se tocan |
|---|---|---|
| Diez hospitales con sus médicos y pacientes | Alto | Multitenencia en el modelo de datos, autorización por organización, réplicas del backend (sección 3.1) |
| Interoperar con el expediente de un hospital | Alto | Un adaptador HL7 FHIR para pacientes, observaciones y diagnósticos; identidad federada |
| Entrada de señal digital del electrocardiógrafo | Bajo | Una ruta nueva en la inferencia que omita $g$ y entre por $\phi$; el contrato JSON se conserva |
| Reemplazar XGBoost por una red | Bajo en arquitectura | Sólo cambia la imagen de la inferencia; el contrato se conserva si se mantienen los campos |
| Registro sanitario como software de dispositivo médico | Muy alto, transversal | Proceso de ciclo de vida (IEC 62304), gestión de riesgos (ISO 14971), trazabilidad requisito-prueba, control de cambios del modelo |

Los dos escenarios de bajo impacto confirman que la descomposición por volatilidad funcionó: lo que más
probablemente cambie, el modelo, está aislado detrás de un contrato estable.

## 9. Preguntas de un comité de posgrado

**¿Por qué no un servicio por subdominio?** Porque el dominio clínico es cohesionado (un estudio, su
validación, su receta y sus mensajes se leen juntos) y el equipo es pequeño. Partirlo habría cambiado
transacciones locales por consistencia eventual sin beneficio.

**¿Dónde está el punto único de falla?** En tres lugares: la réplica única del backend, el servidor
PostgreSQL sin alta disponibilidad y la función de autorización única sin segunda barrera.

**¿Cómo se sabe que la arquitectura documentada es la real?** Por verificación contra el sistema
desplegado (consultas de sólo lectura a Azure del 27 de septiembre) y por la tabla de diseño contra lo
construido. No hay una reconstrucción automática de la arquitectura desde el código.

## Lecturas de referencia

Citadas de memoria; conviene verificarlas antes de usarlas en un documento formal.

- Bass, L., Clements, P., y Kazman, R. *Software architecture in practice*. Addison-Wesley.
- Conway, M. E. (1968). How do committees invent? *Datamation*.
- Fowler, M. (2002). *Patterns of enterprise application architecture*. Addison-Wesley.
- Ford, N., Parsons, R., y Kua, P. (2017). *Building evolutionary architectures*. O'Reilly.
- Perry, D. E., y Wolf, A. L. (1992). Foundations for the study of software architecture. *ACM SIGSOFT
  Software Engineering Notes*.
