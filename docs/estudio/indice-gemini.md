# CardioDetect: índice de la documentación

Documentación del proyecto de titulación CardioDetect (CETI, Ingeniería en Desarrollo de Software),
reunida el 7 de octubre de 2026 y ampliada el 6 de noviembre con la documentación en tres niveles y el material de la presentación. CardioDetect es una plataforma de apoyo al diagnóstico que clasifica
fotografías de electrocardiogramas impresos en cuatro clases (infarto agudo, latidos anormales,
historial de infarto y normal) con validación obligatoria del médico (*human-in-the-loop*). Tiene
cuatro componentes: un servicio de IA en Python (visión artificial clásica y XGBoost), un backend en
Node.js con Express y TypeScript, una plataforma web en React para el médico y el administrador, y
una app en React Native con Expo para el paciente. Los tres servicios corren en Azure Container Apps
con PostgreSQL 16 y Blob Storage.

## Cómo leer esta carpeta

Cuando dos documentos den cifras distintas, manda el de fecha más reciente. Tres avisos:

1. **Las cifras del modelo que valen son las sin fuga.** El 27 de septiembre se descubrió que el
   dataset repite archivos (927 imágenes, 490 ECG distintos; sólo 30 infartos agudos distintos) y que
   la partición del entrenamiento mezclaba copias de las imágenes de prueba. Sin esa fuga, la
   exactitud del modelo 1.2.0 es 0.903 y la sensibilidad para infarto agudo es 0.60. Las cifras
   anteriores (96.8 % de exactitud, sensibilidad de 1.0 para infarto, 0.964 del notebook) están
   infladas. El documento 10 explica todo.
2. **Los diagramas del documento técnico (02) y del enmaquetado (03) son de septiembre** y todavía
   muestran tecnologías que no se construyeron: Laravel, Kotlin, Key Vault y Entra ID. Lo construido
   es Node.js con Express, React Native con Expo, secretos en cada Container App y un segundo factor
   TOTP propio. El documento 11, sección 7, compara el diseño con lo construido.
3. **El documento 90 es histórico.** Es el notebook del 21 de septiembre con el modelo 1.1.0 y cifras
   con fuga; se conserva por su código y sus gráficas.


## Los tres niveles

Desde el 6 de noviembre cada documento existe en tres versiones. El **nivel 1 (básico)** lo explica para
cualquier persona, con analogías. El **nivel 2 (ingeniería)** es el documento original (01 a 07 y 10 a 17).
El **nivel 3 (posgrado)** lo analiza para maestría y doctorado. El documento 20 dice qué archivo
corresponde a cada nivel de cada tema.

## Documentos

