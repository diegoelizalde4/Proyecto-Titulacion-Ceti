# El Documento Técnico de CardioDetect: análisis de posgrado

> **Nivel 3 de 3: posgrado.** Para lectores con formación de posgrado en ingeniería de software o
> documentación técnica. Da por leído el **nivel 2**, el documento formal (unas 107 páginas, 14 capítulos,
> regenerado el 20 de octubre), y lo analiza como descripción de arquitectura: vistas, decisiones, deriva
> entre documento y sistema, y la documentación generada por código. El **nivel 1** está en
> `docs/niveles/basico/02-documento-tecnico.md`. Estado al 6 de noviembre de 2026.

## 1. El documento como descripción de arquitectura

ISO/IEC/IEEE 42010 define una descripción de arquitectura por sus interesados, sus preocupaciones, los
puntos de vista que las atienden y las vistas que los aplican. Leído con esa norma, el Documento Técnico
cubre bien las preocupaciones de desarrollo y despliegue y menos bien las de operación y evolución:

| Vista (4+1 de Kruchten, 1995) | Capítulos | Cobertura |
|---|---|---|
| Lógica | 3 (capas), 5 (datos), 6 (API) | Completa |
| De desarrollo | 2 (ingeniería, ramificación), 4 (tecnologías) | Completa |
| De procesos | 3.4 (flujo extremo a extremo), 10 (integración) | Parcial: concurrencia y tiempo real poco tratados |
| Física | 3.11 a 3.15 (contenedores, Azure, entornos) | Completa para el despliegue; sin modelo de fallas |
| Escenarios | 1.8 (flujo HITL en el diseño), 12 (CRUD) | Presente como casos, no como escenarios de atributo de calidad |

Lo que una descripción de nivel de posgrado agregaría es la trazabilidad explícita entre preocupaciones
y vistas: qué decisión responde a qué atributo de calidad y con qué táctica. El nivel 3 de arquitectura
de esta carpeta hace ese ejercicio.

## 2. Decisiones registradas

El documento incluye registros de decisiones de arquitectura (ADR) en el formato de Nygard (contexto,
decisión, consecuencias). Su valor está en la sección de consecuencias, que obliga a escribir lo que se
pierde. Dos ADR son especialmente defendibles porque documentan una desviación del diseño original con
su causa: el backend en Node.js en lugar de Laravel (ADR-006) y la app en React Native con Expo en lugar
de Kotlin (ADR-007), ambas forzadas por el entorno de desarrollo y ambas preservando el contrato.

## 3. Deriva entre el documento y el sistema

El documento tiene un problema conocido: varios diagramas de septiembre muestran tecnologías que no se
construyeron (Laravel, Kotlin, Key Vault, Entra ID), mientras que el texto describe lo construido. Es un
caso de deriva entre artefactos del mismo documento, y tiene una causa estructural: el texto se genera
por código y se regenera, pero los diagramas son imágenes hechas aparte que no se regeneraron.

La lección general de la documentación como código es que sólo se mantiene sincronizado lo que se genera
desde una fuente única. Los diagramas como texto (Mermaid o PlantUML) generados en el mismo proceso que
el documento, o derivados del propio sistema (por ejemplo, el diagrama entidad-relación desde el esquema
SQL), eliminarían la deriva. Los documentos de estudio de esta carpeta usan Mermaid por esa razón.

## 4. La documentación generada por código

El documento se genera con `build_docx.py` (python-docx), no se edita a mano. Las ventajas son las de
cualquier artefacto construido: reproducibilidad, revisión en el control de versiones, cifras que salen
de una sola fuente y regeneración rápida cuando cambia un dato (como las cifras sin fuga). El costo es
que la edición la hace quien mantiene el generador, y que el formato visual queda limitado por la
librería. Para un documento de 107 páginas con 58 tablas, la ventaja domina.

## 5. La calidad de la escritura como requisito

El documento se reescribió completo el 7 de septiembre porque se leía como un texto genérico. La
reescritura se midió: la longitud media de las frases bajó de 31.5 a 24.3 palabras, el percentil 90 de 56
a 39, las viñetas de 180 a 28 y las subsecciones sin prosa de 25 a 0. Tratar la legibilidad como un
requisito medible, con métricas antes y después, es poco común en documentación técnica y es una buena
práctica: hace verificable lo que de otro modo sería una opinión.

## 6. Limitaciones

- **Dos menciones a la norma de 2010** se corrigieron hasta la regeneración del 20 de octubre; antes
  convivían la NOM-024-SSA3-2010 y la 2012. La norma vigente es la de 2012.
- **Sin escenarios de atributo de calidad** con estímulo, respuesta y medida.
- **Sin modelo de fallas** de la vista física (qué falla, cómo se detecta, cómo se recupera).
- **Diagramas sin regenerar**, como se explicó.

## 7. Preguntas de un comité de posgrado

**¿Qué vista falta?** La de procesos con concurrencia: el tiempo real, el estado en memoria y la réplica
única son las decisiones con más consecuencias y las menos tratadas.

**¿Cómo se garantiza que el documento describe el sistema real?** Para el texto, por la regeneración; para
los diagramas, no se garantiza. La comparación de diseño contra lo construido del nivel 2 de arquitectura
es la verificación disponible.

## Lecturas de referencia

Citadas de memoria; conviene verificarlas antes de usarlas en un documento formal.

- ISO/IEC/IEEE 42010:2011. *Systems and software engineering: Architecture description*.
- Kruchten, P. (1995). The 4+1 view model of architecture. *IEEE Software*.
- Nygard, M. (2011). *Documenting architecture decisions*.
