# La base de datos de CardioDetect, explicada para cualquier persona

> **Nivel 1 de 3: básico.** Para quien no estudió ingeniería. Explica cómo está construida la base de
> datos de CardioDetect, cómo evita errores cuando muchos la usan a la vez y qué le falta, con ejemplos
> de la vida diaria. El mismo tema en los otros niveles: **nivel 2, ingeniería**,
> `docs/estudio/08-base-de-datos.md`; **nivel 3, posgrado**, `docs/niveles/posgrado/17-base-de-datos.md`.
> Estado al 6 de noviembre de 2026; el esquema no ha cambiado desde el 24 de septiembre.

## En una frase

La base de datos de CardioDetect es un PostgreSQL 16 en Azure con 19 tablas, que sólo el servidor
central puede usar, y que se protege a sí misma de datos inválidos, de duplicados y de dos personas
cambiando lo mismo al mismo tiempo.

## Las respuestas rápidas

| Pregunta | Respuesta |
|---|---|
| ¿Qué programa es? | PostgreSQL 16, una base de datos gratuita y de las más usadas del mundo, administrada por Azure |
| ¿Cuántas tablas? | 19, con 14 índices propios |
| ¿Quién la usa? | Sólo el servidor central, con 10 conexiones abiertas que se reparten |
| ¿Cuánto ocupa? | 4.42 GB de 32 disponibles (13 %) |
| ¿Cuánto cuesta? | Nada: entra en los servicios gratuitos de la suscripción de estudiante; a precio de lista serían unos 17.70 dólares al mes |
| ¿Cómo se prueba? | 25 pruebas que corren igual contra la base real y contra una copia en memoria |

## Qué es una base de datos relacional

Una base de datos relacional guarda la información en **tablas**. Cada tabla es como una hoja de
cálculo: cada **fila** es un registro (un paciente) y cada **columna** es un dato (su nombre, su fecha de
nacimiento). Para pedirle cosas se usa un lenguaje llamado **SQL**: «dame los estudios de este paciente,
del más reciente al más antiguo».

Lo «relacional» es que las tablas se conectan. La tabla de estudios no repite el nombre del paciente:
guarda el número que identifica al paciente, y con ese número se busca su ficha. Es como en un archivero:
las hojas sueltas llevan el número de expediente y no el nombre completo copiado en cada una.

## Las reglas que la base hace cumplir sola

Una base de datos bien diseñada no confía ciegamente en el programa que la usa. Tiene reglas propias, y
si alguien intenta guardar algo que las rompe, se niega.

| Regla | Qué hace | Para imaginarlo |
|---|---|---|
| Llave primaria | Cada fila tiene un identificador único | El número de CURP: no hay dos iguales |
| Llave foránea | Un estudio sólo puede apuntar a un paciente que existe | No se puede archivar una hoja con un número de expediente que no existe |
| Único | No se repite un valor, como el correo de una cuenta | Dos personas no pueden tener el mismo correo de acceso |
| Rango (CHECK) | El peso entre 0 y 500 kg, la talla entre 21 y 259 cm | Un formulario que no acepta una edad de 300 años |
| Lista cerrada (enumerado) | El estado de un estudio sólo puede ser uno de cuatro | Un menú desplegable sin la opción de escribir otra cosa |
| Obligatorio (NOT NULL) | Lo indispensable no puede quedar vacío | El campo con asterisco |

## Los índices: el índice de un libro

Buscar los estudios de un paciente revisando todas las filas sería como buscar un tema leyendo el libro
completo. Un **índice** es como el índice al final de un libro: dice dónde está cada cosa. La base tiene
14 índices hechos a la medida de las búsquedas que hace el servidor: los pacientes de un médico, los
estudios de un paciente del más reciente al más antiguo, las citas de la semana, los mensajes en orden,
la campana de avisos.

Un índice especial evita las citas dobles: no deja que existan dos citas **confirmadas** del mismo médico
a la misma hora. Si una cita se cancela, el horario se libera solo, porque el índice sólo cuenta las
confirmadas.

## Datos con forma libre: los campos JSON