| # | Documento | Qué contiene | Fecha y vigencia |
|---|---|---|---|
| 01 | Project Charter (versión 2.10) | Acta del proyecto: alcance, objetivos, requerimientos, riesgos, encuestas, entrevistas a médicos, gastos reales del proyecto (Azure por medidor), normas ISO; desde la 2.9, indicadores de impacto, alineación con el Programa Sectorial de Salud, matriz de congruencia, registro de decisiones, hitos, criterios de éxito y hoja de aprobación; desde la 2.10, las 46 acciones de la matriz diagnóstica con su estado y los criterios de aceptación | 25 de octubre de 2026 |
| 02 | Documento técnico | Descripción completa del sistema y del modelo | Regenerado el 20 de octubre (cita la NOM-024-SSA3-2012); diagramas de septiembre (aviso 2) |
| 03 | Enmaquetado | El proceso según la guía del CETI: ingeniería, desarrollo, calidad e implementación | Regenerado el 5 de octubre; diagramas de septiembre (aviso 2) |
| 04 | Documento de pruebas (versión 1.2) | Estrategia, casos, matriz de trazabilidad y resultados de las pruebas | 5 de octubre de 2026 |
| 05 | Necesidades del proyecto | 90 necesidades para completar y sostener el proyecto, 36 metodológicas | Regenerado el 5 de octubre |
| 06 | Matriz diagnóstica | Evaluación diagnóstica del proyecto en 16 elementos, con su avance por corte | Corte del 20 de octubre: los 16 elementos en 4 |
| 07 | Reporte de titulación | Reporte de proyecto según la sección 4.1 de la guía de titulación del CETI (83 páginas), con diagramas del sistema desplegado | 6 de octubre de 2026; el documento formal más reciente |
| 10 | Estudio: módulo de IA | El más detallado del modelo: lector de fotos, mediciones, 299 características, XGBoost con sus ecuaciones, evaluación sin fuga con intervalos de confianza, comparación de modelos, SHAP y preguntas de un sinodal. La sección 3 tiene las librerías, herramientas, clases y funciones de cada archivo | 27 de septiembre; sección 3 del 7 de octubre |
| 11 | Estudio: arquitectura | Componentes, comunicación, flujos, decisiones, diseño contra lo construido, atributos de calidad. La sección 11 reúne todas las tecnologías del proyecto y para qué se usó cada una | 27 de septiembre; sección 11 del 7 de octubre |
| 12 | Estudio: despliegue y nube | Recursos de Azure verificados, red, secretos, imágenes Docker, historial de despliegues, CI, APK y operación. La sección 15 lista herramientas, servicios y comandos | 27 de septiembre; actualizado el 7 de octubre |
| 13 | Estudio: seguridad | Controles, criptografía, autenticación en dos pasos, autorización, 28 brechas y plan de corrección. La sección 5 tiene las librerías y las funciones de cada control | 27 de septiembre; sección 5 del 7 de octubre |
| 14 | Estudio: backend, web y app | Los tres proyectos por dentro: 83 rutas del API, servicios, páginas, pantallas, sesión, tiempo real y pruebas. La sección 17 reúne las librerías con su versión, las clases y las funciones | 27 de septiembre; sección 17 del 7 de octubre |
| 15 | Estudio: datos | Modelo relacional, 19 tablas, ciclo de vida de un estudio, Blob Storage, datos personales y datos de la IA. La sección 16 dice con qué tecnología y qué funciones se escribe y se lee cada dato | 27 de septiembre; sección 16 del 7 de octubre |
| 16 | Estudio: visión artificial | El lector de fotos (`ai/ecg_photo.py`) etapa por etapa: cuadrícula por autocorrelación, enderezado, tinta, filas con Viterbi, pulso de calibración, formato, escalas y derivaciones. La sección 2 cataloga sus librerías, sus 4 clases y sus 41 funciones | 5 de octubre; sección 2 del 7 de octubre |
| 17 | Estudio: base de datos | PostgreSQL 16 en Azure: conexión, patrón de almacén, tablas columna por columna, índices, migraciones, consultas, transacciones, seguridad y calidad (ISO/IEC 25012). La sección 2 tiene las clases y funciones de la capa de datos | 5 de octubre; sección 2 del 7 de octubre |
| 20 | Índice de los tres niveles | Qué es cada nivel y dónde está cada documento en sus tres versiones | 6 de noviembre de 2026 |
| 21 a 27 | Nivel básico de los documentos formales | Charter, documento técnico, enmaquetado, pruebas, necesidades, matriz y reporte explicados para cualquier persona, con analogías | 6 de noviembre de 2026 |
| 30 a 37 | Nivel básico de los documentos de estudio | IA, arquitectura, nube, seguridad, backend y app, datos, visión artificial y base de datos explicados para cualquier persona | 6 de noviembre de 2026 |
| 41 a 47 | Nivel posgrado de los documentos formales | Análisis para maestría y doctorado: gobierno del proyecto, validez, diseño de pruebas, medición | 6 de noviembre de 2026 |
| 50 a 57 | Nivel posgrado de los documentos de estudio | Formalización, estadística, alternativas, amenazas a la validez y agenda de investigación | 6 de noviembre de 2026 |
| 80 | Discursos de la lona | Un minuto y cuatro minutos frente a la lona, en tres niveles | 6 de noviembre de 2026 |
| 81 | Exposición formal | Guion de 15 minutos para los tres integrantes, en tres niveles, con guion de demostración | 6 de noviembre de 2026 |
| 82 | Preguntas y respuestas | Preguntas probables por nivel y las incómodas, con respuesta corta | 6 de noviembre de 2026 |
| 90 | Histórico: notebook del modelo de IA | Memoria técnica ejecutable con código, tablas y gráficas del modelo 1.1.0 | 21 de septiembre; cifras con fuga (aviso 1) |

## Dónde están las tecnologías, librerías, clases y funciones

| Tema | Documento y sección |
|---|---|
| Todas las tecnologías del proyecto, con versión y para qué se usó cada una | 11, sección 11 |
| Librerías de Python del módulo de IA, sus clases y las funciones de cada archivo | 10, sección 3 |
| Visión artificial: funciones de OpenCV, NumPy y SciPy, y las 41 funciones del lector | 16, sección 2 |
| Backend, web y app: librerías con versión, clases y funciones | 14, sección 17 |
| Seguridad: primitivas criptográficas, librerías y funciones de cada control | 13, sección 5 |
| Base de datos: funciones de PostgreSQL y de `pg`, la interfaz `Store` y sus implementaciones | 17, sección 2 |
| Herramientas de despliegue, comandos de Azure CLI y acciones del CI | 12, sección 15 |
| Qué tecnología guarda cada dato y qué funciones lo escriben y lo leen | 15, sección 16 |

## Estado del sistema al 6 de noviembre de 2026

Sin despliegues después del 24 de septiembre; las versiones son las mismas del 7 de octubre.

| Componente | Versión desplegada en Azure |
|---|---|
| Servicio de IA | `cardio-ia:v4`, modelo 1.2.0 (entrenado el 23 de septiembre) |
| Backend | `cardio-back:v7` |
| Web | `cardio-front:v8` |
| App Android | 1.4.0 (versionCode 5), release `v1.4.0-movil` |

La integración continua (GitHub Actions) está en verde desde el 5 de octubre.

## Lo que no se incluyó

Los documentos de estudio del 21 de septiembre (antes 10 a 13) y los anexos de esa fecha (antes 20 a
25: modelo de seguridad, contexto de sesión, registro de cambios, contrato del servicio de IA, modelo
de datos y contrato OpenAPI) se quitaron porque los documentos 10 a 17 los reemplazan con el sistema
actual. Siguen en el historial del repositorio. La tesina (carpeta `tesina/`) también quedó fuera: es
un borrador de junio que describe tecnologías que después se reemplazaron.
