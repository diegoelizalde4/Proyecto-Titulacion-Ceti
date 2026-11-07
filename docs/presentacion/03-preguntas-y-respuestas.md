# CardioDetect: preguntas probables y cómo responderlas

Preguntas que pueden hacer los visitantes, los profesores y los sinodales el 18 de noviembre de 2026,
con una respuesta corta para decir en voz alta y, cuando hace falta, dónde está el detalle. Están
ordenadas por nivel, igual que los discursos: **1** público general, **2** ingeniería, **3** maestría
y doctorado. Al final están las preguntas incómodas, que conviene ensayar en voz alta.

Regla para todas: primero la respuesta en una frase, después el porqué. Si no saben algo, se dice: «No
lo medimos; lo que sí sabemos es…». Un sinodal valora más eso que una respuesta adivinada.

---

## Nivel 1. Público general

**¿Esto sustituye al médico?**
No. El sistema propone y el médico decide. El paciente ni siquiera ve lo que dijo la inteligencia
artificial: sólo ve el resultado cuando su médico ya lo revisó. Es como el corrector del celular:
sugiere, pero la persona decide.

**¿Cualquiera puede usarlo?**
El paciente lo usa con su médico. El médico lo da de alta y le entrega un código para activar su cuenta
en la app. No es una app para diagnosticarse solo.

**¿Qué tan seguido acierta?**
Con 490 electrocardiogramas distintos, acertó 90 de cada 100. En infartos agudos reconoce 6 de cada 10,
y por eso siempre lo revisa un médico.

**¿Qué enfermedades detecta?**
Cuatro resultados: infarto agudo, latido anormal, infarto antiguo (cuando el corazón quedó con una
cicatriz) y normal. Son las cuatro que traían los datos públicos con que lo entrenamos.

**¿Y si tomo mal la foto?**
El sistema lo nota y le pide otra, diciendo por qué: por ejemplo, que no se ve la hoja completa o que
hay poca luz. Preferimos que pida otra foto a que dé un resultado equivocado.

**¿Mis datos están seguros?**
Para entrar se necesita la contraseña y un código que cambia cada 30 segundos en el celular, como el
token del banco. Cada médico ve sólo a sus pacientes y cada acción queda registrada.

**¿Cuánto cuesta?**
Mantenerlo en la nube nos cuesta unos 41 dólares al mes. Para un hospital con mil estudios al mes
saldría entre uno y tres pesos por estudio.

**¿Ya lo usan en algún hospital?**
Todavía no. Es un prototipo académico, no tiene la certificación sanitaria que se necesita para usarlo
con pacientes reales. Eso es parte de lo que falta.

**¿Por qué una foto y no el archivo del aparato?**
Porque muchos aparatos de clínicas sólo imprimen. La foto funciona con lo que ya existe.

**¿Cuánto tarda?**
Unos tres segundos en leer la foto. Lo que más tarda es que el médico la revise.

---

## Nivel 2. Ingeniería

**¿Qué tecnologías usaron?**
IA en Python con OpenCV, NumPy, SciPy, NeuroKit2 y XGBoost, servida con FastAPI. Backend en Node.js
con Express y TypeScript sobre PostgreSQL 16. Web en React con Vite servida por nginx. App en React
Native con Expo. Todo en Azure Container Apps, con imágenes en Azure Container Registry y archivos en
Blob Storage. Detalle: estudio de arquitectura, sección 11.

**¿Por qué Node.js y no Laravel, como decía el diseño inicial?**
El entorno de desarrollo no tenía PHP y había que ejecutar y verificar el backend desde el inicio. Se
implementó el mismo contrato OpenAPI en Node.js con TypeScript (ADR-006). Lo mismo pasó con la app:
React Native con Expo en lugar de Kotlin (ADR-007).

**¿Por qué no una red neuronal para leer la foto?**
No hay un conjunto rotulado de trazos para entrenarla, el médico necesita ver cómo se leyó cada hoja y
la inferencia debía correr en CPU. La visión clásica deja una imagen de cada paso.

