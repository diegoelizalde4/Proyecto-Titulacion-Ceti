# CardioDetect: exposición formal ante el comité

Guion de unos 15 minutos para la presentación del 18 de noviembre de 2026, repartido entre los tres
integrantes según los roles documentados del proyecto (Project Charter, sección 25.4):

| Bloque | Quién | Tiempo | Tema |
|---|---|---|---|
| 1 | Diego Elizalde (Project Manager e IA) | 2:00 | Apertura, problema y pregunta |
| 2 | Diego Elizalde | 1:00 | Cómo se trabajó y qué dijeron los médicos |
| 3 | Diego Baca (backend, datos y nube) | 2:00 | Arquitectura y backend |
| 4 | Diego Elizalde | 3:00 | Lector de fotos y modelo |
| 5 | Roman Cruz (web y móvil) | 3:00 | Panel del médico y app del paciente, con demostración |
| 6 | Diego Baca | 1:30 | Seguridad, nube y costos |
| 7 | Diego Elizalde | 2:30 | Resultados, lecciones, limitaciones y cierre |

El guion viene en tres versiones completas con la misma estructura:

- **Versión 1, público general.** Para un comité mixto o cuando hay público que no es de sistemas.
  Cada concepto técnico llega con una analogía.
- **Versión 2, ingeniería.** La versión por defecto ante el comité de titulación de Ingeniería en
  Desarrollo de Software.
- **Versión 3, posgrado.** Para un comité con sinodales de maestría o doctorado en tecnología. Pone el
  peso en el diseño experimental, la validez y las decisiones con sus alternativas.

Se puede combinar: por ejemplo, los bloques 1 y 2 de la versión 1 y los bloques 4 y 7 de la versión 3,
si el sinodal de IA es el que más pregunta. Los bloques empatan en tiempo y en la idea con que terminan.

Las indicaciones entre corchetes y en cursiva no se leen. **[VALIDACIÓN]** marca dónde decir los
resultados de la validación con el aplicativo (ventana del 19 al 30 de octubre), si ya los tienen; el 25
de octubre el Charter la tenía «en curso, sin mediciones» y en el repositorio no hay resultados
posteriores.

---

## Guion de la demostración (bloque 5)

La demostración es la parte que más convence y la que más puede fallar. Prepárenla así:

1. **Antes de entrar:** sesión iniciada en la web con la cuenta del médico (el segundo factor ya
   capturado) y en la app con un paciente de prueba. Un ECG impreso a la mano y otro ya subido y
   validado, por si la red falla.
2. **En vivo:** el paciente toma la foto con el escáner de la app; en la web aparece el estudio en la
   cola; Roman lo abre, muestra las vistas «Cuadrícula ubicada» y «Señal», las mediciones y la
   probabilidad por clase, y lo valida. En la app el paciente ve el resultado validado.
3. **Si la red falla:** abrir el estudio ya validado y la lona (figura 1). Decir «la subida tarda unos
   tres segundos; les muestro uno que subimos antes» y seguir sin disculparse más.
4. **No mostrar** datos reales de pacientes ni la cuenta del administrador con su bitácora.

---

## Versión 1. Público general

### Bloque 1. Apertura, problema y pregunta (Diego Elizalde, 2:00)

> Buenos días. Somos Diego Elizalde, Roman Cruz y Diego Baca, y les presentamos CardioDetect, una
> plataforma que ayuda a diagnosticar enfermedades del corazón a partir de una fotografía del
> electrocardiograma.
>
> Empiezo con un dato. En 2023 murieron en México 189 210 personas por enfermedades del corazón, según
> el INEGI. Es la primera causa de muerte del país. El estudio con el que se detectan primero es el
> electrocardiograma, el ECG: una hoja con rayas que registra la electricidad del corazón. Cada latido
> deja una figura, como cada nota deja su marca en una partitura, y un médico entrenado lee en esas
> figuras si hubo un infarto o si el ritmo está mal.
>
> Leerlo bien es difícil. Un análisis de muchos estudios publicado en 2020 encontró que los médicos, en
> general, aciertan alrededor del 54 % de las veces, y los cardiólogos, el 75 %. Además, en muchas
> clínicas el aparato sólo imprime la hoja, y esa hoja espera a que alguien con experiencia la lea.
>
> De ahí salió nuestra pregunta: ¿se puede construir un sistema que, con sólo una foto de esa hoja,
> proponga un diagnóstico que el médico pueda revisar, sin quitarle a él la decisión?

