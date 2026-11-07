# El Reporte de titulación de CardioDetect, explicado para cualquier persona

> **Nivel 1 de 3: básico.** Para quien no estudió ingeniería. Explica qué es el reporte con el que el
> equipo se titula, qué cuenta cada capítulo y qué concluye, con ejemplos de la vida diaria. El mismo tema
> en los otros niveles: **nivel 2, ingeniería**, el documento formal
> `docs/reporte-titulacion/CardioDetect_Reporte_de_Proyecto.docx` (83 páginas, 6 de octubre);
> **nivel 3, posgrado**, `docs/niveles/posgrado/07-reporte-de-titulacion.md`. Estado al 6 de noviembre de
> 2026: según el Charter, la memoria con los resultados de la validación se entrega a los asesores el 13
> de noviembre.

## En una frase

El Reporte de titulación cuenta CardioDetect como un trabajo de investigación aplicada: qué problema se
observó, qué se propuso, cómo se construyó, qué resultados dio frente a las hipótesis y qué falta, en el
formato de la guía de titulación del CETI.

## Qué es

Para titularse, el CETI ofrece varias modalidades. El equipo eligió la de **reporte de proyecto o
prototipo de aplicación del conocimiento**, y la guía de titulación (sección 4.1) dice qué capítulos debe
tener. Es el documento que leen los sinodales, los profesores que evalúan la titulación.

Si los otros documentos son los planos y la bitácora de la obra, el reporte es la memoria final que el
arquitecto presenta: qué se pidió, qué se construyó, cómo quedó y qué aprendió.

## Las partes

### Preliminares

La portada, un **resumen** en español y otro en inglés (*abstract*) con las cifras principales, y los
índices. El resumen dice en una página todo el proyecto: el problema (las enfermedades del corazón son la
primera causa de muerte en México), la propuesta, la arquitectura, los resultados sin fuga (exactitud de
0.903 y sensibilidad para infarto de 0.60) y la limitación principal.

### Introducción y justificación

Por qué el tema importa y por qué este proyecto en particular.

### Capítulo I. El problema

| Sección | Qué dice |
|---|---|
| 1.1 Planteamiento | El problema tiene tres dimensiones: la lectura del ECG depende de la experiencia del médico, muchos equipos sólo imprimen y el paciente no tiene un canal digital para sus estudios. Lo sostienen la encuesta a 26 médicos (la mitad dijo que leer un ECG de rutina le quita tiempo con el paciente) y la literatura (54 % de precisión mediana en médicos). Cierra con la pregunta que guió el desarrollo |
| 1.2 Objetivos | Un objetivo general y siete específicos, uno por componente, cada uno con su forma de comprobarse |
| 1.3 Hipótesis | Cuatro hipótesis, H1 a H4, cada una con un número que la confirma o la refuta |
| 1.4 Viabilidad | Oportunidad, mercado, costos, presupuesto, límites y hoja de ruta |

Una frase del planteamiento muestra el tono del reporte: al empezar, el equipo supuso que el problema
principal era la demora; las entrevistas mostraron que también pesa el error de interpretación, y se
conservaron las dos propuestas de valor.

### Capítulo II. Marco teórico

La base de conocimiento para entender el proyecto: el estado del arte (qué existe), cómo funciona el
electrocardiograma de 12 derivaciones, por qué el papel milimétrico sirve de regla, cómo se corrige el QT
por la frecuencia, el procesamiento de imágenes y señales, el aprendizaje con árboles potenciados
(XGBoost), cómo se explican las predicciones y por qué hace falta validación humana, el marco normativo
mexicano y las normas de calidad. Las citas siguen el formato APA y se verificaron.

### Capítulo III. Diseño y desarrollo

Cómo se hizo, en orden:

1. **Observar el fenómeno:** lo que dijeron los médicos, el conjunto de datos y las fotos reales.
2. **Describir el prototipo.**
3. **Diseñar y experimentar cada etapa:** la estrategia de investigación, los contratos antes de
   programar, la lectura de la foto, las mediciones, el modelo, la API y la seguridad, el panel web, la
   app, el despliegue, la gestión de riesgos y los métodos de análisis con sus limitaciones.
4. **Probar el prototipo.**

### Capítulo IV. Resultados

Es el capítulo central. Presenta los resultados en el orden de los objetivos y después los contrasta con
las hipótesis.

