# El módulo de inteligencia artificial, explicado para cualquier persona

> **Nivel 1 de 3: básico.** Para quien no estudió ingeniería ni medicina. Explica qué hace la
> inteligencia artificial de CardioDetect, cómo se construyó y qué tan bien funciona, con ejemplos de
> la vida diaria. El mismo tema en los otros niveles: **nivel 2, ingeniería**,
> `docs/ia/CardioDetect_Modulo_IA.md`; **nivel 3, posgrado**, `docs/niveles/posgrado/10-modulo-de-ia.md`.
> Estado al 6 de noviembre de 2026: el modelo en servicio es el 1.2.0, el mismo desde el 24 de
> septiembre.

## En una frase

La inteligencia artificial de CardioDetect mira la foto de un electrocardiograma impreso, la convierte
otra vez en la señal eléctrica del corazón, mide lo que mediría un médico y propone uno de cuatro
diagnósticos, que después un médico revisa.

## Palabras que vas a encontrar

| Palabra | Qué significa | Para imaginarlo |
|---|---|---|
| Electrocardiograma (ECG) | Registro de la actividad eléctrica del corazón en una hoja | Una grabación de la «electricidad» de cada latido |
| Derivación | Cada una de las 12 vistas del corazón que toma el aparato | Doce cámaras de seguridad que graban el mismo cuarto desde ángulos distintos |
| Papel milimétrico | La cuadrícula rosa de la hoja | Una regla impresa en todo el papel |
| Ganancia | Cuántos milímetros mide en la hoja un milivoltio | El zoom vertical de la hoja |
| Pulso de calibración | El escalón rectangular que imprime el aparato al inicio | La escala de un mapa: dice cuánto vale cada centímetro |
| Señal | La curva del voltaje contra el tiempo | La música; la hoja impresa es su partitura |
| Característica | Un número que describe algo de la señal | Un dato de la ficha de un jugador: estatura, velocidad |
| Modelo | El programa que aprendió a clasificar con ejemplos | Un estudiante que aprendió viendo casos resueltos |
| Entrenar | Enseñarle al modelo con ejemplos de respuesta conocida | Estudiar con exámenes resueltos |
| Probar | Medir qué tan bien responde casos que no vio | El examen final |
| Exactitud | De cada 100 casos, cuántos acierta | La calificación del examen |
| Sensibilidad | De cada 100 enfermos de un tipo, a cuántos reconoce | Qué tanto encuentra a los que sí están enfermos |
| Prediagnóstico | La propuesta de la IA, antes de que la revise el médico | Un borrador que espera la firma del jefe |

## 1. El problema que resuelve

Un electrocardiograma registra la electricidad que hace latir al corazón. Cada latido deja en el papel
una figura con picos y valles, y cada parte de esa figura tiene un nombre (onda P, complejo QRS, onda
T). Un médico entrenado mira esas figuras en las 12 derivaciones y reconoce si hubo un infarto, si el
ritmo es irregular o si todo está normal.

Hay dos dificultades. Leer un ECG bien requiere mucha práctica: un análisis de muchos estudios
encontró que los médicos aciertan alrededor del 54 % de las veces y los cardiólogos alrededor del 75 %
(Cook et al., 2020). Y en muchas clínicas el aparato sólo imprime la hoja; no guarda la señal en un
archivo que una computadora pueda leer.

La IA de CardioDetect ataca la segunda dificultad y ayuda con la primera: lee la hoja desde una foto y
le da al médico una propuesta, con las medidas y con las partes de la hoja donde vio algo raro.

## 2. Dos trabajos separados: leer y clasificar

El equipo dividió el problema en dos partes que no se mezclan, como en una oficina donde una persona
captura los datos de un formulario en papel y otra persona los analiza:

```mermaid
flowchart LR
  A[Foto de la hoja] --> B[Leer la hoja<br/>visión artificial]
  B --> C[Señal en milivoltios<br/>y segundos]
  C --> D[Medidas del latido]
  C --> E[299 números que<br/>describen la señal]
  E --> F[Modelo XGBoost<br/>propone 1 de 4]
  F --> G[El médico revisa]
```

La primera parte, **leer la hoja**, usa visión artificial clásica: reglas de geometría y de
procesamiento de imágenes, escritas paso por paso. La segunda, **clasificar**, usa aprendizaje
automático: un modelo que aprendió de ejemplos.