**¿Por qué XGBoost y no una CNN?**
Con 490 ECG distintos una red profunda sobreajusta. XGBoost acepta faltantes, pesa 1.5 MB, clasifica en
13 ms y se explica con SHAP. Comparado sin fuga contra otros cinco modelos, quedó arriba o empatado.

**¿Cómo se comunican los componentes?**
La app y la web llaman al backend por HTTPS con JWT. El backend llama a la IA por la red interna del
entorno de Container Apps con una clave de servicio; la IA no tiene entrada pública. Las alertas al
médico van por Server-Sent Events.

**¿Cómo manejan las imágenes?**
Se guardan en Blob Storage; el backend entra con identidad administrada y entrega enlaces firmados de
10 minutos, ligados al estudio.

**¿Por qué el backend tiene una sola réplica?**
Guarda en memoria el contador de intentos fallidos y las conexiones de tiempo real; con dos réplicas
esos datos se partirían. Escalar pide moverlos a un almacén compartido.

**¿Cómo probaron?**
512 pruebas automatizadas en GitHub Actions: 150 de la IA, 222 del API, 69 de la web y 71 de la app,
con pruebas unitarias, de integración, BDD con Cucumber y de extremo a extremo con Playwright. Para el
lector hay un banco de 120 hojas sintéticas con respuesta conocida y un arnés de degradaciones.

**¿Cómo despliegan?**
Imágenes Docker construidas en local, etiquetadas por versión (`cardio-ia:v4`, `cardio-back:v7`,
`cardio-front:v8`) y subidas al registro; cada Container App apunta a una etiqueta. El modelo va
versionado en el repositorio y se copia a la imagen de la IA; el Dockerfile lo carga al construir, así
que un modelo roto falla en el build y no en Azure.

**¿Qué pasa si se cae la IA?**
La foto se guarda antes de llamar a la IA. Si la inferencia falla o tarda más de 20 segundos, el estudio
queda «no procesado» con el motivo, la foto sigue disponible y el médico puede pedir un reanálisis. El
resto del sistema sigue funcionando.

**¿Qué tan exactas son las mediciones?**
Frente a lo impreso por el aparato: frecuencia dentro de ±3 lpm en 6 de 7 fotos, QRS dentro de 11 ms;
el QT sale de 10 a 69 ms corto porque el equipo mide un QT global y nosotros por derivación.

**¿Cumple la NOM-024?**
Se tomó como referencia la NOM-024-SSA3-2012. Hay una diferencia declarada: la norma exige firma
electrónica avanzada y el sistema tiene firma simple con contraseña de firma.

**¿Qué brechas de seguridad conocen?**
Documentamos 28, ninguna crítica. Las más serias: sesiones sin revocación, sin límite de intentos en
la contraseña y sin encabezados de seguridad. Están en el estudio de seguridad con su plan de
corrección.

**¿Cuánto cuesta operarlo?**
El gasto real medido en Azure fue de 1.33 a 1.45 dólares por día, unos 41 al mes; casi todo es
Container Apps.

**¿El médico puede corregir la lectura de la foto?**
Sí. Puede mover las esquinas y las líneas de la cuadrícula sobre la foto; la web resuelve una
homografía y manda la corrección a la IA para un nuevo análisis.

---

## Nivel 3. Maestría y doctorado

**¿Cómo descubrieron la fuga y cómo la corrigieron?**
Dos imágenes de prueba tenían probabilidades idénticas; el MD5 confirmó copias exactas. 927 imágenes son
490 archivos: cada infarto aparece ocho veces y cada Normal y PMI dos. La partición por imagen dejó 119
de 186 imágenes de prueba con copia en entrenamiento. Reevaluamos con validación cruzada repetida 5 × 5
sobre ECG únicos, con predicción fuera de pliegue y con una partición 80/20 por archivo.

**¿Puede haber varios ECG del mismo paciente?**
No se puede descartar: el conjunto no trae identificador de paciente. Sí descartamos casi duplicados:
entre archivos distintos la correlación máxima fue 0.78, sin la plantilla común de la hoja.

