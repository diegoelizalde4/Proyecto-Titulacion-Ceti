# El backend, la web y la app de CardioDetect: análisis de posgrado

> **Nivel 3 de 3: posgrado.** Para lectores con formación de posgrado en ingeniería de software o
> interacción humano-computadora. Da por leído el **nivel 2**, `docs/estudio/05-frontend-y-backend.md`
> (83 rutas, servicios, páginas, pantallas, sesión, tiempo real y pruebas), y analiza el modelo de
> dominio, el diseño de la API, la interfaz como mecanismo de supervisión humana y la estrategia de
> verificación. El **nivel 1** está en `docs/niveles/basico/14-backend-web-y-app.md`. Estado al 6 de
> noviembre de 2026.

## 1. Modelo de dominio

El dominio tiene tres agregados naturales, cada uno con sus invariantes:

| Agregado | Raíz | Invariantes |
|---|---|---|
| Paciente | `patients` | Un titular; un número de expediente único; acceso por relación (`patient_doctors`); una cuenta de la app como máximo |
| Estudio | `studies` | Una predicción y una validación como máximo; la clase final la decide el médico; un estudio validado no se borra |
| Receta | `prescriptions` | Una receta firmada no se edita; sólo la firma quien la creó; no hay receta sin partidas |

El backend no implementa agregados como objetos con comportamiento: el dominio vive en funciones de
servicio y en restricciones de la base. Es un modelo de transacciones por guion (*transaction script*,
Fowler) con invariantes repartidas entre código y esquema. Para el tamaño del dominio es adecuado; el
costo es que las invariantes no tienen un lugar único y una de ellas, la validación definitiva, no se
cumple (brecha 28).

## 2. Diseño de la API

### 2.1 Semántica de los códigos

La API usa los códigos HTTP con una semántica consistente: 401 para identidad ausente o inválida, 403
para identidad válida sin permiso (incluida la falta de relación con el paciente), 409 para conflictos de
estado (estudio validado, hueco ocupado, cuenta activada), 422 para validación de entrada con errores
por campo, 429 para bloqueo y 503 o 504 para la dependencia de inferencia. El cuerpo de error es uniforme
(`message` más `errors` por campo), cercano al espíritu del RFC 7807 sin adoptarlo.

Una decisión de diseño discutible es responder 403 a un paciente ajeno en lugar de 404: confirma la
existencia del recurso a quien no tiene acceso. Con identificadores UUID la enumeración es impracticable,
así que el riesgo es bajo, pero la práctica conservadora es 404.

### 2.2 Validación de entrada

Los cuerpos se validan con zod en la frontera, antes del dominio. Los esquemas no se comparten con los
clientes: la web y la app tienen sus propias validaciones, y el contrato OpenAPI es una tercera fuente.
Tres fuentes de verdad para la forma de los datos es una fuente de deriva. Generar el OpenAPI desde los
esquemas de zod, o los tipos del cliente desde el OpenAPI, la eliminaría.

### 2.3 Verificación del contrato

Ajv valida respuestas reales contra el OpenAPI. Es una verificación del proveedor contra su propia
especificación. No hay contratos dirigidos por el consumidor (como Pact), que capturarían lo que la web y
la app esperan de verdad; la deriva entre 51 operaciones documentadas y 83 implementadas pasa sin
detección por la misma razón.

## 3. La interfaz como mecanismo de supervisión humana

El requisito de que el médico decida no se cumple sólo con un botón de validar. Un diseño de supervisión
efectiva tiene que dar al humano la información para discrepar y evitar que acepte por inercia. La
página del estudio aplica cuatro principios, algunos explícitos en las guías de interacción humano-IA
(Amershi et al., 2019):

| Principio | Implementación | Riesgo que mitiga |
|---|---|---|
| Mostrar la evidencia, no sólo la conclusión | Cinco vistas: hallazgos, original, retícula ubicada, señal y derivaciones | Aceptar una etiqueta sin ver cómo se obtuvo |
| Mostrar la incertidumbre | Probabilidad de las cuatro clases y margen de error de cada medición | Leer una propuesta como un hecho |
| Permitir corregir la entrada, no sólo la salida | Ajuste de la retícula sobre la foto y reanálisis | Validar un resultado basado en una lectura errónea |
| Separar la propuesta del destinatario final | El paciente no recibe la propuesta | Que el paciente actúe sobre un diagnóstico no revisado |

Lo que el diseño no hace es forzar la deliberación. No hay una pausa mínima, ni una pregunta de
verificación, ni un modo de lectura ciega (el médico lee antes de ver la propuesta). Esos mecanismos
existen en la literatura de sesgo de automatización y tienen costo en tiempo, que es justo lo que el
sistema quiere ahorrar. La tensión entre eficiencia y supervisión es el problema de diseño central de
cualquier herramienta de apoyo a la decisión clínica, y no se resuelve sin medir con usuarios.

### 3.1 La cola de riesgo como regla transparente

La cola se ordena por una regla explícita (MI ≥ 0.60, FC ≥ 130 o ≤ 40, QTc ≥ 500 ms como riesgo alto) y
no por un modelo aprendido. La transparencia tiene un costo: la regla hereda la sensibilidad del
clasificador para MI, así que un infarto mal clasificado queda en riesgo bajo o medio. La métrica que
debería gobernar la regla es la sensibilidad de la cola para infartos confirmados (indicador I-3 del
Charter, meta 0.95), que hoy no está medida.

### 3.2 Alertas y fatiga

