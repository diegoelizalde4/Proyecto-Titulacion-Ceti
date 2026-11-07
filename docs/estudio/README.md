# CardioDetect: documentos de estudio

Estado al 27 de septiembre de 2026, con dos documentos técnicos agregados el 5 de octubre y, el 7 de
octubre, una sección en cada documento con las tecnologías, librerías, clases y funciones del código y
para qué se usa cada una. Ocho documentos para entender el proyecto completo con los últimos
cambios, escritos a partir del código, del sistema desplegado en Azure y de corridas hechas ese día.
Reemplazan a los documentos de estudio del 21 de septiembre (`docs/pdf-gemini/10` a `13` y `20` a `25`),
que describen versiones anteriores.

| # | Documento | Archivo | PDF | De qué trata |
|---|---|---|---|---|
| 01 | Módulo de IA | `docs/ia/CardioDetect_Modulo_IA.md` | `pdf/01-Modulo-de-IA.pdf` | El más detallado: lector de fotos paso por paso, mediciones, características, XGBoost con sus ecuaciones y parámetros efectivos, evaluación sin fuga con intervalos de confianza, calibración, ablaciones, comparación de modelos, SHAP y preguntas probables de un sinodal. Las herramientas, clases y funciones de cada archivo están en la sección 3 |
| 02 | Arquitectura | `02-arquitectura.md` | `pdf/02-Arquitectura.pdf` | Componentes, comunicación, flujos principales, decisiones de arquitectura, diseño contra lo construido, atributos de calidad; la sección 11 reúne todas las tecnologías del proyecto y para qué se usó cada una |
| 03 | Despliegue y nube | `03-despliegue-y-nube.md` | `pdf/03-Despliegue-y-nube.pdf` | Recursos de Azure verificados, red, secretos, imágenes, historial de despliegues, cómo desplegar, CI, APK, operación; la sección 15 lista herramientas, servicios y comandos |
| 04 | Seguridad | `04-seguridad.md` | `pdf/04-Seguridad.pdf` | Controles, criptografía, autenticación en dos pasos, autorización, protección de datos, análisis del 24 y 27 de septiembre, 28 brechas y plan de corrección; la sección 5 tiene las librerías y las funciones de cada control |
| 05 | Backend, web y app | `05-frontend-y-backend.md` | `pdf/05-Frontend-y-backend.pdf` | Estructura de los tres proyectos, las 83 rutas del API, servicios, páginas, pantallas, sesión, tiempo real, pruebas; la sección 17 reúne librerías con versión, clases y funciones de los tres proyectos |
| 06 | Datos | `06-datos.md` | `pdf/06-Datos.pdf` | Modelo relacional, las 19 tablas, integridad, campos JSON, ciclo de vida de un estudio, Blob Storage, datos personales, datos de la IA, respaldos; la sección 16 dice con qué se escribe y se lee cada dato |
| 07 | Visión artificial | `07-vision-artificial.md` | `pdf/07-Vision-artificial.pdf` | El lector de fotos (`ai/ecg_photo.py`) etapa por etapa, con librerías, funciones, fragmentos de código y cifras medidas; la sección 9 explica a fondo la detección del pulso de calibración y la ganancia de la hoja (5 de octubre); la sección 2 cataloga las clases y las 41 funciones del lector |
| 08 | Base de datos | `08-base-de-datos.md` | `pdf/08-Base-de-datos.pdf` | PostgreSQL 16 en Azure: conexión, patrón de almacén, las 19 tablas columna por columna, índices, migraciones idempotentes, consultas, transacciones y concurrencia, seguridad, operación, calidad según ISO/IEC 25012 y limitaciones (5 de octubre); la sección 2 tiene las clases y funciones de la capa de datos |

## Tres niveles (6 de noviembre)

Estos documentos son el **nivel 2, ingeniería**, de una documentación en tres niveles. Cada uno trae al
inicio una nota con su nivel y su estado al 6 de noviembre. El mismo tema está explicado para cualquier
persona, con analogías, en `docs/niveles/basico/` (nivel 1) y analizado para maestría y doctorado en
`docs/niveles/posgrado/` (nivel 3). El índice completo, que incluye los documentos formales, está en
`docs/niveles/README.md`. Los discursos y las preguntas para la presentación del 18 de noviembre están en
`docs/presentacion/`.

## Estado del sistema

Al 6 de noviembre de 2026 no ha habido despliegues después del 24 de septiembre ni cambios de código del
sistema después del 27; las versiones siguen siendo éstas:

| Componente | Versión desplegada |
|---|---|
| Servicio de IA | `cardio-ia:v4`, modelo 1.2.0 (entrenado el 23 de septiembre) |
| Backend | `cardio-back:v7` |
| Web | `cardio-front:v8` |
| App Android | 1.4.0 (versionCode 5), release `v1.4.0-movil` |

Todo corre en Azure Container Apps (Mexico Central) con PostgreSQL 16 y Blob Storage. El 27 de
septiembre el backend respondía `ia_connected: true` y el gasto del mes era de 18.07 USD de un
presupuesto de 30.

## Lo más importante que salió al actualizar

1. **El dataset de entrenamiento repite archivos.** De 927 imágenes sólo 490 son distintas; los
   infartos agudos son 30 ECG repetidos ocho veces. La partición 80/20 del entrenamiento se hizo por
   imagen, así que 119 de las 186 imágenes de prueba tienen su copia exacta en entrenamiento. El 96.8 %
   de exactitud y la sensibilidad de 1.0 en infarto que se publicaron hasta el 24 de septiembre están
   infladas. Sin fuga, la exactitud es 0.90 (validación cruzada 5 × 5 con ECG únicos) y la sensibilidad
   para infarto agudo es 0.60 (IC 95 % 0.41 a 0.77). El documento 01 recalcula todo; esas son las
   cifras que hay que defender. El modelo desplegado no cambió.
2. **El CI estuvo en rojo del 24 de septiembre al 5 de octubre** por una prueba de Playwright que no
   se actualizó al rediseñar la lista de pacientes (documento 03, sección 10). No era un defecto de la
   aplicación; se corrigió el 27 en el commit `f7e3742`, que se subió el 5 de octubre. Esa corrida
   pasó los ocho trabajos.
3. **El firewall de PostgreSQL acepta conexiones de cualquier servicio de Azure** (documento 04,
   brecha 26).

## Cómo regenerar los PDF

Desde la raíz del repositorio, con Node y `web/frontend/node_modules` instalados:

```bash
ai/.venv/Scripts/python.exe docs/estudio/build.py
```

`build.py` convierte cada Markdown a HTML, dibuja los diagramas Mermaid en el navegador e imprime el
PDF con el Chromium de Playwright. Con un nombre (`build.py 04-Seguridad`) genera sólo ese.
Con `--gemini` genera todos y arma la carpeta `docs/pdf-gemini`: copia los documentos de estudio
con la numeración 10 a 17, el reporte de titulación como 07 y el índice `indice-gemini.md` como 00.
Desde el 6 de noviembre también genera los niveles y la presentación (PDF en `docs/niveles/pdf/` y
`docs/presentacion/pdf/`) y los copia como 20 a 57 y 80 a 82. Con `--niveles` genera sólo esos. En los
documentos de `docs/niveles` las fórmulas en línea pueden escribirse como `$x$`; en los demás, sólo las que
empiezan con barra invertida.
