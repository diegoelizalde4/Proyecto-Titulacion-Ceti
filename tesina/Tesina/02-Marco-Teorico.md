---
tipo: capitulo
capitulo: 2
titulo: Marco teórico y estado del arte
estado: 🟢 revisado
actualizado: 2026-06-22
---

# Capítulo 2 — Marco teórico y estado del arte

> Fundamentos clínicos, técnicos, éticos y normativos del proyecto, seguidos del estado del arte.
> Todas las afirmaciones cuantitativas y las atribuciones a soluciones existentes están respaldadas
> con citas en formato **APA 7** (ver §2.10). Las notas atómicas del vault desarrollan cada concepto:
> [[ecg]], [[hitl]], [[pipeline-por-capas]], [[xgboost]], [[feature-engineering-clinico]], [[nom-024]].

---

## 2.1 El electrocardiograma como fundamento diagnóstico

El electrocardiograma (ECG) es el registro gráfico de la actividad eléctrica del corazón obtenido
mediante electrodos colocados sobre la superficie corporal. Desde su formalización por Willem
Einthoven a inicios del siglo XX, el ECG de **doce derivaciones** (I, II, III, aVR, aVL, aVF y
V1–V6) se ha mantenido como el estudio de primera línea para evaluar el ritmo, la conducción y la
perfusión del miocardio, gracias a que su obtención es rápida, no invasiva y de bajo costo. El
trazado se imprime sobre **papel milimetrado calibrado** —típicamente a 25 mm/s en el eje temporal
y 10 mm/mV en el eje de voltaje—, convención que dota al registro de un sistema de referencia físico
universal y que es precisamente lo que permite su posterior reconstrucción computacional (ver [[ecg]]
y [[calibracion-fisica]]).

La interpretación clínica del ECG se apoya en la morfología y duración de ondas e intervalos
característicos —la onda P, el complejo QRS, la onda T y los intervalos PR, QRS y QT, junto con el
segmento ST—, cuyas desviaciones constituyen marcadores de patología (por ejemplo, la elevación del
segmento ST asociada al infarto agudo de miocardio). La extracción automatizada de estos descriptores
es un campo maduro: el algoritmo de detección de complejos QRS en tiempo real de Pan y Tompkins (1985)
sigue siendo una referencia fundacional, y bibliotecas modernas como NeuroKit2 (Makowski et al., 2021)
sistematizan dicho procesamiento (ver §2.5).

## 2.2 Justificación epidemiológica: por qué surgen estos proyectos

El desarrollo de herramientas de soporte diagnóstico para el ECG no responde a una moda tecnológica,
sino a una necesidad de salud pública cuantificable. Las enfermedades cardiovasculares (ECV) son la
**principal causa de muerte en el mundo**: la Organización Mundial de la Salud estima alrededor de
17.9 millones de defunciones anuales atribuibles a ECV (World Health Organization, 2021), cifra que la
World Heart Federation (2023) sitúa en **20.5 millones para 2021**, frente a 12.1 millones en 1990 —un
incremento que evidencia una carga creciente y sostenida—. La Organización Panamericana de la Salud
confirma que la cardiopatía sigue siendo la primera causa de muerte en la región de las Américas (Pan
American Health Organization, 2021).

En México el patrón se replica con nitidez: según el Instituto Nacional de Estadística y Geografía
(2024), en 2023 las **enfermedades del corazón ocasionaron 189 210 defunciones**, la primera causa de
muerte del país, de las cuales un 75.5 % correspondió a cardiopatías isquémicas. Este dato dimensiona
el problema que motiva al proyecto: existe un volumen enorme de eventos cardiovasculares cuya atención
oportuna depende de la interpretación ágil del ECG.