### Bloque 2. Cómo trabajamos y qué nos dijeron los médicos (Diego Elizalde, 1:00)

> Antes de programar, preguntamos. Aplicamos tres encuestas, dos a médicos y una a la población, en
> total 62 personas, y entrevistamos a dos médicos: uno que se está formando como cardiólogo y una
> médica con muchos años en hospitales. Nos dijeron cosas que cambiaron el proyecto. Por ejemplo, el
> 92 % de los médicos necesita consultar casos con colegas, así que agregamos la opción de compartir y
> transferir pacientes. Y la mayoría prefería ver un porcentaje de probabilidad en vez de una etiqueta,
> así que el sistema muestra los porcentajes.
>
> Trabajamos por entregas cortas, revisando cada dos semanas qué funcionaba y qué no, como se hace en
> los equipos de software profesionales. Diego Baca les explica cómo está armado el sistema.

### Bloque 3. Arquitectura y backend (Diego Baca, 2:00)

> CardioDetect tiene cuatro partes que trabajan juntas, como un restaurante. La app del paciente y la
> página web del médico son las mesas, donde se hacen los pedidos. El backend es el mesero: recibe cada
> pedido, revisa que quien lo pide tenga permiso y lo lleva a donde corresponde. El servicio de
> inteligencia artificial es la cocina especializada: recibe la foto y regresa el análisis. Y la base de
> datos es el archivero, con un cajón para cada paciente, sus estudios, sus recetas y sus citas.
>
> Cuando el paciente sube su foto, el backend la guarda en un almacén de archivos seguro, se la manda a
> la inteligencia artificial y guarda el resultado. Pero ese resultado no se le muestra al paciente:
> se queda esperando a que el médico lo revise. Si el análisis sugiere algo grave, el médico recibe una
> alerta en su pantalla al momento, con sonido.
>
> Todo vive en la nube de Microsoft, Azure. Es como rentar un local en una plaza en lugar de construir el
> edificio: pagamos sólo lo que usamos y no tenemos que mantener servidores. Cada parte va empacada en
> un contenedor, que es como una caja de mudanza estándar: se puede mover a cualquier servidor y funciona
> igual. Ahora Diego Elizalde les explica cómo se lee la foto.

### Bloque 4. Lector de fotos y modelo (Diego Elizalde, 3:00)

> Leer una foto de un electrocardiograma es la parte más difícil del proyecto. La foto puede venir
> chueca, con sombras o doblada. Nuestro truco fue fijarnos en los cuadritos del papel. Ese papel es
> milimétrico: cada cuadrito equivale a una fracción de segundo a lo ancho y a una cantidad de voltaje a
> lo alto. Es una regla impresa. Igual que mediría una mesa con una cinta métrica, el sistema mide cada
> latido contando cuadritos.
>
> *[señala la figura 1]* Primero busca la cuadrícula y endereza la foto. Después separa la línea del
> trazo, la sigue de izquierda a derecha y encuentra al inicio de la hoja un pequeño escalón que imprime
> el aparato. Ese escalón es como la escala de un mapa: dice cuánto vale cada milímetro. Con todo eso,
> la computadora reconstruye las doce señales del corazón como si las hubiera grabado el aparato.
>
> Si la foto no es un electrocardiograma, o no se puede leer bien, el sistema no adivina: pide otra
> foto y dice por qué. Preferimos un «no pude leerla» a un resultado equivocado.
>
> Con la señal reconstruida, mide lo que mide un médico: cuántas veces late el corazón por minuto y
> cuánto dura cada parte del latido. Después, el modelo de inteligencia artificial propone uno de cuatro
> resultados: infarto agudo, latido anormal, infarto antiguo o normal. Ese modelo funciona como un
> comité de 1 600 preguntas sencillas, del tipo «¿esta onda mide más de tanto?», donde cada pregunta
> nueva corrige los errores de las anteriores. Lo elegimos porque aprende bien con pocos datos, responde
> en milésimas de segundo y permite explicar por qué decidió lo que decidió.

