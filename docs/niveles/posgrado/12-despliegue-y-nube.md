# El despliegue y la nube de CardioDetect: análisis de posgrado

> **Nivel 3 de 3: posgrado.** Para lectores con formación de posgrado en sistemas distribuidos,
> ingeniería de confiabilidad u operaciones. Da por leído el **nivel 2**,
> `docs/estudio/03-despliegue-y-nube.md` (recursos, red, secretos, imágenes, historial, CI y operación), y
> analiza disponibilidad, capacidad, proceso de entrega, costo y observabilidad. El **nivel 1** está en
> `docs/niveles/basico/12-despliegue-y-nube.md`. Estado al 6 de noviembre de 2026: versiones del 24 de
> septiembre.

## 1. Disponibilidad: sin objetivos declarados

El sistema no tiene objetivos de nivel de servicio (SLO). Para razonar sobre su disponibilidad conviene
estimarla desde la composición. Los componentes en serie del camino crítico «subir un estudio y
recibirlo en la cola» son el ingreso, el backend (una réplica), la inferencia (una réplica), PostgreSQL
(sin alta disponibilidad) y Blob Storage. Si cada servicio administrado ofrece una disponibilidad del
orden de 99.9 % (hay que verificar los acuerdos vigentes de cada uno), la disponibilidad compuesta en
serie es el producto:

$$
A_{\text{serie}} = \prod_i A_i \approx 0.999^3 \approx 0.997,
$$

unas 26 horas de indisponibilidad al año, sin contar los reinicios propios: cada despliegue del backend
corta el servicio y las conexiones de tiempo real durante segundos. La degradación es parcial por diseño:
si falla la inferencia, el estudio se guarda como «no procesado» y el resto del sistema sigue, así que la
disponibilidad de «guardar el estudio» es mayor que la de «obtener el prediagnóstico».

Las réplicas únicas no son un descuido sino una consecuencia del estado en memoria del backend (nivel 3
de arquitectura, sección 3.1). Para un SLO de 99.9 % en el camino crítico harían falta, como mínimo, dos
réplicas del backend con estado externalizado y alta disponibilidad en PostgreSQL.

## 2. Capacidad

La inferencia tarda 3.1 s de media por foto, casi todo en la lectura. Con una tasa de servicio
$\mu \approx 0.32$ fotos/s por proceso, la utilización para 1 000 estudios al mes es

$$
\rho = \frac{\lambda}{\mu} = \frac{1000 / (30 \cdot 86\,400)}{0.32} \approx 0.001.
$$

El volumen promedio no es el problema; las ráfagas sí. Si el servicio procesa una foto a la vez, $k$
subidas simultáneas hacen esperar a la última unos $3.1k$ s, y el backend corta a los 20 s: más de seis
subidas simultáneas producirían estudios «no procesados» por tiempo agotado aunque la foto fuera
legible. El número de procesos del servidor de la inferencia y una cola entre el backend y la
inferencia (con reintento en lugar de corte) son los dos ajustes que cambian ese límite. La inferencia
no guarda estado, así que escalarla horizontalmente es directo.

## 3. Proceso de entrega

### 3.1 Lo que hay

| Práctica | Estado |
|---|---|
| Artefactos inmutables y versionados | Sí: imágenes etiquetadas (`cardio-ia:v4`, `cardio-back:v7`, `cardio-front:v8`) |
| Despliegue progresivo con verificación | Manual pero ordenado: inferencia, backend y web, cada uno con una compuerta de salud específica (una ruta nueva responde 401 y no 404; el JavaScript publicado contiene un texto nuevo) |
| Reversión | Una orden: apuntar la Container App a la etiqueta anterior |
| Protección ante fallo de arranque | Revisiones de Container Apps: la anterior sigue sirviendo |
| Integración continua | Ocho trabajos, en verde desde el 5 de octubre |
| Entrega continua | No: el trabajo de despliegue existe pero no se ejecuta |
| Infraestructura como código | No: scripts imperativos en orden |
| Construcción reproducible y con procedencia | No: las imágenes se construyen en la PC de desarrollo |

Las compuertas de salud por versión merecen una nota: comprobar que una ruta que la versión anterior no
tenía ahora responde 401 en lugar de 404 es una forma barata y precisa de confirmar que el tráfico llega
a la revisión nueva, más fiable que un `/health` genérico que ambas versiones responden igual.

### 3.2 Medidas de entrega

Con las métricas de Forsgren, Humble y Kim (2018) y el historial del nivel 2:

| Métrica | Valor observado | Comentario |
|---|---|---|
| Frecuencia de despliegue | 7 despliegues del 12 al 24 de septiembre | Alta durante el desarrollo; ninguno después |
| Tiempo de entrega | Del cambio al despliegue, horas | Por scripts manuales |
| Tasa de cambios fallidos | Al menos una revisión que no arrancó (extensión de PostgreSQL) | Contenida por las revisiones |
| Tiempo de restauración | Minutos, con reversión por etiqueta | No medido formalmente |

