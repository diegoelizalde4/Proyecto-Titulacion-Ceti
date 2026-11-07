# La nube y el despliegue de CardioDetect, explicados para cualquier persona

> **Nivel 1 de 3: básico.** Para quien no estudió ingeniería. Explica dónde vive CardioDetect, cómo se
> sube una versión nueva, cómo se revisa cada cambio y cuánto cuesta, con ejemplos de la vida diaria. El
> mismo tema en los otros niveles: **nivel 2, ingeniería**, `docs/estudio/03-despliegue-y-nube.md`;
> **nivel 3, posgrado**, `docs/niveles/posgrado/12-despliegue-y-nube.md`. Estado al 6 de noviembre de
> 2026: las versiones en servicio son las del 24 de septiembre (IA v4, servidor v7, web v8, app 1.4.0).

## En una frase

CardioDetect corre en la nube de Microsoft (Azure), en una región de México, dentro de tres
«contenedores» que se actualizan con scripts probados, y cada cambio al código pasa por una línea de
revisión automática antes de llegar a los usuarios.

## Palabras que vas a encontrar

| Palabra | Qué significa | Para imaginarlo |
|---|---|---|
| Nube | Servidores de otra empresa que se rentan por uso | Rentar un local en una plaza en vez de construir el edificio |
| Azure | La nube de Microsoft | La plaza comercial |
| Región | El centro de datos donde corre el sistema | La sucursal de la plaza; la nuestra está en México |
| Contenedor | Un programa empacado con todo lo que necesita | Un contenedor de barco: misma caja, se sube a cualquier barco |
| Imagen | La versión congelada de un contenedor, lista para arrancar | El molde con el que se hacen piezas idénticas |
| Registro de imágenes | El almacén donde se guardan las imágenes | La bodega de moldes, cada uno con su número de versión |
| Réplica | Una copia del programa funcionando | Una caja abierta atendiendo; dos réplicas son dos cajas |
| Despliegue | Poner en servicio una versión nueva | Cambiar el menú del restaurante sin cerrarlo |
| Integración continua (CI) | Revisión automática de cada cambio al código | El control de calidad de una fábrica, con varias estaciones |
| APK | El archivo que instala la app en Android | La caja con el instructivo para instalar un aparato |

## Por qué en la nube

El equipo pudo haber conseguido una computadora y dejarla prendida en una casa. No se hizo así por tres
razones: un sistema médico tiene que estar disponible desde cualquier lugar, tiene que ser seguro, y
nadie del equipo tiene que estar cuidando una máquina. En la nube, Microsoft se encarga de la luz, el
aire acondicionado, el internet, las actualizaciones del sistema operativo y la seguridad física.

Se usó una suscripción **Azure for Students**, que da un crédito para estudiantes. Esa suscripción tiene
reglas: sólo deja usar algunas regiones (por eso todo está en la región «México Central») y no permite
construir las imágenes en la nube, así que se construyen en la computadora de desarrollo y se suben.

## Qué hay en la nube

Todo vive en un «grupo de recursos», una carpeta de Azure llamada `rg-cardiodetect`:

| Recurso | Para qué sirve | Para imaginarlo |
|---|---|---|
| Entorno de Container Apps | El lugar donde corren los tres programas, con su propia red interna | El edificio con sus pasillos internos |
| Contenedor de la IA | Analiza las fotos. No tiene entrada desde internet | La cocina sin puerta a la calle |
| Contenedor del servidor central | Recibe todas las peticiones de la app y de la web | El mostrador de atención |
| Contenedor de la web | Entrega la página del médico | El aparador |
| Base de datos PostgreSQL | Guarda pacientes, estudios, diagnósticos, recetas, citas y bitácora | El archivero, con servicio de mantenimiento incluido |
| Almacén de archivos (Blob Storage) | Guarda las fotos de los ECG y los adjuntos del expediente | La bodega con candado |
| Registro de imágenes | Guarda las versiones de los tres programas | La bodega de moldes |
| Log Analytics | Recibe los registros de lo que pasa en los programas | La grabación de las cámaras de seguridad |

### Por qué cada uno tiene el tamaño que tiene

- **La IA** tiene 2 GB de memoria porque carga herramientas científicas pesadas y recibe fotos de
  hasta 15 MB.
- **El servidor central** tiene 1 GB y una sola réplica, porque guarda en memoria cuántos intentos
  fallidos lleva cada usuario y quién está conectado a las alertas. Si hubiera dos réplicas, cada una
  tendría su propia cuenta y se confundirían, como dos cajeros que llevan por separado la cuenta de una
  misma mesa.