La alerta urgente de la web es deliberadamente intrusiva: cubre la pantalla, suena, no se cierra con
Escape y exige abrir el estudio o acusar recibo. Es una función de forzamiento adecuada para un evento
raro y grave. La literatura de seguridad del paciente documenta la fatiga por alarmas cuando la tasa de
alertas falsas es alta (Sendelbach y Funk, 2013). Con el VPP de infarto estimado en el nivel 3 del módulo
de IA (0.90 a la prevalencia del conjunto, 0.59 al 1 %), la tasa de alertas falsas dependerá del
escenario de uso; en atención primaria podría ser suficiente para producir fatiga.

## 4. La app: restricciones de plataforma

### 4.1 Avisos sin servicio de mensajería

Sin Firebase, los avisos con la app cerrada dependen de una tarea de WorkManager con periodo mínimo de 15
minutos, sujeta a los modos de ahorro de energía de Android. La latencia no es una constante sino una
distribución con cola larga (de 15 minutos a horas). Para la alerta grave, que el paciente recibe al subir
el estudio, la latencia es irrelevante porque la app está abierta; para la validación del médico, que
llega horas después, es aceptable. La decisión es coherente con el caso de uso, no con un caso de
emergencia.

### 4.2 Sesión y confianza en el dispositivo

El token de renovación se guarda en SecureStore (Keystore de Android) y el de acceso sólo en memoria. La
tarea en segundo plano pide un token de acceso pero no guarda la renovación nueva, para que una tarea
automática no extienda la sesión indefinidamente: es una solución local al problema de renovación sin fin
(brecha 2), que no resuelve el problema del lado del servidor. El token de dispositivo de confianza no
caduca (brecha 21).

### 4.3 Subida de archivos

El cambio de `fetch` a `XMLHttpRequest` para multipart, forzado por una incompatibilidad de Expo SDK 57,
es un ejemplo de dependencia del marco que no se ve en las pruebas unitarias con dobles de red. Sólo una
prueba en dispositivo lo detectó.

## 5. La homografía en la web

El ajuste manual de la retícula resuelve una homografía $H \in \mathbb{R}^{3\times3}$ con 8 grados de
libertad a partir de cuatro correspondencias, por el método lineal directo, con eliminación gaussiana.
Con exactamente cuatro puntos la solución es exacta, pero el sistema puede estar mal condicionado si las
coordenadas están en píxeles grandes; la normalización de Hartley (trasladar al centroide y escalar a
distancia media $\sqrt2$) mejora el condicionamiento y es la práctica estándar (Hartley y Zisserman,
2004). Con cuatro puntos marcados a mano, el error dominante es el del marcado, no el numérico.

## 6. Estrategia de verificación

| Capa | Pruebas | Lo que verifica | Lo que no |
|---|---|---|---|
| Backend | 222 Vitest con Supertest, en memoria | Reglas de dominio, autorización, códigos | Concurrencia real |
| Persistencia | 25 de contrato contra PostgreSQL 16 | Equivalencia de adaptadores | Anomalías de concurrencia |
| Comportamiento | 3 escenarios BDD | El flujo humano en el ciclo en lenguaje de dominio | Variantes del flujo |
| Red | Colección de Postman con Newman | La API por HTTP, incluidos rechazos | Carga |
| Web | 69 de componentes y 2 de punta a punta | Pantallas y el flujo principal | Accesibilidad, regresión visual |
| App | 71 de Jest | Cliente, sesión, pantallas | Comportamiento en dispositivo |

Los umbrales de cobertura del CI (45 % en la web, 20 % en la app) son bajos y la cobertura de líneas no
mide la calidad de las aserciones. Una prueba de mutación sobre los servicios de autorización y de riesgo
daría una medida más honesta de la capacidad de las pruebas de detectar defectos donde más importa.

## 7. Agenda

| Trabajo | Método |
|---|---|
| Medir la supervisión humana | Estudio con médicos: tasa de aceptación de propuestas erróneas, con y sin evidencia intermedia |
| Usabilidad | Pruebas con usuarios con protocolo de pensamiento en voz alta y cuestionario SUS |
| Accesibilidad | Auditoría WCAG 2.1 nivel AA de la web |
| Una sola fuente de esquemas | OpenAPI generado desde zod; clientes tipados generados |
| Contratos de consumidor | Pact entre la web, la app y el backend |
| Prueba de mutación | Sobre autorización, riesgo y validación |

## 8. Preguntas de un comité de posgrado

**¿Por qué el paciente no ve la propuesta si el médico tarda?** Porque una propuesta no revisada es un
riesgo de información: puede alarmar sin fundamento o tranquilizar falsamente. El sistema sustituye la
propuesta por una alerta sin diagnóstico cuando el riesgo es alto, que es la información accionable.

**¿Qué pasa si el médico nunca valida?** El estudio queda en la cola indefinidamente. No hay escalamiento
por tiempo; el indicador I-4 (horas hasta la validación por nivel de riesgo) es el que lo mediría.

**¿La regla de riesgo es clínicamente válida?** Sus umbrales son razonables (taquicardia y bradicardia
extremas, QTc prolongado), pero la regla no se validó contra desenlaces. Es una regla de priorización, no
un instrumento diagnóstico.

## Lecturas de referencia

Citadas de memoria; conviene verificarlas antes de usarlas en un documento formal.

- Amershi, S., et al. (2019). Guidelines for human-AI interaction. *Proceedings of CHI*.
- Fowler, M. (2002). *Patterns of enterprise application architecture*. Addison-Wesley.
- Hartley, R., y Zisserman, A. (2004). *Multiple view geometry in computer vision*. Cambridge University
  Press.
- Nottingham, M., y Wilde, E. (2016). *Problem details for HTTP APIs* (RFC 7807).
- Sendelbach, S., y Funk, M. (2013). Alarm fatigue: A patient safety concern. *AACN Advanced Critical
  Care*.
