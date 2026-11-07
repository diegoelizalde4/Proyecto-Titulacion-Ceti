# La arquitectura de CardioDetect, explicada para cualquier persona

> **Nivel 1 de 3: básico.** Para quien no estudió ingeniería. Explica de qué partes está hecho
> CardioDetect, cómo se hablan entre sí y por qué se armó así, con ejemplos de la vida diaria. El mismo
> tema en los otros niveles: **nivel 2, ingeniería**, `docs/estudio/02-arquitectura.md`; **nivel 3,
> posgrado**, `docs/niveles/posgrado/11-arquitectura.md`. Estado al 6 de noviembre de 2026; la
> arquitectura no ha cambiado desde el 24 de septiembre.

## En una frase

CardioDetect está hecho de cuatro programas que trabajan juntos (una app para el paciente, una página
web para el médico, un servidor central y un servicio de inteligencia artificial), más una base de datos
y un almacén de archivos, todos en la nube de Microsoft.

## Qué es una arquitectura de software

La arquitectura de un programa es como el plano de una casa: dice qué cuartos hay, para qué sirve cada
uno, por dónde se pasa de uno a otro y qué muros cargan el peso. No dice de qué color se pintan las
paredes; eso son los detalles. Este documento describe el plano de CardioDetect.

## La regla que ordena todo: el médico decide

Antes de ver las partes, hay una regla que manda sobre todas: **la inteligencia artificial nunca escribe
un diagnóstico por sí sola**. Propone, y el médico autoriza, niega o corrige. Se le llama «humano en el
ciclo» (en inglés, *human-in-the-loop*). Esa regla no está sólo en la pantalla: el servidor central
nunca le manda al paciente lo que dijo la IA. Aunque alguien cambiara la app, no podría ver un
prediagnóstico sin revisar, porque ese dato nunca le llega.

## Las partes, con un restaurante como ejemplo

```mermaid
flowchart LR
  P[Paciente<br/>app Android] --> B[Servidor central<br/>backend]
  M[Médico<br/>página web] --> B
  A[Administrador<br/>página web] --> B
  B --> IA[Inteligencia artificial]
  B --> DB[(Base de datos)]
  B --> S[(Almacén de fotos)]
```

| Parte | En el restaurante | Qué hace en CardioDetect |
|---|---|---|
| App del paciente | Una mesa | El paciente sube la foto de su ECG, ve su resultado validado, sus recetas y sus citas, y escribe a su médico |
| Página web del médico | Otra mesa | El médico revisa estudios, valida, lleva el expediente, hace recetas, agenda citas y responde mensajes |
| Panel del administrador | La gerencia | Da de alta médicos, reparte pacientes, publica anuncios y revisa la bitácora |
| Servidor central (backend) | El mesero | Recibe cada pedido, revisa que quien lo pide tenga permiso, y lo lleva a donde corresponde |
| Inteligencia artificial | La cocina especializada | Recibe una foto y regresa el análisis; no guarda nada |
| Base de datos | El archivero | Guarda pacientes, estudios, diagnósticos, recetas, citas, mensajes y la bitácora |
| Almacén de fotos | La bodega | Guarda las fotos de los electrocardiogramas y los archivos del expediente |

En un buen restaurante, los clientes no entran a la cocina ni abren el archivero: todo pasa por el
mesero. Aquí igual. La app y la web sólo hablan con el servidor central, y el servidor central es el
único que habla con la IA, con la base de datos y con el almacén. Así hay una sola puerta que vigilar:
todo lo que llega se revisa en un mismo lugar.

## Por qué la inteligencia artificial vive aparte

La IA es un programa separado del servidor central por cuatro razones:

1. **Habla otro idioma.** Está escrita en Python, porque ahí están las herramientas científicas para
   procesar imágenes; el resto está en JavaScript y TypeScript.
2. **Necesita más espacio.** Usa el doble de memoria que el servidor central.
3. **No necesita salir a la calle.** No tiene entrada desde internet; sólo el servidor central la puede
   llamar, por una red interna y con una clave. Es como una cocina sin puerta a la calle.
4. **No guarda nada.** Recibe una foto y devuelve un resultado. Por eso se puede reemplazar o duplicar
   sin tocar los datos de nadie.

## Qué pasa cuando el paciente sube una foto

