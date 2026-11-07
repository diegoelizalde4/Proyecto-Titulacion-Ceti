# El lector de fotos (visión artificial), explicado para cualquier persona

> **Nivel 1 de 3: básico.** Para quien no estudió ingeniería. Explica cómo CardioDetect convierte la
> foto de una hoja impresa en la señal eléctrica del corazón, con ejemplos de la vida diaria. El mismo
> tema en los otros niveles: **nivel 2, ingeniería**, `docs/estudio/07-vision-artificial.md`;
> **nivel 3, posgrado**, `docs/niveles/posgrado/16-vision-artificial.md`. Estado al 6 de noviembre de
> 2026: el lector en servicio es el del 24 de septiembre (`ai/ecg_photo.py`).

## En una frase

El lector de fotos es la parte de CardioDetect que mira una foto de un electrocardiograma, encuentra la
cuadrícula del papel, sigue la línea de cada latido y la convierte en números de voltaje y tiempo, o
dice con claridad que no pudo.

## Por qué hace falta

Un electrocardiógrafo moderno guarda la señal como datos. Pero muchos aparatos de clínicas sólo la
imprimen, y lo que llega al médico, o lo que el paciente se lleva a casa, es una hoja. Para que una
computadora la analice, alguien tiene que convertir esa hoja otra vez en datos. Eso hace el lector.

Leer una foto es mucho más difícil que leer un archivo:

| Problema de la foto | Ejemplo | Qué hace el lector |
|---|---|---|
| Está chueca o en perspectiva | Se tomó en diagonal, sobre la mesa | Endereza con la cuadrícula y corrige la escala a lo largo de cada fila |
| Tiene sombras | La mano o el teléfono tapan la luz | Mide la tinta contra el papel que la rodea, no contra un valor fijo |
| La cuadrícula cambia de color | Rosa, roja, naranja o gris | Busca un patrón que se repite, no un color |
| Hay texto y marcas | Nombre del paciente, medidas del aparato | Sigue la línea continua y descarta lo que no la continúa |
| La hoja tiene otro acomodo | 3 filas de 4 con 3 tiras, o 6 filas de 2 | Cuenta las filas y busca las marcas de cambio de derivación |
| El voltaje viene a otra escala | El aparato imprime a 2.5 mm por milivoltio | Lo mide con el pulso de calibración |
| Está doblada | La hoja venía en la bolsa | Sigue la línea aunque se mueva; si una fila queda cortada, rechaza |
| No es un ECG | Una cara, un paisaje, una captura de chat | No encuentra cuadrícula y rechaza |

El lector no usa redes neuronales: usa operaciones de procesamiento de imágenes conocidas, cada una
con sus números escritos, y cada paso deja una imagen que el médico puede revisar. Está escrito en
Python con OpenCV, NumPy y SciPy, tres librerías científicas muy usadas.

## Paso 1. Preparar la imagen

La foto puede venir de 12 megapíxeles o de 2. Lo primero es reducirla a un tamaño de trabajo, unos 2 000
píxeles del lado mayor, para que todas se procesen igual y en un tiempo razonable. Es como pasar todas
las fotos de un álbum al mismo tamaño antes de compararlas.

## Paso 2. Encontrar la cuadrícula

### Qué busca

La cuadrícula del papel es la regla de todo: cada línea fina está a 1 mm y cada línea gruesa a 5 mm. El
lector busca un patrón que se repita a la misma distancia, sin importar su color.

### Cómo lo busca

Divide la foto en cuadros de 128 × 128 píxeles y en cada uno hace una prueba: compara el cuadro consigo
mismo desplazado un poquito a la derecha, un poquito hacia abajo, y así. Si en el cuadro hay una
cuadrícula, el cuadro se parece mucho a sí mismo cada vez que se desplaza exactamente un cuadrito. Esa
técnica se llama autocorrelación.

Para imaginarlo: si uno calca un piso de azulejos en papel transparente y lo desliza sobre el piso,
cada vez que avanza un azulejo completo el calco vuelve a coincidir. Con una foto de una cara eso no
pasa en ningún desplazamiento.

### Qué obtiene

De todos los cuadros que sí tienen cuadrícula, el lector saca:

1. **La distancia entre líneas**, en píxeles. Con ella sabe cuántos píxeles mide un milímetro.
2. **El ángulo** de la hoja, para enderezarla.
3. **Dónde está la hoja** dentro de la foto.

Si menos de 12 cuadros tienen cuadrícula, o la cuadrícula ocupa menos del 8 % de la imagen, el lector
concluye que no es un electrocardiograma y se detiene. Así se rechazaron la cara y la captura de video
que subieron usuarios reales.

Esta búsqueda es la parte más lenta: unos 600 cuadros, de 1.6 a 2.9 segundos de los 3 que tarda la
lectura completa.

## Paso 3. Enderezar y medir

Con el ángulo, el lector gira la imagen hasta que las líneas queden derechas, como cuando uno endereza
una foto en el celular. Con la distancia entre líneas fija la escala: cuántos píxeles son un milímetro
de papel. Desde ese momento, el lector piensa en milímetros y no en píxeles.

