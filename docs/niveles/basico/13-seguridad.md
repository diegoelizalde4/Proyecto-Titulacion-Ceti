# La seguridad de CardioDetect, explicada para cualquier persona

> **Nivel 1 de 3: básico.** Para quien no estudió ingeniería. Explica cómo CardioDetect protege los
> datos de los pacientes, qué controles tiene y qué le falta, con ejemplos de la vida diaria. El mismo
> tema en los otros niveles: **nivel 2, ingeniería**, `docs/estudio/04-seguridad.md`; **nivel 3,
> posgrado**, `docs/niveles/posgrado/13-seguridad.md`. Estado al 6 de noviembre de 2026; los controles
> son los desplegados el 24 de septiembre y la lista de brechas es la del 27 de septiembre.

## En una frase

CardioDetect protege los datos médicos con varias capas, como una casa con reja, puerta, cerradura y
caja fuerte: para entrar se necesitan contraseña y un código del celular, cada médico sólo ve a sus
pacientes, todo viaja cifrado y cada acción importante queda anotada; el equipo además revisó su propio
sistema y anotó lo que le falta.

## Por qué importa tanto

CardioDetect guarda electrocardiogramas, diagnósticos, recetas y datos de identidad (nombre, CURP,
antecedentes). La ley mexicana los considera **datos personales sensibles**: si se filtran, pueden dañar
a una persona, por ejemplo al negarle un seguro o un empleo. El equipo tomó como referencia la norma
mexicana de expedientes clínicos electrónicos (NOM-024-SSA3-2012) y fijó un nivel de seguridad
«reforzado».

## La idea de fondo: varias capas

En seguridad no se confía en una sola cerradura. Se ponen varias, de modo que si una falla, la
siguiente detenga al intruso. Se le llama **defensa en profundidad**.

| Lo que alguien malintencionado intentaría | La capa que lo detiene |
|---|---|
| Adivinar o robar una contraseña | Además necesita el código del celular, y a los 5 códigos erróneos la cuenta se bloquea 15 minutos |
| Robar la base de datos | Las contraseñas no están guardadas tal cual y los secretos del celular están cifrados |
| Robar la credencial de una sesión | Vence a los 15 minutos |
| Activar la cuenta de otra persona | Necesita un código de activación que el médico entrega en mano |
| Ver pacientes ajenos | El servidor revisa en cada consulta si ese paciente es suyo |
| Abrir la foto de un ECG con un enlace copiado | El enlace vence a los 10 minutos y sólo sirve para esa foto |
| Llamar directo a la inteligencia artificial | No tiene entrada desde internet y pide una clave |
| Que el paciente vea un diagnóstico sin revisar | El servidor nunca se lo manda |
| Hacer algo sin que quede registro | La bitácora anota quién, qué y cuándo |

## 1. Entrar al sistema: dos pasos

### La contraseña y el código del celular

Desde el 13 de septiembre, la contraseña sola no basta. Después de escribirla, el sistema pide un código
de 6 dígitos que muestra la app Google Authenticator en el celular y que cambia cada 30 segundos. Es
como el token del banco: aunque alguien sepa la contraseña, sin el celular no entra.

La primera vez, el sistema muestra un código QR que el usuario escanea con Google Authenticator. Desde
ese momento, el celular y el servidor comparten un secreto y, con la hora, los dos calculan el mismo
código. Nadie se lo dice al otro: lo calculan por separado, como dos relojes sincronizados.

### Detalles que hacen la diferencia

- **Margen de reloj.** Se acepta el código actual, el anterior y el siguiente, por si el reloj del
  celular va un poco adelantado o atrasado.
- **Un código no sirve dos veces.** Si alguien ve el código por encima del hombro e intenta usarlo
  después, el sistema ya lo dio por usado.
- **Bloqueo.** Cinco códigos equivocados bloquean la cuenta 15 minutos. Probar el millón de
  combinaciones posibles tardaría años.

El cálculo del código se programó a mano siguiendo el estándar internacional (RFC 6238), y las pruebas
lo comparan con los ejemplos oficiales del estándar.

### El teléfono de confianza

En la app, el paciente sólo escribe el código del celular la primera vez en cada teléfono. Después, el
teléfono queda registrado como de confianza con una ficha guardada en una zona cifrada del propio
Android. Es como la tarjeta de un estacionamiento que ya conoce tu coche.

## 2. Las contraseñas no se guardan

