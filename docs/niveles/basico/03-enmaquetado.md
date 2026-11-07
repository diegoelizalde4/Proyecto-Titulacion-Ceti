# El Enmaquetado de CardioDetect, explicado para cualquier persona

> **Nivel 1 de 3: básico.** Para quien no estudió ingeniería. Explica qué es el documento de
> Enmaquetado, qué cuenta cada parte y qué se hizo para cada una, con ejemplos de la vida diaria. El
> mismo tema en los otros niveles: **nivel 2, ingeniería**, el documento formal
> `docs/proyecto-doc/CardioDetect_Enmaquetado.docx`; **nivel 3, posgrado**,
> `docs/niveles/posgrado/03-enmaquetado.md`. Estado al 6 de noviembre de 2026: el documento se regeneró
> el 5 de octubre.

## En una frase

El Enmaquetado es el segundo documento técnico que pide la guía del CETI: recorre el proceso completo de
construir CardioDetect, desde la arquitectura hasta el despliegue, con un manual de usuario, y cada
capítulo empieza explicando con palabras sencillas qué es el tema antes de entrar en detalle.

## Qué es «enmaquetado»

En diseño, una maqueta es el modelo de algo antes de construirlo. En la guía del CETI, el
«enmaquetado» es el documento que muestra cómo se armó el sistema por partes, siguiendo un índice fijo.
Es como el álbum de una obra de construcción: cimientos, estructura, instalaciones, acabados y entrega,
con fotos y explicaciones de cada etapa.

Una característica de este documento es que cada capítulo abre con una sección **«¿Qué es?»**, que
explica el concepto para quien no lo conoce. Por eso sirve como puente entre el nivel básico y el de
ingeniería.

## Las cuatro partes

### Parte I y II. Ingeniería y desarrollo

| Capítulo | Qué cuenta |
|---|---|
| Arquitectura | Las capas del sistema, el recorrido de una petición, los componentes y por qué el análisis de la foto vive en un servicio aparte |
| Tecnologías | Las herramientas por área, por qué se eligió cada una y las decisiones que conviene explicar (Node.js en lugar de Laravel, por ejemplo) |
| Base de datos | Las entidades, cómo se relacionan, el diccionario de datos, el script de creación y los pasos que siguió el equipo |
| API | Las rutas, un ejemplo de pedido y respuesta, los códigos de respuesta y el contrato con la IA |
| Backend | Cómo está organizado el servidor por dentro |
| Frontend | Los diseños de pantalla, la navegación, las pantallas de la web y de la app, los componentes, los formularios y el sistema de diseño |
| Integración | Cómo se conectan la web con el servidor y el servidor con la IA, y cómo viajan los errores entre ellos |
| Autenticación | Las rutas de acceso, cómo se guardan las contraseñas, cómo se revisa la credencial en cada pedido, los permisos por rol, la firma de recetas y el segundo factor |

### Parte III. Calidad

Esta parte se agregó para cubrir lo que pide la guía sobre calidad.

| Capítulo | Qué cuenta |
|---|---|
| Pruebas | Qué se prueba en cada nivel, un escenario de negocio de punta a punta, los resultados, las pruebas del sistema desplegado, la integración continua y lo que falta probar |
| Seguridad | Las amenazas consideradas, el acceso en dos pasos, el alta de pacientes con código, los permisos por rol, la protección de los datos, la configuración segura al arrancar, la bitácora y los controles pendientes |
| Usabilidad | Los principios aplicados, lo que pidieron los usuarios, las correcciones que salieron del uso real, la accesibilidad y lo que falta medir |

La sección de **usabilidad** cuenta algo valioso: varias correcciones salieron de ver a usuarios reales
usar el sistema. Por ejemplo, cuando un usuario subió la foto de una cara y el sistema la tomó como
electrocardiograma, se rehízo el lector de fotos para que exigiera la cuadrícula del papel.

### Parte IV. Implementación

| Capítulo | Qué cuenta |
|---|---|
| Despliegue | La arquitectura en la nube, el camino del código a producción, las versiones desplegadas, la configuración y los secretos, los problemas que hubo, cómo se distribuye la app y cuánto cuesta operar |
| Documentación | El mapa de documentos del proyecto, la documentación como contrato, el registro de cambios y cómo se generan los documentos formales con código |
| Manual de usuario | Paso a paso para el médico (primer acceso, panel, alta de un paciente, revisar un estudio, emitir una receta, expediente, citas y mensajes) y para el paciente (instalar y activar la app, enviar un electrocardiograma) |

El **manual de usuario** es la parte más práctica: con capturas reales, explica qué botón tocar en cada
paso. Es como el instructivo de un aparato: no explica cómo funciona por dentro, sino cómo usarlo.

### Cierre y anexos

El **resumen general del proceso** recorre todo el proyecto en una página, con las etapas y la evidencia
de cada una, y el estado del sistema. El **anexo A** explica el módulo de IA de la foto a la señal, la
calibración, las características, la clasificación, los resultados, si el modelo aprende cardiología o
un atajo, por qué XGBoost y sus limitaciones.

## Cómo se actualizó

| Fecha | Qué se hizo |
|---|---|
| Septiembre | Primera versión con las partes I y II |
| 21 de septiembre | Se agregaron las partes III (calidad) y IV (implementación) |
| 5 de octubre | Se regeneró con las cifras sin fuga y se agregaron el costo de operación (15.7) y otras secciones de la parte IV |

Al igual que el Documento Técnico, algunos diagramas son de septiembre y muestran tecnologías que no se
construyeron (Laravel, Kotlin, Key Vault, Entra ID). El texto describe lo construido.

## En qué se distingue de los otros documentos

| Documento | Para qué sirve |
|---|---|
| Project Charter | Planear y justificar el proyecto; registrar la evidencia de campo |
| Documento Técnico | Referencia de ingeniería detallada, por componente |
| **Enmaquetado** | **Recorrido del proceso según el índice del CETI, con «¿Qué es?» en cada capítulo y manual de usuario** |
| Documento de Pruebas | La evidencia de que el sistema funciona |
| Reporte de titulación | El proyecto contado como investigación, para titularse |

## Preguntas frecuentes

**¿Por qué tanto documento con temas parecidos?** Cada uno responde a un requisito distinto de la guía
del CETI o de una materia. Comparten temas, pero con otro propósito y otro lector.

**¿Cuál leer primero?** Para entender el sistema rápido, este: cada capítulo empieza con la explicación
sencilla.

## Para seguir

- **Nivel 2, ingeniería:** el documento formal, `docs/proyecto-doc/CardioDetect_Enmaquetado.docx`, y su
  PDF en `docs/pdf-gemini/03-Enmaquetado.pdf`.
- **Nivel 3, posgrado:** `docs/niveles/posgrado/03-enmaquetado.md`.