¿Por qué no una sola inteligencia artificial que vea la foto y diga el diagnóstico? Por tres razones.
Para que una red neuronal aprenda a ver fotos de ECG se necesitan decenas de miles de ejemplos, y
teníamos 490 electrocardiogramas distintos. Además, el médico necesita ver cómo se leyó la hoja; con una
red de ese tipo, el razonamiento queda escondido entre millones de números. Y la lectura paso por paso
permite medir la frecuencia y los intervalos, cosa que una red que sólo da una etiqueta no hace.

## 3. Leer la hoja, paso por paso

### 3.1 La foto llega

La foto la toma el paciente o el médico. En la app, el escáner de documentos del teléfono detecta los
bordes de la hoja y la recorta, igual que las apps que escanean recibos. Así la foto llega casi de
frente y sin la mesa alrededor.

### 3.2 Encontrar la cuadrícula

Lo primero que busca el sistema son los cuadritos del papel. Todo ECG impreso trae su propia regla: la
línea fina está a 1 mm y la gruesa a 5 mm. El sistema busca un patrón que se repite a la misma
distancia en toda la hoja, como cuando uno reconoce un piso de azulejos aunque la foto esté chueca.

Encontrar la cuadrícula da tres cosas a la vez:

1. **El ángulo.** Si las líneas están inclinadas, la foto está chueca y se endereza.
2. **La escala.** Cuántos píxeles de la foto mide un milímetro del papel.
3. **Una prueba de identidad.** Una cara, un paisaje o la captura de un chat no tienen una cuadrícula
   regular. Si no hay cuadrícula, no es un electrocardiograma.

Esta prueba existe por un caso real. Antes del 23 de septiembre, alguien subió la foto de una cara y el
lector de entonces la tomó como un electrocardiograma: confundió una ceja con un trazo. El lector actual
se construyó alrededor de la cuadrícula para que eso no vuelva a pasar.

### 3.3 Separar la tinta

Después separa el trazo negro de todo lo demás: la cuadrícula rosa, las sombras y el texto impreso. Es
como pasar un marcatextos sólo por la línea del electrocardiograma.

### 3.4 Seguir el trazo

En cada fila de la hoja hay una línea que sube y baja. Seguirla parece fácil, pero en una foto la línea
se cruza con letras, con la cuadrícula y a veces con la fila de arriba. El sistema la sigue columna por
columna y, en cada paso, escoge el pedacito de tinta que mejor continúa el camino, como un GPS que
escoge la ruta más continua y no se brinca a otra calle. La técnica se llama programación dinámica, y
su gracia es que no decide paso por paso a ciegas: compara caminos completos y se queda con el más
coherente.

### 3.5 Reconocer el formato de la hoja

No todas las hojas acomodan igual las 12 derivaciones. La más común tiene 3 filas de 4 derivaciones y
una tira larga abajo (se escribe 3×4+1). Las hojas del hospital que subieron nuestros usuarios tenían 3
tiras largas (3×4+3), y otras vienen en 6 filas de 2. El sistema cuenta las filas, busca las marcas
impresas donde cambia de derivación y así sabe cuál es cuál, como quien reconoce el orden de las fotos
de un álbum por cómo están pegadas.

Este paso importa mucho. Si el sistema confundiera la derivación V2 con la V3, todo lo demás estaría
mal aunque la línea se leyera perfecta.

### 3.6 El pulso de calibración

Al inicio de cada fila, el aparato imprime un escalón rectangular. Ese escalón mide lo que mide un
milivoltio en esa hoja. Es la escala del mapa. Casi siempre 1 milivoltio son 10 mm, pero un equipo del
hospital imprimía a 2.5 mm por milivoltio, cuatro veces más chico. El sistema prueba cuatro escalas
posibles y se queda con la que coincide con el escalón. Gracias a eso leyó hojas de un formato que nunca
había visto al entrenar.

### 3.7 De la foto a la señal

Con la escala del tiempo (el papel avanza 25 mm por segundo) y la del voltaje, el sistema convierte la
línea dibujada en números: cuánto voltaje hay en cada instante. Es pasar la partitura a música. Ahora la
señal significa lo mismo si la foto se tomó de cerca o de lejos, con un teléfono caro o uno barato.

### 3.8 Cuando no puede leer, lo dice

