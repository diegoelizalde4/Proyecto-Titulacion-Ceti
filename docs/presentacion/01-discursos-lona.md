# CardioDetect: discursos para explicar la lona

Discursos para la presentación del 18 de noviembre de 2026, frente a la lona de 120 × 90 cm. Cada
discurso viene en tres niveles, según quién se acerque:

| Nivel | Para quién | Cómo se reconoce |
|---|---|---|
| 1. Público general | Visitantes, familiares, alumnos de otras carreras, personal administrativo | Pregunta «¿qué hace?» o «¿para qué sirve?» |
| 2. Ingeniería | Profesores, ingenieros, alumnos de sistemas | Pregunta «¿con qué lo hicieron?» o «¿cómo funciona por dentro?» |
| 3. Posgrado | Sinodales con maestría o doctorado, investigadores | Pregunta por la validación, los datos, la estadística o el método |

Cada nivel tiene dos versiones: la de **un minuto**, para quien va de paso, y el **recorrido de unos
cuatro minutos**, que sigue la lona de izquierda a derecha. A ritmo tranquilo se dicen unas 130 palabras
por minuto; los textos están medidos con esa cuenta.

Las indicaciones entre corchetes y en cursiva (*[señala la figura 1]*) no se leen: dicen qué parte de la
lona señalar.

---

## Antes de empezar

**Las cifras que se dicen.** Son las de la evaluación sin fuga del 27 de septiembre, las mismas de la
lona. No usen el 96.8 % ni la sensibilidad de 1.0 que aparecían en documentos anteriores.

| Dato | Cifra para decir |
|---|---|
| Exactitud del modelo | 0.903, es decir, 90 de cada 100 aciertos, con 490 electrocardiogramas distintos |
| Infarto agudo | Reconoce 18 de 30: sensibilidad de 0.60 |
| Fotos reales | Leyó 14 de 18 hojas; rechazó las 2 imágenes que no eran electrocardiogramas |
| Frecuencia cardiaca | Dentro de ±3 latidos por minuto frente a lo impreso, en 6 de 7 fotos |
| Tiempo | De 2.1 a 4.6 segundos por foto; 3.1 de media |
| Pruebas | 512 pruebas automatizadas en verde |
| Problema | 189 210 muertes por enfermedades del corazón en México en 2023 (INEGI, 2024) |
| Lectura humana | 54 % de precisión mediana en médicos y 74.9 % en cardiólogos (Cook et al., 2020) |

**Lo que todavía no está en el repositorio.** La validación con el aplicativo (ventana del 19 al 30 de
octubre) aparecía «en curso» el 25 de octubre. Si ya tienen sus resultados, agréguenlos en el lugar
marcado con **[VALIDACIÓN]**. Si no, sáltense esa frase.

**Mapa de la lona.**

| Columna | Secciones | Qué señalar |
|---|---|---|
| Izquierda | Resumen, Problemática, Objetivos, Hipótesis | Las cifras en negritas de Problemática y las hipótesis H1 a H4 |
| Centro | Metodología (Fig. 1), Resultados | El diagrama de flujo y los seis recuadros de colores |
| Derecha | Figuras 2 y 3, Conclusiones, Referencias | La fila punteada en rojo de la matriz y la barra roja del infarto |

**Si usan la versión 2 de la lona** (`Lona-CardioDetect-v2`), el centro es sólo de resultados y las
figuras cambian de número. Los discursos sirven igual; sólo cambia dónde señalar.

| Columna | Secciones | Qué señalar |
|---|---|---|
| Izquierda | Igual que la versión 1 | Igual que la versión 1 |
| Centro | Resultados (cuatro recuadros con dibujos), ¿Se cumplieron los objetivos?, Resultados del modelo (Fig. 1 y 2) | «9 de cada 10» y «6 de cada 10», la tabla con Cumplido y Parcial, la matriz |
| Derecha | Metodología (Fig. 3) con los logos de las tecnologías, Conclusiones, Referencias | El diagrama de flujo y los logos |