### Bloque 5. Panel del médico y app del paciente (Roman Cruz, 3:00)

> Yo les muestro cómo se usa. *[demostración: paso 2 del guion]*
>
> Ésta es la app del paciente. Su médico lo dio de alta y le entregó un código para activar su cuenta,
> y para entrar usa su contraseña y un código del celular, como el token del banco. El paciente toca
> «subir ECG», el teléfono detecta los bordes de la hoja y la recorta sola. Al subirla, la app le dice
> «en revisión». Fíjense en esto: el paciente no ve lo que dijo la inteligencia artificial. Sólo ve el
> diagnóstico cuando el médico ya lo revisó.
>
> Ahora la página del médico. Lo primero que ve es una fila de estudios por revisar, ordenada por
> urgencia: arriba los que la inteligencia artificial marcó como posible infarto. Abro el estudio. Aquí
> está la foto, aquí lo que encontró el sistema, la cuadrícula y la señal reconstruida, y aquí las
> medidas y el porcentaje de cada posible diagnóstico. El médico tiene tres botones: autorizar, negar o
> corregir. Si corrige, marca sobre la foto dónde vio el problema, y esa corrección nos sirve para
> enseñarle mejor al sistema en el futuro.
>
> Desde aquí también hace la receta, que firma con una contraseña especial, agenda citas y le escribe
> al paciente. En la app, el paciente ve su receta y puede poner una alarma para cada medicamento. Y si
> un estudio sale grave, la app le muestra qué síntomas lo deben llevar a urgencias y un botón para
> llamar al 911.

### Bloque 6. Seguridad, nube y costos (Diego Baca, 1:30)

> Son datos médicos, así que la seguridad se diseñó desde el principio. Para entrar se piden dos cosas:
> la contraseña y un código que cambia cada 30 segundos en el celular. Las contraseñas no se guardan
> tal cual: se guardan transformadas de forma que no se pueden recuperar, aunque alguien robe la base de
> datos. Cada médico ve sólo a sus pacientes, y cada acción importante queda registrada con quién la
> hizo y cuándo, como una bitácora de vuelo.
>
> También revisamos nuestro propio sistema buscando fallas y anotamos 28 puntos por mejorar, con un
> plan para corregirlos. Preferimos saberlo nosotros antes que otro.
>
> ¿Y cuánto cuesta? Mantener todo en la nube nos cuesta unos 41 dólares al mes. Para un hospital que
> haga mil electrocardiogramas al mes, eso sale entre uno y tres pesos por estudio.

### Bloque 7. Resultados, lecciones y cierre (Diego Elizalde, 2:30)

> ¿Qué tan bien funciona? Lo probamos con 490 electrocardiogramas distintos y acertó 90 de cada 100.
> Con fotos reales tomadas con celular leyó 14 de 18 hojas, y rechazó las dos imágenes que no eran
> electrocardiogramas. La frecuencia cardiaca que calcula se parece a la que imprime el aparato: la
> diferencia es de unos 3 latidos por minuto. Y tarda unos 3 segundos por foto. **[VALIDACIÓN]**
>
> También les decimos dónde falla. De cada 10 infartos agudos, reconoce 6. La razón es que en los datos
> públicos que usamos sólo había 30 infartos distintos. Por eso el sistema nunca decide solo.
>
> Y les cuento cómo lo supimos, porque fue la lección más grande. Al principio el sistema parecía
> acertar el 97 %. Revisando, descubrimos que muchas imágenes de los datos estaban repetidas, y algunas
> de las que usábamos para examinarlo eran copias de las que usamos para enseñarle. Es como estudiar con
> las mismas preguntas del examen: sacas 10, pero no aprendiste. Al quitar las copias, la cifra real
> bajó al 90 %. Preferimos presentarles la cifra real.
>
> Lo que falta para usarlo en un hospital está claro: reconocer más enfermedades del corazón, probarlo
> con datos de otros hospitales y obtener los permisos sanitarios. Lo que dejamos resuelto es lo más
> difícil de ingeniería: convertir una foto en una señal confiable, y decir con claridad cuándo no lo
> es. La inteligencia artificial propone; el médico decide. Muchas gracias.