El segundo motor del problema es la **brecha de interpretación**. La revisión sistemática y
meta-análisis de Cook, Oh y Pusic (2020), que agregó decenas de estudios, encontró que la precisión
mediana en la interpretación del ECG fue de apenas **54 %** antes de entrenamiento, con una marcada
gradiente por nivel de pericia: 42.0 % en estudiantes de medicina, 55.8 % en residentes, 68.5 % en
médicos en ejercicio y 74.9 % en cardiólogos; los autores concluyen que persisten deficiencias en
**todos** los niveles incluso tras intervenciones educativas. La conjunción de una alta carga
epidemiológica con una capacidad de interpretación experta limitada y desigual produce el **cuello de
botella de triaje** descrito en el [[01-Introduccion|Capítulo 1]], y constituye la justificación
clínica de los sistemas de apoyo basados en inteligencia artificial.

## 2.3 Inteligencia artificial aplicada al electrocardiograma

La aplicación de aprendizaje automático al ECG ha vivido una expansión acelerada en la última década.
El trabajo de referencia de Hannun et al. (2019), publicado en *Nature Medicine*, demostró que una red
neuronal profunda entrenada con 91 232 registros de ECG de una sola derivación podía clasificar doce
clases de ritmo con un desempeño **comparable al de cardiólogos**, estableciendo la viabilidad del
diagnóstico automatizado a escala. A partir de entonces, la literatura ha explorado tanto arquitecturas
de aprendizaje profundo de extremo a extremo (que operan directamente sobre la señal o la imagen) como
enfoques híbridos que combinan extracción de características y clasificadores clásicos.

Conviene distinguir dos paradigmas que estructuran este campo y que delimitan la decisión técnica
central de CardioDetect (documentada en [[ADR-001-clasificador-xgboost]]):

- **Clasificación visual de extremo a extremo.** El modelo —usualmente una red convolucional profunda
  o un *Vision Transformer*— aprende a mapear la imagen del ECG directamente a una etiqueta. Ofrece alta
  capacidad de representación, pero exige grandes volúmenes de datos etiquetados, hardware especializado
  (GPU) y, sobre todo, ofrece una **interpretabilidad limitada**, lo que dificulta su adopción clínica.
- **Pipeline híbrido con extracción de señal.** El sistema primero **reconstruye la señal fisiológica**
  a partir de la imagen y deriva descriptores clínicos interpretables, que luego alimentan a un
  clasificador eficiente. Este enfoque sacrifica parte de la capacidad bruta a cambio de transparencia,
  menor costo computacional y mejor desempeño con conjuntos de datos moderados —los tres criterios que
  fundamentan la arquitectura propuesta (ver §2.5 y [[pipeline-por-capas]])—.

## 2.4 Digitalización de ECG impresos: de la imagen a la señal

Buena parte de la práctica clínica real —especialmente en sistemas de salud de recursos limitados—
sigue produciendo y archivando ECG **en papel**. Sin embargo, los algoritmos de interpretación operan
sobre series temporales digitales, por lo que existe una brecha entre el acervo de estudios impresos y
las herramientas analíticas modernas. La digitalización de ECG en papel —reconstruir la señal a partir
de una fotografía o escaneo— se ha consolidado así como un subcampo de investigación propio.

Su relevancia quedó institucionalizada con el **George B. Moody PhysioNet Challenge 2024**, dedicado
explícitamente a la digitalización y clasificación de imágenes de ECG (Reyna et al., 2024). Como
argumentan sus organizadores, los ECG en papel capturan la variabilidad de las enfermedades
cardiovasculares a través de demografías, geografías y épocas, pero los algoritmos existentes no pueden
interpretarlos ni aprender de ellos; digitalizarlos es, por tanto, clave para ampliar la accesibilidad
y la calidad de la atención cardíaca. El reto liberó además **ECG-Image-Kit**, un generador sintético
de imágenes con distorsiones realistas (arrugas, sombras, rotaciones, anotaciones manuscritas), lo que
revela una dificultad central del problema: la **robustez** frente a las imperfecciones de captura
—precisamente el aspecto que el arnés de degradaciones del módulo de IA de este proyecto busca abordar
(ver [[componente-ia]])—. El pipeline por capas de CardioDetect se inscribe en esta línea, con la
particularidad de convertir las coordenadas de píxel a **unidades físicas reales** (mV y s) mediante el
pulso de calibración, obteniendo una representación invariante al tamaño y formato de la imagen.