En cada paso hay una revisión. Si no hay cuadrícula, si no aparecen las filas o si el formato es dudoso,
el sistema responde con el motivo y no da diagnóstico. Es un cajero que prefiere decir «no le entendí,
repítamelo» a dar mal el cambio. La regla quedó escrita en el código: nombrar mal las derivaciones es
peor que pedir otra foto.

La regla se midió. Con 120 hojas de prueba fotografiadas, la versión anterior leía 98 pero confundía
las derivaciones en 10. La versión actual lee 69 y las confunde en 4. Lee menos hojas, pero se equivoca
menos al leerlas, y el equipo decidió que eso era mejor para un uso médico.

## 4. Las medidas del latido

Con la señal reconstruida, el sistema mide lo mismo que imprime un electrocardiógrafo en la parte de
arriba del reporte:

| Medida | Qué es | Para imaginarlo |
|---|---|---|
| Frecuencia cardiaca (FC) | Latidos por minuto | Contar los pasos de alguien que camina |
| PR | Lo que tarda la señal en pasar de las cavidades de arriba (aurículas) a las de abajo (ventrículos) | El tiempo que tarda el elevador en bajar del piso de arriba al de abajo |
| QRS | Lo que dura la contracción principal | Lo que dura el golpe del martillo |
| QT | Desde que los ventrículos se activan hasta que se recargan | El ciclo completo de disparar y volver a cargar |
| QTc | El QT corregido por la frecuencia, con tres fórmulas (Bazett, Hodges y Fridericia) | Comparar tiempos de carrera ajustando por la pendiente del camino |
| Ejes | Hacia dónde apunta la electricidad del corazón | Una brújula que dice la dirección principal |

Además compara cada derivación contra lo que se ve en los electrocardiogramas normales. Si algo se sale
mucho, tres desviaciones o más de lo normal, marca esa derivación en la foto con un recuadro, para que
el médico vaya directo a ella.

¿Qué tan exactas son esas medidas? Contra lo que imprimió el electrocardiógrafo en hojas reales, la
frecuencia salió dentro de unos 3 latidos por minuto en 6 de 7 fotos y el QRS dentro de 11 milésimas de
segundo. El QT salió más corto, de 10 a 69 milésimas, porque el aparato lo mide juntando las 12
derivaciones y nuestro sistema lo mide derivación por derivación. Por eso la pantalla del médico dice
que, si la hoja trae las medidas del aparato, esas son más exactas.

## 5. Describir la señal con números

El modelo no ve la foto: ve números. De cada derivación se calculan 23 datos: 14 que describen la forma
de la curva (qué tan alta, qué tan variable, cuánta energía tiene) y 9 clínicos (por ejemplo, la altura
del segmento ST, que se eleva en un infarto agudo). Como hay 12 derivaciones más la tira larga de ritmo,
son 13 señales por 23 datos: 299 números por electrocardiograma.

Es como la ficha de un jugador de futbol: estatura, velocidad, goles, pases. Con la ficha completa, un
entrenador puede decir en qué posición juega sin verlo jugar. Para calcular los datos clínicos se usó
NeuroKit2, una librería científica que localiza las ondas de cada latido.

## 6. El modelo que propone el diagnóstico

### 6.1 Un árbol de decisión

Un árbol de decisión es un juego de 20 preguntas. «¿El segmento ST en la derivación aVF está elevado más
de cierto valor?» Si sí, va por un lado; si no, por otro. Al final de las preguntas hay una respuesta.

### 6.2 Muchos árboles que se corrigen entre sí

Un solo árbol se equivoca seguido. XGBoost, el modelo que usamos, construye 1 600 árboles pequeños, de
cuatro preguntas cada uno, uno después de otro. Cada árbol nuevo se fija en los casos donde los
anteriores se equivocaron y trata de corregirlos, como un grupo de estudio donde cada quien revisa los
errores del anterior. La respuesta final suma lo que dicen todos.

Al terminar, el modelo da una probabilidad para cada una de las cuatro clases: por ejemplo, 85 % infarto
agudo, 10 % latido anormal, 4 % historial de infarto y 1 % normal. La de mayor probabilidad es el
prediagnóstico, y el médico ve los cuatro porcentajes.

### 6.3 Las cuatro clases

| Clave | Nombre | Qué significa |
|---|---|---|
| MI | Infarto agudo de miocardio | Un infarto que está ocurriendo; es la urgencia |
| HB | Latido anormal | Arritmias: latidos fuera de ritmo |
| PMI | Historial de infarto | El corazón quedó con la marca de un infarto anterior |
| Normal | Normal | Sin hallazgos de las otras tres |

