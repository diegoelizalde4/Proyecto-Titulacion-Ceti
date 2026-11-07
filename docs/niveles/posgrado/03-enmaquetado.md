# El Enmaquetado de CardioDetect: análisis de posgrado

> **Nivel 3 de 3: posgrado.** Para lectores con formación de posgrado en ingeniería de software,
> interacción humano-computadora o calidad de software. Da por leído el **nivel 2**, el documento formal
> (regenerado el 5 de octubre, con las partes III de calidad y IV de implementación), y lo analiza como
> modelo de calidad, como evidencia de usabilidad y como pieza de comunicación técnica. El **nivel 1**
> está en `docs/niveles/basico/03-enmaquetado.md`. Estado al 6 de noviembre de 2026.

## 1. La estructura «¿Qué es?» como decisión de comunicación

Cada capítulo abre con una sección que define el concepto antes de describir cómo se aplicó. Es una
estructura de andamiaje: el lector que no conoce el tema obtiene el marco, y el que lo conoce puede
saltarlo. Para un documento que leen evaluadores de perfiles distintos, la decisión es acertada. Su costo
es la extensión y la repetición con el Documento Técnico, con el que comparte casi todos los temas.

## 2. La parte de calidad frente a un modelo de calidad

ISO/IEC 25010:2023 define características de calidad del producto. Leída con ese modelo, la parte III
cubre tres de forma explícita:

| Característica (25010) | Capítulo | Evidencia | Lo que falta |
|---|---|---|---|
| Idoneidad funcional | Pruebas | Pruebas por nivel, escenario de negocio, sistema desplegado | Aceptación con usuarios |
| Seguridad | Seguridad | Amenazas, controles, configuración segura, bitácora, pendientes | Verificación independiente |
| Capacidad de interacción (usabilidad) | Usabilidad | Principios, pedidos de usuarios, correcciones por uso, accesibilidad | Medición con usuarios |
| Eficiencia de desempeño | — (en Pruebas, como rendimiento) | Tiempo por foto | Carga concurrente |
| Fiabilidad | — | Revisiones de Container Apps, «no procesado» | Disponibilidad medida |
| Mantenibilidad | — (implícita en documentación) | Pruebas automatizadas, generadores | Métricas de código |
| Portabilidad y compatibilidad | — (en Despliegue) | Docker Compose local | — |

El documento cubre lo que la guía del CETI pide para la parte de calidad. Un análisis completo con el
modelo de la norma daría una sección por característica, con una métrica y su valor.

## 3. La usabilidad: evidencia de campo sin medición

El capítulo de usabilidad tiene una virtud metodológica: documenta **correcciones que salieron del uso
real**, como el rediseño del lector después de que una cara se aceptara como electrocardiograma. Eso es
evidencia de diseño iterativo con retroalimentación de usuarios. Lo que no tiene es medición:

- **Evaluación heurística** (Nielsen) por evaluadores independientes, barata y rápida.
- **Pruebas con usuarios** con tareas, tasa de éxito, tiempo y errores, y un cuestionario estandarizado
  como el SUS (Brooke, 1996), que da una puntuación comparable con otros sistemas.
- **Auditoría de accesibilidad** contra WCAG 2.1 nivel AA.

El propio capítulo tiene una sección «Lo que falta medir», lo que convierte la ausencia en un pendiente
declarado y no en una omisión.

## 4. El manual de usuario como especificación implícita

El manual describe el uso paso a paso para el médico y el paciente, con capturas reales. Desde la
ingeniería de requisitos, un manual escrito sobre el sistema construido es una especificación implícita
del comportamiento observable: si una captura y el sistema discrepan, uno de los dos está mal. Mantenerlo
sincronizado exige regenerar las capturas con cada versión de la interfaz; las pruebas de punta a punta
con Playwright ya recorren parte de esos flujos y podrían producir las capturas como efecto secundario.

## 5. La parte de implementación

El capítulo de despliegue documenta problemas reales (el 426 de nginx, la extensión de PostgreSQL, el
salto de línea de un secreto) con causa y solución. Un registro de incidentes con esa estructura es la
base de una revisión posterior sin culpables, la práctica de los equipos de confiabilidad. El costo de
operación (sección 15.7) con gasto medido es la evidencia económica más sólida del proyecto.

## 6. Limitaciones

- Diagramas de septiembre con tecnologías no construidas (como en el Documento Técnico).
- Solapamiento amplio con el Documento Técnico, con riesgo de que las dos versiones de un mismo tema
  diverjan.
- Ninguna característica de calidad tiene una métrica con valor objetivo.

## 7. Preguntas de un comité de posgrado

**¿Cómo saben que el sistema es usable?** Por correcciones derivadas del uso y por los pedidos de los
usuarios en las encuestas; no por una medición estandarizada, que está pendiente.

**¿Por qué dos documentos técnicos con temas parecidos?** Porque responden a dos requisitos distintos de
la guía. Conviene que uno sea la fuente y el otro la cite, para que no diverjan.

## Lecturas de referencia

Citadas de memoria; conviene verificarlas antes de usarlas en un documento formal.

- Brooke, J. (1996). SUS: A «quick and dirty» usability scale. En *Usability evaluation in industry*.
  Taylor & Francis.
- ISO/IEC 25010:2023. *Systems and software engineering: Systems and software quality requirements and
  evaluation (SQuaRE): Product quality model*.
- Nielsen, J. (1994). Heuristic evaluation. En J. Nielsen y R. L. Mack (Eds.), *Usability inspection
  methods*. Wiley.
- W3C. (2018). *Web content accessibility guidelines (WCAG) 2.1*.