---

## Versión 2. Ingeniería

### Bloque 1. Apertura, problema y pregunta (Diego Elizalde, 2:00)

> Buenos días. Somos Diego Elizalde, Roman Cruz y Diego Baca. Presentamos CardioDetect, una plataforma
> de apoyo al diagnóstico cardiológico que clasifica electrocardiogramas de 12 derivaciones a partir de
> una fotografía de la hoja impresa, con validación médica obligatoria.
>
> Las enfermedades del corazón son la primera causa de muerte en México: 189 210 defunciones en 2023.
> La interpretación del ECG tiene una precisión mediana de 54 % en médicos y de 74.9 % en cardiólogos,
> según el metaanálisis de Cook y colaboradores de 2020. Y hay un problema tecnológico: las
> herramientas de interpretación automática y de expediente necesitan la señal digital del equipo, pero
> muchos electrocardiógrafos sólo imprimen.
>
> Nuestra pregunta fue si un sistema puede reconstruir la señal desde una foto, proponer un
> prediagnóstico que el médico pueda entender y verificar, e integrarlo a un expediente y a un canal con
> el paciente, a un costo que una institución pueda pagar. El objetivo general lo concretamos en siete
> objetivos específicos por componente y cuatro hipótesis con criterio numérico, que vamos a contrastar
> al final.

### Bloque 2. Método de trabajo e investigación de campo (Diego Elizalde, 1:00)

> Trabajamos con Scrum, en sprints de dos semanas, y con contratos de integración definidos antes de
> programar: OpenAPI para el backend y un contrato JSON para el servicio de IA. Eso permitió desarrollar
> cada componente contra el contrato.
>
> La investigación de campo tuvo tres encuestas, a 26 médicos, a 6 médicos y a 30 personas de la
> población, y dos entrevistas. Generó 20 solicitudes de cambio. Implementamos, entre otras, la
> interconsulta, porque el 92.3 % de los médicos la necesita, y la probabilidad porcentual por clase,
> que prefirió el 65.4 %. La entrevista también nos dejó el hallazgo más fuerte en contra: el médico en
> formación en cardiología consideró insuficiente el alcance de cuatro clases.

### Bloque 3. Arquitectura y backend (Diego Baca, 2:00)

> La arquitectura tiene cuatro componentes. El servicio de IA en Python con FastAPI, sin entrada
> pública. El backend en Node.js con Express y TypeScript, con 83 rutas documentadas en OpenAPI. La web
> del médico y del administrador en React con Vite, servida por nginx. Y la app del paciente en React
> Native con Expo.
>
> El backend concentra la lógica de dominio y la autorización. Persiste en PostgreSQL 16, con 19 tablas
> y migraciones idempotentes, detrás de una interfaz `Store` que tiene una implementación en memoria
> para pruebas y otra en PostgreSQL para producción. Las imágenes van a Azure Blob Storage y se sirven
> con enlaces firmados de 10 minutos. El backend llama a la IA por la red interna del entorno con una
> clave de servicio, guarda el prediagnóstico y lo deja pendiente de validación. Si el resultado es de
> riesgo alto, emite una alerta por Server-Sent Events al panel del médico.
>
> Los tres servicios corren en Azure Container Apps, región México Central, con imágenes en Azure
> Container Registry. El modelo va versionado en el repositorio y se copia a la imagen de la IA; el
> Dockerfile lo carga al construir, así que un modelo roto falla en el build y no al arrancar en Azure.

### Bloque 4. Lector de fotos y modelo (Diego Elizalde, 3:00)

