# Los datos de CardioDetect: análisis de posgrado

> **Nivel 3 de 3: posgrado.** Para lectores con formación de posgrado en ciencia de datos, informática
> médica o gobierno de datos. Da por leído el **nivel 2**, `docs/estudio/06-datos.md` (mapa de datos,
> tablas, ciclo de vida, datos personales y datos de la IA), y analiza procedencia, calidad de rótulos,
> gobierno y retención. El **nivel 1** está en `docs/niveles/basico/15-datos.md`. Estado al 6 de noviembre
> de 2026.

## 1. Dos regímenes de datos con reglas distintas

CardioDetect maneja dos clases de datos que obedecen a marcos distintos y que conviene no mezclar:

| Régimen | Datos | Marco que lo rige | Riesgo dominante |
|---|---|---|---|
| Operacional | Pacientes, estudios, validaciones, recetas, mensajes, bitácora, fotos | LFPDPPP, NOM-024-SSA3-2012 y la normativa del expediente clínico | Confidencialidad, integridad y retención |
| Analítico | Conjunto de entrenamiento, características, línea base, modelo | Licencia del conjunto público y reproducibilidad científica | Validez: procedencia, rótulos, duplicados y desplazamiento |

Hay un puente entre los dos que todavía no se cruzó: las correcciones de los médicos, que son datos
operacionales con valor analítico (rótulos para un modelo futuro). Cruzarlo exige resolver el uso
secundario (sección 6).

## 2. Procedencia del conjunto de entrenamiento

El conjunto es *ECG Images Dataset of Cardiac Patients* (Khan y Hussain, 2021; descrito en Khan,
Hussain y Malik, 2021). Su procedencia tiene tres propiedades que limitan lo que se puede concluir:

1. **Un solo origen.** Un hospital, un tipo de equipo, una plantilla de hoja, una ganancia. Cualquier
   regularidad del protocolo de adquisición es indistinguible de una regularidad de la clase.
2. **Escaneos, no fotografías.** El dominio de entrada del sistema desplegado (fotos de celular) no está
   representado.
3. **Sin identificador de paciente ni metadatos clínicos.** No hay edad, sexo, comorbilidades ni la
   procedencia del rótulo (quién lo asignó, con qué criterio, con qué concordancia).

En la terminología de las hojas de datos para conjuntos de datos (Gebru et al., 2021), faltan las
secciones de proceso de recolección, de rotulado y de usos recomendados. Para un trabajo de posgrado, la
primera tarea con este conjunto sería escribir esa hoja de datos con lo que se sabe y lo que no.

## 3. Duplicados: detección, mecanismo y consecuencias

### 3.1 Detección

La detección fue por huella criptográfica (MD5) sobre los bytes del archivo, que identifica copias
exactas. Los casi duplicados (mismo ECG recomprimido, recortado o escaneado dos veces) no tienen la misma
huella; para descartarlos se usó la correlación entre imágenes, quitando la plantilla común de la hoja,
con un máximo de 0.78 entre archivos distintos frente a 1.0 de las copias. Una detección más general
usaría huellas perceptuales (hash de diferencias o de bloques DCT) o la distancia entre representaciones
de la señal digitalizada.

### 3.2 Mecanismo

El patrón es estructural, no aleatorio: `MI(n) = MI(n+30)` con multiplicidad 8, `Normal(n) =
Normal(n+142)` y `PMI(n) = PMI(n+86)` con multiplicidad 2, y HB sin copias. Un patrón así sugiere que el
conjunto publicado se armó replicando bloques de archivos, quizá para equilibrar clases. El nivel 2
documenta el patrón; el mecanismo exacto no se conoce.

### 3.3 Consecuencias que van más allá del proyecto

La multiplicidad por clase está correlacionada con la clase: la clase minoritaria (MI) es la más
replicada. Eso produce dos efectos. Con partición por imagen, la fuga es máxima justo en la clase de
mayor interés clínico (ningún MI de prueba era inédito). Y la proporción aparente de MI en el conjunto
(239 de 927, 26 %) es cuatro veces la real (30 de 490, 6 %), lo que distorsiona cualquier análisis de
prevalencia.

Hay una implicación que merece investigarse: cualquier trabajo publicado que use este conjunto con una
partición por imagen está expuesto a la misma fuga y probablemente reporte cifras infladas para infarto.
Revisar cómo particionó la literatura que lo usa es una contribución metodológica concreta y verificable.

## 4. Calidad de los rótulos

Los rótulos vienen del conjunto público, sin información de concordancia entre lectores. Con cuatro
clases de interpretación clínica, la concordancia entre cardiólogos no es perfecta, y el modelo hereda el
ruido de rótulo como un techo de desempeño. Dos consecuencias:

- **Las clases no son mutuamente excluyentes en la clínica.** Un paciente puede tener un infarto antiguo
  y una arritmia. La formulación multiclase con una sola etiqueta impone exclusividad; una formulación
  multietiqueta sería más fiel, como en PTB-XL, que anota varios enunciados por registro.
- **La validación médica genera rótulos de mejor calidad, pero sesgados.** Las correcciones se hacen
  sobre lo que el modelo propuso, así que dependen de él (sesgo de anclaje); y sólo existen para los
  estudios que el sistema logró leer.

## 5. El ciclo de vida del estudio como máquina de estados

Los estados de `studies.status` forman una máquina con estas transiciones:

$$
\text{procesando} \to \{\text{prediagnosticado}, \text{no\_procesado}\}, \quad
\text{prediagnosticado} \to \text{validado}, \quad \text{no\_procesado} \to \text{procesando} \text{ (reanálisis)}.
$$