Casi todo en la base tiene una forma fija. Pero la respuesta de la IA cambia según el estudio: a veces
hay hallazgos en tres derivaciones, a veces en ninguna; las medidas, las imágenes y la distribución de la
hoja tienen su propia estructura. Para eso se usan **campos JSON**, que son como un sobre dentro del
expediente donde se guarda un documento con su propio formato. La base los guarda y los puede consultar,
pero no les exige columnas fijas.

## Cuando muchos usan la base a la vez

Este es el problema más interesante de una base de datos: qué pasa si dos personas hacen algo al mismo
tiempo. CardioDetect resuelve cuatro casos.

### 1. Todo o nada: las transacciones

Dar de alta un paciente escribe en tres tablas: su ficha, su cuenta pendiente y el acceso de su médico.
Si se guardaran dos y la tercera fallara, quedaría un paciente a medias. Para evitarlo, esas tres
escrituras van en una **transacción**: o se hacen las tres, o no se hace ninguna. Es como una
transferencia bancaria: el dinero no puede salir de una cuenta sin entrar en la otra.

Lo mismo pasa al validar un estudio (la decisión y el cambio de estado van juntos), al hacer una receta
(la receta nunca queda sin medicamentos) y al borrar un estudio indebido.

### 2. Números de expediente sin repetir

El número de expediente nuevo es el mayor que existe más uno. Si dos médicos dan de alta a la vez, los
dos podrían leer el mismo «mayor» y asignar el mismo número. La base pone un **candado** mientras asigna:
el segundo espera a que el primero termine. Es el dispensador de turnos de un banco. Y por si algo
fallara, la regla de «único» es la última red.

### 3. Un código del celular no se usa dos veces

Si alguien manda el mismo código de acceso dos veces muy rápido, el servidor podría leer «todavía no se
usó» en las dos peticiones y aceptar las dos. Para evitarlo, la condición se revisa dentro de la misma
escritura: «anota este código como usado **sólo si** no se había usado». La base hace las dos cosas en
un solo paso y sólo una petición gana. Es como sentarse en una silla: comprobar si está libre y sentarse
ocurren en el mismo movimiento.

### 4. Dos pacientes y la misma hora

Si dos pacientes eligen la misma hora con el mismo médico al mismo tiempo, el índice de citas sólo deja
pasar la primera. El servidor reconoce el error de la segunda y le contesta al paciente que ese horario
se acaba de ocupar.

## Cómo crece la base sin perder datos

Cada ronda de trabajo agregó cosas: en septiembre se sumaron el segundo factor, los mensajes, las
mediciones de la IA. Agregar tablas o columnas a una base con datos es delicado: no se puede vaciar el
archivero para cambiar los cajones.

CardioDetect lo resolvió con un solo archivo que describe la base completa y que el servidor ejecuta
cada vez que arranca. El truco es que cada instrucción dice «créalo **si no existe**». Ejecutarlo dos
veces deja la base igual que ejecutarlo una. A esto se le llama **idempotencia**, y es como presionar
varias veces el botón del elevador: el elevador viene una sola vez.

| Fecha | Qué se agregó |
|---|---|
| Junio | Usuarios, pacientes, estudios, predicciones, validaciones, recetas y bitácora |
| 12 de septiembre | Perfil del médico, ficha del paciente, notas, archivos, horario y citas |
| 13 de septiembre | Segundo factor, activación de cuentas y teléfonos de confianza |
| 17 de septiembre | Administrador, pacientes compartidos, categorías, notificaciones |
| 18 de septiembre | Mensajes, anuncios y derivaciones marcadas |
| 23 de septiembre | Mediciones del trazo y motivo de rechazo de la IA |

La ventaja es la sencillez: no hay un paso extra al desplegar. El costo es que no se puede «deshacer»
un cambio de forma automática. Si la base creciera mucho, convendría una herramienta de migraciones.

## El enchufe estándar

El servidor no habla directo con PostgreSQL: habla con una interfaz llamada `Store`, un enchufe estándar
con unas 70 operaciones (dar de alta un paciente, guardar una validación, listar citas). A ese enchufe se
le conectan dos cosas: la base real y una versión que vive en la memoria. Las pruebas usan la de memoria,
que es instantánea; la nube usa la real.