> La foto se lee con visión artificial clásica, en OpenCV, NumPy y SciPy. No entrenamos una red de
> segmentación porque no existe un conjunto rotulado de trazos, porque el médico necesita ver cómo se
> leyó cada hoja y porque la inferencia debía correr en CPU.
>
> *[señala la figura 1]* El lector estima el periodo de la cuadrícula por autocorrelación de bloques,
> endereza la imagen y fija la escala en milímetros. Separa la tinta, encuentra las filas de trazo y
> sigue cada una con programación dinámica tipo Viterbi. Deduce el formato de la hoja por el número de
> filas y por las marcas de cambio de derivación, y mide la ganancia con el pulso de calibración,
> probando cuatro ganancias. Así reconstruye las 12 derivaciones y la tira de ritmo en milivoltios
> contra segundos. Tiene compuertas de validez: sin papel milimétrico, sin filas suficientes o con un
> formato ambiguo, responde con un motivo de rechazo y sin predicción.
>
> Sobre la señal medimos frecuencia, PR, QRS, QT, QTc con tres fórmulas y los ejes, y calculamos con
> NeuroKit2 23 descriptores, 14 estadísticos y 9 clínicos, para cada una de 13 señales: 299
> características. El clasificador es XGBoost multiclase: 1 600 árboles de profundidad 4, tasa de
> aprendizaje 0.05 y pesos de clase balanceados. Lo preferimos a una red profunda por tres razones:
> tenemos 490 ECG distintos, acepta faltantes sin imputar y se explica con SHAP. Pesa 1.5 MB y clasifica
> en 13 ms; la lectura completa de la foto tarda 3.1 segundos de media.

### Bloque 5. Panel del médico y app del paciente (Roman Cruz, 3:00)

> *[demostración: paso 2 del guion]*
>
> La app del paciente está hecha con React Native y Expo para Android 7 o superior. El alta la hace el
> médico, que entrega un código de activación de un solo uso. En la activación, el paciente configura
> el segundo factor con Google Authenticator, y el teléfono queda registrado como de confianza con un
> token guardado en el Keystore de Android. Para la captura usamos el escáner de documentos de Google ML
> Kit, que detecta los bordes y corrige la perspectiva antes de subir.
>
> El servidor no le manda al paciente el prediagnóstico de la IA. La app traduce el estado a lenguaje
> del paciente: «en revisión», «foto sin leer» con el motivo, o el diagnóstico validado.
>
> En la web, el panel del médico es una cola ordenada por riesgo y antigüedad. La página del estudio
> tiene cinco vistas de la foto: hallazgos, original, cuadrícula ubicada, señal y derivaciones. Debajo,
> la probabilidad por clase, las mediciones con su margen de error esperado y los hallazgos por
> derivación con su puntuación z respecto de la población normal. El médico autoriza, niega o corrige.
> Si la IA leyó mal la cuadrícula, el médico puede ajustar las esquinas y las líneas sobre la foto, y
> resolvemos una homografía para mandar la corrección a la IA y pedir un nuevo análisis.
>
> También hay expediente, recetas con firma, citas con un índice único parcial que impide reservar el
> mismo hueco dos veces, mensajería y un panel de administración con bitácora.

### Bloque 6. Seguridad, nube y costos (Diego Baca, 1:30)

> Tomamos como referencia la NOM-024-SSA3-2012. Hay segundo factor TOTP según el RFC 6238 con bloqueo
> tras cinco códigos erróneos; contraseñas con scrypt; secretos TOTP cifrados con AES-256-GCM; JWT de
> acceso de 15 minutos; autorización por recurso en cada consulta; la IA sin entrada pública; y bitácora
> de acciones con autor y fecha.
>
> Hicimos un análisis de seguridad propio y documentamos 28 brechas, ninguna crítica, con un plan de
> corrección. Las más serias: sesiones sin revocación, sin límite de intentos en la contraseña y sin
> encabezados de seguridad. Una limitación normativa: la norma exige firma electrónica avanzada y
> nosotros tenemos firma simple.
>
> Hay 512 pruebas automatizadas en GitHub Actions: 150 de la IA, 222 del API, 69 de la web y 71 de la
> app. El gasto real medido en Azure fue de 1.33 a 1.45 dólares por día, unos 41 al mes. Con mil
> estudios mensuales, cuesta de uno a tres pesos por estudio.

### Bloque 7. Resultados, lecciones, limitaciones y cierre (Diego Elizalde, 2:30)

