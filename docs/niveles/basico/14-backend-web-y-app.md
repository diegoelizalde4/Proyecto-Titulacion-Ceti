# El servidor, la página del médico y la app del paciente, explicados para cualquier persona

> **Nivel 1 de 3: básico.** Para quien no estudió ingeniería. Explica qué hace cada pantalla de
> CardioDetect y cómo trabaja por dentro el servidor que las atiende, con ejemplos de la vida diaria. El
> mismo tema en los otros niveles: **nivel 2, ingeniería**, `docs/estudio/05-frontend-y-backend.md`;
> **nivel 3, posgrado**, `docs/niveles/posgrado/14-backend-web-y-app.md`. Estado al 6 de noviembre de
> 2026: servidor v7, web v8 y app 1.4.0, en servicio desde el 24 de septiembre.

## En una frase

CardioDetect tiene tres programas que el usuario no ve o ve directamente: un servidor central que hace
cumplir las reglas, una página web donde el médico revisa y decide, y una app de Android donde el
paciente sube su electrocardiograma y sigue su tratamiento.

## Los tres programas

| Programa | Quién lo usa | Hecho con | Tamaño | Pruebas automáticas |
|---|---|---|---|---|
| Servidor central (backend) | Nadie directamente: lo usan la web y la app | Node.js, Express y TypeScript | Unas 5 500 líneas | 222, más 3 escenarios en lenguaje natural |
| Página web | El médico y el administrador | React | Unas 6 600 líneas | 69, más 2 recorridos automáticos en navegador |
| App | El paciente | React Native con Expo | Unas 3 600 líneas | 71 |

Los tres hablan el mismo idioma: mensajes en formato JSON (texto ordenado en campos, como un formulario)
que viajan cifrados por internet, con una credencial en cada mensaje. La web y la app no comparten
código entre sí, pero las dos respetan el mismo **contrato**: un documento (OpenAPI) que dice qué se le
puede pedir al servidor y qué responde. Es como el menú de un restaurante: los meseros y los clientes
pueden cambiar, pero el menú dice qué se puede pedir.

## Parte 1. El servidor central

### Cómo arranca

Al prenderse, el servidor revisa su propia configuración antes de atender a nadie. Si está en la nube
y detecta una clave de prueba, una contraseña de demostración o que le falta la base de datos, se niega
a arrancar. Es preferible no abrir el negocio a abrirlo con la puerta sin cerradura. Después se conecta a
la base de datos, crea las tablas que falten y empieza a escuchar.

### Cómo atiende una petición

Cada petición pasa por una serie de revisiones, como un paquete en una aduana:

```mermaid
flowchart LR
  A[Llega la petición] --> B[¿Trae credencial<br/>vigente?]
  B --> C[¿Su puesto le permite<br/>esta acción?]
  C --> D[¿Los datos vienen<br/>bien llenados?]
  D --> E[¿Este paciente<br/>es suyo?]
  E --> F[Se hace el trabajo]
  F --> G[Se anota en la bitácora<br/>y se avisa a quien toque]
  G --> H[Respuesta]
```

Si falla cualquier revisión, la petición se detiene ahí y el servidor responde con un código que dice
por qué, como un semáforo con razones:

| Código | Qué significa |
|---|---|
| 200 o 201 | Todo bien (201: se creó algo nuevo) |
| 401 | No te reconozco: falta la credencial o venció |
| 403 | Te reconozco, pero no tienes permiso para esto |
| 404 | Eso no existe |
| 409 | Choque: por ejemplo, el horario de la cita ya lo tomó alguien más |
| 415 | Ese tipo de archivo no lo acepto |
| 422 | Faltan datos o están mal; la respuesta dice cuál campo |
| 429 | Demasiados intentos; espera 15 minutos |
| 503 o 504 | La inteligencia artificial no está disponible o tardó demasiado |

Con esos códigos la web puede mostrar el mensaje correcto junto al campo correcto.

### Lo que decide el servidor

El servidor tiene «servicios», pequeños especialistas que deciden una cosa cada uno. Los más
interesantes:

**La regla de riesgo.** Ordena la cola del médico. Un estudio es de riesgo **alto** si la IA propone
infarto agudo con 60 % o más, si la frecuencia es de 130 o más o de 40 o menos latidos por minuto, o si
el QTc es de 500 milisegundos o más. Es de riesgo **medio** si la IA propone las otras clases anormales,
infarto con menos de 60 %, un QRS largo o tres hallazgos o más. Es una regla clínica sencilla y
explícita, no una caja negra.

**Las alertas.** Si un estudio recién analizado es de riesgo alto, el servidor avisa al instante a los
médicos del paciente y le manda al paciente una alerta con precauciones, sin diagnóstico.

**El intermediario de la IA.** Arma el paquete con la foto, se lo manda a la IA con la clave de
servicio, espera hasta 20 segundos y traduce los errores a algo que la web entienda.

**El horario.** Calcula los huecos libres del médico (por defecto, de lunes a viernes de 9:00 a 17:00, en
citas de 30 minutos), cuidando las diferencias de hora.

