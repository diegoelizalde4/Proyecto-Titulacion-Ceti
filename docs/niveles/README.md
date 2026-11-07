# CardioDetect: la documentación en tres niveles

Cada documento del proyecto existe en tres versiones, para que cualquiera lo pueda leer al nivel que
necesite. Estado al 6 de noviembre de 2026.

| Nivel | Para quién | Cómo está escrito |
|---|---|---|
| **1. Básico** | Cualquier persona: familiares, visitantes, alumnos de otras carreras, integrantes del equipo que no trabajaron ese tema | Sin suponer conocimientos técnicos; cada concepto con una analogía de la vida diaria; qué se hizo, por qué y qué falta |
| **2. Ingeniería** | Ingenieros, profesores y el comité de titulación | El documento técnico o formal original, con código, parámetros, tablas y cifras |
| **3. Posgrado** | Personas con maestría o doctorado en tecnología, sinodales especialistas | Formalización, alternativas, estadística, amenazas a la validez, literatura y agenda de investigación |

El nivel 3 no repite al 2: lo da por leído y lo analiza. Las cifras son las mismas en los tres niveles
(las de la evaluación sin fuga del 27 de septiembre). Las lecturas de referencia del nivel 3 están
citadas de memoria y marcadas para verificar; las referencias verificadas del proyecto están en los
documentos de nivel 2.

## Documentos formales

| # | Documento | 1. Básico | 2. Ingeniería | 3. Posgrado |
|---|---|---|---|---|
| 01 | Project Charter | `basico/01-project-charter.md` | `docs/proyecto-doc/Project Charter CardioDetect.docx` (v2.10) | `posgrado/01-project-charter.md` |
| 02 | Documento Técnico | `basico/02-documento-tecnico.md` | `docs/proyecto-doc/cardiodetect_documento.docx` | `posgrado/02-documento-tecnico.md` |
| 03 | Enmaquetado | `basico/03-enmaquetado.md` | `docs/proyecto-doc/CardioDetect_Enmaquetado.docx` | `posgrado/03-enmaquetado.md` |
| 04 | Documento de Pruebas | `basico/04-documento-de-pruebas.md` | `docs/proyecto-doc/CardioDetect_Pruebas.docx` | `posgrado/04-documento-de-pruebas.md` |
| 05 | Necesidades | `basico/05-necesidades.md` | `docs/proyecto-doc/CardioDetect_Necesidades.docx` | `posgrado/05-necesidades.md` |
| 06 | Matriz diagnóstica | `basico/06-matriz-diagnostica.md` | `docs/proyecto-doc/Matriz diagnóstica-CardioDetect.docx` | `posgrado/06-matriz-diagnostica.md` |
| 07 | Reporte de titulación | `basico/07-reporte-de-titulacion.md` | `docs/reporte-titulacion/CardioDetect_Reporte_de_Proyecto.docx` | `posgrado/07-reporte-de-titulacion.md` |

## Documentos de estudio

| # | Tema | 1. Básico | 2. Ingeniería | 3. Posgrado |
|---|---|---|---|---|
| 10 | Módulo de IA | `basico/10-modulo-de-ia.md` | `docs/ia/CardioDetect_Modulo_IA.md` | `posgrado/10-modulo-de-ia.md` |
| 11 | Arquitectura | `basico/11-arquitectura.md` | `docs/estudio/02-arquitectura.md` | `posgrado/11-arquitectura.md` |
| 12 | Despliegue y nube | `basico/12-despliegue-y-nube.md` | `docs/estudio/03-despliegue-y-nube.md` | `posgrado/12-despliegue-y-nube.md` |
| 13 | Seguridad | `basico/13-seguridad.md` | `docs/estudio/04-seguridad.md` | `posgrado/13-seguridad.md` |
| 14 | Backend, web y app | `basico/14-backend-web-y-app.md` | `docs/estudio/05-frontend-y-backend.md` | `posgrado/14-backend-web-y-app.md` |
| 15 | Datos | `basico/15-datos.md` | `docs/estudio/06-datos.md` | `posgrado/15-datos.md` |
| 16 | Visión artificial | `basico/16-vision-artificial.md` | `docs/estudio/07-vision-artificial.md` | `posgrado/16-vision-artificial.md` |
| 17 | Base de datos | `basico/17-base-de-datos.md` | `docs/estudio/08-base-de-datos.md` | `posgrado/17-base-de-datos.md` |

## Por dónde empezar

- **Para entender el proyecto completo en una tarde:** los básicos 10, 16 y 11, en ese orden.
- **Para preparar la presentación:** `docs/presentacion/` (discursos y preguntas) y el básico 07.
- **Para un sinodal doctor en IA:** posgrado 10 y 16, y después el 07.
- **Para un sinodal de ingeniería de software:** posgrado 11, 13 y 04.

## Lo que se actualizó el 6 de noviembre

- Los 15 documentos de nivel 1 y los 15 de nivel 3 son nuevos.
- Los documentos de estudio de nivel 2 recibieron al inicio una nota con su nivel y su estado al 6 de
  noviembre. El sistema no ha cambiado desde los despliegues del 24 de septiembre.
- Los básicos 04 y 05 traen una tabla con lo que cambió desde su versión formal (pruebas, integración
  continua y necesidades ya atendidas).

## PDF

Los PDF de los tres niveles se generan con `docs/estudio/build.py` (ver su README) y se copian a
`docs/pdf-gemini/` con la numeración del índice de esa carpeta.