**¿Por qué el AUC de infarto es 0.99 si la sensibilidad es 0.60?**
El AUC mide el ordenamiento y la sensibilidad, el punto de corte. El modelo casi siempre da más
probabilidad de infarto a un infarto que a lo que no lo es, pero con 30 positivos esa probabilidad
queda entre 0.2 y 0.5 y otra clase gana por mayoría. Con umbral de 0.2 la sensibilidad sería 0.83, cifra
optimista mientras el umbral no se fije con validación anidada.

**¿Por qué no ajustaron el umbral ya?**
Porque elegirlo con las mismas predicciones con que se reporta sesga la cifra. Hace falta validación
anidada, y está en el trabajo pendiente junto con reentrenar con partición agrupada.

**¿Qué intervalos de confianza reportan?**
Wilson para la exactitud fuera de pliegue (0.875 a 0.927) y Clopper-Pearson para sensibilidades (infarto
0.41 a 0.77). En validación cruzada repetida, media ± desviación entre pliegues (0.903 ± 0.019).

**¿La diferencia con otros modelos es significativa?**
Con la prueba t de remuestreo corregida de Nadeau y Bengio, sobre las mismas 25 particiones: contra
Random Forest sí (p = 0.033) y contra k-NN también (p < 0.001); contra regresión logística, MLP y SVM
no (p de 0.33 a 0.48). Elegimos XGBoost por faltantes, costo y
explicabilidad, no por una superioridad demostrada. La regresión logística detecta más infartos (0.687
contra 0.547), pero con 30 casos no alcanza para concluir.

**¿Cómo saben que no aprende atajos?**
Tres evidencias: un modelo sólo con parámetros de calibración de la hoja quedó cerca del azar (0.333);
sólo con morfología rinde igual que el completo (0.906 frente a 0.903); y SHAP apunta a rasgos con
sentido clínico, como el ST en aVF para infarto y la T invertida en V2 a V4 para el historial de
infarto. Lo que no se puede descartar con un solo origen son sesgos del equipo o del protocolo.

**¿Es mejor que el azar?**
Prueba de permutación con 50 barajados: 0.404 ± 0.025 contra 0.896, p = 1/51, el mínimo posible con 50
permutaciones. Adivinar la clase mayoritaria da 0.47.

**¿Sobreajusta?**
Interpola el entrenamiento (100 %, pérdida de 0.0039) contra 0.90 fuera de pliegue. La pérdida de
validación toca su mínimo en la ronda 262 y a 400 está a milésimas. La curva de aprendizaje sigue
subiendo con más datos, así que el límite es el tamaño del conjunto.

**¿Cómo eligieron los hiperparámetros?**
No se buscaron: se fijaron en junio en valores conservadores para comparar versiones sólo por los
datos. Un barrido de uno en uno dejó la exactitud entre 0.900 y 0.914, dentro de la desviación entre
pliegues.

**¿Las probabilidades están calibradas?**
No se calibraron explícitamente. Sin fuga, el ECE es 0.031 y el Brier 0.136 en el conjunto; en fotos no
está medido.

**¿Generaliza a fotos de otros hospitales?**
No está medido para la clasificación. El lector leyó 14 de 18 fotos reales en su formato, incluidas
hojas a 2.5 mm/mV y una doblada, pero esas fotos no tienen diagnóstico confirmado.

**¿Qué es el desfase entre entrenamiento y servicio que mencionan?**
En junio el modelo recibía en producción características calculadas con código más nuevo y su
exactitud real cayó de 0.978 a 0.806. Desde 1.2.0 entrenamiento y servicio usan el mismo lector; con 20
imágenes, las 20 dieron la misma clase.

**¿Cuál es la complejidad del seguimiento del trazo?**
Viterbi sobre los tramos de tinta de cada columna: O(W · S²), con W cercano a 2 000 columnas y S casi
siempre menor que 10.

**¿La tira de ritmo a 50 Hz no tiene aliasing?**
Sí: con Nyquist en 25 Hz la forma del QRS queda degradada en esa versión. Las mediciones clínicas no la
usan; remuestrean a 500 Hz.