**Las transferencias.** Cambia el médico titular de un paciente, con o sin dejarle acceso al anterior, y
avisa a los involucrados.

**El archivo de fotos.** Guarda cada foto con un nombre al azar y revisa que nadie pueda pedir un
archivo fuera de su carpeta con nombres tramposos.

### Dónde guarda las cosas

El servidor no habla directo con la base de datos: habla con un «enchufe» estándar (`Store`, con unas
70 operaciones) al que se conecta la base real (PostgreSQL) o una versión que vive en memoria para las
pruebas. Una prueba especial corre los mismos casos contra las dos, para asegurar que se porten igual.

Las operaciones que tocan varias cosas a la vez, como dar de alta a un paciente con su cuenta, se hacen
«en transacción»: o se hace todo, o no se hace nada. Es como una transferencia bancaria: no puede salir
el dinero de una cuenta sin entrar en la otra.

### Avisos en tiempo real

La web del médico deja abierta una conexión con el servidor, como una radio encendida. Cuando hay una
alerta, el servidor habla por esa radio y la web reacciona al instante. Cada 25 segundos el servidor
manda una señal de «sigo aquí» para que ningún intermediario corte la conexión por inactividad. La
conexión dura lo que dura la credencial; al vencer, la web se reconecta con una nueva.

## Parte 2. La página web del médico

### Entrar

El médico escribe su correo y contraseña. La primera vez ve un código QR para Google Authenticator;
después, sólo escribe el código de 6 dígitos. La sesión se olvida al cerrar el navegador, porque en un
consultorio la computadora se comparte.

### Las páginas

| Página | Qué hace |
|---|---|
| Panel | La fila de estudios por revisar, ordenada por riesgo y antigüedad, con el motivo de cada uno («IA: infarto (92 %)», «QTc 510 ms»); además, las citas de hoy, los mensajes sin leer y las recetas en borrador. Se actualiza cada minuto |
| Pacientes | Lista con buscador y botones para abrir el expediente, subir un ECG, mandar mensaje, agendar cita o hacer receta |
| Nuevo paciente | Alta con ficha completa (CURP, tipo de sangre, peso, talla, antecedentes, medicamentos); al guardar muestra una sola vez el código de activación para el paciente |
| Expediente | Estudios, notas y archivos; datos del paciente; recetas; mensajes; transferir a otro médico |
| Estudio | La pantalla más importante (abajo) |
| Mensajes | Conversaciones a la izquierda y el chat a la derecha, como WhatsApp |
| Calendario | La semana con citas, alta y cancelación, y el horario de atención |
| Mi perfil | Datos del médico, cédula y foto |
| Administración | Sólo para el administrador: médicos, pacientes y acceso, estudios, anuncios y bitácora |

### La página del estudio: donde el médico decide

Aquí se cumple la regla de que el médico decide. La foto se puede ver de cinco formas:

| Vista | Qué muestra |
|---|---|
| Hallazgos | La foto con recuadros en las derivaciones donde algo se sale de lo normal |
| Original | La foto tal como se subió |
| Cuadrícula ubicada | Lo que encontró la IA: el papel, las filas y el formato |
| Señal | Las 12 derivaciones reconstruidas, como las grabaría el aparato |
| Derivaciones | La foto con el nombre de cada derivación en su lugar |

Debajo están los cuatro porcentajes de la IA, las medidas del latido con su margen de error y la lista de
hallazgos. El médico tiene tres botones: **autorizar**, **negar** o **corregir**. Si corrige, elige otra
clase o una categoría nueva y marca sobre la foto en qué derivaciones vio el problema.

Si la IA leyó mal la cuadrícula, el médico puede pasar al modo «ajustar»: mueve con el ratón las cuatro
esquinas y las líneas de filas y columnas, y pide un nuevo análisis. Como la foto puede estar en
perspectiva, la página hace un cálculo geométrico (una homografía) para que las líneas que dibuja el
médico caigan en el lugar correcto del papel. Es lo mismo que hace un programa de escaneo cuando
«endereza» un documento fotografiado en diagonal.

Desde aquí también se hace la receta ligada al estudio y se borra un estudio que no debió subirse,
siempre con un motivo.

### La alerta urgente

Cuando llega una alerta de riesgo alto, la web cubre la pantalla, suena tres pitidos, hace parpadear el
título de la pestaña y, si la pestaña está oculta, muestra un aviso del sistema. No se cierra con un clic
afuera: el médico tiene que abrir el estudio o marcar «Enterado». Es como la alarma de un monitor en un
hospital: no se apaga sola.

### Hecha a mano

La web no usa librerías de diseño ni de gráficas: los componentes, los íconos y la gráfica de la señal
están escritos en el proyecto, con los mismos colores que la app.

## Parte 3. La app del paciente

### Activar la cuenta

El paciente no se registra solo. Su médico lo da de alta y le entrega un código de activación. En la
app, el paciente toca «Activar mi cuenta», escribe su correo y el código, crea una contraseña y configura
Google Authenticator. Desde entonces, ese teléfono queda como de confianza y ya no pide el código; la
sesión se recuerda 7 días.

### Las seis pestañas