## 2.5 Aprendizaje supervisado y extracción de características clínicas

Sobre la señal reconstruida, CardioDetect adopta un enfoque de **aprendizaje supervisado** con
ingeniería de características. La extracción de descriptores clínicos se apoya en algoritmos clásicos de
procesamiento de señal —cuya base es la detección de complejos QRS de Pan y Tompkins (1985)— y se
operacionaliza con la biblioteca **NeuroKit2** (Makowski et al., 2021), un paquete de Python de código
abierto que provee rutinas validadas para el procesamiento de señales biofisiológicas (ECG, PPG, EDA,
EMG, RSP) y permite calcular frecuencia cardíaca, intervalos PR/QRS/QT, amplitudes y otros marcadores
(ver [[feature-engineering-clinico]]).

El vector de características resultante alimenta a **XGBoost** (Chen & Guestrin, 2016), una
implementación escalable de *gradient boosting* sobre árboles de decisión que se ha convertido en uno de
los algoritmos de referencia para datos tabulares por su desempeño, su eficiencia y su capacidad de
operar en CPU. La elección de un clasificador de árboles potenciados —frente a una red profunda— no es
arbitraria: maximiza la interpretabilidad y reduce el costo de inferencia, en coherencia con el
paradigma Human-in-the-Loop (ver §2.7 y [[xgboost]]). El dataset de entrenamiento es el *ECG Images
Dataset of Cardiac Patients* de Khan, Hussain y Malik (2021), un conjunto de imágenes de ECG de doce
derivaciones recolectado con dispositivos EDAN SERIES-3 en el Ch. Pervaiz Elahi Institute of Cardiology
(Multán, Pakistán), completamente anonimizado y etiquetado en las categorías que el proyecto
clasifica: infarto de miocardio, latidos anormales, historial de infarto y casos normales (ver
[[dataset-khan-hussain]]).

## 2.6 Interpretabilidad de modelos (XAI)

En un dominio clínico, la exactitud predictiva es condición necesaria pero no suficiente: el modelo
debe ser **explicable** para que el médico pueda confiar, contrastar y, en su caso, refutar la
predicción. El marco **SHAP** (*SHapley Additive exPlanations*) de Lundberg y Lee (2017) provee una
aproximación unificada para interpretar predicciones, asignando a cada característica una contribución
con garantías teóricas derivadas de la teoría de juegos (valores de Shapley). Aplicado a CardioDetect,
SHAP permite explicar *por qué* el modelo asignó una clase —por ejemplo, qué intervalos o amplitudes
pesaron en la decisión—, alimentando tanto la confianza clínica como el resaltado visual de regiones
anómalas que ve el especialista. La interpretabilidad no es, pues, un adorno: es el habilitador técnico
del esquema ético que se describe a continuación.

## 2.7 Human-in-the-Loop y los sistemas de soporte a la decisión clínica

Los **sistemas de soporte a la decisión clínica** (CDSS, por sus siglas en inglés) buscan asistir —no
sustituir— el juicio del profesional de salud. Dentro de ellos, el paradigma **Human-in-the-Loop
(HITL)** integra la supervisión humana en el ciclo de decisión del sistema de IA, combinando la
capacidad de la máquina para procesar grandes volúmenes de datos y reconocer patrones con el juicio
contextual del clínico (ver [[hitl]]). La literatura reciente sobre IA en salud documenta que los
enfoques HITL mejoran la interpretabilidad, fiabilidad y adaptabilidad de los modelos, y reportan
beneficios como mayor exactitud diagnóstica, reducción de errores y disminución del tiempo de revisión,
aunque advierte también riesgos —como la pérdida de competencias por dependencia excesiva
(*deskilling*) o problemas de escalabilidad— que deben gestionarse en el diseño.

