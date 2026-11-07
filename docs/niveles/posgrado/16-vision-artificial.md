# El lector de fotos de CardioDetect: análisis de posgrado

> **Nivel 3 de 3: posgrado.** Para lectores con formación de posgrado en visión por computadora,
> procesamiento de señales o ingeniería biomédica. Da por leído el **nivel 2**,
> `docs/estudio/07-vision-artificial.md`, y reformula el lector (`ai/ecg_photo.py`) como un problema de
> estimación con supuestos explícitos, analiza la propagación del error y lo sitúa frente a las
> alternativas de la literatura. El **nivel 1** está en `docs/niveles/basico/16-vision-artificial.md`.
> Estado al 6 de noviembre de 2026: lector del 24 de septiembre.

## 1. El problema de la digitalización

Dada una fotografía $I: \Omega \subset \mathbb{Z}^2 \to [0,255]^3$ de una hoja de ECG, se busca
recuperar las señales $s_\ell(t)$, $\ell \in \{\text{I}, \dots, \text{V6}\}$, en unidades físicas. El
problema está mal planteado sin supuestos: la hoja es un objeto plano sometido a una transformación
proyectiva desconocida, con iluminación no uniforme, una retícula de color variable, texto superpuesto,
un formato de disposición desconocido y una ganancia desconocida. El lector hace explícitos cuatro
supuestos que lo vuelven bien planteado:

1. **Retícula periódica.** La hoja contiene una retícula de periodo $p_0 = 1$ mm (y $5p_0$) que cubre una
   fracción apreciable de la imagen.
2. **Velocidad conocida.** El papel avanza a $v = 25$ mm/s, así que la escala temporal se deriva de la
   espacial.
3. **Pulso de calibración.** Al inicio de cada fila hay un pulso de 1 mV cuya altura en milímetros es la
   ganancia $G \in \mathcal{G} = \{10, 5, 20, 2.5\}$ mm/mV.
4. **Formato en un catálogo finito.** La disposición pertenece a $\{3\times4, 6\times2\}$ con 0 a 3 tiras
   de ritmo.

Bajo esos supuestos el problema se descompone en estimaciones sucesivas: geometría (periodo, ángulo,
región), fotometría (tinta contra papel), topología (filas y su trazo), escala (ganancia) y semántica
(qué derivación es cada segmento). Cada estimación tiene una compuerta que rechaza cuando su supuesto no
se sostiene, lo que convierte un problema mal planteado en uno que falla de forma declarada.

## 2. Geometría: el periodo de la retícula

### 2.1 Autocorrelación por bloques

Para cada bloque $B$ de $128 \times 128$ px del canal $c = \min(G, B)$ con un pasa altos (resta de un
desenfoque gaussiano, $\sigma = 6$ px), se calcula la autocorrelación

$$
R_B(\boldsymbol{\delta}) = \sum_{\mathbf{x}} \tilde c(\mathbf{x})\, \tilde c(\mathbf{x} + \boldsymbol{\delta}),
$$

por el teorema de Wiener-Khinchin, $R_B = \mathcal{F}^{-1}\{|\mathcal{F}\{\tilde c\}|^2\}$, con costo
$O(m^2 \log m)$ por bloque de lado $m$. Una retícula de periodo $p$ y orientación $\theta$ produce picos
en la red recíproca generada por dos vectores perpendiculares de norma $p$; el lector busca ese par. La
elección del canal $\min(G,B)$ hace la detección invariante al tono de la retícula (rosa, roja, naranja o
gris bajan G y B; la gris baja los tres) sin un modelo de color.

**Por qué no la transformada de Hough.** Hough detecta rectas, no periodicidad: también responde a
renglones de texto y a bordes de la hoja, y exige después inferir el periodo de las rectas detectadas.
La autocorrelación responde sólo a estructura periódica y entrega periodo y orientación en una sola
operación. Su costo es el dominante del lector (unos 600 bloques, 1.6 a 2.9 s de los 3 s totales en la
máquina de desarrollo), y es trivialmente paralelizable.

### 2.2 La compuerta como prueba de hipótesis