El sistema no guarda la contraseña de nadie. Guarda el resultado de pasarla por una función llamada
**scrypt**, que funciona como una licuadora: es fácil hacer el licuado con la fruta, pero imposible
recuperar la fruta a partir del licuado. Cuando alguien inicia sesión, el sistema licúa lo que escribió
y compara los licuados.

Además, a cada contraseña se le agrega una **sal**: un ingrediente al azar distinto para cada persona.
Así, dos personas con la misma contraseña tienen licuados distintos, y un atacante no puede usar una
lista de licuados ya preparados.

scrypt además está hecho a propósito para ser lento y gastar memoria, lo que vuelve carísimo probar
millones de contraseñas.

Los secretos del código del celular sí tienen que poder recuperarse (el servidor los usa para calcular
el código), así que se guardan en una **caja fuerte**: cifrados con AES-256-GCM, el mismo tipo de
cifrado que usan los bancos. Sin la llave, que vive fuera de la base de datos, son ilegibles.

## 3. Mientras usas el sistema: las credenciales

Al iniciar sesión, el sistema entrega dos credenciales digitales (llamadas JWT):

| Credencial | Cuánto dura | Para imaginarlo |
|---|---|---|
| De acceso | 15 minutos | El brazalete de un evento: se muestra en cada puerta y vence pronto |
| De renovación | 7 días | El boleto que permite pedir un brazalete nuevo sin volver a formarse |

En la web, la sesión se olvida al cerrar el navegador, porque en un consultorio la computadora se
comparte. En el celular, que es personal, se recuerda 7 días.

## 4. Las cuentas nuevas

Un paciente no se puede registrar solo. Su médico lo da de alta y el sistema genera un **código de
activación** de 8 caracteres, como `K7QM-4XTR`, que el médico ve una sola vez y le entrega al paciente.
Es como entregar la llave de un departamento en mano: sin la llave, nadie entra aunque sepa la
dirección.

El código está pensado para dictarse sin errores: no usa letras que se confundan con números (ni la O
con el 0, ni la I o la L con el 1). Vence a los 7 días, se guarda licuado como una contraseña y, con 5
intentos cada 15 minutos, probar todas las combinaciones tardaría millones de años.

Las cuentas de los médicos las crea el administrador, con dos contraseñas distintas: una para entrar y
otra para firmar recetas.

## 5. Quién puede ver qué

Identificar a alguien (autenticar) no es lo mismo que decidir qué puede tocar (autorizar). Es como un
hospital: el gafete dice quién eres, pero cada piso tiene sus reglas de quién pasa.

| Acción | Paciente | Médico | Administrador |
|---|---|---|---|
| Ver su propio expediente | Sí, sin lo que dijo la IA | No aplica | No |
| Ver expedientes | No | Sólo de sus pacientes | No |
| Validar un estudio o firmar una receta | No | Sí, de sus pacientes | No |
| Crear médicos y revisar la bitácora | No | No | Sí |

La regla de «sus pacientes» (los propios o los que otro médico le compartió) vive en una sola consulta
que usan todas las partes del servidor. Si un médico pide el estudio de un paciente ajeno, el sistema
responde «prohibido» aunque su sesión sea válida. Y quien decide es siempre el servidor, nunca la app ni
la página, porque una app se puede modificar; el servidor no.

Otro cuidado: las preguntas a la base de datos se hacen con casillas fijas (consultas parametrizadas).
Es como un formulario donde cada dato va en su casilla: aunque alguien escriba algo malicioso en el
nombre, el sistema lo trata como un nombre y no como una orden. Eso evita un ataque muy común llamado
inyección SQL.

## 6. Los datos en el camino y guardados

- **En el camino:** todo viaja cifrado con HTTPS, como un sobre sellado.
- **Las fotos:** no tienen una dirección pública. Para verlas, el servidor revisa primero si tienes
  derecho y te da un enlace que vence en 10 minutos, como un boleto con hora.
- **La inteligencia artificial:** vive en una red interna sin puerta a la calle.
- **El prediagnóstico:** el servidor no se lo manda al paciente. Si un estudio es de riesgo alto, el
  paciente recibe una alerta con precauciones y síntomas de alarma, pero sin diagnóstico, y su médico
  recibe una alerta inmediata.

## 7. Configuración y bitácora

- **Las claves del sistema** no están en el código: se guardan como secretos en la configuración de la
  nube.
- **El servidor no arranca con claves de prueba.** Si alguien intentara ponerlo en producción con las
  contraseñas de demostración, se niega a iniciar.