- **La web** es sólo un aparador con archivos fijos, así que puede apagarse cuando nadie la usa y
  prenderse cuando alguien entra. Funciona como la luz con sensor de movimiento: ahorra, pero la primera
  visita después de un rato tarda unos segundos en «prender».

### La base de datos

Es un servidor PostgreSQL 16 administrado por Azure, del plan más pequeño (B1ms), que entra en los
servicios gratuitos de la suscripción. Azure hace respaldos automáticos y los guarda 7 días: si algo se
borra por error, se puede regresar a un momento anterior. Hay que decir algo con honestidad: esa
restauración nunca se ha probado.

### Las fotos

Las fotos de los ECG van a un contenedor privado del almacén. Una regla borra las fotos 90 días después
de subirlas, para no guardar datos médicos más tiempo del necesario. El diagnóstico, las medidas y la
validación del médico se quedan en la base de datos; lo que desaparece a los 90 días es la imagen. Los
archivos del expediente van a otro contenedor que no caduca.

## Cómo entra la gente y cómo se protege la casa

| Quién | Por dónde entra |
|---|---|
| El médico, desde su navegador | Por la dirección de la web, que reenvía las peticiones al servidor central |
| El paciente, desde la app | Directo a la dirección del servidor central |
| La IA | Nadie de afuera: sólo el servidor central, por el pasillo interno y con una clave |

Las contraseñas y claves del sistema (por ejemplo, la de la base de datos) se guardan como «secretos»
en la configuración de cada contenedor, nunca en el código. Las copias de esas claves viven en la
computadora de Diego, fuera del repositorio. Para descargar sus imágenes y entrar al almacén, los
programas usan una **identidad administrada**: un gafete que Azure le da al programa, sin contraseña
que se pueda perder o copiar.

## Cómo se sube una versión nueva

Cada versión de cada programa tiene un número (la IA va en la 4, el servidor en la 7 y la web en la 8).
Subir una versión nueva sigue siempre los mismos pasos, escritos en un script para no olvidar ninguno:

1. **Construir las cajas.** En la computadora de desarrollo se construyen las imágenes con Docker.
2. **Llevarlas a la bodega.** Se suben al registro de imágenes con su número de versión.
3. **Cambiar primero la cocina.** Se actualiza la IA y se espera a que responda bien, porque el
   servidor nuevo puede esperar datos nuevos de ella.
4. **Cambiar el mostrador.** Se actualiza el servidor central y se espera a que responda una ruta que
   sólo existe en la versión nueva. Así se sabe que de verdad cambió.
5. **Cambiar el aparador.** Se actualiza la web y se espera a que muestre un texto nuevo.
6. **Revisar que la puerta sigue cerrada.** Sin iniciar sesión, se comprueba que la contraseña sola no
   abre la sesión y que las páginas protegidas responden «no autorizado».
7. **Prueba de humo.** Un script hace preguntas sencillas para confirmar que todo responde.

Azure ayuda con una protección importante: cada cambio crea una «revisión» nueva, y si la nueva no
arranca, la anterior sigue atendiendo. Es como un relevo de turno: el empleado anterior no se va hasta
que llega el nuevo y está listo. Así pasó una vez con la base de datos: la versión nueva del servidor no
arrancaba por una configuración faltante, y los usuarios no lo notaron porque la anterior siguió
funcionando.

### El historial

| Fecha | Qué se subió |
|---|---|
| 12 de septiembre | Primera puesta en la nube; después, base de datos y almacén reales, expediente, recetas y citas |
| 13 de septiembre | Segundo factor con el celular y alta de pacientes con código de activación |
| 18 de septiembre | Administrador, pacientes compartidos, mensajes, transferir pacientes, anuncios y avisos al teléfono |
| 24 de septiembre | Lector de fotos nuevo, modelo 1.2.0, mediciones; el paciente deja de recibir el prediagnóstico y llegan las alertas urgentes en tiempo real |

Desde el 24 de septiembre no ha habido versiones nuevas.

### Si hay que regresar

Si una versión sale mal, se puede volver a la anterior con un solo comando, porque todas las versiones
siguen guardadas en la bodega con su número.

## La línea de revisión automática

Cada vez que alguien sube un cambio al código en GitHub, una línea de control de calidad lo revisa
sola, como en una fábrica donde cada pieza pasa por varias estaciones antes de empacarse. La línea de
CardioDetect tiene ocho estaciones:

| Estación | Qué revisa |
|---|---|
| IA | Las pruebas del módulo de IA |
| Servidor central | Errores de tipos, pruebas, la base de datos real, el almacén y escenarios escritos en lenguaje natural |
| API con Postman | Que cada pedido al servidor responda lo que debe, incluidos los que deben fallar por seguridad |
| Web | Errores de tipos, pruebas y que la página se pueda construir |
| Web de punta a punta | Un navegador automático que entra y usa la página como lo haría el médico |
| App | Errores de tipos y pruebas |
| Imágenes | Que las tres imágenes se construyan y que la IA arranque con su modelo |
| Despliegue | Preparada pero apagada: subir a la nube sigue siendo manual |

En total corren 512 pruebas. Hubo un tropiezo que vale la pena contar: del 24 de septiembre al 5 de
octubre la línea estuvo en rojo. No era un error de la aplicación, sino de una prueba: buscaba un enlace
con el nombre de una paciente y, después de rediseñar la lista, había cuatro enlaces con ese nombre. Se
corrigió la prueba y desde el 5 de octubre todo pasa en verde.

## La app del paciente

La app no está en la tienda de Google. Se distribuye como un archivo APK firmado. La firma es como el
sello del fabricante: Android sólo acepta una actualización si viene con el mismo sello que la versión
instalada. Por eso la clave de firma no se puede perder; si se perdiera, los pacientes tendrían que
borrar la app y volver a instalarla, perdiendo su sesión recordada.

| Versión | Fecha |
|---|---|
| 1.0.0 | 13 de septiembre |
| 1.2.0 | 18 de septiembre |
| 1.4.0 | 24 de septiembre, la actual |

## Probarlo todo en una sola computadora

Con un solo comando (Docker Compose), el sistema completo, con base de datos, IA, servidor y web, se
levanta en una computadora con el mismo código que corre en Azure. Sirve para desarrollar y para hacer
una demostración aunque no haya internet.

## Cuánto cuesta

El equipo midió el gasto real por medidor en el portal de Azure. Del 12 de septiembre al 4 de octubre se
gastaron 26.60 dólares: casi todo en los contenedores (22.86), algo en la bodega de imágenes (3.67) y
centavos en la base y el almacén, que entran en los servicios gratuitos. El gasto estable es de 1.33 a
1.45 dólares al día, unos 41 al mes.

Para entenderlo en pesos: con un hospital que hiciera mil electrocardiogramas al mes, la nube costaría
de uno a tres pesos por estudio. El crédito de estudiante alcanza hasta finales de noviembre, después
de la presentación.

## Problemas que ya se resolvieron

| Qué pasó | Por qué | Cómo se resolvió |
|---|---|---|
| Azure no dejaba construir las imágenes en la nube | La suscripción de estudiante no lo permite | Se construyen en la computadora y se suben |
| La web respondía «426» al pedir datos al servidor | El intermediario de la web hablaba una versión vieja del protocolo | Se configuró para usar la versión 1.1 |
| El servidor nuevo no arrancaba | La base no tenía permitidas dos extensiones que usa | Se agregaron a la lista permitida |
| Una clave secreta «no existía» aunque se había agregado | Faltaba un salto de línea y se pegó a la línea anterior | Se separó y ahora se revisa el salto final |
| La app no podía subir la foto | Un cambio en la versión de Expo | Se cambió la forma de enviar el archivo |

## Lo que falta

- **Un plano automático de la infraestructura** (Bicep o Terraform), para recrearla con un comando.
- **Que la línea de revisión también despliegue**, sin pasos manuales.
- **Una bóveda de secretos** (Key Vault).
- **Cerrar más la puerta de la base de datos**, que hoy acepta intentos de conexión desde cualquier
  servicio de Azure.
- **Probar que los respaldos se pueden restaurar.**
- **Un dominio propio**, en lugar de las direcciones largas que genera Azure.

## Preguntas frecuentes

**¿Qué pasa cuando se acabe el crédito?** El sistema dejaría de funcionar si nadie paga la suscripción.
El crédito alcanza hasta finales de noviembre; para seguir después habría que pasar a una suscripción
de pago, unos 41 dólares al mes con el uso actual.

**¿Dónde están físicamente los datos?** En la región México Central de Azure.

**¿Cuánto tarda subir una versión?** Construir las imágenes y subirlas toma minutos; la imagen de la IA
pesa unos 2.5 GB y es la más lenta.

## Para seguir

- **Nivel 2, ingeniería:** `docs/estudio/03-despliegue-y-nube.md`, con cada recurso, sus parámetros,
  los comandos y los scripts.
- **Nivel 3, posgrado:** `docs/niveles/posgrado/12-despliegue-y-nube.md`, con disponibilidad,
  confiabilidad, costo y operación como problema de ingeniería.
- **Seguridad:** `docs/niveles/basico/13-seguridad.md`.