**¿Qué amenazas a la validez reconocen?**
Interna: fuga ya corregida y umbral no anidado. Externa: un solo origen de datos, escaneos y no fotos,
sin validación clínica prospectiva. De constructo: cuatro clases que un especialista consideró
insuficientes. De conclusión: 30 infartos dan intervalos anchos.

**¿Qué aporta el proyecto frente a la literatura?**
Los trabajos de nivel cardiólogo, como Hannun y colaboradores (2019), parten de señal digital. El aporte
aquí es una digitalización trazable desde fotografía, que generaliza a formatos y ganancias no vistos y
que rechaza las entradas que no puede leer, más una evaluación que documenta y corrige su propia fuga.

**¿Qué haría falta para un estudio clínico?**
Un conjunto de fotos reales con diagnóstico confirmado por cardiólogos, un protocolo prospectivo, el
tiempo de lectura con y sin la herramienta como desenlace, y el marco regulatorio de software como
dispositivo médico: IEC 62304, ISO 13485 e ISO 14971 completa, con registro ante COFEPRIS.

---

## Preguntas incómodas

Ensáyenlas en voz alta. La respuesta corta va primero.

**«Antes decían 96.8 %. ¿Por qué ahora 90 %?»**
Porque encontramos que el conjunto público repetía imágenes y algunas de prueba eran copias de las de
entrenamiento. Es como estudiar con las mismas preguntas del examen. Al quitar las copias, la cifra real
es 0.903. Lo encontramos nosotros, y por eso la cifra que defendemos es la honesta.

**«Si detecta 6 de 10 infartos, ¿no es peligroso?»**
Lo sería si decidiera solo. El médico revisa cada estudio y el paciente no ve el prediagnóstico. El 0.60
es la razón principal por la que el diseño exige validación médica. Mejorarlo exige más infartos en los
datos; con umbral de 0.2 llegaría a 0.83, pero hay que fijarlo con validación anidada.

**«¿Por qué sólo cuatro clases?»**
Son las etiquetas del conjunto público disponible. El médico en formación que entrevistamos dijo que no
bastan para un piloto, y lo registramos como la solicitud de cambio más importante (SC-07): ampliar con
PTB-XL u otro conjunto con arritmias.

**«¿Está certificado para usarse con pacientes?»**
No. Es un prototipo académico. Para usarse en clínica necesitaría registro como software de
dispositivo médico, firma electrónica avanzada y validación clínica.

**«¿Quién hizo qué?»**
Respondan con lo que de verdad hizo cada uno. Los roles documentados (Charter, sección 25.4) son: Diego
Elizalde, Project Manager y módulo de IA; Diego Baca, backend, base de datos, nube e integración
continua; Roman Cruz, web, app, manual de usuario y validación con el aplicativo. El Charter registra
como riesgo R-14 la concentración del trabajo en el Project Manager, y el historial de commits es de
una sola cuenta; si el comité lo nota, conviene reconocerlo y explicar cómo se repartió el resto del
trabajo (documentación, investigación de campo, pruebas y validación).

**«¿Cuánto tiempo le ahorra al médico?»**
No lo medimos. Es el supuesto principal del análisis de costos y está como trabajo futuro: medir el
tiempo de lectura con y sin la herramienta.

**«¿Qué pasa si un infarto sale mal clasificado y no dispara la alerta?»**
La alerta exige probabilidad de infarto de 0.60 o más, así que un infarto mal clasificado no la dispara.
La salvaguarda es que todos los estudios pasan por la cola del médico, ordenada por riesgo y
antigüedad.

**«¿Por qué confiar en datos de un solo hospital?»**
No hay que confiar más allá de ese dominio, y así lo decimos. La validación externa con estudios de
otros equipos y poblaciones es el primer pendiente.

**«Las encuestas no son representativas.»**
Correcto: son exploratorias, sin muestreo probabilístico. Las usamos para decidir cambios al sistema, no
para estimar proporciones de la población.

**«¿Qué resultados tuvo la validación con el aplicativo?»**
**[VALIDACIÓN]** Si ya los tienen, díganlos con cifras. Si no: «La ventana fue del 19 al 30 de octubre;
estamos reuniendo los registros», y digan qué se midió (indicadores I-1 a I-4 del Charter).