Inicio, Estudios, Citas, Recetas, Mensajes y Perfil. Mensajes muestra un punto rojo si hay mensajes sin
leer.

### Subir el electrocardiograma

El botón principal de Inicio es «Subir ECG». La app usa el escáner de documentos de Google: detecta los
bordes de la hoja, la endereza y recorta sólo el papel, como las apps que escanean recibos. Si el
teléfono no tiene los servicios de Google, usa la cámara normal; también se puede elegir una foto de la
galería.

### Lo que el paciente ve

La app nunca muestra lo que dijo la IA, porque el servidor no se lo manda. Traduce el estado del estudio
a palabras sencillas:

| Estado | Lo que ve el paciente |
|---|---|
| En revisión | Su médico todavía no lo revisa |
| Foto sin leer | El motivo y cómo tomar otra: hoja completa, de frente y con buena luz |
| Requiere atención | Hay algo que revisar con su médico |
| Diagnóstico | El resultado que validó su médico |

### La alerta grave

Si el estudio es de riesgo alto, una pantalla completa le dice al paciente que podría ser grave y que su
médico ya fue avisado. Le enumera los síntomas con los que debe llamar al 911 o ir a urgencias (dolor u
opresión en el pecho, falta de aire, sudor frío, desmayo) y las precauciones mientras tanto (no manejar,
reposar, tener el teléfono a la mano). Tiene un botón para llamar al 911 y otro para escribirle a su
médico.

### Avisos sin servicios externos

Las apps suelen recibir avisos de un servicio de Google (Firebase). CardioDetect no lo usa, para no
depender de cuentas externas. Con la app abierta, revisa cada minuto si hay avisos; con la app cerrada,
una tarea de Android lo revisa cada 15 minutos o más, cuando el sistema lo permite. Las alertas urgentes
van por un canal de máxima importancia, con sonido y vibración. El texto de un aviso nunca lleva el
diagnóstico, porque se ve en la pantalla bloqueada.

### Recetas con alarma

Cada medicamento de una receta firmada tiene un botón para crear su alarma. La app abre el reloj de
Android con el texto ya escrito («Tomar Losartán 50 mg») y el paciente sólo elige la hora. Atiende un
hallazgo de la encuesta a médicos: el 57.7 % señaló la falta de apego al tratamiento como la causa
principal de recaídas.

### Citas sin choques

El paciente ve los días con huecos libres de su médico, elige uno y la cita queda confirmada al momento.
Si dos pacientes intentan tomar el mismo hueco al mismo tiempo, la base de datos sólo deja pasar al
primero, gracias a una regla de unicidad. Es como dos personas que intentan sentarse en la misma silla:
sólo una se sienta.

## Cómo se probó

| Qué se prueba | Con qué | Para imaginarlo |
|---|---|---|
| Cada parte del servidor | Vitest | Revisar cada pieza antes de armar el coche |
| Que la base real y la de memoria se porten igual | Prueba de contrato contra PostgreSQL | Probar el aparato conectado a la pared y a la batería |
| El flujo del médico en lenguaje natural | Cucumber | Escribir «Dado un estudio, cuando el médico autoriza, entonces el paciente ve…» y que la computadora lo ejecute |
| Pedidos reales por la red | Postman y Newman | Un cliente misterioso que hace pedidos, incluidos algunos que deben ser rechazados |
| Que el servidor y su contrato digan lo mismo | Comparación automática | Revisar que el menú coincida con lo que sale de la cocina |
| Las pantallas de la web | Vitest con Testing Library | Probar cada botón |
| La web completa en un navegador | Playwright | Un robot que usa la página como el médico |
| La app | Jest | Probar cada pantalla y la sesión |

## Lo que falta o no está bien

| Tema | Estado |
|---|---|
| Fotos WebP | La web y el servidor las aceptan, pero la IA no las lee: quedan «no procesadas» |
| Validar dos veces | El servidor acepta una segunda validación y reemplaza la primera; la web no ofrece hacerlo |
| Correo del paciente | Si el médico lo cambia en el expediente, no cambia el correo con el que el paciente entra a la app |
| Cerrar sesión | No invalida la credencial en el servidor |
| Autenticador perdido de un paciente | No hay pantalla para restablecerlo |
| El contrato | Describe 51 de las 83 operaciones del servidor |

## Preguntas frecuentes

**¿Hay app para iPhone?** No. Expo permitiría compilarla para iOS, pero el proyecto sólo produjo la de
Android.

**¿La app está en la tienda de Google?** No. Se instala con un archivo APK firmado.

**¿El paciente puede hablar con su médico?** Sí, por mensajes, y puede citar un estudio o una receta en
la conversación.

## Para seguir

- **Nivel 2, ingeniería:** `docs/estudio/05-frontend-y-backend.md`, con las 83 rutas, cada servicio, cada
  página, cada pantalla y las librerías con versión.
- **Nivel 3, posgrado:** `docs/niveles/posgrado/14-backend-web-y-app.md`, con el diseño del dominio, la
  interacción humano-IA y la verificación.
- **La base de datos:** `docs/niveles/basico/17-base-de-datos.md`.