### 3.3 La cadena de suministro

La suscripción de estudiante no permite construir imágenes en el registro, así que se construyen en la
PC de desarrollo. Eso rompe la procedencia: no hay registro verificable de qué código y qué dependencias
produjeron cada imagen, más allá de la disciplina del desarrollador. En el marco SLSA, el proyecto está en
el nivel más bajo. Mover la construcción al CI (que ya construye las tres imágenes en cada corrida) y
publicar desde ahí, con la huella del commit en la etiqueta, cerraría la brecha sin costo de Azure.

## 4. Costo

### 4.1 Estructura

El gasto real medido del 12 de septiembre al 4 de octubre fue de 26.60 USD: 22.86 en Container Apps,
3.67 en el registro y centavos en base y almacenamiento, que entran en los niveles gratuitos. El costo es
casi enteramente **fijo**: réplicas mínimas de la inferencia y del backend en reposo. El costo marginal
por estudio es despreciable frente al fijo.

### 4.2 Economía unitaria

Con un costo fijo $C_f \approx 41$ USD al mes y un costo marginal $c_m \approx 0$, el costo por estudio
es $C_f / n$, una hipérbola en el volumen. De ahí la conclusión del Charter: el modelo sólo tiene sentido
por volumen (1 a 3 pesos por estudio con 1 000 al mes) y no por médico individual. Dos palancas cambian
$C_f$: escalar a cero la inferencia (a costa de un arranque en frío de segundos, con 2 GiB y OpenCV, sobre
el tiempo de respuesta de la primera foto) y compartir el entorno entre varios hospitales.

### 4.3 Riesgo de continuidad

El crédito de estudiante se agota a finales de noviembre. Pasar a una suscripción de pago con la misma
configuración cuesta lo mismo; el riesgo no es económico sino administrativo (quién paga y bajo qué
cuenta) y técnico (recrear la infraestructura sin infraestructura como código si hubiera que cambiar de
suscripción).

## 5. Observabilidad

El sistema tiene registros (Log Analytics) y un presupuesto con alertas de gasto. No tiene métricas de
aplicación (latencia por ruta, tasa de errores, tasa de rechazo de la inferencia), ni trazas distribuidas
entre backend e inferencia, ni alertas de disponibilidad. Para un sistema clínico, la métrica operativa
más informativa sería la **tasa de rechazo de la inferencia por motivo**: un aumento súbito de
`no_grid` o `rows_cut` indicaría un cambio en cómo se toman las fotos, que es un desplazamiento de
dominio observable en producción.

## 6. Distribución de la app

La app se distribuye como APK firmado fuera de la tienda. La clave de firma es un punto único de falla
de la continuidad: sin ella, ninguna actualización se instala sobre la versión existente y los pacientes
perderían su sesión recordada. Su custodia (hoy, una copia fuera del repositorio en la máquina de Diego)
debería incluir un respaldo cifrado en un segundo lugar. La distribución por tienda delegaría la firma
final al servicio de la tienda y daría actualizaciones automáticas.

## 7. Agenda

| Trabajo | Resultado |
|---|---|
| Definir SLO para el camino crítico y la latencia | Objetivos medibles y un presupuesto de error |
| Infraestructura como código (Bicep o Terraform) | Recreación determinista en cualquier suscripción |
| Construcción y publicación desde el CI | Procedencia de imágenes |
| Métricas de aplicación y tasa de rechazo por motivo | Detección temprana de desplazamiento de dominio |
| Cola entre backend e inferencia | Ráfagas sin cortes por tiempo |
| Simulacro de restauración de la base | Tiempo de recuperación medido |

## 8. Preguntas de un comité de posgrado

**¿Por qué Container Apps y no Kubernetes?** Porque Container Apps da revisiones, ingreso, red interna e
identidad administrada sin operar un clúster, y la facturación por uso cabe en el crédito de estudiante.
Para tres servicios, el costo operativo de Kubernetes no se justifica.

**¿Qué tan rápido se recupera de un desastre regional?** No se recupera sin trabajo manual: no hay copia
en otra región ni de la base ni de los blobs, y la infraestructura se recrea con scripts.

**¿Por qué el CI no despliega?** Por una decisión de alcance: no se configuró la credencial de servicio de
Azure. El trabajo existe y se salta sin ella.

## Lecturas de referencia

Citadas de memoria; conviene verificarlas antes de usarlas en un documento formal.

- Beyer, B., Jones, C., Petoff, J., y Murphy, N. R. (Eds.). (2016). *Site reliability engineering*.
  O'Reilly.
- Forsgren, N., Humble, J., y Kim, G. (2018). *Accelerate*. IT Revolution.
- Morris, K. (2020). *Infrastructure as code* (2.ª ed.). O'Reilly.
- Wiggins, A. (2011). *The twelve-factor app*.