- **La bitácora** anota quién hizo cada acción importante y cuándo: validar un estudio, firmar una
  receta, crear un médico. Es el libro de visitas de un edificio.

## 8. Cómo se revisó

El equipo no sólo construyó controles: también atacó su propio sistema, con permiso y sin dañar nada.
El 24 y el 27 de septiembre revisó el código línea por línea, buscó fallas conocidas en las librerías,
hizo peticiones de sólo lectura al sistema publicado en Azure y revisó la configuración de la nube.

Además hay pruebas automáticas de seguridad: por ejemplo, que la contraseña sola no abra sesión, que un
médico no vea pacientes ajenos y que un código ya usado sea rechazado.

## 9. Lo que falta, dicho con honestidad

La revisión anotó **28 brechas**: puntos donde la seguridad puede mejorar. Ninguna es crítica: la
revisión de quién ve qué y la protección de las consultas a la base resistieron las pruebas. Una ya se corrigió: el paciente veía el prediagnóstico antes de
que el médico lo validara, y desde el 24 de septiembre ya no. Estas son las más importantes de las que
siguen abiertas:

| Brecha | En palabras sencillas | Por qué importa |
|---|---|---|
| Firma de recetas simple | La norma pide firma electrónica avanzada (como la e.firma del SAT) y se usa una contraseña de firma | Una receta así no tendría validez legal plena |
| Sesiones que no se pueden cortar | Cerrar sesión o cambiar la contraseña no invalida las credenciales que ya existen | Si alguien roba una sesión, puede seguir usándola |
| Sin límite de intentos en la contraseña | El código del celular sí se bloquea; la contraseña no | Facilita probar contraseñas, aunque falte el código |
| Sin encabezados de seguridad | El servidor no manda las instrucciones de protección que entienden los navegadores | Deja abiertas algunas formas de ataque desde páginas maliciosas |
| Usuario de la base con demasiados permisos | El servidor entra a la base como administrador | Si alguien entrara, podría modificar la bitácora |
| La base acepta intentos de conexión de cualquier servicio de Azure | La puerta de la base está abierta a todo Azure, protegida sólo por la contraseña | Bastaría con conocer esa contraseña |
| Documentos que prometían más | Algunos documentos de diseño mencionaban controles que no se construyeron | En una defensa, alguien podría comprobarlo |

Antes de usarlo con pacientes reales, el plan dice cerrar primero las sesiones, el límite de intentos,
los encabezados y la puerta de la base de datos, y la firma avanzada si las recetas van a tener validez
legal. El plan completo, con el orden y el esfuerzo estimado (desde menos de una hora hasta un día por
punto), está en el documento de nivel 2. Diego decidió documentar las brechas primero y dejar la
corrección para después, por el trabajo que implicaba.

## 10. Lo que se planeó y no se hizo

Algunos documentos de diseño mencionaban un firewall de aplicaciones web, una bóveda de claves (Key
Vault), cifrado adicional de datos dentro de la aplicación y verificación de la cédula profesional del
médico. No se construyeron. Esto está anotado como brecha para que nadie confunda el diseño con lo que
existe.

## Preguntas frecuentes

**¿Es seguro?** Tiene los controles importantes para un prototipo con datos sensibles y una lista
honesta de lo que falta. No está listo para pacientes reales sin cerrar primero las brechas
prioritarias.

**¿Qué pasa si pierdo el celular?** El médico pide al administrador que restablezca su autenticador. En
el caso de un paciente, hoy se hace directamente en la base de datos; falta una pantalla para eso.

**¿El administrador puede ver mi diagnóstico?** No puede abrir expedientes ni estudios. Sí ve, para
repartir pacientes, el nombre, la edad y el último resultado; está anotado como brecha menor.

**¿Por qué no usaron un servicio de identidad de Microsoft?** No existía la cuenta de ese servicio y
adoptarlo obligaba a rehacer el acceso de la web y de la app. El segundo factor hecho en casa sigue el
estándar y está probado contra sus ejemplos oficiales.

## Para seguir

- **Nivel 2, ingeniería:** `docs/estudio/04-seguridad.md`, con cada control, su código, las
  librerías, el análisis y el plan de corrección completo.
- **Nivel 3, posgrado:** `docs/niveles/posgrado/13-seguridad.md`, con el modelo de amenazas, el
  análisis criptográfico y el marco normativo.
- **Dónde se guarda cada dato:** `docs/niveles/basico/15-datos.md`.
