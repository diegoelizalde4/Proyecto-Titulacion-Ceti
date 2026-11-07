# El Documento de Pruebas de CardioDetect: análisis de posgrado

> **Nivel 3 de 3: posgrado.** Para lectores con formación de posgrado en verificación y validación de
> software o en evaluación de sistemas con aprendizaje automático. Da por leído el **nivel 2**, el
> documento formal (versión 1.2, 5 de octubre), y analiza la adecuación de las pruebas, el problema del
> oráculo, la verificación de la propia verificación y el diseño de la aceptación. El **nivel 1** está en
> `docs/niveles/basico/04-documento-de-pruebas.md`. Estado al 6 de noviembre de 2026.

## 1. Qué afirma la evidencia y con qué fuerza

El documento cierra con una forma de razonar que conviene destacar: separa las afirmaciones que la
evidencia sostiene de las que no. Sostiene que cada componente cumple lo especificado en sus unidades e
interfaces, que lo probado en memoria vale en PostgreSQL y Blob Storage, que el modelo clasifica bien el
conjunto de entrenamiento y que el flujo humano en el ciclo funciona en un navegador real. No sostiene
el desempeño con fotos de consulta, el comportamiento con usuarios concurrentes ni la aceptación de los
médicos. Esa partición es la que un evaluador espera y no siempre encuentra.

## 2. Adecuación: cantidad de pruebas no es capacidad de detectar defectos

El proyecto pasó de 283 pruebas (17 de septiembre) a 512 (5 de octubre). El número y la cobertura de
líneas (60 % en la IA, 83 % en el backend, 50 % en la web y 21 % en la app al 17 de septiembre) son
medidas de esfuerzo, no de efectividad: la correlación entre cobertura y capacidad de detectar defectos
es débil cuando se controla por el tamaño de la suite (Inozemtseva y Holmes, 2014). Dos formas de medir
la capacidad real:

- **Prueba de mutación** sobre los módulos críticos (autorización, regla de riesgo, serialización del
  estudio para el paciente, validación). La puntuación de mutación dice qué fracción de defectos
  sembrados detectan las pruebas.
- **Análisis de defectos encontrados.** El 17 de septiembre aparecieron cinco defectos en un día al
  implementar pruebas nuevas, lo que indica que la suite anterior tenía zonas ciegas. La pregunta útil es
  qué clase de defecto era cada uno y qué tipo de prueba lo encontró.

## 3. La verificación de la verificación

El hallazgo más instructivo del documento es que el flujo de integración continua nunca había sido YAML
válido, así que nunca se había ejecutado, y la versión 1.0 afirmaba lo contrario. Es un caso de
**infraestructura de verificación no verificada**: el sistema que debía dar evidencia no daba ninguna, y
la ausencia de señal se leyó como señal positiva. La corrección general es tratar la infraestructura de
pruebas como código con sus propias pruebas: un cambio deliberadamente roto debe hacer fallar el CI
(una prueba canario) y la evidencia debe ser el registro de una corrida, no la existencia del archivo.

Un segundo caso, del 24 de septiembre al 5 de octubre, fue el inverso: el CI en rojo por un defecto de la
prueba (un localizador ambiguo después de un rediseño), no de la aplicación. Una suite que falla por
fragilidad entrena al equipo a ignorar el rojo, que es el modo de falla opuesto e igual de dañino.

## 4. Pruebas que documentan defectos

El documento usa pruebas marcadas como **fallo esperado**: pasan mientras el defecto que documentan siga
presente. Es una técnica útil para convertir un defecto conocido en una especificación ejecutable: cuando
alguien lo corrija, la prueba empezará a fallar y obligará a cambiar la marca. El riesgo es que se
normalicen y se olviden; conviene ligar cada una a una entrada del registro de defectos con fecha.

## 5. El problema del oráculo en la visión y el modelo

Para la mayor parte del sistema el oráculo es claro: una ruta debe responder 403 a un paciente ajeno.
Para el lector y el modelo no lo es: con una foto real nadie conoce la señal exacta. El proyecto lo
resolvió de tres formas, que corresponden a técnicas conocidas de prueba de sistemas con aprendizaje
automático (Zhang et al., 2020):

| Técnica | En CardioDetect | Qué resuelve |
|---|---|---|
| Oráculo por construcción | Banco de hojas sintéticas con señal, intervalos y ejes conocidos | Exactitud de la lectura en condiciones controladas |
| Oráculo parcial | Lo impreso por el electrocardiógrafo (FC, QRS, QT, ejes) | Exactitud de las mediciones en fotos reales |
| Oráculo diferencial | La distribución automática devuelta como manual da la misma lectura | Consistencia entre dos caminos del mismo sistema |

