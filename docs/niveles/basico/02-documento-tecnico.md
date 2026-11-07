# El Documento Técnico de CardioDetect, explicado para cualquier persona

> **Nivel 1 de 3: básico.** Para quien no estudió ingeniería. Explica qué es el Documento Técnico, qué
> cuenta cada capítulo y cómo leerlo sin perderse, con ejemplos de la vida diaria. El mismo tema en los
> otros niveles: **nivel 2, ingeniería**, el documento formal
> `docs/proyecto-doc/cardiodetect_documento.docx` (unas 107 páginas, 60 figuras y 58 tablas);
> **nivel 3, posgrado**, `docs/niveles/posgrado/02-documento-tecnico.md`. Estado al 6 de noviembre de
> 2026: el documento se regeneró el 20 de octubre.

## En una frase

El Documento Técnico es el manual de ingeniería de CardioDetect: describe en 14 capítulos cómo se diseñó
la interfaz, cómo se organizó el trabajo, cómo está construido cada componente y cómo se integran, para
que otro equipo pudiera entenderlo y continuarlo.

## Qué es y para qué sirve

Si el Project Charter es el contrato de la obra, el Documento Técnico es el expediente de los planos: el
eléctrico, el hidráulico, el estructural. Está escrito para ingenieros, pero se puede recorrer sabiendo
qué responde cada capítulo. Se genera con un programa a partir de su contenido, igual que el Charter,
para que nadie lo edite a mano y pierda los cambios en la siguiente versión.

## Un aviso antes de leerlo

Varios diagramas del documento son de septiembre y todavía muestran tecnologías que **se planearon pero
no se construyeron**: Laravel (en lugar de Node.js), Kotlin (en lugar de React Native con Expo), Key
Vault (en lugar de secretos en cada contenedor) y Entra ID (en lugar del segundo factor propio). El
texto del documento sí habla de lo construido. Cuando un diagrama y el texto no coincidan, manda el
texto, y el detalle de qué se planeó y qué se hizo está en el documento de arquitectura. Es como un plano
de una casa con una ventana que al final se cambió de lugar: el plano viejo sigue en la carpeta, pero la
ventana está donde está.

## Los capítulos

### 1. Desarrollo del enmaquetado (el diseño de las pantallas)

Antes de programar, el equipo diseñó las pantallas: el enfoque «diseño primero». Se definió un **sistema
de diseño**: los colores, tamaños de letra y espaciados que se repiten en todo el sistema, como la paleta
de colores de una marca. Cada pantalla se pensó en **cuatro estados**: con datos, cargando, vacía y con
error. Es lo que distingue un sistema cuidado: también se diseña qué ve el usuario cuando algo falla o
cuando todavía no hay nada.

El capítulo incluye el inventario de pantallas (22 diseños del panel, pacientes, expediente, estudio,
receta y firma, en sus estados), la navegación y cómo el diseño muestra el flujo en el que el médico
decide. También trata la **accesibilidad**: que las pantallas se puedan leer con buen contraste y usar
con teclado.

### 2. Ingeniería (cómo se organizó el trabajo)

Explica la metodología (Scrum, por entregas cortas), los principios de ingeniería y una decisión
importante: la **gestión por contratos** en el «Sprint 0». Antes de programar, se escribieron los
contratos entre los componentes: qué se le puede pedir al servidor y qué responde, y qué recibe y
devuelve la inteligencia artificial. Así cada parte se pudo construir por separado sin esperar a las
demás, como cuando en una obra se acuerdan antes las medidas de puertas y ventanas para que el herrero y
el albañil trabajen al mismo tiempo.

También están los requerimientos no funcionales clave (por ejemplo, responder en menos de 5 segundos),
la estrategia de pruebas, la integración continua, los riesgos, las **decisiones de arquitectura**
registradas como ADR (cada una con su contexto, la decisión y sus consecuencias), el cronograma por
sprints, las métricas de calidad y la trazabilidad de requisitos.

### 3. Arquitectura del sistema

