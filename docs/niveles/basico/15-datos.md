# Los datos de CardioDetect, explicados para cualquier persona

> **Nivel 1 de 3: básico.** Para quien no estudió ingeniería. Explica qué información guarda
> CardioDetect, dónde la guarda, cuánto tiempo y quién la puede ver, con ejemplos de la vida diaria. El
> mismo tema en los otros niveles: **nivel 2, ingeniería**, `docs/estudio/06-datos.md`; **nivel 3,
> posgrado**, `docs/niveles/posgrado/15-datos.md`. Estado al 6 de noviembre de 2026; el esquema es el
> desplegado el 24 de septiembre.

## En una frase

CardioDetect guarda la información de pacientes, estudios, diagnósticos, recetas, citas y mensajes en
una base de datos organizada en 19 tablas, las fotos de los electrocardiogramas en un almacén aparte que
las borra a los 90 días, y los datos con que aprendió la inteligencia artificial en la computadora de
desarrollo.

## El mapa: qué se guarda y dónde

| Qué | Dónde | Para imaginarlo | Cuánto dura |
|---|---|---|---|
| Cuentas, pacientes, estudios, diagnósticos, recetas, citas, mensajes, avisos y bitácora | Base de datos PostgreSQL en Azure | Un archivero con cajones etiquetados | Mientras exista el sistema |
| Fotos de los ECG y las imágenes del análisis | Almacén de archivos, carpeta «ecg» | Una bodega con candado | 90 días |
| Archivos del expediente, fotos de perfil, imágenes de anuncios | Almacén de archivos, carpeta «expedientes» | Otra bodega | Mientras exista el sistema |
| La sesión en la web | El navegador del médico | Un brazalete que vence | De 15 minutos a 7 días, o hasta cerrar el navegador |
| La sesión en la app | Zona cifrada del teléfono | Una tarjeta en la cartera con candado | 7 días |
| Los intentos fallidos de acceso | La memoria del servidor | Una libreta que se borra al apagar | Hasta que el servidor se reinicia |
| Los electrocardiogramas con que aprendió la IA | La computadora de desarrollo | Los libros con que estudió | No se suben a internet |
| El modelo de IA | En el código y dentro de su contenedor | Lo que el estudiante aprendió | Cada versión se conserva |

La inteligencia artificial no guarda nada: recibe una foto, la analiza, responde y la borra de su
memoria.

## La base de datos: un archivero con 19 cajones

Una base de datos relacional guarda la información en **tablas**, que son como hojas de cálculo: cada
fila es un registro (un paciente, un estudio) y cada columna un dato (nombre, fecha). Las tablas se
**relacionan** entre sí: un estudio dice a qué paciente pertenece, y una receta dice qué médico la
firmó. Es como un archivero donde cada expediente tiene un número, y las hojas sueltas llevan anotado el
número del expediente al que pertenecen.

Las 19 tablas, agrupadas:

| Grupo | Tablas | Qué guardan |
|---|---|---|
| Cuentas | `users`, `trusted_devices` | Una fila por cuenta (paciente, médico o administrador) y los teléfonos de confianza |
| Pacientes | `patients`, `patient_doctors` | La ficha de identificación y qué médicos tienen acceso a cada paciente |
| Estudios | `studies`, `predictions`, `validations`, `diagnosis_categories` | El electrocardiograma subido, lo que propuso la IA, lo que decidió el médico y las categorías que agregaron los médicos |
| Recetas | `medications_catalog`, `prescriptions`, `prescription_items` | El cuadro de medicamentos, las recetas y sus renglones |
| Expediente y agenda | `clinical_notes`, `patient_files`, `doctor_schedule`, `appointments` | Notas, archivos, horario del médico y citas |
| Comunicación | `messages`, `notifications`, `announcements` | Mensajes, avisos y anuncios del administrador |
| Bitácora | `audit_log` | Quién hizo qué y cuándo |

### Lo que dice el estudio y lo que dice el médico, por separado

Un detalle de diseño importante: lo que propone la IA (`predictions`) y lo que decide el médico
(`validations`) se guardan en tablas distintas. Así nunca se confunde la propuesta con la decisión, y se
puede comparar cuántas veces el médico estuvo de acuerdo con la IA. Si el médico **autoriza**, la clase
final es la de la IA; si **niega**, queda Normal; si **corrige**, queda la que eligió.

### Los números de expediente

Cada paciente recibe un número de expediente como `EXP-001001`. Si dos médicos dieran de alta un
paciente en el mismo instante, podrían recibir el mismo número. Para evitarlo, la base pone un «candado»
mientras asigna el número: el segundo espera a que el primero termine. Es como el dispensador de turnos
de un banco: aunque dos personas lleguen a la vez, cada una saca un número distinto.

## El viaje de un estudio

```mermaid
flowchart LR
  A[Se sube la foto] --> B[Procesando]
  B -->|la IA la leyó| C[Prediagnosticado]
  B -->|la IA no pudo| D[No procesado<br/>con el motivo]
  C --> E[Validado<br/>por el médico]
  D -->|el médico pide<br/>otro análisis| B
  E --> F[A los 90 días se borra la foto;<br/>el diagnóstico se queda]
```

1. **Se sube la foto.** Se guarda primero en el almacén y se crea el estudio como «procesando».
2. **La IA responde.** Si leyó la foto, el estudio pasa a «prediagnosticado» con la propuesta, las
   medidas y las imágenes del análisis. Si no pudo, pasa a «no procesado» con el motivo.