La regla «al menos 12 bloques con retícula y al menos 8 % de la imagen» funciona como una prueba de la
hipótesis nula «no hay retícula». No está calibrada (no hay una tasa de falsos positivos teórica), pero
su comportamiento empírico es el que importa: rechazó las 2 imágenes ajenas reales y, en las pruebas, un
retrato, un paisaje, ruido, una hoja en blanco y un documento de texto. Un fallo conocido de la regla
sería una imagen con otra estructura periódica (una tela a cuadros, un azulejo); el filtro de trazo
posterior (sección 4) la rechazaría por falta de filas de tinta.

## 3. Fotometría: separar la tinta

Bajo un modelo de formación de imagen multiplicativo $I(\mathbf{x}) = \rho(\mathbf{x})\, L(\mathbf{x})$,
con reflectancia $\rho$ e iluminación $L$ lentamente variable, el contraste relativo

$$
d(\mathbf{x}) = 255 \cdot \frac{\max\{0,\; b(\mathbf{x}) - g(\mathbf{x})\}}{\max\{b(\mathbf{x}),\, 40\}}
\approx 255\left(1 - \frac{\rho_{\text{tinta}}}{\rho_{\text{papel}}}\right)
$$

es aproximadamente invariante a $L$, porque el fondo estimado $b$ (cierre morfológico con un elemento
mayor que el grosor del trazo, Serra 1982) comparte la iluminación local. Es la misma idea que la
normalización homomórfica o Retinex. Un umbral global sobre $g$ no tiene esa propiedad: dentro de una
sombra confunde la retícula con el trazo. La cota inferior de 40 evita dividir por un fondo casi negro y
es una decisión empírica.

## 4. Topología: seguir el trazo

### 4.1 Formulación

En cada columna $x$ de una fila, sea $\mathcal{S}_x = \{s_1, \dots, s_{S_x}\} \cup \{\varnothing\}$ el
conjunto de tramos verticales de tinta más un estado vacío. Se busca la secuencia $\mathbf{z} = (z_1,
\dots, z_W)$, $z_x \in \mathcal{S}_x$, que minimiza

$$
E(\mathbf{z}) = \sum_{x} U(z_x) + \sum_{x} V(z_{x-1}, z_x),
$$

con un costo unario $U$ que premia la tinta y penaliza el vacío, y un costo de transición $V$ que penaliza
saltos verticales entre tramos consecutivos. Es un campo aleatorio de Markov de cadena, y su mínimo exacto
se obtiene por programación dinámica (Viterbi, 1967; Forney, 1973):