```mermaid
sequenceDiagram
  participant App as App del paciente
  participant B as Servidor central
  participant S as Almacén de fotos
  participant IA as Inteligencia artificial
  participant W as Web del médico
  App->>B: Sube la foto
  B->>S: Guarda la foto primero
  B->>IA: Pide el análisis (máximo 20 s)
  IA-->>B: Clase, porcentajes, medidas
  B->>B: Guarda el resultado como «por revisar»
  B-->>App: «En revisión»
  B-->>W: Aparece en la cola del médico
  Note over B,W: Si es de riesgo alto, alerta inmediata al médico
  W->>B: El médico autoriza, niega o corrige
  B-->>App: Ahora sí, el diagnóstico validado
```

Hay dos detalles de diseño en este recorrido:

- **La foto se guarda antes de llamar a la IA.** Si la IA falla o tarda más de 20 segundos, el estudio
  queda como «no procesado», la foto sigue ahí y el médico puede pedir que se analice otra vez. No se
  pierde nada.
- **El paciente espera al médico.** La app dice «en revisión» hasta que el médico decide.

## Cómo se hablan las partes

| Conexión | Para imaginarlo |
|---|---|
| Todo viaja cifrado (HTTPS) | Un sobre sellado: quien lo intercepte no puede leerlo |
| Cada petición lleva una credencial temporal (JWT) | El brazalete de un evento: dice quién eres y vence a los 15 minutos |
| El servidor central llama a la IA con una clave de servicio | Una contraseña que sólo conocen el mesero y la cocina |
| Las fotos se piden con un enlace que vence en 10 minutos | Un boleto con hora: sirve para entrar ahora, no mañana |
| Las alertas urgentes llegan al momento (Server-Sent Events) | Una radio que el médico deja encendida: el servidor habla en cuanto hay algo |
| Además, cada tanto la web y la app preguntan si hay novedades | Como revisar el buzón cada rato, por si la radio se cortó |

¿Por qué enlaces que vencen? Una etiqueta de imagen en una página web no puede mandar la credencial del
usuario. Entonces el servidor revisa primero si quien pide la foto tiene derecho a verla, y le da un
enlace corto que sólo sirve para esa foto y sólo por 10 minutos. Si alguien copia el enlace, al rato ya
no sirve.

## Cómo está organizado el servidor central por dentro

El servidor central tiene capas, como un edificio de oficinas:

1. **La recepción** (rutas): recibe la petición y revisa que venga bien llenada.
2. **El guardia** (middleware): revisa la credencial y el puesto de quien pide (paciente, médico o
   administrador).
3. **Las oficinas** (servicios): hacen el trabajo, por ejemplo calcular el riesgo de un estudio.
4. **El archivo** (almacenamiento): guarda y lee los datos.

El archivo tiene una idea ingeniosa. El servidor no habla directo con la base de datos: habla con un
«enchufe» estándar llamado `Store`. A ese enchufe se le puede conectar la base de datos real
(PostgreSQL) o una versión que vive sólo en memoria. Las pruebas automáticas usan la de memoria, que es
rapidísima y no necesita instalar nada; en la nube se usa la real. Es como un aparato que funciona igual
conectado a la pared o a una batería. Para estar seguros de que las dos se portan igual, una prueba
especial corre los mismos casos contra las dos.

## Todo en un solo repositorio

El código de las cuatro partes, la documentación y los scripts para la nube viven en un mismo
repositorio de git, una especie de carpeta compartida con historial completo. Si un cambio toca la app,
la web y el servidor a la vez, entra en un solo paquete con sus pruebas. Es como tener todos los planos
de una casa en una misma carpeta y no repartidos entre arquitectos.

## Las decisiones importantes y por qué se tomaron

Cada decisión tenía otra opción. Aquí están las principales y por qué se escogió una:

| Decisión | La otra opción | Por qué se escogió |
|---|---|---|
| Servidor central en Node.js | Laravel (PHP), como decía el plan de junio | Ya había un servidor en Node probado contra el contrato y usaba el mismo lenguaje que la web y la app; en la computadora de trabajo no había PHP |
| App con React Native y Expo | Una app nativa en Kotlin | No había herramientas de Android instaladas al decidir, y Expo permitía probar en web y en Android desde el mismo código |
| Lectura de la foto por geometría y modelo XGBoost | Una red neuronal profunda | 490 electrocardiogramas distintos no alcanzan para una red profunda; XGBoost se explica y corre sin tarjeta gráfica |
| IA en su propio contenedor, sin entrada desde internet | Meterla dentro del servidor central | Otro lenguaje, otra memoria y aislada |
| Azure Container Apps | Servidores virtuales | Un solo servicio para los tres programas, red interna para la IA y se paga por uso |
| Segundo factor con código del celular, hecho en casa | Un servicio de identidad de Microsoft | Ese servicio obligaba a rehacer el acceso de la web y de la app |
| Alertas por Server-Sent Events | Que la web pregunte cada 30 segundos | Sólo hace falta avisar del servidor al médico, y SSE pasa sin problema por los intermediarios |
| Avisos al teléfono sin Firebase | Notificaciones push de Google | Sin cuentas externas ni credenciales; a cambio, con la app cerrada un aviso puede tardar de 15 minutos a un par de horas |
| Un solo servidor central, sin copias | Varias copias que se reparten el trabajo | Algunos datos (los intentos fallidos de acceso y las conexiones de las alertas) viven en memoria; con varias copias se partirían |

## Lo que se planeó y lo que se construyó

Los documentos de junio describían algunas cosas que al final se hicieron distinto. Conviene saberlo,
porque en la presentación alguien puede comparar:

| Se planeó | Se construyó |
|---|---|
| Servidor central en Laravel | Node.js con Express y TypeScript |
| App en Kotlin | React Native con Expo |
| Identidad con un servicio de Microsoft | Credenciales propias con segundo factor |
| Secretos en una bóveda (Key Vault) | Secretos guardados en la configuración de cada contenedor |
| Un firewall de aplicaciones web | No se construyó |
| Pipeline de IA por capas con red neuronal opcional | Lector guiado por el papel y XGBoost |

Lo que no se construyó está anotado como pendiente en el documento de seguridad.

## Cualidades del sistema

Los ingenieros evalúan una arquitectura por sus «atributos de calidad». En palabras sencillas:

| Cualidad | La pregunta | Cómo está CardioDetect |
|---|---|---|
| Rendimiento | ¿Es rápido? | Unos 3 segundos por foto; el requisito era menos de 5 |
| Disponibilidad | ¿Siempre está en línea? | No hay respaldo duplicado: si el servidor central se reinicia, el sistema se detiene unos segundos. La base de datos guarda respaldos de 7 días |
| Escalabilidad | ¿Aguanta más usuarios? | La IA se podría duplicar fácilmente; el servidor central necesitaría cambios para tener varias copias |
| Seguridad | ¿Protege los datos? | Segundo factor obligatorio, cada médico ve sólo a sus pacientes, IA sin entrada pública; 28 puntos por mejorar documentados |
| Mantenibilidad | ¿Es fácil de cambiar sin romper? | 512 pruebas automáticas que corren con cada cambio |
| Portabilidad | ¿Se puede llevar a otro lado? | Todo el sistema se levanta en una computadora con un solo comando (Docker Compose), con el mismo código que en la nube |

## Los límites que hay que decir

1. **No hay copias de respaldo en marcha.** Un solo servidor central y una sola IA.
2. **La infraestructura se creó con comandos, no con un plano automático.** Para recrearla en otra
   cuenta de Azure hay que seguir los scripts en orden.
3. **El modelo aprendió de escaneos de un solo conjunto de datos.** Su exactitud con fotos de celular
   no está medida.

## Preguntas frecuentes

**¿Por qué no hicieron todo en un solo programa?** Porque la IA necesita otro lenguaje y otra memoria, y
porque aislarla de internet la protege. Separar también permite cambiar una parte sin tocar las demás.

**¿Qué es un contenedor?** Una caja estándar que lleva el programa con todo lo que necesita para correr,
como un contenedor de barco: se sube a cualquier barco y llega igual.

**¿Qué pasa si se cae la IA?** El resto sigue funcionando. Los estudios quedan «no procesados» con su
foto, y el médico los puede mandar a analizar otra vez.

## Para seguir

- **Nivel 2, ingeniería:** `docs/estudio/02-arquitectura.md`, con los flujos, los protocolos, las
  decisiones y las tecnologías con versión.
- **Nivel 3, posgrado:** `docs/niveles/posgrado/11-arquitectura.md`, con las tácticas, los
  compromisos entre atributos de calidad y cómo evolucionaría.
- **La nube a detalle:** `docs/niveles/basico/12-despliegue-y-nube.md`.