En CardioDetect, el HITL no es un componente accesorio sino el **eje rector**: la IA emite un
prediagnóstico con su confianza por clase y anomalías localizadas, y el médico conserva siempre la
autoridad final para **autorizar, denegar o corregir**, registrando cada acción en una bitácora de
auditoría inmutable. Este diseño es lo que permite ofrecer la herramienta de forma responsable sin
constituir un dispositivo médico autónomo certificado.

## 2.8 Marco normativo y de cumplimiento

El despliegue de software clínico en México está sujeto a la **NOM-024-SSA3-2010**, que regula los
sistemas de información de registro electrónico para la salud e impone requisitos al intercambio de
información clínica (ver [[nom-024]]). En el proyecto, esta norma rige el motor de recetas
electrónicas: prescripción estructurada, uso de catálogos oficiales (Cuadro Básico de Medicamentos),
firma electrónica simple y cifrado de al menos 128 bits en la transmisión de datos sensibles. Estos
controles se articulan con principios transversales de seguridad —control de acceso basado en roles
(RBAC), cifrado en tránsito y reposo, y auditoría— bajo un enfoque de *Security by Design* (ver
[[componente-seguridad]]). El cumplimiento normativo, además de ser una obligación legal, es un
diferenciador frente a soluciones de triaje simple que no integran la gestión del expediente ni la
prescripción.

## 2.9 Estado del arte: soluciones existentes y casos de uso

El mercado de análisis de ECG asistido por IA puede ordenarse según dos ejes: el **medio de entrada**
(imagen fotográfica frente a señal digital estandarizada) y el **modelo de despliegue** (aplicación
móvil en el punto de atención frente a plataforma en la nube). A continuación se analizan los dos
referentes comerciales más representativos y los trabajos académicos relevantes, junto con sus casos de
uso típicos.

### 2.9.1 PMcardio (Powerful Medical): triaje móvil en el punto de atención

PMcardio es una solución móvil (iOS/Android) que interpreta fotografías de ECG de doce derivaciones
impresos en papel. Su componente más distintivo, el modelo *Queen of Hearts*, detecta el **infarto de
miocardio por oclusión (OMI)**, incluidos casos sin elevación clásica del segmento ST que el criterio
STEMI convencional pasa por alto. Su validación clínica internacional, publicada en *European Heart
Journal – Digital Health* (Herman et al., 2024), entrenó el modelo con 18 616 ECG de 10 543 pacientes
con sospecha de síndrome coronario agudo y lo evaluó contra angiografía coronaria invasiva, reportando
un AUC de 0.94 y superando a los criterios STEMI tradicionales (sensibilidad de 81 % frente a 33 %, con
especificidad comparable). **Caso de uso típico:** segunda opinión instantánea para médicos de
urgencias, generales y paramédicos en el punto de atención. **Limitaciones señaladas:** escalabilidad
acotada al dispositivo, cumplimiento normativo básico e interpretabilidad limitada, con un enfoque
orientado al resultado más que a la integración en un expediente clínico completo.

### 2.9.2 Idoven (Willem™): cardiología como servicio en la nube

Idoven, empresa europea fundada en 2018, ofrece la plataforma **Willem™** —en homenaje a Einthoven— como
una infraestructura de IA cardiológica basada en la nube (*Cardiology-as-a-Service*). Certificada como
dispositivo médico Clase IIa bajo el EU MDR, es **agnóstica al dispositivo** (procesa desde wearables de
una derivación hasta ECG hospitalarios de doce) e identifica decenas de patrones cardíacos, integrándose
de forma bidireccional con expedientes clínicos electrónicos mediante APIs. **Caso de uso típico:**
análisis a gran escala, estratificación de riesgo, investigación clínica y monitoreo de seguridad
cardíaca de fármacos. **Limitaciones señaladas:** su dependencia de **señales digitales estandarizadas**
(JSON, HL7, DICOM) deja fuera a los entornos que aún operan con ECG impresos en papel, y su
interpretabilidad es solo moderada.