**El modelo.** El reporte muestra dos evaluaciones, lado a lado: la original, con copias de las imágenes
de prueba en el entrenamiento (0.97 de exactitud), y la buena, con cada electrocardiograma una sola vez
(0.903). Dice con claridad cuál vale y por qué.

**El lector con fotos reales.** De 20 fotos, rechazó las 2 que no eran electrocardiogramas y leyó 14 de
18 hojas. También cuenta cómo mejoró el lector entre versiones con las mismas fotos.

**Las mediciones.** Comparó lo que midió el sistema con lo que imprimió el electrocardiógrafo: la
frecuencia se acercó (unos 3 latidos por minuto) y el QRS también (unos 10 ms); el QT salió más corto.

**Contra los objetivos:**

| Objetivo | Resultado | ¿Cumplido? |
|---|---|---|
| Lector que rechace lo que no es ECG | 14 de 18 hojas leídas; 2 de 2 rechazadas | Sí |
| Clasificador con exactitud de 0.85 y sensibilidad de infarto de 0.95 | 0.903 y 0.60 | Parcial |
| Mediciones comparables con las impresas | Frecuencia y QRS sí; QT no | Parcial |
| API con seguridad | Segundo factor, roles, bitácora | Sí |
| Panel web del médico | Cola de riesgo, estudio, validación, expediente, citas, recetas, mensajes | Sí |
| App del paciente | APK 1.4.0 para Android 7 o superior | Sí |
| Despliegue con respuesta menor a 5 segundos | En Azure; de 2.1 a 4.6 s por foto | Sí |

**Contra las hipótesis:** H1 se cumplió en parte, H2 se cumplió, H3 se cumplió y H4 se cumplió para la
frecuencia y el QRS pero no para el QT.

**Los problemas de método.** El reporte dedica una sección a cinco problemas que cambiaron el rumbo y lo
que se aprendió de cada uno: el desfase entre entrenamiento y servicio, que el conjunto de datos no se
parecía a las fotos reales, que la revisión automática nunca se había ejecutado, una pregunta de encuesta
mal publicada y los archivos repetidos. Su lección final: partir siempre los datos por paciente o por
archivo, nunca por imagen.

**Las conclusiones** dicen que el proyecto cumplió su objetivo general en el nivel de prototipo, que el
pendiente principal del modelo es la sensibilidad para infarto, que el aprendizaje más importante fue de
método (probar pronto con datos de campo y preferir el rechazo a la lectura equivocada) y qué falta para
salir del ámbito académico.

### Referencias, glosario y anexos

Las referencias en APA, un glosario de términos y seis anexos: la respuesta del servicio de IA, los
motivos de rechazo de una foto, el resultado foto por foto, pantallas complementarias, el instrumento y
los resultados de la encuesta A, y el mapa del repositorio y los documentos.

## Lo que todavía puede cambiar

El reporte es del 6 de octubre. El Charter fija el 13 de noviembre para entregar a los asesores la memoria
con los resultados de la validación con el aplicativo (del 19 al 30 de octubre). Al 6 de noviembre, esos
resultados no están en el repositorio. Cuando existan, el lugar natural para agregarlos es el capítulo IV,
en una sección sobre la puesta en marcha con usuarios.

## Cómo se relaciona con la presentación

La lona y los discursos del 18 de noviembre resumen este reporte: los mismos objetivos, las mismas
hipótesis, las mismas cifras sin fuga y las mismas limitaciones. Si un sinodal pregunta por un detalle,
casi siempre la respuesta está en el capítulo IV.

## Preguntas frecuentes

**¿Por qué el reporte muestra la cifra «mala» junto a la «buena»?** Porque ocultar la evaluación con
fuga sería peor: alguien podría encontrar el 96.8 % en un documento viejo. Mostrar las dos y explicar la
diferencia demuestra que el equipo entiende su propio resultado.

**¿Quién lo escribió?** Lo firman los tres integrantes del equipo. Se genera con un programa propio,
igual que los otros documentos formales.

## Para seguir

- **Nivel 2, ingeniería:** el documento formal, `docs/reporte-titulacion/CardioDetect_Reporte_de_Proyecto.docx`,
  y su PDF en `docs/pdf-gemini/07-Reporte-de-titulacion.pdf`.
- **Nivel 3, posgrado:** `docs/niveles/posgrado/07-reporte-de-titulacion.md`.
- **Los discursos y las preguntas probables:** `docs/presentacion/`.
