# El documento de Necesidades de CardioDetect, explicado para cualquier persona

> **Nivel 1 de 3: básico.** Para quien no estudió ingeniería. Explica qué es el inventario de
> necesidades, cómo se ordenó y qué de él ya se atendió, con ejemplos de la vida diaria. El mismo tema en
> los otros niveles: **nivel 2, ingeniería**, el documento formal
> `docs/proyecto-doc/CardioDetect_Necesidades.docx`; **nivel 3, posgrado**,
> `docs/niveles/posgrado/05-necesidades.md`. Estado al 6 de noviembre de 2026: el documento se regeneró el
> 5 de octubre.

## En una frase

El documento de Necesidades es la lista de todo lo que le faltaba al proyecto para completarse,
probarse con usuarios y sostenerse: 90 necesidades, cada una con su porqué, su origen y su prioridad, de
las cuales 36 son metodológicas, es decir, de la parte de investigación.

## Qué es y en qué se distingue de los otros documentos

Antes de una mudanza, uno hace una lista: qué falta comprar, qué hay que tramitar, qué tiene que estar
listo antes de qué. Este documento es esa lista para CardioDetect. Lo pidió el asesor metodológico.

Conviene no confundirlo con otros:

| Documento | Responde |
|---|---|
| Documento Técnico | ¿Qué hace el sistema y cómo está hecho? |
| Project Charter | ¿Qué se comprometió a entregar? |
| **Necesidades** | **¿Qué falta para terminarlo, probarlo y sostenerlo?** |

## Cómo está organizada cada necesidad

Cada necesidad es una fila con cinco datos:

| Dato | Qué dice | Ejemplo |
|---|---|---|
| Identificador | Una clave con su categoría | N-M04 (metodológica número 4) |
| Necesidad | Qué hace falta | La pregunta de investigación |
| Por qué se necesita | Qué se rompe si no se atiende | Sin pregunta no hay variables que medir |
| Origen | De dónde salió: un pendiente, una solicitud de cambio, una decisión | Observación del asesor metodológico |
| Prioridad | Qué tan urgente es | Bloqueante, Importante o Posterior |

Las tres prioridades funcionan como en una sala de urgencias:

- **Bloqueante:** sin esto no se puede avanzar. Es la persona que llega sin respirar.
- **Importante:** hay que atenderlo, pero no detiene lo demás.
- **Posterior:** puede esperar a después de la entrega.

## Las nueve categorías

| Categoría | Clave | Cuántas | Ejemplos de lo que cubre |
|---|---|---|---|
| Metodológicas | N-M | 36 | Diseño de la investigación, pregunta, hipótesis, variables, muestra, validez de los instrumentos, ética, validación del software, reproducibilidad |
| Funcionales | N-F | 17 | Pantallas de recetas y firma, app instalable con la dirección real del servidor |
| Inteligencia artificial | N-IA | 4 | Ampliar las clases de diagnóstico |
| Datos y fuentes de evidencia | N-D | 6 | Electrocardiogramas reales para la validación |
| Infraestructura | N-I | 7 | Pasos de despliegue, recursos en Azure, almacenamiento, secretos |
| Seguridad | N-S | 7 | Controles pendientes |
| Económicas | N-E | 4 | Crédito de la nube |
| Conocimiento y personas | N-C | 5 | Asesoría clínica y metodológica |
| Académicas | N-A | 4 | Evidencia para la titulación |
| **Total** | | **90** | 24 bloqueantes, 53 importantes y 13 posteriores |

## Lo que dice el reparto

La lectura más importante del documento está en su cierre. Las necesidades metodológicas son el 40 % del
total y 10 de las 24 bloqueantes. El documento lo explica así: el proyecto se construyó primero como
desarrollo de software, y la parte de investigación (la pregunta, las hipótesis, cómo medir) se armó
después, a partir de la evidencia que ya existía. Corregir eso era el trabajo principal que quedaba, y
también el más barato: no exigía servidores ni dinero, sino sentarse con el asesor metodológico y tomar
decisiones de diseño.