¿Cómo se sabe que las dos se portan igual? Con **25 pruebas de contrato**: los mismos casos se corren
contra las dos, y en la línea de revisión automática se corren contra un PostgreSQL 16 real. Si algo
funciona en una y no en la otra, la prueba falla antes de llegar a los usuarios.

## La seguridad de los datos

| Dato | Cómo se guarda |
|---|---|
| Contraseñas y códigos de activación | Licuados con scrypt: no se pueden recuperar |
| Secretos del código del celular | Cifrados con AES-256-GCM, como en una caja fuerte |
| Teléfonos de confianza | Sólo la huella del token, no el token |
| Todo lo demás | Protegido por el acceso: sólo el servidor entra, y el servidor revisa en cada consulta si ese paciente es del médico que pregunta |

Todas las preguntas a la base usan casillas fijas para los datos, lo que impide que alguien cuele una
orden maliciosa escrita en un campo.

## La calidad de los datos

El equipo revisó la base con una norma internacional de calidad de datos, la ISO/IEC 25012. En palabras
sencillas:

| Cualidad | La pregunta | Cómo se cumple |
|---|---|---|
| Exactitud | ¿Los datos son correctos? | Rangos que rechazan valores imposibles |
| Completitud | ¿Falta algo indispensable? | Campos obligatorios |
| Consistencia | ¿Los datos se contradicen? | Llaves, valores únicos, listas cerradas y transacciones |
| Credibilidad | ¿Se puede confiar en quién lo dijo? | Cada validación guarda qué médico la hizo y cuándo |
| Actualidad | ¿Está al día? | El último resultado del paciente se recalcula al validar o borrar |
| Confidencialidad | ¿Sólo lo ve quien debe? | Contraseñas licuadas, secretos cifrados y acceso por médico |
| Trazabilidad | ¿Se sabe quién hizo qué? | La bitácora |
| Recuperabilidad | ¿Se puede recuperar si algo sale mal? | Respaldos automáticos de 7 días |
| Disponibilidad | ¿Siempre está? | Un solo servidor, sin copia en marcha: es una limitación |

## Lo que le falta

| Limitación | En palabras sencillas | Cómo se mejoraría |
|---|---|---|
| La conexión cifrada no revisa el certificado | Es como confiar en un sobre sellado sin revisar quién lo selló | Revisar el certificado de Azure |
| El servidor entra como dueño de la base | Si alguien tomara el servidor, podría borrar o reescribir todo | Un usuario con los permisos mínimos |
| La bitácora se podría editar | Ninguna pantalla lo hace, pero la base lo permite | Quitar el permiso de editar y borrar en la bitácora |
| La puerta acepta intentos de todo Azure | Bastaría conocer la contraseña | Red privada o lista de direcciones permitidas |
| Las consultas al expediente no se registran | No se sabe quién abrió un expediente | Registrar las lecturas |
| Un solo servidor | Si la zona falla, el sistema se cae | Servidor de respaldo en otra zona |
| El aislamiento entre médicos depende del servidor | Si una parte del código olvidara revisar, la base no lo impediría | Reglas por renglón dentro de la propia base (RLS) |

Las cuatro primeras están en la lista de brechas de seguridad con su plan de corrección.

## Preguntas frecuentes

**¿Por qué PostgreSQL y no otra base?** Es gratuita, muy confiable, maneja bien datos con forma libre
(JSON) y Azure la ofrece administrada. La primera versión del proyecto ya la había elegido.

**¿Qué pasa si se borra algo por error?** Los respaldos permiten regresar la base a cualquier momento de
los últimos 7 días, en un servidor nuevo. Esa restauración nunca se ha probado.

**¿Se puede usar sin internet?** Para desarrollo sí: con Docker Compose se levanta una base igual en la
computadora.

## Para seguir

- **Nivel 2, ingeniería:** `docs/estudio/08-base-de-datos.md`, con las 19 tablas columna por columna,
  los índices, las consultas, las transacciones y el código.
- **Nivel 3, posgrado:** `docs/niveles/posgrado/17-base-de-datos.md`, con el modelo de consistencia, el
  aislamiento de transacciones y la evolución del esquema.
- **Qué datos se guardan y por qué:** `docs/niveles/basico/15-datos.md`.