| En los discursos dice | En la versión 2 es |
|---|---|
| Fig. 1 (proceso) | Fig. 3, columna derecha |
| Fig. 2 (matriz de confusión) | Fig. 1, centro abajo |
| Fig. 3 (datos de entrenamiento) | Fig. 2, centro abajo |
| Los seis recuadros de Resultados | Los cuatro recuadros con dibujos y la tabla de objetivos |

---

## Nivel 1. Público general

### Un minuto

> ¿Sabía que las enfermedades del corazón son la primera causa de muerte en México? Para
> detectarlas, el primer estudio es el electrocardiograma: esta hoja con rayas que registra la
> electricidad del corazón. *[señala la línea roja del encabezado]* El problema es que muchas clínicas
> todavía lo imprimen en papel y alguien con experiencia tiene que leerlo.
>
> Nosotros hicimos CardioDetect. El paciente le toma una foto a su electrocardiograma con el celular,
> nuestro sistema la convierte otra vez en señal, mide el ritmo y propone un posible diagnóstico. Y
> aquí está lo importante: esa propuesta nunca llega sola al paciente. Siempre la revisa un médico, que
> la aprueba, la corrige o la rechaza. Funciona como el corrector del celular: sugiere, pero usted
> decide.
>
> Hoy acierta 90 de cada 100 veces. ¿Le muestro cómo funciona?

### Recorrido de cuatro minutos

**1. El problema** *[columna izquierda, Problemática]*

> El electrocardiograma es como una grabación de la electricidad del corazón. Cada latido deja una
> figura en el papel, y un médico entrenado sabe leer en esas figuras si hubo un infarto o si el ritmo
> está mal. Pero leerlo bien es difícil: un estudio que juntó muchas investigaciones encontró que los
> médicos en general aciertan alrededor de la mitad de las veces, y los cardiólogos, tres de cada
> cuatro. *[señala 54 % y 74.9 %]* Y en muchas clínicas la hoja sale impresa y espera a que alguien la
> lea.

**2. La idea** *[Resumen y Objetivos]*

> Lo que hicimos fue un sistema que lee esa hoja desde una foto. Piense en una partitura: la hoja del
> electrocardiograma es la partitura, y nuestro sistema la convierte otra vez en música que la
> computadora puede «escuchar». Con esa señal mide cuántas veces late el corazón por minuto y cuánto
> dura cada parte del latido, y propone uno de cuatro resultados: infarto agudo, latido anormal,
> infarto antiguo o normal.

**3. Cómo lo hace** *[centro, Fig. 1]*

> Este diagrama es el camino completo. *[recorre la figura con el dedo]* El paciente toma la foto. El
> sistema primero busca los cuadritos del papel, porque esos cuadritos son una regla impresa: igual
> que mediría una mesa con cinta métrica, aquí medimos los latidos con los cuadritos. Si la foto no es
> un electrocardiograma o está muy borrosa, el sistema no adivina: pide otra foto. Es como un cajero que
> prefiere decirle «no le entendí, repítamelo» antes que darle mal el cambio.
>
> Si la foto sirve, la computadora calcula las medidas y un modelo de inteligencia artificial propone
> el resultado. *[señala el recuadro rojo]* Y aquí entra el médico: él autoriza, corrige o rechaza.
> Sólo después el paciente ve su resultado. La inteligencia artificial es el copiloto; el médico
> siempre maneja.

**4. Qué tan bien funciona** *[Resultados]*

> Lo probamos con 490 electrocardiogramas distintos y acertó 90 de cada 100. *[señala 0.903]* Con
> fotos reales tomadas con celular leyó 14 de 18 hojas, y las dos fotos que no eran electrocardiogramas
> las rechazó. *[señala 14 de 18 y 2 de 2]* La frecuencia del corazón que calcula se parece a la que
> imprime el aparato: la diferencia es de unos 3 latidos por minuto.
>
> También le decimos con honestidad dónde falla. *[señala 0.60 en rojo]* De cada 10 infartos agudos,
> reconoce 6. Por eso nunca decide solo: el médico revisa cada caso. **[VALIDACIÓN: «Además, médicos
> lo probaron con el aplicativo y…»]**

**5. Lo que aprendimos** *[Conclusiones]*