> Resultados del modelo, evaluado con cada ECG una sola vez: exactitud de 0.903 ± 0.019 en validación
> cruzada 5 × 5, ROC-AUC macro de 0.987. Por clase, sensibilidad de 0.95 en latido anormal y en normal,
> 0.81 en historial de infarto y 0.60 en infarto agudo. Con 20 fotos reales, rechazamos las 2 que no
> eran ECG y leímos 14 de 18 hojas en su formato correcto. La frecuencia quedó dentro de ±3 lpm en 6 de
> 7 fotos y el QRS dentro de 11 ms; el QT salió de 10 a 69 ms más corto. **[VALIDACIÓN]**
>
> Contra las hipótesis: H1 se cumple en parte, por la sensibilidad de infarto; H2 se cumple, porque el
> modelo sólo con morfología rinde igual que el completo; H3 se cumple; y H4 se cumple para frecuencia y
> QRS, y no para el QT.
>
> Dos problemas de método cambiaron el proyecto. Primero, un desfase entre entrenamiento y servicio: el
> modelo de junio recibía en producción características calculadas con otra versión del código, y su
> exactitud real era de 0.81. Desde la versión 1.2.0 las dos rutas usan el mismo lector. Segundo, el
> conjunto público repite archivos: 927 imágenes son 490 ECG distintos, y la partición por imagen ponía
> copias de la prueba en el entrenamiento. La exactitud bajó de 0.97 a 0.90 al partir por archivo. La
> lección es partir siempre por archivo o por paciente.
>
> Lo pendiente: más clases con PTB-XL, validación externa, reentrenar sin fuga, un QT global, firma
> avanzada y certificación sanitaria. CardioDetect deja resuelta la parte difícil de ingeniería:
> convertir una foto en una señal confiable y declarar cuándo no lo es. Gracias; quedamos atentos a sus
> preguntas.

---

## Versión 3. Posgrado

### Bloque 1. Apertura, problema y pregunta (Diego Elizalde, 2:00)

> Buenos días. Presentamos CardioDetect: digitalización de electrocardiogramas impresos a partir de
> fotografías y clasificación en cuatro clases, con un esquema *human-in-the-loop* en el que el médico es
> el decisor final.
>
> El problema tiene tres componentes. Clínico: las enfermedades del corazón son la primera causa de
> muerte en México, y la interpretación humana del ECG tiene una precisión mediana de 54 %, 74.9 % en
> cardiólogos, con heterogeneidad alta entre estudios. Tecnológico: los sistemas de interpretación
> automática, incluidos los modelos de nivel cardiólogo como el de Hannun y colaboradores, suponen
> acceso a la señal digital, que muchos equipos no exportan. Y de integración: un prediagnóstico sin
> trazabilidad no se puede auditar.
>
> La pregunta de investigación fue si la señal reconstruida desde una fotografía conserva información
> diagnóstica suficiente para clasificar en cuatro clases, y en qué condiciones un sistema así puede
> rechazar las entradas que no puede leer. La planteamos como cuatro hipótesis falsables con criterio
> numérico fijado antes de evaluar.

### Bloque 2. Método y evidencia de campo (Diego Elizalde, 1:00)

> El desarrollo siguió Scrum y, para el modelo, CRISP-DM, con contratos de integración definidos antes
> de implementar. La evidencia de campo es exploratoria: tres encuestas con muestras de 26, 6 y 30
> personas, sin muestreo probabilístico, y dos entrevistas. Por eso la usamos para priorizar cambios y no
> para estimar parámetros poblacionales. El hallazgo más relevante es una tensión: el informante en
> formación en cardiología usaría la herramienta como verificación posterior a su lectura, y la médica
> con trayectoria la usaría para triaje en urgencias. Esa tensión define dos propuestas de valor
> distintas y queda abierta.

### Bloque 3. Arquitectura (Diego Baca, 2:00)

