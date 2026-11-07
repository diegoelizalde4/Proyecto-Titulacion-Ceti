# El módulo de IA de CardioDetect: análisis de posgrado

> **Nivel 3 de 3: posgrado.** Para lectores con maestría o doctorado en computación, estadística o
> ingeniería biomédica. Supone conocidas las bases de aprendizaje automático y de inferencia
> estadística. No repite la descripción del módulo: la da por leída del **nivel 2**,
> `docs/ia/CardioDetect_Modulo_IA.md`, y la reformula como problema de estimación, de decisión y de
> validez. El **nivel 1** está en `docs/niveles/basico/10-modulo-de-ia.md`. Estado al 6 de noviembre de
> 2026: modelo 1.2.0, evaluación sin fuga del 27 de septiembre.

## 1. El problema, formulado

Sea $I$ una fotografía de un ECG impreso de 12 derivaciones. El sistema implementa una composición

$$
\hat y = h\big(\phi(g(I))\big), \qquad g: I \mapsto \mathbf{s} \in (\mathbb{R}^{T})^{13} \cup \{\bot\}
$$

donde $g$ es el lector (digitalización determinista, con salida de rechazo $\bot$), $\phi:\mathbb{R}^{13
\times T} \to \mathbb{R}^{299}$ es un extractor de características diseñado a mano y $h$ es un clasificador
aprendido sobre $\mathcal{Y} = \{\text{HB}, \text{MI}, \text{Normal}, \text{PMI}\}$. Dos propiedades de la
composición importan para todo lo que sigue:

1. **El error se descompone por etapa.** $g$ y $\phi$ no se aprenden; su error es un sesgo de medición
   que $h$ hereda. Esto permite atribuir fallas a una etapa, lo que una red de extremo a extremo no
   permite, pero también significa que $h$ sólo es tan bueno como la distribución de $\phi(g(I))$ con que
   se entrenó.
2. **El rechazo es parte de la salida.** El sistema es un clasificador selectivo con opción de rechazo
   en el sentido de Chow (1970): para una fracción de entradas emite $\bot$ en lugar de una clase. El
   criterio de rechazo de $g$ no es una probabilidad posterior sino un conjunto de compuertas
   geométricas (sin retícula, filas irregulares, formato ambiguo). La sección 6 discute las
   consecuencias.

La decisión clínica final no es $\hat y$: es $y^{\text{final}} = d(\hat y, \mathbf{p}, \text{evidencia},
\text{médico})$. Formalmente, el sistema evaluable no es $h$ sino el par humano-máquina, y las métricas de
$h$ son sólo una cota de lo que aporta ese par (sección 8).

## 2. Qué se estima y con qué protocolo

### 2.1 El estimando

La cantidad de interés es el riesgo de generalización $R(h) = \mathbb{E}_{(x,y)\sim\mathcal{D}}
[\ell(h(x), y)]$ sobre una distribución $\mathcal{D}$ de **pacientes**, no de imágenes. Cuando una misma
unidad de muestreo (un ECG) aparece varias veces, la validación cruzada por imagen estima otra cosa: un
riesgo sobre una distribución mezcla en la que parte de la prueba coincide con el entrenamiento. Esa es
la fuga del proyecto, y su forma es la de Kaufman et al. (2012): una dependencia entre particiones que
viola el supuesto de independencia del estimador.

El tamaño de la fuga se puede acotar. Con 119 de 186 imágenes de prueba con copia exacta y acierto de
1.0 en ellas, la exactitud reportada de 0.968 es una mezcla
$0.64 \cdot 1.0 + 0.36 \cdot \hat a_{\text{inéditas}}$, de donde $\hat a_{\text{inéditas}} \approx 0.91$:
consistente con la estimación sin fuga (0.903 ± 0.019). La fuga no inventó el desempeño del modelo; lo
infló en la proporción de prueba contaminada.

### 2.2 Los tres protocolos sin fuga

| Protocolo | Unidad | Qué estima | Resultado |
|---|---|---|---|
| Validación cruzada repetida 5 × 5, estratificada, sobre ECG únicos | Archivo distinto | Media y variabilidad del riesgo entre particiones | 0.903 ± 0.019 |
| Predicción fuera de pliegue (5 pliegues) | Archivo distinto | Una predicción por ECG; habilita matriz de confusión, IC y calibración | 0.904, IC de Wilson 0.875 a 0.927 |
| Partición 80/20 por archivo | Archivo distinto | Desempeño en 98 ECG nunca vistos | 0.888, IC 0.810 a 0.936 |
| 927 imágenes con pliegues agrupados por MD5 | Grupo de copias | Lo mismo, conservando el peso de las copias | 0.911 |