> Aprendimos dos cosas. La primera: los datos con que se entrena una inteligencia artificial pueden
> engañar. Descubrimos que muchas imágenes de nuestros datos estaban repetidas, y eso hacía que el
> sistema pareciera mejor de lo que era: es como estudiar con las mismas preguntas del examen; sacas
> 10, pero no aprendiste. Lo corregimos y por eso hoy damos la cifra real. La segunda: es mejor que el
> sistema diga «no puedo leer esta foto» a que dé un resultado equivocado.

**Cierre**

> Está funcionando en la nube, con una página para el médico y una aplicación para el paciente. ¿Quiere
> que le enseñe cómo se ve en el celular?

### Analogías de apoyo

Úsenlas si alguien no entendió una parte.

| Concepto | Analogía |
|---|---|
| Electrocardiograma | La grabación de la electricidad del corazón; cada latido deja su figura, como cada nota en una partitura |
| Papel milimétrico | Una regla impresa en la hoja: los cuadritos permiten medir tiempo y voltaje |
| Pulso de calibración (el escalón al inicio de la hoja) | La escala de un mapa: dice cuánto vale cada centímetro |
| Reconstruir la señal | Pasar la foto de una partitura a música que se puede escuchar |
| Modelo de IA (XGBoost) | Un comité de 1 600 preguntas sencillas; cada pregunta corrige lo que las anteriores se equivocaron |
| Médico en el ciclo | El corrector del celular: sugiere, pero la persona decide |
| Rechazar una foto | El cajero que pide que le repitan antes de dar mal el cambio |
| Datos repetidos | Estudiar con las mismas preguntas del examen |
| La nube (Azure) | Rentar un local en una plaza en vez de construir el edificio |
| Segundo factor de acceso | Como el token del banco: además de la contraseña, un código del celular |

---

## Nivel 2. Ingeniería

### Un minuto

> CardioDetect es una plataforma de apoyo al diagnóstico que clasifica electrocardiogramas de 12
> derivaciones a partir de una fotografía de la hoja impresa. El servicio de IA en Python usa visión
> artificial clásica para reconstruir la señal en milivoltios y segundos, guiándose por la cuadrícula
> del papel y el pulso de calibración. Sobre esa señal mide frecuencia, PR, QRS, QT y ejes, extrae 299
> características con NeuroKit2 y clasifica en cuatro clases con XGBoost.
>
> La propuesta pasa obligatoriamente por el médico, que la valida en un panel web en React; el paciente
> usa una app Android en React Native. El backend es Node.js con Express y PostgreSQL, y todo corre en
> Azure Container Apps.
>
> Evaluado sin fuga de datos, el modelo tiene 0.903 de exactitud; su punto débil es el infarto agudo,
> con sensibilidad de 0.60.

### Recorrido de cuatro minutos

**1. Problema y requisito** *[Problemática, Objetivos]*

> El punto de partida es que muchas clínicas tienen electrocardiógrafos que sólo imprimen. Las
> herramientas comerciales de interpretación automática necesitan la señal digital del equipo, así que
> no sirven ahí. Nuestro requisito fue trabajar con lo que hay: una foto de celular de la hoja.

**2. El lector de fotos** *[Fig. 1, primera fila]*

> La parte más difícil fue leer la foto. No usamos una red neuronal para eso, porque no existe un
> conjunto etiquetado de trazos para entrenarla y porque el médico necesita ver cómo se leyó la hoja.
> El lector encuentra el periodo de la cuadrícula por autocorrelación, endereza la imagen, separa la
> tinta del trazo, sigue cada fila con programación dinámica tipo Viterbi, detecta el formato de la
> hoja y mide la ganancia con el pulso de calibración. Si alguna compuerta falla, por ejemplo no hay
> papel milimétrico, responde con un motivo de rechazo en lugar de una predicción.

**3. El modelo** *[Fig. 1, segunda fila]*

> Con la señal en unidades físicas medimos los intervalos y calculamos 23 descriptores por cada una de
> las 13 señales: las 12 derivaciones y la tira de ritmo. Son 299 características. El clasificador es
> XGBoost multiclase con 1 600 árboles de profundidad 4 y pesos por clase, porque el conjunto está
> desbalanceado. Lo preferimos sobre una red profunda porque sólo tenemos 490 ECG distintos, porque
> acepta faltantes sin imputar, clasifica en milisegundos en CPU y se explica con SHAP.