Describe las piezas y cómo se conectan: la vista de componentes, la vista por capas, el flujo completo
desde la foto hasta el diagnóstico validado, la distribución en la nube, la escalabilidad, la
disponibilidad, el aislamiento de la IA, los contenedores y el despliegue en Azure. Si se quiere la
versión sencilla, está en el documento básico de arquitectura.

### 4. Tecnologías

Dice qué herramientas se usaron y por qué. Una sección importante es la 4.9, **aprendizaje automático
clásico frente a aprendizaje profundo**: por qué se eligió XGBoost sobre características calculadas y
no una red neuronal profunda. La razón principal es que con unos cientos de electrocardiogramas una red
profunda memoriza en lugar de aprender, y que XGBoost se puede explicar y corre sin tarjeta gráfica.
También trata el costo de operación en la nube y el trabajo futuro.

### 5. Base de datos

El modelo de datos: las entidades, el diagrama de cómo se relacionan, los tipos, las reglas, la bitácora
de sólo inserción, cómo el modelo atiende a la norma de expedientes electrónicos (NOM-024), los índices,
el ciclo de vida de un estudio, la privacidad y los respaldos.

### 6. API

La API es el menú del servidor: la lista de lo que se le puede pedir. El capítulo explica sus
principios, cómo se identifica y autoriza a quien pide, las rutas principales, el ciclo de un estudio a
través de la API, el contrato con la inteligencia artificial, cómo se manejan los errores y ejemplos de
pedido y respuesta.

### 7 a 9. Backend, modelo de IA y frontend

Cómo está construido por dentro cada componente: el servidor central, el modelo de inteligencia
artificial (con sus resultados) y la web y la app.

### 10 a 13. Integración, autenticación, operaciones básicas y validaciones

- **Integración:** cómo se conectan las piezas y qué pasa cuando un error cruza de una a otra.
- **Autenticación:** cómo se inicia sesión, el segundo factor y cómo se guardan las contraseñas.
- **CRUD:** las cuatro operaciones básicas sobre los datos (crear, leer, actualizar y borrar) aplicadas a
  pacientes, estudios y recetas.
- **Validaciones:** cómo el sistema revisa que los datos que llegan sean correctos antes de guardarlos.

### 14. Referencias

Las fuentes del documento, en formato APA.

## Cómo se actualizó

| Momento | Qué pasó |
|---|---|
| Junio a septiembre | Se escribió y se amplió cada sección hasta unas 107 páginas |
| 7 de septiembre | Se reescribió completo para que se leyera como un reporte formal: frases más cortas, tiempo pasado para contar lo que hizo el equipo y prosa en lugar de listas sueltas |
| 5 de octubre | Se pusieron las cifras del modelo sin fuga |
| 20 de octubre | Se regeneró citando la norma vigente, la NOM-024-SSA3-2012 |

## Qué cifras valen

Las cifras del modelo que valen son las de la evaluación sin fuga: exactitud de 0.903 y sensibilidad de
0.60 para infarto agudo. Si en alguna figura o tabla antigua aparece 96.8 %, esa cifra está inflada por
los archivos repetidos del conjunto de datos.

## Preguntas frecuentes

**¿En qué se diferencia del Reporte de titulación?** El Reporte cuenta el proyecto como investigación:
problema, método, resultados y conclusiones. El Documento Técnico es la referencia de ingeniería, más
detallada en cómo está hecho cada componente.

**¿Y del Enmaquetado?** El Enmaquetado sigue el índice que pide la guía del CETI para el segundo
documento técnico y agrega calidad, despliegue y el manual de usuario. Comparten temas, con otro orden y
otra profundidad.

## Para seguir

- **Nivel 2, ingeniería:** el documento formal, `docs/proyecto-doc/cardiodetect_documento.docx`, y su PDF
  en `docs/pdf-gemini/02-Documento-tecnico.pdf`.
- **Nivel 3, posgrado:** `docs/niveles/posgrado/02-documento-tecnico.md`.
- **Cada componente explicado sencillo:** los documentos básicos 10 a 17 de esta carpeta.