> La arquitectura separa tres responsabilidades. La inferencia está en un servicio sin estado, sin
> entrada pública, detrás de un contrato JSON versionado. La lógica de dominio, la autorización por
> recurso y la persistencia están en un backend Node.js con TypeScript, con un puerto de persistencia
> `Store` que tiene dos adaptadores: uno en memoria y otro sobre PostgreSQL 16. La presentación está en
> dos clientes, web y móvil.
>
> Tres decisiones tienen consecuencias que conviene discutir. Primera: el modelo va versionado junto al
> código y se copia a la imagen de la IA, que lo carga al construirse; la imagen etiquetada es la unidad
> de trazabilidad entre código y modelo, y el archivo del modelo guarda con qué lector se entrenó.
> Segunda: el backend corre con una sola réplica porque guarda en memoria el contador de
> intentos fallidos y las conexiones de Server-Sent Events de las alertas; escalar horizontalmente
> exigiría mover ese estado a un almacén compartido y las alertas a un bus de mensajes.
> Tercera: el prediagnóstico de la IA nunca sale hacia el paciente; el servidor lo filtra, así que el
> requisito de validación médica es una invariante del sistema y no de la interfaz.

### Bloque 4. Digitalización y modelo (Diego Elizalde, 3:00)

> La digitalización es determinista y cada etapa deja evidencia visual. La cuadrícula se estima por
> autocorrelación de bloques, lo que da el periodo en píxeles por milímetro y la orientación. El trazo
> se sigue con un Viterbi sobre los tramos de tinta de cada columna: con unas 2 000 columnas y casi
> siempre menos de 10 tramos, el costo es O(W · S²). La ganancia se infiere detectando el pulso de
> calibración bajo cuatro hipótesis de ganancia, lo que generalizó a hojas de 2.5 mm/mV ausentes del
> entrenamiento. Elegimos este enfoque sobre una segmentación aprendida porque no hay rótulos de trazo,
> porque se requiere trazabilidad y porque el presupuesto era de CPU.
>
> La representación son 299 características: 23 descriptores por 13 señales, a partir de la
> delineación de NeuroKit2. El clasificador es XGBoost con entropía cruzada multiclase ponderada por
> clase, aproximación de segundo orden con gradiente s(p − y) y hessiana 2sp(1 − p), peso de hoja
> −G/(H + λ) con λ = 1; 1 600 árboles, profundidad 4, η = 0.05. Los hiperparámetros se fijaron en junio
> y no se ajustaron, para comparar versiones sólo por los datos; un barrido posterior, de uno en uno,
> dejó la exactitud entre 0.900 y 0.914, dentro de la desviación entre pliegues. La curva de aprendizaje
> sigue subiendo con más datos, de 0.76 con 39 ECG a 0.89 con 392, así que el límite es el tamaño del
> conjunto más que la capacidad del modelo.

### Bloque 5. Sistema en uso (Roman Cruz, 3:00)

> *[demostración: paso 2 del guion]*
>
> El sistema materializa el esquema humano en el ciclo en tres puntos. En la captura, el escáner de
> documentos del teléfono normaliza la perspectiva antes de la lectura, lo que reduce el desplazamiento
> de dominio entre escaneos limpios y fotos. En la decisión, el médico ve la evidencia intermedia, no
> sólo la etiqueta: la cuadrícula ubicada, la señal reconstruida, las mediciones con su error esperado y
> las derivaciones con hallazgos según su puntuación z frente a la población normal. Y en la
> corrección, el médico puede editar la geometría de la cuadrícula sobre la foto; resolvemos una
> homografía de ocho incógnitas para traducir esa edición a coordenadas de la cuadrícula y pedir un
> nuevo análisis. Las correcciones con categoría nueva y derivación marcada son rótulos para un modelo
> futuro.
>
> Para el paciente, la invariante es que sólo ve diagnósticos validados. Ante un estudio de riesgo
> alto recibe una alerta sin diagnóstico, con signos de alarma y un botón al 911, y el médico recibe una
> alerta en tiempo real. Conviene notar una consecuencia de diseño: la alerta exige una probabilidad de
> infarto de 0.60 o más, así que un infarto mal clasificado tampoco la dispara. La salvaguarda real es la
> revisión médica.

### Bloque 6. Seguridad, cumplimiento y costo (Diego Baca, 1:30)