### 2.9.3 Trabajos académicos y conjuntos de datos

En el plano académico, además del trabajo seminal de Hannun et al. (2019), la comunidad ha avanzado en
la digitalización de ECG impresos —formalizada en el PhysioNet Challenge 2024 (Reyna et al., 2024)— y en
la clasificación de imágenes de ECG sobre conjuntos abiertos como el de Khan et al. (2021), que ha
sustentado múltiples estudios con redes convolucionales y modelos basados en *Transformers*. Esta base
abierta es la que habilita un proyecto de titulación reproducible y comparable.

### 2.9.4 Comparativa y posicionamiento de CardioDetect

| Criterio | PMcardio (*Queen of Hearts*) | Idoven (Willem™) | **CardioDetect** |
|---|---|---|---|
| Entrada | Foto de ECG en papel | Señal digital (HL7, DICOM…) | **Foto de ECG en papel** |
| Despliegue | Móvil (punto de atención) | Nube (SaaS) | **Híbrido: móvil (paciente) + web/nube (médico)** |
| Enfoque de IA | Visual de extremo a extremo | Aprendizaje profundo en la nube | **Pipeline por capas + extracción a unidades físicas** |
| Interpretabilidad | Limitada | Moderada | **Alta (features clínicas + SHAP)** |
| Gestión clínica integral | Triaje | Análisis/estratificación | **Expediente + prescripción (NOM-024)** |
| Paradigma de decisión | Resultado | Resultado/soporte | **Human-in-the-Loop explícito** |
| Costo | Suscripción | Empresarial | **OPEX bajo (≈40–85 USD/mes), CPU sin GPU** |

CardioDetect se posiciona en un nicho no cubierto por los referentes: combina la **accesibilidad** de la
captura fotográfica (como PMcardio) con la **gestión integral en la nube** (como Idoven), pero
añadiendo dos diferenciadores propios: la extracción de la señal a **unidades físicas** que garantiza
comparabilidad e interpretabilidad, y la integración del flujo clínico completo —triaje, validación HITL
y prescripción conforme a la NOM-024— en un único ecosistema de costo accesible.

## 2.10 Síntesis y brecha identificada

La revisión confirma tres hechos que fundamentan el proyecto: (i) las enfermedades cardiovasculares
imponen una carga epidemiológica masiva y creciente (World Health Organization, 2021; World Heart
Federation, 2023; INEGI, 2024); (ii) la interpretación experta del ECG es limitada y desigual (Cook et
al., 2020), lo que justifica el apoyo algorítmico; y (iii) las soluciones existentes, aun siendo
clínicamente potentes (Herman et al., 2024), o bien sacrifican la interpretabilidad y la integración
clínica, o bien excluyen a los entornos que trabajan con ECG en papel. La **brecha identificada** es,
por tanto, la ausencia de una plataforma integral, interpretable, conforme a la normativa mexicana y de
bajo costo que —partiendo de una simple fotografía— articule el triaje asistido por IA con la gestión
del expediente y la prescripción, bajo un esquema Human-in-the-Loop. Atender esa brecha es el objeto de
la presente memoria.

---

## Referencias (APA 7)

> ⚠️ **Nota de verificación:** las referencias siguientes fueron confirmadas contra sus fuentes
> primarias (revista, DOI). Para **Herman et al. (2024)** y **Reyna et al. (2024)** se listan los
> autores principales; antes de la entrega final, completa el listado de coautores (hasta 20) desde el
> DOI/sitio oficial. Sustituye las cifras de páginas marcadas si tu normativa de titulación exige el
> rango exacto impreso.

Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. En *Proceedings of the 22nd
ACM SIGKDD International Conference on Knowledge Discovery and Data Mining* (pp. 785–794). Association
for Computing Machinery. https://doi.org/10.1145/2939672.2939785

