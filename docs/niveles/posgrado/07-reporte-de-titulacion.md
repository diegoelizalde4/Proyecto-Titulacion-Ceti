# El Reporte de titulación de CardioDetect: análisis de posgrado

> **Nivel 3 de 3: posgrado.** Para sinodales y lectores con formación de posgrado en metodología de la
> investigación, ingeniería de software empírica o informática médica. Da por leído el **nivel 2**, el
> reporte formal (`docs/reporte-titulacion/CardioDetect_Reporte_de_Proyecto.docx`, 83 páginas, 6 de
> octubre), y lo examina como pieza de investigación: diseño, falsabilidad de las hipótesis, validez y
> reporte. El **nivel 1** está en `docs/niveles/basico/07-reporte-de-titulacion.md`. Estado al 6 de
> noviembre de 2026.

## 1. Qué tipo de investigación es

El reporte declara una investigación **aplicada**, **experimental** en la parte técnica y **descriptiva
transversal** en la de campo, con enfoque mixto (la misma declaración que el Charter 2.9, que sustituyó
las del borrador de la memoria, que no coincidían). La caracterización es correcta con una precisión: lo
experimental es la manipulación de la **versión del sistema** (lector y modelo) como tratamiento, con los
datos, los hiperparámetros y el conjunto de fotos de prueba controlados. No hay asignación aleatoria de
unidades a tratamientos ni grupo de control humano, así que en la terminología de la ingeniería de
software empírica (Wohlin et al., 2012) es más un **experimento tecnológico** o un estudio de evaluación
de artefacto que un experimento controlado con sujetos.

Esa distinción importa para lo que el reporte puede concluir. Puede afirmar que una versión del lector lee
más hojas que otra con las mismas fotos; no puede afirmar que el sistema mejora la práctica médica, porque
eso exige sujetos humanos y un diseño que el proyecto todavía no ejecutó.

## 2. Las hipótesis: falsabilidad y momento de formulación

### 2.1 Falsabilidad

Las cuatro hipótesis tienen criterio numérico, lo que las vuelve falsables:

| Hipótesis | Criterio | Resultado | Veredicto del reporte |
|---|---|---|---|
| H1. La señal de la foto conserva información para clasificar | Exactitud ≥ 0.85 y sensibilidad MI ≥ 0.95 | 0.903 y 0.60 | Confirmada en parte |
| H2. Aprende morfología y no adquisición | Control de calibración al azar; morfología sola a ≤ 0.02 del completo | 0.333; 0.906 frente a 0.903 | Confirmada |
| H3. Guiarse por el papel rechaza lo ajeno sin rechazar lo legítimo | Todas las ajenas rechazadas; la mayoría leídas | 2 de 2; 14 de 18 | Confirmada |
| H4. Las mediciones se acercan a las impresas | FC ±5 lpm, QRS ±20 ms | FC sí, QRS sí, QT no | Confirmada para FC y QRS |

Tres observaciones de rigor:

1. **H1 es conjuntiva.** Con «A y B» y B refutada, la hipótesis está refutada; «confirmada en parte» es
   una descripción, no un veredicto lógico. La forma más limpia es separarla en H1a (exactitud) y H1b
   (sensibilidad de infarto) y reportar H1b como refutada.
2. **H2 con un control del pipeline anterior.** El control de calibración (0.333) se midió con el pipeline
   por capas, no con el lector actual. La parte sin fuga de H2 (morfología sola, 0.906) sí es del modelo
   actual. Conviene repetir el control con el lector actual para que la evidencia sea homogénea.
3. **H3 con una muestra mínima.** «Todas las ajenas rechazadas» sobre $n = 2$ imágenes reales es un
   criterio que se cumple con poca información; el banco de pruebas (retrato, paisaje, ruido, hoja en
   blanco, texto) lo refuerza, pero sigue siendo un conjunto de casos, no una tasa estimada.

### 2.2 Cuándo se formularon

La matriz diagnóstica registra que el reporte del 24 de septiembre formuló la pregunta de investigación,
los objetivos verificables y las cuatro hipótesis, cuando buena parte de los resultados ya se conocía.
Eso expone el trabajo a la crítica de formular hipótesis después de conocer los resultados (HARKing,
Kerr, 1998). La defensa honesta tiene dos partes. Los criterios de H1 no se inventaron entonces: son los
objetivos y resultados clave fijados al inicio del proyecto (exactitud ≥ 0.85, sensibilidad ≥ 0.95), y el
resultado no los cumplió, lo cual es lo contrario de lo que produce el HARKing. Y H2 y H3 provienen de
decisiones de diseño documentadas antes (la prueba de control de junio; el lector guiado por la retícula
del 23 de septiembre). Conviene que el reporte lo declare explícitamente, porque un sinodal lo va a
preguntar.

## 3. Validez

Con la clasificación de Wohlin et al. (2012):