Dos observaciones de método. Primero, la unidad correcta sería el **paciente**; el conjunto no trae
identificador, así que el archivo es la mejor aproximación disponible y la correlación máxima entre
archivos distintos (0.78, sin la plantilla de la hoja) acota los casi duplicados pero no descarta dos
registros del mismo paciente. Segundo, la desviación entre pliegues (0.019) subestima la incertidumbre
del estimador de la media, porque los conjuntos de entrenamiento se traslapan; de ahí la corrección de
Nadeau y Bengio (2003) para comparar modelos (sección 4).

### 2.3 Intervalos

Para proporciones se usaron intervalos de Wilson (exactitud) y de Clopper-Pearson (sensibilidades). Para
la sensibilidad de infarto, $18/30$ da $[0.406, 0.773]$. El ancho del intervalo es el resultado más
informativo del proyecto: con $n_{\text{MI}} = 30$ no se puede distinguir una sensibilidad de 0.45 de una
de 0.75. Para estimar una sensibilidad cercana a $p = 0.8$ con semiamplitud $d$ al 95 %, la aproximación
normal pide

$$
n_{\text{MI}} \approx \frac{z_{0.975}^2\, p(1-p)}{d^2} = \frac{3.84 \cdot 0.16}{d^2}
\;\Rightarrow\; n \approx 62 \text{ para } d = 0.10, \quad n \approx 246 \text{ para } d = 0.05.
$$

Esa es la escala de un conjunto de validación externa útil: decenas a cientos de **infartos distintos**,
no de imágenes.

## 3. La decisión: umbral, costos y prevalencia

### 3.1 Regla de decisión bayesiana

El modelo devuelve $\mathbf{p}(x) \in \Delta^3$ y la regla desplegada es $\hat y = \arg\max_k p_k$. Si
el costo de un falso negativo de infarto es $c_{FN}$ y el de un falso positivo es $c_{FP}$, la regla que
minimiza el riesgo esperado para el contraste uno contra el resto es

$$
\text{predecir MI} \iff p_{\text{MI}}(x) > \tau^* = \frac{c_{FP}}{c_{FP} + c_{FN}}.
$$

Con $c_{FN} = 10\,c_{FP}$, $\tau^* \approx 0.09$. El *argmax* equivale a un umbral implícito que depende
de cómo se reparte el resto de la masa: entre $0.25$ (las otras tres clases empatadas) y $0.5$ (una sola
rival), muy por encima de $\tau^*$. Eso contradice la política declarada en el ADR-005 de que la
sensibilidad manda. Esto explica la paradoja aparente del AUC de 0.99 con sensibilidad
de 0.60: el ordenamiento es bueno y el punto de operación está mal elegido para la función de costo
declarada. La tabla de umbrales (0.2 → sensibilidad 0.83 con 6 falsos positivos) muestra el margen, pero
es una estimación sesgada hacia arriba porque el umbral se eligió con las mismas predicciones con que se
evalúa (Varma y Simon, 2006). El procedimiento correcto es elegir $\tau$ en un ciclo interno de
validación anidada y evaluar en el externo.

### 3.2 Pesos de clase y probabilidades

El entrenamiento usa pesos $w_c = N / (K N_c)$, es decir, optimiza la entropía cruzada bajo un prior
uniforme sobre clases. Las probabilidades resultantes corresponden a ese prior, no al empírico. Si el
prior de despliegue $\pi'$ difiere del de entrenamiento $\pi$, el ajuste de Saerens et al. (2002) da