3. **El médico decide.** El estudio pasa a «validado» con su decisión, la fecha y quién la tomó.
4. **Pasan 90 días.** Una regla del almacén borra la foto. El diagnóstico, las medidas y la validación se
   quedan en la base; lo que ya no se puede es volver a analizar la foto.

¿Por qué borrar las fotos? Porque pueden traer impreso el nombre del paciente en el encabezado, y
guardar datos sensibles más tiempo del necesario aumenta el riesgo sin dar beneficio.

## Lo que no se puede borrar

Un expediente médico tiene que ser confiable: lo que se registró no debería desaparecer ni cambiar sin
dejar rastro.

| Dato | ¿Se puede borrar o cambiar? |
|---|---|
| Estudio ya validado | No; ya es parte del expediente |
| Estudio sin validar | Sí, si se subió por error, con un motivo obligatorio |
| Notas clínicas y mensajes | No se editan ni se borran |
| Receta firmada | No se edita |
| Pacientes y usuarios | No se borran; las cuentas se desactivan |
| Bitácora | Ninguna pantalla la modifica |

## Los datos personales

La ley mexicana de protección de datos personales (LFPDPPP) considera los datos de salud como
**sensibles**. Así están clasificados en CardioDetect:

| Tipo | Ejemplos | Quién los ve |
|---|---|---|
| Identificación | Nombre, fecha de nacimiento, CURP, domicilio | Los médicos del paciente y el propio paciente; el administrador sólo nombre, edad, sexo y último resultado |
| Contacto | Teléfono, correo, contacto de emergencia | Los médicos del paciente y el paciente |
| Salud | Electrocardiogramas, diagnósticos, alergias, medicamentos, recetas, notas, mensajes | Los médicos del paciente; el paciente ve su diagnóstico validado, pero no la propuesta de la IA |
| Credenciales | Contraseñas y secretos | Nadie: se guardan licuadas o cifradas |
| Actividad | La bitácora | El administrador |

## Los datos con que aprendió la IA

El modelo aprendió con un conjunto público de imágenes de electrocardiogramas publicado por
investigadores (Khan, Hussain y Malik, 2021). Esas imágenes viven en la computadora de desarrollo y no se
suben a internet ni al repositorio.

El hallazgo más importante sobre los datos fue que el conjunto **repetía archivos**: de 927 imágenes,
sólo 490 eran distintas. Cada infarto agudo estaba ocho veces. Esto se descubrió el 27 de septiembre y
cambió las cifras del modelo, porque al probarlo muchas preguntas del examen eran copias de lo que ya
había estudiado.

| Clase | Imágenes | Distintas |
|---|---|---|
| Latido anormal | 232 | 232 |
| Infarto agudo | 239 | 30 |
| Normal | 284 | 142 |
| Historial de infarto | 172 | 86 |
| **Total** | **927** | **490** |

Se detectó comparando una «huella digital» de cada archivo (un código llamado MD5, que es el mismo para
dos archivos idénticos). Es como comparar huellas dactilares: dos personas no comparten huella, y dos
archivos distintos no comparten MD5.

## Respaldos

| Qué | Respaldo | Para imaginarlo |
|---|---|---|
| La base de datos | Azure guarda respaldos automáticos de 7 días y permite regresar a un momento anterior | Una máquina del tiempo de una semana |
| Las fotos | Sin respaldo | Si se borra una foto por error, no se recupera |
| El modelo | Cada versión está en el código y en su contenedor | Cada edición del libro guardada en la biblioteca |

Hay que decirlo con honestidad: la restauración de la base nunca se ha probado.

## Lo que falta o no está bien

| Hueco | En palabras sencillas |
|---|---|
| Una validación se puede reescribir | Por un camino que la web no ofrece, una segunda decisión reemplaza a la primera; la bitácora sí guarda las dos |
| El correo del paciente | Si el médico lo cambia, no cambia el correo con el que el paciente entra a la app |
| Consultas sin registro | Abrir un expediente no deja rastro en la bitácora; la norma de expedientes lo pide |
| La bitácora se podría alterar | Ninguna pantalla la cambia, pero la credencial del servidor tiene permiso para hacerlo |
| Fotos reales en la computadora | Las fotos que se usaron para probar el lector traen nombres y no tienen fecha de borrado |
| Sin respaldo de fotos | Un borrado accidental no se recupera |

## Preguntas frecuentes

**¿Mis datos se usan para entrenar la IA?** No. El modelo actual aprendió sólo con el conjunto público.
Las correcciones de los médicos se guardan y podrían servir para un modelo futuro, pero eso no se ha
hecho.

**¿Cuánto tiempo guardan mi electrocardiograma?** La foto, 90 días. El diagnóstico y las medidas se
quedan en tu expediente.

**¿Quién puede ver mi expediente?** Tu médico y los médicos con los que te compartió. El administrador
no puede abrirlo.

## Para seguir

- **Nivel 2, ingeniería:** `docs/estudio/06-datos.md`, con cada tabla columna por columna, las llaves,
  los campos JSON y con qué funciones se escribe y se lee cada dato.
- **Nivel 3, posgrado:** `docs/niveles/posgrado/15-datos.md`, con el modelo de datos, la gobernanza y la
  calidad de los datos de entrenamiento.
- **La base de datos por dentro:** `docs/niveles/basico/17-base-de-datos.md`.