Falta una técnica que encaja de forma natural: la **prueba metamórfica** (Segura et al., 2016). Para el
lector hay relaciones que deben preservarse sin conocer la salida exacta: una rotación pequeña de la foto,
un cambio de brillo, una recompresión o un recorte del margen no deben cambiar el formato leído ni la
frecuencia más allá de una tolerancia. Para el clasificador, las leyes de Einthoven y Goldberger dan
relaciones entre derivaciones que una lectura correcta debe cumplir. El arnés de degradaciones ya
implementa parte de la idea, pero mide la tasa de lectura, no la preservación de la salida.

## 6. El desempeño del modelo como prueba de sistema

El caso CP-28 (sensibilidad de infarto ≥ 0.95) pasó a fallido en la versión 1.2, al aplicar la
evaluación sin fuga. Desde la teoría de pruebas es el ejemplo de un **oráculo mal construido** que se
corrigió: la prueba original pasaba porque el conjunto de prueba contenía copias del de entrenamiento.
Una prueba de sistema de un modelo tiene que fijar la unidad de partición como parte de su
especificación, no como detalle de implementación.

## 7. Diseño de la aceptación

### 7.1 Los criterios

Los 14 casos de aceptación (8 de médico y 6 de paciente) en formato dado-cuando-entonces y los criterios
(por ejemplo, tasa de éxito al subir un ECG ≥ 80 %) son verificables. Su interpretación necesita un tamaño
de muestra: con 10 intentos y 8 éxitos, el intervalo de Clopper-Pearson es de 0.44 a 0.97, que no permite
afirmar el 80 %. Para que «≥ 80 %» sea una conclusión y no una observación, hace falta definir el criterio
sobre el límite inferior del intervalo y elegir $n$ en consecuencia: si se observa un éxito del 90 %,
con 60 tareas el límite inferior de Clopper-Pearson queda en 0.795, todavía debajo de 0.80, y con 80
tareas sube a 0.812.

### 7.2 Lo que la aceptación debería medir además

El documento deja escrita la pregunta más importante: si los médicos revisan el prediagnóstico con
cuidado o lo autorizan por inercia. Para medirlo en una prueba de aceptación, se pueden sembrar
prediagnósticos erróneos conocidos entre los casos y registrar cuántos se corrigen. Es la forma directa
de estimar el sesgo de automatización en el uso real, y requiere consentimiento informado de los
participantes y que los casos sembrados no lleguen nunca a un paciente.

## 8. Relación con las normas

ISO/IEC/IEEE 29119 organiza el proceso (estrategia, plan, diseño, ejecución, informe). El documento
cubre la estrategia, el diseño de casos, la trazabilidad y el informe; el plan de pruebas pendiente tiene
fechas y requisitos previos. Lo que la norma pide y el documento no tiene es la evaluación del riesgo de
producto como base para priorizar las pruebas: aquí la priorización existe, pero es implícita.

## 9. Estado al 6 de noviembre

| Dato del documento | Estado actual |
|---|---|
| 283 pruebas | 512 (150 IA, 222 API, 69 web, 71 app) |
| CI nunca ejecutado en GitHub | En verde desde el 5 de octubre |
| Aceptación: 0 de 14 casos | Ventana del 19 al 30 de octubre; resultados no registrados en el repositorio |
| CP-28 fallido | Sin cambio: el modelo no se ha reentrenado |

## 10. Preguntas de un comité de posgrado

**¿512 pruebas en verde garantizan corrección?** No; garantizan que los 512 oráculos se satisfacen. La
puntuación de mutación y la prueba metamórfica dirían cuánto de lo no probado queda expuesto.

**¿Cómo prueban un componente sin oráculo?** Con oráculos por construcción (banco sintético), parciales
(lo impreso) y diferenciales; falta el metamórfico.

**¿La prueba de punta a punta en Azure es suficiente?** Cubre el flujo sin segundo factor; el flujo con
segundo factor depende de un código que sólo genera el autenticador de una persona, lo que impide
automatizarlo sin una cuenta de prueba con secreto conocido.

## Lecturas de referencia

Citadas de memoria; conviene verificarlas antes de usarlas en un documento formal.

- Inozemtseva, L., y Holmes, R. (2014). Coverage is not strongly correlated with test suite
  effectiveness. *ICSE*.
- ISO/IEC/IEEE 29119. *Software and systems engineering: Software testing*.
- Segura, S., Fraser, G., Sánchez, A. B., y Ruiz-Cortés, A. (2016). A survey on metamorphic testing.
  *IEEE Transactions on Software Engineering*.
- Zhang, J. M., Harman, M., Ma, L., y Liu, Y. (2020). Machine learning testing: Survey, landscapes and
  horizons. *IEEE Transactions on Software Engineering*.