Invariantes que el diseño quiere sostener y cómo se sostienen:

| Invariante | Mecanismo | Estado |
|---|---|---|
| Un estudio validado no se borra | Conflicto en la ruta de borrado | Se cumple |
| La predicción y el estado cambian juntos | Transacción | Se cumple |
| Una validación es definitiva | — | No se cumple: una segunda validación reemplaza a la primera (brecha 28) |
| `last_result` refleja la última clase final o, si no hay, la de la IA | Recalculado al validar o borrar | Se cumple; mezcla dos semánticas en una columna |

La última fila apunta a un problema de modelado: `last_result` guarda unas veces la decisión del médico y
otras la propuesta de la IA, sin distinguirlas. La vista del administrador la muestra (brecha 17). Una
columna para cada semántica, o un indicador de procedencia, eliminaría la ambigüedad.

## 6. Gobierno de datos personales

### 6.1 Principios de la LFPDPPP y su estado

| Principio | En CardioDetect |
|---|---|
| Finalidad | Implícita (atención médica); no hay aviso de privacidad en el sistema |
| Minimización | Parcial: la foto caduca a los 90 días; la ficha de identificación es completa por diseño |
| Calidad | Restricciones de dominio en la base; sin proceso de corrección por el titular |
| Responsabilidad | Bitácora de acciones; sin bitácora de lecturas |
| Derechos ARCO | Sin flujo en el sistema |

### 6.2 Uso secundario de las correcciones

Usar las correcciones de los médicos para reentrenar es un uso distinto a la finalidad original (la
atención del paciente). Requiere una base de legitimación (consentimiento o disociación de los datos) y
un proceso de desidentificación: las fotos traen el nombre del paciente impreso en el encabezado, y la
señal digitalizada sin metadatos es mucho menos identificable que la imagen. El camino de menor riesgo es
reentrenar con señales y rótulos, sin imágenes ni identificadores.

### 6.3 Retención

La regla de borrar las fotos a los 90 días es una decisión de minimización. Hay que contrastarla con la
normativa del expediente clínico: la NOM-004-SSA3-2012 fija, hasta donde se recuerda, un periodo mínimo
de conservación del expediente de varios años contado desde el último acto médico. Si la imagen del ECG
se considera parte del expediente, la regla de 90 días entraría en conflicto con esa obligación; si sólo
lo es el resultado validado, la regla es defendible. Es una pregunta jurídica que el proyecto no ha
resuelto y que conviene verificar directamente en la norma antes de un piloto.

## 7. Reproducibilidad del régimen analítico

| Artefacto | Versionado | Consecuencia |
|---|---|---|
| Código del lector, de las características y del entrenamiento | Git | Reproducible |
| Conjunto de imágenes | No (en la PC de desarrollo; fuente pública) | Reproducible si la fuente pública no cambia |
| Características (`features.csv`) | No | Regenerable con el lector, a costo de minutos |
| Línea base de la clase Normal | Git | Reproducible |
| Modelo | Git y la imagen del contenedor | Reproducible y desplegado |
| Evaluación sin fuga | Resultados fuera de git | Regenerable con `evaluate_model.py` |
| Fotos reales | No, por contener datos personales | No reproducible por terceros |

La cadena es reproducible en principio, con una dependencia frágil: la fuente pública del conjunto. Una
herramienta de versionado de datos que registre la huella de cada imagen fijaría el estado exacto sin
copiar los datos al repositorio.

## 8. Agenda

| Trabajo | Resultado |
|---|---|
| Hoja de datos del conjunto | Documento con procedencia, rotulado, duplicados y usos recomendados |
| Revisión de la literatura que usa el conjunto | Cuántos trabajos particionan por imagen y qué cifras reportan |
| Detección de casi duplicados con huellas perceptuales | Confirmar que no hay copias no exactas |
| Formulación multietiqueta con PTB-XL | Clases no exclusivas y rótulos de mejor calidad |
| Política de retención contrastada con la normativa | Regla de conservación de imágenes y resultados |
| Protocolo de uso secundario de las correcciones | Base de legitimación y desidentificación |

## 9. Preguntas de un comité de posgrado

**¿Por qué no se detectaron antes los duplicados?** Porque la partición estratificada por imagen no los
exhibe: la exactitud alta parecía plausible para un conjunto limpio. Se detectaron por un síntoma
estadístico (probabilidades idénticas en dos imágenes de prueba), lo que sugiere un control rutinario:
buscar predicciones idénticas entre ejemplos distintos.

**¿Las 490 imágenes únicas son 490 pacientes?** No se sabe. Son 490 archivos distintos; sin identificador
de paciente, un mismo paciente podría aportar varios registros.

**¿Los datos operacionales podrían servir para validar el modelo?** Sí, con la validación del médico como
estándar de referencia imperfecto. Para un estándar más fuerte, una muestra con lectura independiente por
consenso de cardiólogos.

## Lecturas de referencia

Citadas de memoria; conviene verificarlas antes de usarlas en un documento formal.

- Gebru, T., et al. (2021). Datasheets for datasets. *Communications of the ACM*.
- Khan, A. H., Hussain, M., y Malik, M. K. (2021). ECG images dataset of cardiac and COVID-19 patients.
  *Data in Brief*.
- Wagner, P., et al. (2020). PTB-XL, a large publicly available electrocardiography dataset. *Scientific
  Data*.
- Wilkinson, M. D., et al. (2016). The FAIR guiding principles for scientific data management and
  stewardship. *Scientific Data*.
- Secretaría de Salud. NOM-004-SSA3-2012, del expediente clínico. *Diario Oficial de la Federación*.