**4. Resultados** *[Resultados y Fig. 2]*

> Validación cruzada 5 × 5 contando cada ECG una sola vez: 0.903 de exactitud y ROC-AUC macro de 0.987.
> *[señala la matriz]* La fila marcada en rojo es el infarto agudo: 18 de 30. Con fotos reales el
> lector leyó 14 de 18 hojas en su formato correcto y rechazó las dos que no eran ECG. La frecuencia
> quedó dentro de ±3 lpm en 6 de 7 fotos y el QRS dentro de 11 ms; el QT sale corto, de 10 a 69 ms,
> porque el equipo mide un QT global y nosotros lo medimos derivación por derivación. **[VALIDACIÓN]**

**5. El sistema completo** *[Fig. 1, tercera fila]*

> El backend orquesta el flujo: guarda la imagen en Blob Storage, llama al servicio de IA por red
> interna con una clave de servicio, y el resultado queda pendiente hasta que el médico lo valida; el
> paciente no recibe el prediagnóstico de la IA. Hay autenticación en dos pasos con TOTP, roles,
> bitácora, recetas firmadas con una contraseña de firma y alertas en tiempo real cuando un estudio es
> de riesgo alto. Son 512 pruebas automatizadas en integración continua.

**6. Lecciones** *[Conclusiones, Fig. 3]*

> *[señala la Fig. 3]* El conjunto de datos tenía 927 imágenes, pero sólo 490 distintas; los infartos
> eran 30 archivos repetidos ocho veces. Nuestra primera partición fue por imagen, así que había copias
> de la prueba en el entrenamiento y la exactitud aparecía en 0.97. Al partir por archivo bajó a 0.90.
> También encontramos un desfase entre entrenamiento y servicio que bajaba la exactitud real a 0.81; desde
> la versión 1.2.0 las dos rutas usan exactamente el mismo lector. La lección es partir por archivo o por
> paciente y probar pronto con datos de campo.

**Cierre**

> Lo que falta para un uso clínico está identificado: más clases diagnósticas, validación con datos de
> otros hospitales y un piloto. ¿Le muestro el flujo en el panel del médico?

---

## Nivel 3. Posgrado

### Un minuto

> CardioDetect aborda la interpretación de electrocardiogramas impresos cuando no hay señal digital. La
> fotografía se digitaliza con un pipeline determinista guiado por el papel: estimación del periodo de la
> cuadrícula por autocorrelación, seguimiento del trazo por programación dinámica y escala de voltaje por
> el pulso de calibración. La clasificación usa un ensamble de árboles potenciados sobre 299
> descriptores morfológicos y clínicos, con el médico como decisor final.
>
> El resultado que defendemos es el de una evaluación sin fuga, después de encontrar que el conjunto
> público repite archivos: exactitud de 0.903 ± 0.019 en validación cruzada 5 × 5 por ECG único, y
> sensibilidad para infarto agudo de 0.60, con un intervalo de 0.41 a 0.77 porque sólo hay 30 casos
> distintos. Un experimento de control muestra que el modelo aprende morfología y no artefactos de la
> adquisición.

### Recorrido de cuatro a cinco minutos

**1. Pregunta de investigación** *[Problemática, Hipótesis]*

> La pregunta fue si una fotografía conserva suficiente información diagnóstica para clasificar en
> cuatro clases, y si un sistema así puede integrarse a la práctica sin sustituir el juicio clínico.
> *[señala H1 a H4]* La planteamos como cuatro hipótesis falsables, cada una con su criterio: H1
> exactitud de al menos 0.85 y sensibilidad para infarto de al menos 0.95; H2 que el modelo aprende la
> morfología y no rasgos de adquisición; H3 que guiarse por el papel permite rechazar lo que no es ECG
> sin rechazar estudios legítimos; H4 que las mediciones sobre la foto se acercan a las impresas.

**2. Digitalización** *[Fig. 1]*