## Paso 4. Separar la tinta

El trazo del latido es una línea oscura sobre papel claro, pero una sombra también oscurece el papel. Si
el lector buscara «lo que es más oscuro que cierto tono», dentro de una sombra confundiría la cuadrícula
con el trazo.

La solución fue medir el trazo contra el papel que lo rodea, en proporción. Primero estima cómo se ve el
papel sin el trazo (borrando las líneas delgadas, como quien pasa una goma), y después pregunta: «¿este
punto es mucho más oscuro que el papel de junto?». Una sombra oscurece al papel y a las líneas en la
misma proporción, así que dentro de ella la comparación sigue funcionando. Es como juzgar si una
persona es alta comparándola con la gente de su grupo y no con una medida fija.

## Paso 5. Encontrar las filas y seguir la línea

### Las filas

La hoja tiene varias filas de trazo, una debajo de otra. El lector las encuentra buscando las franjas
horizontales con más tinta.

### Seguir la línea

En cada fila, la línea sube y baja con cada latido. En una columna de píxeles puede haber varios
pedacitos de tinta: la línea, una letra, la orilla de la fila vecina. El lector tiene que escoger, en
cada columna, cuál pedacito es la línea.

Lo hace con un método llamado Viterbi, que se usa desde hace décadas en telecomunicaciones y en
reconocimiento de voz. En lugar de decidir columna por columna, compara caminos completos: prefiere el
camino que se mueve poco de una columna a la siguiente y que pasa por tinta real. Es como un GPS: no
decide en cada esquina sin ver el mapa, sino que compara rutas enteras y escoge la más coherente. Por
eso no se brinca a una letra ni a la fila de al lado.

### ¿Es una fila de verdad?

Una franja con tinta puede ser texto impreso y no trazo. El lector revisa que la línea encontrada tenga
la forma y la extensión de un trazo de ECG. Si hay menos de tres filas de trazo, rechaza la foto.

## Paso 6. El pulso de calibración

### Qué es

Al inicio de cada fila, el electrocardiógrafo imprime un rectángulo: un escalón que mide exactamente 1
milivoltio de alto y unos 200 milisegundos de ancho. Es la escala del mapa. Casi todos los aparatos lo
imprimen a 10 mm por milivoltio, pero algunos usan 5, 20 o 2.5 mm para que las ondas grandes no se salgan
de la fila.

### Por qué importa tanto

La cuadrícula dice cuántos milímetros hay, pero no cuántos milímetros mide un milivoltio. Sólo el pulso
lo dice. El aparato del hospital de donde vinieron las fotos reales imprime a 2.5 mm por milivoltio. Si
el lector supusiera 10, todos los voltajes de esas hojas saldrían cuatro veces más chicos, y el modelo
vería un corazón casi plano.

### Cómo lo busca

Al inicio de cada fila prueba las cuatro escalas, de la más común a la menos común: 10, 5, 20 y 2.5 mm
por milivoltio. Para cada una sabe qué tamaño debería tener el rectángulo, y busca dos bordes verticales
que lo formen con el alto correcto.

### La regla de los dos testigos

Un rectángulo de la forma correcta podría aparecer por casualidad, por ejemplo con una letra o un
pedazo de la cuadrícula. Por eso el lector sólo cree en una escala si la confirman al menos dos filas.

Esto salvó una lectura real. En una foto de prueba, la cuarta fila tenía un rectángulo que parecía un
pulso a 5 mm por milivoltio. Si el lector le hubiera creído, todos los voltajes de la hoja habrían salido
al doble. Como ninguna otra fila lo confirmó, lo ignoró. Es la misma lógica de un juicio: un solo testigo
no basta.

Si no encuentra pulsos, supone 10 mm por milivoltio y lo anota en la lectura («voltaje por la
cuadrícula»), para que el médico lo sepa.

## Paso 7. Saber qué derivación es cada pedazo

Las 12 derivaciones se acomodan de varias formas. El lector cuenta las filas para saber el formato:

| Filas en la hoja | Formato | Tiras largas de ritmo |
|---|---|---|
| 3 | 3 filas de 4 | ninguna |
| 4 | 3 filas de 4 | 1 |
| 5 | 3 filas de 4 | 2 |
| 6 | 3 filas de 4 con 3 tiras, o 6 filas de 2 | se decide con las marcas impresas |
| 7 u 8 | 6 filas de 2 | 1 o 2 |

Con seis filas hay dos opciones posibles. Ahí el lector busca las marcas pequeñas que imprime el aparato
donde cambia de derivación: en una hoja de 3 filas de 4 aparecen en tres lugares de cada fila; en una de
6 filas de 2, a la mitad. Si no puede decidir con seguridad, rechaza: confundir las derivaciones es el
peor error posible, porque todo lo demás quedaría mal aunque la línea se leyera bien.

## Paso 8. Convertir a voltaje y tiempo

El papel avanza 25 mm por segundo. Con la escala de milímetros y la del pulso, cada punto de la línea se
convierte en un par de números: en qué instante y con cuánto voltaje. El lector además corrige la escala
del tiempo a lo largo de cada fila, porque en una foto en perspectiva un extremo de la fila sale más
chico que el otro.