### 6.4 Darle más peso a lo que casi no aparece

En los datos había 232 electrocardiogramas de latido anormal y sólo 30 de infarto agudo. Si el modelo
aprendiera sin ajuste, casi nunca diría «infarto», porque casi nunca lo ve. Por eso cada infarto pesa
más al aprender, unas ocho veces lo que pesa un latido anormal, igual que en una votación donde el voto
de un grupo pequeño se multiplica para que se escuche.

### 6.5 Por qué este modelo

Se comparó contra otros cinco tipos de modelo con los mismos datos. XGBoost quedó primero en
exactitud, empatado en la práctica con otros tres. Se eligió porque funciona con datos faltantes,
ocupa poco (1.5 MB), responde en milésimas de segundo sin tarjeta gráfica y permite explicar qué datos
pesaron en cada decisión.

## 7. Cómo se sabe si funciona

### 7.1 El examen

Para saber si un estudiante aprendió, se le examina con preguntas que no vio. Con un modelo es igual:
se separan algunos electrocardiogramas, no se usan para enseñarle y después se le pregunta por ellos.

Un solo examen puede salir bien por suerte. Por eso se usó **validación cruzada 5 × 5**: los datos se
parten en cinco grupos, cada grupo sirve de examen una vez mientras los otros cuatro enseñan, y todo eso
se repite cinco veces con grupos distintos. Son 25 exámenes, y se reporta el promedio.

### 7.2 El hallazgo de los datos repetidos

Ésta es la parte más importante del proyecto, y la contamos tal cual.

Al principio, el modelo parecía acertar el 97 % de las veces. El 27 de septiembre, revisando resultados,
el equipo vio dos imágenes de prueba con exactamente las mismas probabilidades. Eso no debería pasar con
dos electrocardiogramas distintos. Al comparar los archivos byte por byte resultó que eran el mismo
archivo con dos nombres.

Revisando todo el conjunto: de 927 imágenes, sólo 490 eran distintas. Cada infarto agudo aparecía ocho
veces. Y como el examen se había armado escogiendo imágenes al azar, muchas preguntas del examen eran
copias exactas de las que el modelo había visto al estudiar: 119 de 186.

Es como estudiar con las mismas preguntas del examen. Sacas 10, pero no aprendiste. El equipo repitió
toda la evaluación contando cada electrocardiograma una sola vez, y la calificación real quedó en 90.

| Cifra | Con los repetidos | Real, sin repetidos |
|---|---|---|
| Exactitud | 97 de cada 100 | 90 de cada 100 |
| Infartos agudos reconocidos | 100 % | 60 %, es decir 18 de 30 |

El modelo no cambió: cambió lo que sabemos de él. La lección para cualquier proyecto de inteligencia
artificial es revisar los duplicados antes de armar el examen.

### 7.3 Los resultados reales

| Clase | De cada 10, reconoce |
|---|---|
| Latido anormal | 9 o 10 (sensibilidad 0.95) |
| Normal | 9 o 10 (0.95) |
| Historial de infarto | 8 (0.81) |
| Infarto agudo | 6 (0.60) |

El infarto agudo es el punto débil, por una razón sencilla: sólo había 30 infartos distintos para
aprender. Con tan pocos casos, además, la cifra es incierta: el valor real podría estar entre 41 % y 77 %.

Hay un detalle curioso. El modelo casi siempre le da más probabilidad de infarto a un infarto que a un
caso que no lo es; sabe ordenar. Pero con pocos ejemplos esa probabilidad se queda en 20 % a 50 %, y
otra clase gana la votación. Es como un alumno que sospecha la respuesta correcta pero no se atreve a
marcarla. Si se le dijera «marca infarto en cuanto tengas un 20 % de sospecha», reconocería unos 8 de 10,
a cambio de algunas falsas alarmas. Esa regla todavía no se aplica, porque hay que calcularla con un
método más estricto para no engañarnos otra vez.

### 7.4 ¿Aprende del corazón o hace trampa?

Un modelo puede sacar buena calificación por la razón equivocada, como un alumno que adivina por el
color de la hoja del examen. El equipo lo revisó de tres formas:

1. Entrenó un modelo sólo con datos de cómo se tomó la foto (escala, tamaño, márgenes). Ese modelo
   acertó casi como si adivinara. Entonces la forma de tomar la foto no basta para acertar.