$$
D_x(s) = U(s) + \min_{s' \in \mathcal{S}_{x-1}} \big[D_{x-1}(s') + V(s', s)\big],
$$

con costo $O(W \cdot S^2)$, $W \approx 2\,000$ y $S$ casi siempre menor que 10.

**Frente a las alternativas.** El centroide de los píxeles oscuros por columna (el método anterior)
promedia el trazo con texto, retícula y filas vecinas. Los contornos activos tienen mínimos locales y
exigen inicialización. Una segmentación aprendida (U-Net o similares, como en las propuestas del
PhysioNet Challenge 2024 sobre digitalización de imágenes de ECG, Reyna et al., 2024) necesita trazos
rotulados, que este proyecto no tenía, aunque herramientas de generación sintética como ECG-Image-Kit
los vuelven obtenibles. La programación dinámica da el óptimo global de un criterio interpretable.

### 4.2 Lo que la formulación no captura

El trazo de ECG puede ser casi vertical en el QRS (pendientes de varios mV en decenas de ms). Con
tramos por columna, una pendiente que recorre muchos píxeles en una columna se representa como un tramo
largo, y la posición asignada (su centro o un extremo) introduce un error en el pico R. Además, cuando dos
filas se tocan (ondas grandes que invaden la fila vecina), $\mathcal{S}_x$ contiene tramos de ambas y la
penalización de salto puede no bastar. El rechazo por filas irregulares o cortadas es la defensa
práctica.

## 5. Escala: la ganancia como selección de modelo con consenso

Para cada fila $r$ y cada $G \in \mathcal{G}$, el lector busca un par de bordes que formen un pulso con
la altura esperada $G \cdot \hat\kappa$ px (con $\hat\kappa$ en px/mm de la retícula) y el ancho de unos
200 ms. Sea $A_r(G) \in \{0,1\}$ la detección. La ganancia de la hoja es la que reúne al menos dos
testigos:

$$
\hat G = \arg\max_{G} \sum_r A_r(G) \quad \text{si} \quad \max_G \sum_r A_r(G) \ge 2, \qquad
\hat G = 10 \text{ (anotado) en otro caso}.
$$

Si una fila produce un falso pulso para una ganancia dada con probabilidad $q$, y las filas son
independientes, aceptar con un solo testigo en $R$ filas falla con probabilidad $\approx 1 - (1-q)^R$,
mientras que exigir dos falla con $\approx \binom{R}{2} q^2$. Con $q = 0.05$ y $R = 6$: 0.26 contra 0.04.
El caso real de `Prueba3.jpg` (un rectángulo a 5 mm/mV en una sola fila) es exactamente el escenario que
la regla evita. La regla es un consenso al estilo de RANSAC con umbral de inliers igual a 2.

El valor por defecto cuando no hay pulsos es la fuente de error más grave que queda: una hoja a 2.5 mm/mV
sin pulsos visibles se leería con voltajes 4 veces menores, y la clasificación recibiría un ECG casi
plano. La compuerta de amplitud de `signal_quality.py` captura parte de esos casos; la nota «voltaje por
la cuadrícula» los hace visibles al médico.

## 6. Semántica: el formato como decisión con abstención

Con el número de filas $n_r$ el formato queda determinado salvo en $n_r = 6$, donde compiten
$3\times4+3$ y $6\times2$. El lector usa las marcas impresas de cambio de derivación como evidencia y se
abstiene si no hay suficiente. El costo asimétrico es el fundamento: una asignación errónea permuta las
derivaciones y contamina todas las características de forma silenciosa, mientras que la abstención es
visible.

Existe una comprobación de consistencia que no se implementó y que convertiría esta decisión en una
prueba estadística: las leyes de Einthoven y Goldberger imponen, para derivaciones simultáneas,

$$
\text{II}(t) = \text{I}(t) + \text{III}(t), \qquad \text{aVR}(t) + \text{aVL}(t) + \text{aVF}(t) = 0.
$$

En un formato $3\times4$ las derivaciones de una misma columna son simultáneas, así que los residuos
$r_1(t) = \text{II} - \text{I} - \text{III}$ y $r_2(t) = \text{aVR} + \text{aVL} + \text{aVF}$ deberían ser
ruido. Su energía relativa es un estadístico de prueba para «las derivaciones de los miembros están bien
asignadas», sin rótulos adicionales. Es la mejora de mayor valor por costo del lector.

## 7. Propagación del error de medición

La resolución física está limitada por la densidad de píxeles $\kappa$ (px/mm) de la imagen de trabajo
(unos 5 a 8 px/mm a 2 000 px de lado mayor):

$$
\Delta t = \frac{1}{\kappa\, v}, \qquad \Delta V = \frac{1}{\kappa\, G}.
$$

| $\kappa$ (px/mm) | $G$ (mm/mV) | $\Delta t$ por píxel | $\Delta V$ por píxel |
|---|---|---|---|
| 7.3 | 10 | 5.5 ms | 0.014 mV |
| 7.3 | 2.5 | 5.5 ms | 0.055 mV |
| 5.2 | 2.5 | 7.7 ms | 0.077 mV |

Dos consecuencias. A 2.5 mm/mV la onda P (típicamente 0.1 a 0.25 mV) ocupa de 2 a 5 píxeles de alto, lo
que explica que el PR y el eje P casi nunca se pudieran medir en las hojas del hospital. Y el error del
QRS medido (unos 10 ms) equivale a 1 o 2 píxeles: está cerca del piso de cuantización, así que mejorarlo
exige más resolución de trabajo, no mejor algoritmo. El QT corto (10 a 69 ms) no es cuantización sino
método: el equipo mide el QT global sobre las 12 derivaciones superpuestas, de la primera Q a la última
T, y el sistema lo mide por derivación.

## 8. La señal que recibe el modelo

Cada derivación se remuestrea a 500 puntos para el clasificador. En el formato $3\times4$ cada derivación
dura 2.5 s, lo que da 200 Hz; la tira de ritmo de 10 s queda a 50 Hz, con Nyquist en 25 Hz y aliasing del
QRS. Las mediciones clínicas usan remuestreo a 500 Hz; las características del clasificador derivadas de
la tira de ritmo heredan el aliasing (`rhythm_hr` llega a valores absurdos en el conjunto de datos). La
ablación sin fuga muestra que quitar la tira no empeora la exactitud (0.907), lo que sugiere eliminarla de
la representación.

## 9. Validación: del simulador a la foto

El banco sintético resuelve el problema de la verdad de referencia: genera latidos con ondas gaussianas y
derivaciones de miembros proyectando un vector cardiaco, de modo que intervalos y ejes se conocen por
construcción, y aplica degradaciones fotográficas. Su limitación es la brecha simulación-realidad: las
degradaciones son paramétricas y la morfología sintética es más regular que la real. Los resultados
deben leerse como una cota optimista de la robustez.

Las métricas usadas son operativas (hojas leídas, formato correcto, error de FC y QRS). La literatura de
digitalización usa también métricas de fidelidad de forma de onda, como la relación señal-ruido o la
correlación con la señal original. Con el banco sintético esas métricas son calculables y permitirían
comparar el lector con los métodos del PhysioNet Challenge 2024 en un terreno común.

| Evaluación | Verdad de referencia | Qué mide | Resultado |
|---|---|---|---|
| Banco sintético, 120 hojas | Exacta, por construcción | Lectura, formato, FC, QRS | 69 leídas, 65 en formato; FC mediana 1.1 lpm |
| Fotos reales, 20 | Lo impreso por el equipo (FC, QRS, QT, ejes) | Rechazo, lectura, mediciones | 2 de 2 rechazadas; 14 de 18 leídas; FC dentro de ±3 lpm en 6 de 7 |
| Conjunto de entrenamiento | Ninguna para la señal | Sólo que se lea | Lectura por el mismo lector desde 1.2.0 |

## 10. Agenda de investigación

| Pregunta | Diseño |
|---|---|
| ¿Cuánta fidelidad de forma de onda conserva el lector? | SNR y correlación por derivación en el banco sintético, con la misma métrica del PhysioNet Challenge 2024 |
| ¿Vale la pena una segmentación aprendida? | U-Net entrenada con hojas sintéticas, comparada con Viterbi en fotos reales con trazo rotulado a mano |
| ¿Cuántas derivaciones cruzadas pasan hoy? | Estadístico de Einthoven-Goldberger sobre las lecturas del conjunto y del banco |
| ¿El rechazo sesga por clase? | Tasa de rechazo por clase diagnóstica en el conjunto de entrenamiento |
| ¿Cuánto mejora el error con más resolución? | Repetir el banco a 3 000 y 4 000 px de lado mayor y medir error de QRS y onda P |

## 11. Preguntas de un comité doctoral

**¿Por qué no estimar una homografía completa de la hoja?** La retícula da ángulo y escala; la
perspectiva residual se corrige con una escala temporal por ventanas a lo largo de cada fila. Una
homografía completa exigiría ubicar con precisión cuatro esquinas de la hoja, que en una foto recortada
por el escáner del teléfono pueden no existir. La web sí resuelve una homografía de 8 incógnitas cuando
el médico marca las esquinas a mano.

**¿El rechazo tiene una tasa de error controlada?** No. Las compuertas son umbrales empíricos. Se
caracterizaron por su efecto en el banco y en las fotos reales, no por una tasa teórica.

**¿Qué tan sensible es el lector a sus parámetros?** No se hizo un análisis sistemático. Los umbrales
tienen origen documentado en el nivel 2, medidos sobre el banco y sobre 20 fotos reales; un análisis de
sensibilidad sobre el banco es directo y está pendiente.

## Lecturas de referencia

Lecturas para profundizar, citadas de memoria; conviene verificarlas antes de usarlas en un documento
formal.

- Forney, G. D. (1973). The Viterbi algorithm. *Proceedings of the IEEE*.
- Hartley, R., y Zisserman, A. (2004). *Multiple view geometry in computer vision* (2.ª ed.). Cambridge
  University Press.
- Reyna, M. A., et al. (2024). Digitization and classification of ECG images: The George B. Moody
  PhysioNet Challenge 2024. *Computing in Cardiology*.
- Serra, J. (1982). *Image analysis and mathematical morphology*. Academic Press.
- Shivashankara, K. K., et al. (2024). ECG-Image-Kit: A synthetic image generation toolbox to facilitate
  deep learning-based electrocardiogram digitization. *Physiological Measurement*.
- Viterbi, A. J. (1967). Error bounds for convolutional codes and an asymptotically optimum decoding
  algorithm. *IEEE Transactions on Information Theory*.