$$
p'_k(x) = \frac{\frac{\pi'_k}{\pi_k}\, p_k(x)}{\sum_j \frac{\pi'_j}{\pi_j}\, p_j(x)}.
$$

El ECE de 0.031 medido fuera de pliegue se calculó con la prevalencia del conjunto; no garantiza
calibración en otra prevalencia. En un servicio de urgencias, donde la prevalencia de infarto agudo
entre los ECG tomados es mayor que en consulta externa, la regla de alerta (MI ≥ 0.60) cambia de
significado.

### 3.3 Valor predictivo según el escenario

Con la sensibilidad (0.60) y la especificidad (0.9957) de infarto medidas fuera de pliegue,

$$
\text{VPP} = \frac{\text{Se}\cdot\pi}{\text{Se}\cdot\pi + (1-\text{Sp})(1-\pi)}.
$$

| Prevalencia de MI entre los ECG | VPP | Lectura |
|---|---|---|
| 6.1 % (la del conjunto: 30 de 490) | 0.90 | Coincide con el VPP medido (0.90) |
| 1 % (población ambulatoria) | 0.59 | Cuatro de cada diez alertas serían falsas |
| 20 % (dolor torácico en urgencias) | 0.97 | Alertas casi siempre ciertas, pero se pierden cuatro de cada diez infartos |

El diseño humano en el ciclo cubre los dos modos de falla, pero de forma asimétrica: el médico corrige un
falso positivo al revisarlo; un falso negativo sólo lo corrige si revisa con el mismo cuidado un estudio
que la cola puso abajo.

## 4. Elección de modelo

### 4.1 Por qué árboles potenciados

El régimen es de datos tabulares de dimensión moderada ($d = 299$), muestra pequeña ($n = 490$) y
faltantes estructurales (0.13 %, concentrados en las 11 imágenes sin tira de ritmo). En ese régimen los
ensambles de árboles potenciados suelen dominar a las redes profundas sobre la misma representación, y el
manejo nativo de faltantes de XGBoost (dirección por defecto aprendida en cada corte) evita una
imputación que filtraría información entre pliegues si se hiciera mal. La objeción natural, que una red
sobre la señal cruda podría aprender representaciones mejores, es empírica y no se probó; con 490 ECG la
expectativa de sobreajuste es alta, y la curva de aprendizaje (0.76 con 39 ECG, 0.89 con 392, todavía
creciente) dice que el cuello de botella son los datos.

### 4.2 La comparación y sus límites

Seis familias en las mismas 25 particiones, con la t de remuestreo corregida:

$$
t = \frac{\bar d}{\sqrt{\left(\frac{1}{J} + \frac{n_2}{n_1}\right)\hat\sigma_d^2}}, \qquad J = 25,\; n_2/n_1 = 1/4.
$$

XGBoost (0.903) no difiere significativamente de regresión logística, MLP y SVM (0.890; p de 0.33 a
0.48) y sí de Random Forest (0.879; p = 0.033) y k-NN. Hay tres cautelas. La corrección de Nadeau y
Bengio es conservadora pero no exacta con repeticiones; no se corrigió por comparaciones múltiples (cinco
contrastes; con Bonferroni, el umbral sería 0.01 y Random Forest dejaría de ser significativo); y la
métrica comparada es la exactitud, no la que gobierna. Con la sensibilidad de infarto como métrica, la
regresión logística (0.687) supera a XGBoost (0.547), con 30 positivos y sin poder para concluir. La
elección de XGBoost es defendible por faltantes, costo y explicabilidad, no por superioridad estadística.

### 4.3 Hiperparámetros sin búsqueda

Fijar los hiperparámetros en junio y no buscarlos elimina el sesgo de selección del modelo dentro de la
evaluación, que de otro modo exigiría validación anidada. El barrido de sensibilidad de uno en uno
(0.900 a 0.914) dentro de una desviación entre pliegues indica una superficie plana en la vecindad, sin
probar interacciones.

## 5. Validez de constructo: ¿qué aprende?

### 5.1 Aprendizaje por atajos

Geirhos et al. (2020) describen el aprendizaje por atajos: reglas que funcionan en la distribución de
prueba y no en la tarea. En imágenes de ECG de un solo hospital, los candidatos son la resolución, los
márgenes, la escala y la plantilla. El proyecto los probó con **modelos de control**: un modelo sólo con
los rasgos de calibración de la hoja quedó cerca del azar (0.333, en el pipeline por capas), y uno sólo
con morfología igualó al completo (0.906 contra 0.903). Esto es evidencia de que los rasgos de
adquisición **no bastan**; no es evidencia de que el modelo no los use cuando están disponibles. La
prueba más fuerte sería una intervención: mantener la morfología y permutar los rasgos de adquisición
entre clases, y medir la caída.

### 5.2 SHAP y sus límites

Las atribuciones de SHAP (Lundberg y Lee, 2017) apuntan a rasgos con sentido clínico (ST en aVF para
infarto, T invertida en V2 a V4 para historial de infarto, frecuencia para latido anormal). Con
características correlacionadas (`energy` es $500\cdot\text{rms}^2$; `ptp` es `max − min`; las 13
columnas `median` son casi constantes), TreeSHAP reparte la importancia de forma que depende del
camino del árbol y no identifica efectos causales. La lectura correcta es «el modelo es consistente con
el conocimiento clínico», no «el modelo razona como un cardiólogo».

### 5.3 El desfase entre entrenamiento y servicio como desplazamiento de covariables

El incidente del 17 de septiembre (exactitud real de 0.806 contra 0.978 reportada) es un caso de manual
de deuda técnica en sistemas de aprendizaje automático (Sculley et al., 2015): dos implementaciones de
$\phi$ que divergieron, lo que produjo $p_{\text{serv}}(\phi) \ne p_{\text{entr}}(\phi)$ con $p(y \mid
\text{señal})$ intacta. La corrección estructural (una sola función `to_model_signals` y el lector
registrado en el artefacto del modelo) convierte una invariante de proceso en una invariante de código.
Queda un residuo: el lector cambió después de leer el conjunto de entrenamiento; con 20 imágenes la clase
no cambió y la probabilidad se movió a lo sumo 0.009, lo cual acota pero no elimina el efecto.

## 6. El rechazo como clasificación selectiva

La opción de rechazo trae su propia curva riesgo-cobertura. En el banco sintético, la versión anterior
leía el 82 % de las hojas (98 de 120) con 10 % de derivaciones mal nombradas entre las leídas; la actual
lee el 58 % (69 de 120) con 6 % mal nombradas (4 de 69). Se cambió cobertura por riesgo con un criterio
de costo explícito: una derivación mal nombrada contamina todo el vector $\phi$, mientras que un rechazo
cuesta otra foto.

Dos debilidades. El rechazo no está calibrado: no hay un parámetro que permita moverse sobre la curva ni
una garantía de error a una cobertura dada. Y el rechazo ocurre en $g$, no en $h$: una entrada que $g$
lee bien pero que está fuera de la distribución de $h$ (otra población, otra patología) no se rechaza.
La predicción conformal ofrecería conjuntos de predicción con cobertura marginal garantizada bajo
intercambiabilidad, y un rechazo en $h$ cuando el conjunto tiene más de una clase. La intercambiabilidad
es justo lo que falla ante un desplazamiento de dominio, así que la garantía sería sólo para la
distribución del conjunto de calibración.

## 7. El desplazamiento de dominio

Hay tres desplazamientos distintos entre el entrenamiento y el uso:

| Tipo | En CardioDetect | Medido |
|---|---|---|
| Covariables, en la adquisición | Escaneos limpios contra fotos de celular (perspectiva, sombra, compresión) | Sólo en la lectura: 14 de 18 hojas reales, banco sintético con degradaciones |
| Covariables, en el equipo | Otro electrocardiógrafo, otra ganancia (2.5 mm/mV), otro formato (3 × 4 + 3) | En la lectura sí; en la clasificación no |
| Etiquetas | Otra prevalencia de clases | No; la sección 3.2 da el ajuste |
| Concepto | Otra definición de las clases por otro grupo de cardiólogos | No; es la amenaza menos visible |

Ninguna de las fotos reales tiene diagnóstico confirmado, así que el desempeño de $h$ fuera del dominio
de entrenamiento es desconocido. Este es el límite epistemológico principal del proyecto y conviene
decirlo así ante un comité.

## 8. Evaluar el par humano-máquina

Las métricas de $h$ miden un componente. El efecto clínico depende del par, y la literatura de factores
humanos documenta el **sesgo de automatización**: la tendencia a aceptar la sugerencia de un sistema sin
verificarla, con errores de omisión y de comisión (Parasuraman y Manzey, 2010; Goddard et al., 2012). El
diseño mitiga parte del problema (el médico ve la evidencia intermedia, no sólo la etiqueta; el paciente
no ve la propuesta), pero no lo mide. Los indicadores del Charter (I-1 tiempo de lectura, I-2
concordancia) son el inicio de esa medición; el riesgo es que una concordancia alta se lea como éxito
cuando puede ser complacencia.

Un diseño que separa las dos cosas: lectura con y sin prediagnóstico, en estudios distintos asignados al
azar a cada condición, con un estándar de referencia independiente (consenso de cardiólogos), midiendo
exactitud del médico, tiempo y tasa de aceptación de sugerencias erróneas. Es el tipo de evaluación
temprana que propone DECIDE-AI (Vasey et al., 2022) para sistemas de apoyo a la decisión con un humano en
el ciclo.

## 9. Agenda de investigación

| Pregunta | Diseño propuesto | Resultado que la respondería |
|---|---|---|
| ¿Cuál es la sensibilidad para infarto con un umbral elegido sin sesgo? | Validación anidada: $\tau$ en el ciclo interno con costo $c_{FN}/c_{FP}$ declarado; evaluación en el externo | Sensibilidad y VPP con IC, al umbral elegido |
| ¿Cuánto se pierde de la foto al escaneo? | Pares foto–escaneo del mismo ECG, con el mismo modelo | Diferencia de probabilidades y de clase por par |
| ¿Generaliza a otro hospital? | Conjunto externo de fotos con diagnóstico por consenso, $n_{\text{MI}} \ge 60$ | Exactitud y sensibilidad externas con IC |
| ¿Aporta una red sobre la señal? | CNN 1D sobre las 13 señales reconstruidas, preentrenada en PTB-XL (Wagner et al., 2020) y ajustada | Comparación pareada con la misma partición |
| ¿El médico mejora con la ayuda? | Lectura aleatorizada con y sin prediagnóstico | Diferencia de exactitud y tiempo; tasa de aceptación de errores |
| ¿Se pueden ampliar las clases? | Reentrenar con PTB-XL u otro conjunto con arritmias y trastornos de conducción, leídos con el mismo lector | Desempeño por clase nueva |

Los estándares de reporte que conviene seguir para cualquiera de estas extensiones son TRIPOD+AI (Collins
et al., 2024) para el modelo y DECIDE-AI para la evaluación clínica temprana.

## 10. Preguntas de un comité doctoral

**¿Por qué no publicaron el AUC como métrica principal?** Porque mide el ordenamiento y la decisión del
sistema es un punto de corte; con 30 positivos el AUC de MI (0.99) y la sensibilidad (0.60) cuentan
historias opuestas, y la que afecta al paciente es la segunda.

**¿La validación cruzada repetida da un intervalo de confianza válido?** No directamente: los pliegues no
son independientes. Por eso se reporta media ± desviación como dispersión, el IC de Wilson sobre la
predicción fuera de pliegue (una predicción por ECG) y la t corregida para comparar.

**¿Los pesos de clase no son equivalentes a mover el umbral?** En el límite de un modelo bien
especificado, ponderar por clase y desplazar el umbral producen la misma frontera; en la práctica, con
árboles, los pesos cambian también la estructura aprendida. Ninguno de los dos sustituye elegir el umbral
con la función de costo.

**¿Qué garantiza que el lector no introduzca un sesgo por clase?** Nada formal. Si $g$ falla más en una
clase (por ejemplo, ondas grandes que se salen de la fila en ciertos infartos), el rechazo induce un
sesgo de selección en lo que se evalúa. El análisis de rechazos por clase en el conjunto de
entrenamiento es un control pendiente.

**¿Es reproducible?** Las versiones de librerías están fijadas, la semilla es 42, el modelo viaja en la
imagen y el notebook se genera con código. Lo no reproducible es el conjunto de fotos reales, que tiene
datos de pacientes y no se versiona.

## Lecturas de referencia

Lecturas para profundizar, citadas de memoria; conviene verificarlas antes de usarlas en un documento
formal. Las referencias verificadas del proyecto están en el nivel 2.

- Chow, C. K. (1970). On optimum recognition error and reject tradeoff. *IEEE Transactions on
  Information Theory*.
- Collins, G. S., et al. (2024). TRIPOD+AI statement. *BMJ*.
- Geirhos, R., et al. (2020). Shortcut learning in deep neural networks. *Nature Machine Intelligence*.
- Goddard, K., Roudsari, A., y Wyatt, J. C. (2012). Automation bias: A systematic review of frequency,
  effect mediators, and mitigators. *Journal of the American Medical Informatics Association*.
- Kaufman, S., Rosset, S., Perlich, C., y Stitelman, O. (2012). Leakage in data mining: Formulation,
  detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data*.
- Lundberg, S. M., y Lee, S.-I. (2017). A unified approach to interpreting model predictions. *NeurIPS*.
- Nadeau, C., y Bengio, Y. (2003). Inference for the generalization error. *Machine Learning*.
- Parasuraman, R., y Manzey, D. H. (2010). Complacency and bias in human use of automation. *Human
  Factors*.
- Saerens, M., Latinne, P., y Decaestecker, C. (2002). Adjusting the outputs of a classifier to new a
  priori probabilities. *Neural Computation*.
- Sculley, D., et al. (2015). Hidden technical debt in machine learning systems. *NeurIPS*.
- Varma, S., y Simon, R. (2006). Bias in error estimation when using cross-validation for model
  selection. *BMC Bioinformatics*.
- Vasey, B., et al. (2022). Reporting guideline for the early-stage clinical evaluation of decision
  support systems driven by artificial intelligence: DECIDE-AI. *Nature Medicine*.
- Wagner, P., et al. (2020). PTB-XL, a large publicly available electrocardiography dataset. *Scientific
  Data*.