| Tipo | Amenaza | Tratamiento en el reporte | Lo que falta |
|---|---|---|---|
| Interna | Fuga entre entrenamiento y prueba | Detectada y corregida; ambas evaluaciones mostradas | Umbral de MI elegido con las mismas predicciones (optimista) |
| Interna | Desfase entre entrenamiento y servicio | Detectado, corregido por construcción | Residuo del lector modificado después de leer el conjunto (acotado con 20 imágenes) |
| De constructo | ¿«Clasificar en 4 clases» mide utilidad clínica? | Reconoce que un especialista lo juzgó insuficiente | Desenlaces clínicos (tiempo, exactitud del médico) |
| De constructo | Rótulos del conjunto sin concordancia conocida | Mencionado de forma indirecta | Estándar de referencia por consenso |
| Externa | Un solo hospital, escaneos y no fotos | Declarada como limitación principal | Validación externa con diagnóstico confirmado |
| De conclusión | 30 infartos distintos | IC de Clopper-Pearson de 0.41 a 0.77 | Tamaño de muestra planeado (≈ 62 MI para ±0.10) |
| De conclusión | Comparación de modelos sin corrección múltiple | t corregida de Nadeau y Bengio | Ajuste por cinco contrastes |

El tratamiento de la fuga es la parte metodológicamente más sólida del reporte: identificar el síntoma
(probabilidades idénticas), confirmar el mecanismo (MD5), cuantificar la contaminación (119 de 186) y
reevaluar con tres protocolos. Muchos trabajos publicados no llegan a ese nivel de autocrítica.

## 4. La evidencia de campo

Las encuestas (26, 30 y 6 respuestas) son muestras no probabilísticas; el reporte las usa para
priorizar cambios, no para estimar proporciones poblacionales, lo cual es correcto. La validación de los
instrumentos es el punto débil: no hay evidencia de validez de contenido por juicio de expertos ni de
confiabilidad (consistencia interna) reportada para los cuestionarios, y un reactivo de la encuesta B se
publicó con una opción sin etiqueta. Las dos entrevistas aportan evidencia cualitativa valiosa, en
especial la tensión entre el uso como verificación posterior y el uso como triaje previo, que define dos
propuestas de valor; el reporte la deja abierta sin forzar una lectura, lo cual es lo correcto con dos
informantes.

## 5. Reporte de un modelo predictivo

Comparado con los elementos que pide TRIPOD+AI (Collins et al., 2024) para modelos de predicción con
aprendizaje automático, el reporte cubre la fuente de datos, los predictores, el modelo, la evaluación
interna con intervalos, la calibración (ECE y Brier) y las limitaciones. Le faltan, sobre todo:

- La descripción de los participantes (no existe en el conjunto: edad, sexo, procedencia).
- El tamaño de muestra justificado.
- El tratamiento de los datos faltantes en detalle (está en el nivel 2 del módulo de IA).
- El desempeño en subgrupos.
- La disponibilidad del código y del modelo: el repositorio es privado, así que un tercero no puede
  reproducir el trabajo sin que se le dé acceso; TRIPOD+AI pide declarar cómo se accede.

## 6. Lo que el reporte puede y no puede concluir

| Afirmación | ¿Sostenida por la evidencia? |
|---|---|
| Una foto basta para reconstruir una señal legible en la mayoría de las hojas de un formato conocido | Sí, con 14 de 18 hojas reales y el banco sintético |
| El sistema rechaza entradas que no son ECG | Sí, como casos; no como tasa |
| El modelo clasifica con exactitud de 0.90 en el dominio del conjunto | Sí, con IC |
| El modelo detecta infartos agudos de forma confiable | No: 0.60 con un intervalo amplio |
| El sistema funciona con fotos de celular de otros hospitales | No medido |
| El sistema ahorra tiempo o mejora la exactitud del médico | No medido |

Las conclusiones del reporte respetan esa frontera: hablan de «nivel de prototipo» y de lo que falta para
salir del ámbito académico.

## 7. Lo que debería agregar la versión final

Según el Charter, la memoria con los resultados de la validación con el aplicativo se entrega el 13 de
noviembre. Para que esa sección tenga valor metodológico conviene que reporte:

1. El protocolo: quién participó, cuántos estudios, qué tareas, qué se midió (indicadores I-1 a I-4).
2. Los resultados con su incertidumbre y sin extrapolar más allá de la muestra.
3. Las desviaciones del protocolo, si las hubo.
4. Si no se obtuvieron mediciones, decirlo, con la razón, en lugar de reemplazarlas por impresiones.

## 8. Preguntas probables de un sinodal

**¿Las hipótesis se plantearon antes o después de los resultados?** Respuesta en la sección 2.2: se
redactaron el 24 de septiembre; los criterios de H1 venían de los objetivos iniciales y no se cumplieron.

**¿Por qué no un estudio clínico?** Porque exige un protocolo con sujetos, aprobación ética y un
estándar de referencia por consenso, fuera del alcance y del tiempo de una titulación; está como trabajo
futuro con su diseño.

**¿Qué aporta frente a la literatura?** Una digitalización trazable desde foto que generaliza a
formatos y ganancias no vistos y que sabe rechazar, y una evaluación que documenta y corrige su propia
fuga sobre un conjunto público que la tiene de origen.

**¿Qué haría distinto?** Partir por archivo desde el primer día, fijar un tamaño de muestra para los
infartos, validar los instrumentos antes de aplicarlos y escribir las hipótesis en el protocolo inicial.

## Lecturas de referencia

Citadas de memoria; conviene verificarlas antes de usarlas en un documento formal.

- Collins, G. S., et al. (2024). TRIPOD+AI statement. *BMJ*.
- Hernández-Sampieri, R., y Mendoza, C. P. (2018). *Metodología de la investigación: Las rutas
  cuantitativa, cualitativa y mixta*. McGraw-Hill.
- Kerr, N. L. (1998). HARKing: Hypothesizing after the results are known. *Personality and Social
  Psychology Review*.
- Wohlin, C., et al. (2012). *Experimentation in software engineering*. Springer.