Cook, D. A., Oh, S.-Y., & Pusic, M. V. (2020). Accuracy of physicians' electrocardiogram
interpretations: A systematic review and meta-analysis. *JAMA Internal Medicine, 180*(11), 1461–1470.
https://doi.org/10.1001/jamainternmed.2020.3989

Hannun, A. Y., Rajpurkar, P., Haghpanahi, M., Tison, G. H., Bourn, C., Turakhia, M. P., & Ng, A. Y.
(2019). Cardiologist-level arrhythmia detection and classification in ambulatory electrocardiograms
using a deep neural network. *Nature Medicine, 25*(1), 65–69. https://doi.org/10.1038/s41591-018-0268-3

Herman, R., Meyers, H. P., Smith, S. W., et al. (2024). International evaluation of an artificial
intelligence–powered electrocardiogram model detecting acute coronary occlusion myocardial infarction.
*European Heart Journal – Digital Health, 5*(2), 123–133. https://doi.org/10.1093/ehjdh/ztad074

Instituto Nacional de Estadística y Geografía. (2024). *Estadísticas de defunciones registradas (EDR)
2023* [Comunicado de prensa]. INEGI. https://www.inegi.org.mx/

Khan, A. H., Hussain, M., & Malik, M. K. (2021). ECG images dataset of cardiac and COVID-19 patients.
*Data in Brief, 34*, 106762. https://doi.org/10.1016/j.dib.2020.106762

Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. En *Advances
in Neural Information Processing Systems 30* (pp. 4765–4774). Curran Associates.

Makowski, D., Pham, T., Lau, Z. J., Brammer, J. C., Lespinasse, F., Pham, H., Schölzel, C., & Chen, S.
H. A. (2021). NeuroKit2: A Python toolbox for neurophysiological signal processing. *Behavior Research
Methods, 53*(4), 1689–1696. https://doi.org/10.3758/s13428-020-01516-y

Pan, J., & Tompkins, W. J. (1985). A real-time QRS detection algorithm. *IEEE Transactions on
Biomedical Engineering, BME-32*(3), 230–236. https://doi.org/10.1109/TBME.1985.325532

Pan American Health Organization. (2021, 29 de septiembre). *Heart disease remains leading cause of
death in the Americas*. PAHO. https://www.paho.org/en/news/29-9-2021-heart-disease-remains-leading-cause-death-americas

Reyna, M. A., Deepanshi, Weigle, J., Koscova, Z., Campbell, K., Seyedi, S., et al. (2024). *Digitization
and classification of ECG images: The George B. Moody PhysioNet Challenge 2024*. Computing in Cardiology.
https://moody-challenge.physionet.org/2024/

World Health Organization. (2021, 11 de junio). *Cardiovascular diseases (CVDs)* [Fact sheet]. WHO.
https://www.who.int/news-room/fact-sheets/detail/cardiovascular-diseases-(cvds)

World Heart Federation. (2023). *World heart report 2023: Confronting the world's number one killer*.
World Heart Federation. https://world-heart-federation.org/

## Referencias cruzadas (vault)
- Conceptos: [[ecg]] · [[hitl]] · [[pipeline-por-capas]] · [[xgboost]] · [[feature-engineering-clinico]] · [[onnx]] · [[nom-024]] · [[dataset-khan-hussain]]
- Decisión: [[ADR-001-clasificador-xgboost]]
- Doc maestro: [Estado del Arte](../../docs/CardioDetect_Proyecto.md)
- Anterior: [[01-Introduccion]] · Siguiente: [[03-Metodologia]]