2. Entrenó otro sólo con la forma de las ondas del corazón. Acertó igual que el modelo completo: 0.906
   contra 0.903. La forma del latido es lo que sostiene la clasificación.
3. Revisó qué datos pesan más en cada decisión (una técnica llamada SHAP). Para el infarto agudo pesa
   la elevación del segmento ST en la derivación aVF, que es justo lo que busca un cardiólogo.

### 7.5 El atleta y el balón

En septiembre se encontró otro problema. El modelo de junio había aprendido con números calculados por
una versión del programa, pero en el servidor recibía números calculados por una versión más nueva. Es
como entrenar a un atleta con un balón y hacerlo jugar el partido con otro. Su exactitud real había
bajado a 81 %. Desde la versión 1.2.0, el programa que prepara los datos para aprender y el que los
prepara en el servidor son exactamente el mismo, así que eso ya no puede pasar.

### 7.6 Con fotos de verdad

Se probó con las 20 fotos que los usuarios subieron desde la app entre el 13 y el 23 de septiembre. Dos
no eran electrocardiogramas (una cara y la captura de un video) y las dos se rechazaron. De las 18
hojas, se leyeron 14 en su formato correcto, incluida una hoja doblada, y las otras 4 se rechazaron con
su motivo. Lo que todavía no se sabe es cuántas de esas fotos clasifica bien, porque no tienen un
diagnóstico confirmado por un cardiólogo.

## 8. Dónde vive la IA

La IA es un pequeño servidor que corre en la nube de Microsoft (Azure), dentro de un contenedor: una
caja estándar que lleva el programa y todo lo que necesita, como un contenedor de barco que se sube a
cualquier barco. Nadie puede llamarla desde internet; sólo el backend de CardioDetect, por una red
interna y con una clave. Tarda en promedio 3.1 segundos por foto. Casi todo ese tiempo es leer la hoja;
el modelo decide en 13 milésimas de segundo.

## 9. El médico siempre decide

La IA nunca da el diagnóstico final. El médico ve la foto, la cuadrícula que encontró el sistema, la
señal reconstruida, las medidas y los cuatro porcentajes, y decide: autoriza, niega o corrige. Si
corrige, puede elegir otra clase o una nueva categoría y marcar en qué derivaciones vio el problema.
Esas correcciones son la materia prima para enseñarle mejor a un modelo futuro.

El paciente no ve lo que dijo la IA. Sólo ve el diagnóstico cuando su médico ya lo revisó.

## 10. Lo que falta

- **Más enfermedades.** Hoy son cuatro clases porque son las del conjunto de datos público. Un médico
  que se forma como cardiólogo nos dijo que para usarlo de verdad hacen falta otras arritmias y
  alteraciones de la conducción.
- **Más infartos para aprender.** Con 30 casos no se puede llegar a reconocer 95 de cada 100, que era
  la meta.
- **Datos de otros hospitales.** Todo el aprendizaje viene de un solo hospital.
- **Fotos con diagnóstico confirmado.** Para saber cuánto acierta con fotos de celular.
- **Un QT más exacto.** Medirlo juntando las 12 derivaciones, como el aparato.

## Preguntas frecuentes

**¿La IA aprende sola mientras la usan?** No. El modelo está fijo; sólo cambia cuando el equipo lo
vuelve a entrenar. Las correcciones de los médicos se guardan para ese siguiente entrenamiento.

**¿Por qué 90 % y no 100 %?** Ningún método, humano o máquina, acierta siempre. Lo importante es saber
dónde falla, y para eso el médico revisa cada caso.

**¿Funciona con cualquier celular?** Funciona con fotos de teléfonos comunes, siempre que se vea la
hoja completa, de frente y con buena luz. Si la foto no sirve, el sistema lo dice.

**¿Qué pasa si la foto está doblada?** Una de las fotos reales estaba doblada y se leyó bien. Si el
doblez corta una fila, el sistema la rechaza.

## Para seguir

- **Nivel 2, ingeniería:** `docs/ia/CardioDetect_Modulo_IA.md`, con cada etapa, sus parámetros, las
  librerías y las funciones del código.
- **Nivel 3, posgrado:** `docs/niveles/posgrado/10-modulo-de-ia.md`, con el diseño de la evaluación,
  la estadística y las amenazas a la validez.
- **Visión artificial a fondo:** `docs/niveles/basico/16-vision-artificial.md`.