> El modelo de amenazas cubre robo de credenciales, filtración de la base, robo de tokens, acceso
> horizontal entre pacientes y acceso directo a la inferencia. Los controles son TOTP con bloqueo,
> derivación de clave con scrypt, AES-256-GCM para los secretos TOTP, JWT de 15 minutos, autorización
> por recurso, enlaces firmados y bitácora. Un análisis propio documentó 28 brechas sin ninguna crítica;
> las principales son la ausencia de revocación de sesiones y de límite de intentos.
>
> En cumplimiento, la NOM-024-SSA3-2012 exige firma electrónica avanzada y tenemos firma simple, y el
> sistema no es un dispositivo médico certificado; usamos ISO 14971 sólo de forma parcial y faltan
> IEC 62304 e ISO 13485. En costo, medimos el gasto real de Azure por medidor: unos 41 dólares al mes,
> de uno a tres pesos por estudio a mil estudios mensuales. El supuesto que no hemos medido es el
> tiempo de lectura que se ahorra el médico.

### Bloque 7. Evaluación, validez y cierre (Diego Elizalde, 2:30)

> El resultado principal es metodológico. El conjunto público tiene 927 imágenes, pero 490 archivos
> distintos, y cada infarto aparece ocho veces. La partición original por imagen dejó 119 de 186
> imágenes de prueba con su copia en entrenamiento. Lo detectamos por probabilidades idénticas en dos
> imágenes de prueba y lo confirmamos por MD5. Reevaluamos con tres protocolos sin fuga.
>
> Sin fuga: exactitud de 0.903 ± 0.019 en validación cruzada repetida 5 × 5; fuera de pliegue 0.904,
> con intervalo de Wilson de 0.875 a 0.927; MCC de 0.853, error de calibración esperado de 0.031. La
> sensibilidad para infarto es 0.60, con intervalo de Clopper-Pearson de 0.41 a 0.77; su AUC es 0.99,
> así que el problema es el punto de corte con 30 positivos más que el ordenamiento. Con umbral de 0.2
> llega a 0.83, cifra optimista mientras no se fije con validación anidada. Frente a regresión
> logística, MLP y SVM la diferencia no es significativa con la t corregida de Nadeau y Bengio; frente a
> Random Forest sí, con p de 0.033. La prueba de permutación da p = 1/51.
>
> Para la validez de constructo, los modelos de control muestran que sólo con rasgos de calibración el
> modelo queda cerca del azar y que sólo con morfología iguala al completo, 0.906 frente a 0.903; SHAP
> señala rasgos con sentido clínico, como el ST en aVF para el infarto. **[VALIDACIÓN]**
>
> Las amenazas a la validez son claras: un solo origen de datos sin identificador de paciente,
> escaneos en lugar de fotos, desplazamiento de dominio medido en lectura pero no en clasificación, y un
> espacio de cuatro clases que un especialista consideró insuficiente. El trabajo siguiente es
> reentrenar con partición agrupada, fijar el umbral con validación anidada, ampliar clases con PTB-XL
> y hacer una validación externa prospectiva. La contribución que defendemos es una digitalización
> trazable que sabe rechazar, y una evaluación honesta de lo que el modelo sabe y de lo que no. Gracias.

---

## Si sobra o falta tiempo

| Situación | Qué hacer |
|---|---|
| Faltan 2 minutos o más | Recortar el bloque 2 a una frase y el bloque 6 a la seguridad, sin costos |
| Sobra tiempo | Mostrar en la demostración la vista «Señal» y el ajuste de la cuadrícula |
| La demostración falla | Paso 3 del guion; el bloque 5 se cuenta sobre la figura 1 de la lona |
| Un sinodal interrumpe | Contestar en una o dos frases y regresar al guion; el detalle va en preguntas (documento 03) |

## Transiciones entre integrantes

- Del bloque 2 al 3: «Diego Baca les explica cómo está armado el sistema.»
- Del bloque 3 al 4: «Ahora Diego Elizalde les explica cómo se lee la foto.»
- Del bloque 4 al 5: «Roman les muestra cómo lo usan el médico y el paciente.»
- Del bloque 5 al 6: «Diego Baca les explica cómo protegemos los datos y cuánto cuesta.»
- Del bloque 6 al 7: «Diego Elizalde cierra con los resultados.»