> Elegimos visión clásica por tres razones: no hay conjunto rotulado de trazos para supervisar una
> segmentación, el médico necesita trazabilidad de cada paso y el costo de inferencia debía caber en
> CPU. El seguimiento del trazo es un Viterbi con complejidad O(W · S²), con unas 2 000 columnas y casi
> siempre menos de 10 tramos de tinta por columna. La ganancia se estima buscando el pulso de
> calibración en cuatro ganancias posibles, lo que permitió leer hojas a 2.5 mm/mV que no existían en
> el entrenamiento.

**3. Diseño de la evaluación** *[Resultados, Fig. 2 y 3]*

> *[señala la Fig. 3]* El hallazgo metodológico central es este: 927 imágenes son 490 archivos
> distintos, y cada infarto aparece ocho veces. La partición original por imagen dejó 119 de 186
> imágenes de prueba con su copia en entrenamiento. Lo detectamos porque dos imágenes de prueba tenían
> probabilidades idénticas, y lo confirmamos por MD5. Reevaluamos con tres protocolos sin fuga. La
> exactitud fuera de pliegue es 0.904, con intervalo de Wilson de 0.875 a 0.927; MCC de 0.853 y error
> de calibración esperado de 0.031. Frente a regresión logística, MLP y SVM la diferencia no es
> significativa con la prueba t corregida de Nadeau y Bengio; frente a Random Forest sí, con p de 0.033.
> Una prueba de permutación con 50 barajados da p = 1/51.

**4. Validez** *[Resultados, chips de hipótesis]*

> Para H2 entrenamos modelos de control: sólo con rasgos de calibración el modelo queda cerca del azar,
> y sólo con morfología iguala al completo, 0.906 frente a 0.903. H1 se cumple en parte: la exactitud
> sí, la sensibilidad para infarto no, y el AUC de esa clase es 0.99, así que el problema es el punto de
> corte con pocos positivos más que el orden. Con umbral de 0.2 la sensibilidad sube a 0.83, pero esa
> cifra es optimista mientras el umbral no se fije con validación anidada. H3 se cumple: 2 de 2 imágenes
> ajenas rechazadas y 14 de 18 hojas leídas. H4 se cumple para frecuencia y QRS y se refuta para el QT
> con el método actual. **[VALIDACIÓN]**

**5. Amenazas a la validez y trabajo futuro** *[Conclusiones]*

> Las amenazas principales son un solo origen de datos, sin identificador de paciente, con escaneos
> limpios y no fotos; un desplazamiento de dominio que sólo medimos en lectura, no en clasificación,
> porque las fotos reales no tienen diagnóstico confirmado; y un espacio de clases que el propio
> cardiólogo en formación que entrevistamos consideró insuficiente. Lo siguiente es reentrenar con
> partición agrupada por archivo, fijar el umbral de infarto con validación anidada, ampliar clases con
> PTB-XL y hacer una validación externa prospectiva.

**Cierre**

> Lo que dejamos resuelto es la parte de ingeniería: convertir una fotografía en una señal confiable y
> declarar con claridad cuándo no lo es. ¿Quiere ver el detalle de la evaluación o de la lectura de la
> hoja?

---

## Cómo cambiar de nivel en la conversación

- **Si la persona asiente pero no pregunta,** quédense en el nivel 1 y ofrezcan la demostración.
- **Si pregunta «¿con qué lo hicieron?»,** pasen al nivel 2 desde el punto 2 (el lector de fotos).
- **Si pregunta por datos, validación cruzada o estadística,** pasen al nivel 3 desde el punto 3.
- **Si pregunta por el 0.60,** respondan con la cifra, el motivo (30 infartos distintos) y la salvaguarda
  (el médico revisa todo). No lo minimicen: es la limitación que más credibilidad da al proyecto.
- **Si alguien menciona una cifra vieja (96.8 %),** expliquen la fuga con la analogía del examen y den
  la cifra real.

## Frases de cierre útiles

- «La inteligencia artificial propone, el médico decide.»
- «Preferimos que el sistema diga "no puedo leer esta foto" a que se equivoque en silencio.»
- «La cifra que damos es la real, después de quitar los datos repetidos.»
- «Lo que falta para usarlo en un hospital está identificado: más clases, más hospitales y un piloto.»