El resultado son 12 señales, una por derivación, más las tiras de ritmo. Es la partitura convertida otra
vez en música.

## Cuándo se niega a leer

| Motivo | Qué significa en palabras sencillas |
|---|---|
| Sin cuadrícula | La foto no parece un electrocardiograma |
| Sin trazos | Hay papel milimétrico, pero no se ven líneas de latidos |
| Filas irregulares | Las filas están a distancias muy distintas; algo tapa o corta la hoja |
| Filas cortadas | Una fila no se ve completa, por ejemplo por un doblez o porque la foto la recortó |
| Formato desconocido | No se puede saber con seguridad qué derivación es cada pedazo |
| Derivaciones incompletas | Faltan derivaciones |

En la app, el paciente no ve estos códigos: ve «Foto sin leer», el motivo en sus palabras y cómo tomar
otra (la hoja completa, de frente y con buena luz).

## Cómo se probó

**Pruebas automáticas.** 23 pruebas que corren cada vez que cambia el código. Por ejemplo: un retrato,
un paisaje, ruido, una hoja en blanco y un documento de texto tienen que ser rechazados; una hoja doblada
tiene que leerse con sus derivaciones en su lugar; los pulsos a 2.5, 5 y 10 mm por milivoltio tienen que
reconocerse.

**El simulador.** Para saber si una lectura es correcta hay que conocer la respuesta, y con una foto real
nadie la conoce exactamente. Por eso el equipo construyó un generador de hojas falsas: dibuja un
electrocardiograma con latidos de forma conocida, lo imprime virtualmente en papel de cuatro colores
y lo «fotografía» sobre una mesa con perspectiva, giro, sombra, desenfoque, ruido, compresión y a veces
un doblez. Es un simulador de vuelo: permite probar condiciones difíciles sabiendo exactamente cuál es la
respuesta correcta.

Con 120 hojas simuladas, el lector leyó 69: 65 en su formato correcto y 4 con derivaciones mal
nombradas. La versión anterior leía 98 pero nombraba mal 10. En las bien leídas, la frecuencia tuvo un
error típico de 1.1 latidos por minuto.

**Fotos reales.** De las 20 fotos que subieron los usuarios del 13 al 23 de septiembre, las 2 que no eran
electrocardiogramas se rechazaron, y de las 18 hojas se leyeron 14 en su formato correcto. Las otras 4 se
rechazaron en vez de leerse mal. Las fotos tienen datos de pacientes y no se guardan en el repositorio.

## El lector anterior y por qué se cambió

Hasta septiembre se usaba otro lector, hecho para las imágenes del conjunto de datos, que siempre tenían
el mismo acomodo, la misma cuadrícula rosa en el mismo lugar y la misma escala. Con fotos reales fallaba
de tres maneras: si no había cuadrícula, partía la foto en 12 pedazos de todos modos (así una cara salió
con diagnóstico); con otro acomodo de hoja cruzaba las derivaciones; y no podía leer la escala de 2.5 mm
por milivoltio del hospital.

| | Lector anterior (junio) | Lector actual (septiembre) |
|---|---|---|
| Cuadrícula | Por color rosa, en un lugar fijo | Por patrón que se repite, de cualquier color y ángulo |
| Sin cuadrícula | Seguía de todos modos | Rechaza |
| Línea del latido | Promedio de lo oscuro en cada columna | Camino continuo con Viterbi |
| Acomodos de hoja | Uno | Siete |
| Escala de voltaje | Siempre 10 mm por milivoltio | La mide con el pulso, en cuatro escalas, con dos testigos |

## Lo que todavía no hace

- No lee hojas de 12 filas de 1 ni hojas con dos electrocardiogramas por página.
- Si una hoja a 2.5 mm por milivoltio no trae pulsos, la leería con voltajes cuatro veces menores; la
  nota «voltaje por la cuadrícula» lo deja ver.
- No comprueba las relaciones matemáticas que existen entre derivaciones (por ejemplo, que la II es la
  suma de la I y la III). Esa revisión detectaría derivaciones cruzadas que hoy pasan.
- Tarda unos 3 segundos; procesando los cuadros en paralelo bajaría.
- Los ajustes se midieron con 20 fotos reales; hacen falta muchas más.

## Si la lectura sale mal, el médico la corrige

En la página del estudio, el médico ve la cuadrícula que encontró el lector, con las filas y columnas
dibujadas sobre la foto. Si algo quedó mal, puede mover las cuatro esquinas y las líneas con el ratón y
pedir un nuevo análisis. El lector usa esas marcas en lugar de buscarlas.

## Para seguir

- **Nivel 2, ingeniería:** `docs/estudio/07-vision-artificial.md`, con cada función, sus parámetros,
  fragmentos de código y cifras medidas.
- **Nivel 3, posgrado:** `docs/niveles/posgrado/16-vision-artificial.md`, con la formulación de cada
  método, su complejidad y sus alternativas.
- **Lo que pasa después de leer la hoja:** `docs/niveles/basico/10-modulo-de-ia.md`.