En cambio, ninguna necesidad bloqueante correspondía al módulo de inteligencia artificial, el componente
más maduro. El documento lo resume en una idea: lo que faltaba no era que el sistema funcionara, sino que
pudiera ponerse en manos de alguien, medirse con criterio y dejar constancia de ello.

Hay una excepción que el documento destaca: ampliar las clases de diagnóstico (N-IA01). No bloquea la
entrega académica, pero recoge la única objeción clínica de fondo del trabajo de campo: que cuatro clases
no bastan para usarlo en la práctica.

## Las dos cadenas

Algunas necesidades dependen de otras, como las fichas de dominó. El documento identifica dos cadenas
que corren en paralelo y se encuentran en la ventana de pruebas con usuarios:

```mermaid
flowchart TB
  subgraph M[Cadena de investigación]
    M1[Pregunta de investigación] --> M2[Hipótesis]
    M2 --> M3[Variables que se pueden medir]
    M3 --> M4[Matriz de congruencia]
    M4 --> M5[Criterios de éxito]
  end
  subgraph T[Cadena técnica]
    T1[Pasos de despliegue] --> T2[Recursos, almacén y secretos en Azure]
    T2 --> T3[Servidor en la nube]
    T3 --> T4[App con la dirección real]
    T4 --> T5[App instalable]
  end
  M5 --> V[Protocolo, evaluadores y ECG reales]
  T5 --> V
  V --> E[Ventana de pruebas y evidencia]
```

- **La cadena técnica:** sin los pasos de despliegue no hay servidor en la nube; sin servidor, la app no
  tiene a dónde conectarse; sin app instalable no hay prueba con usuarios.
- **La cadena de investigación:** sin pregunta no hay variables; sin variables no hay criterios de
  éxito; sin criterios, la prueba con usuarios produce impresiones en lugar de resultados.

## Qué se atendió desde que se escribió

El documento se escribió cuando el sistema todavía no estaba en la nube y se regeneró el 5 de octubre.
Desde entonces se atendió buena parte de las dos cadenas:

| Necesidad | Estado al 6 de noviembre |
|---|---|
| Pasos de despliegue, recursos en Azure, almacenamiento y secretos | Atendidas: el sistema está en Azure desde el 12 de septiembre |
| Servidor en la nube y app con su dirección real | Atendidas |
| App instalable | Atendida: APK 1.4.0 del 24 de septiembre |
| Pantallas de recetas y firma | Atendida: recetas con firma en la web desde el 12 de septiembre |
| Pregunta de investigación e hipótesis | Atendidas en el Reporte de titulación y en el Charter 2.9 (H1 a H4) |
| Matriz de congruencia y criterios de éxito | Atendidas en el Charter 2.9, secciones 12.4 y 27 |
| Protocolo, evaluadores y ECG reales | En curso: validación con el aplicativo del 19 al 30 de octubre, sin resultados en el repositorio |
| Ampliar las clases de diagnóstico | Sin decisión: solicitud de cambio SC-07, pendiente de los asesores |

El documento formal no se ha regenerado con este estado; la tabla anterior es la actualización.

## Preguntas frecuentes

**¿Por qué tantas necesidades metodológicas?** Porque el proyecto avanzó primero en el software y
después tuvo que armar la parte de investigación. El documento lo reconoce como el principal pendiente
de ese momento.

**¿Las necesidades son lo mismo que los requerimientos?** No. Un requerimiento dice lo que el sistema debe
hacer («subir una foto»). Una necesidad dice lo que el proyecto necesita para terminarse («un protocolo
para probar con médicos»).

## Para seguir

- **Nivel 2, ingeniería:** el documento formal, `docs/proyecto-doc/CardioDetect_Necesidades.docx`, y su
  PDF en `docs/pdf-gemini/05-Necesidades-del-proyecto.pdf`.
- **Nivel 3, posgrado:** `docs/niveles/posgrado/05-necesidades.md`.
