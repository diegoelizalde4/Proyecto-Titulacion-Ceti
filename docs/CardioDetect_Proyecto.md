# Sistema para clasificación de enfermedades cardíacas mediante imágenes de electrocardiogramas aplicando procesamiento por capas y aprendizaje supervisado

**Autores:**
Diego Alejandro Elizalde Ortiz
Roman Armando Cruz Melendrez
Diego Baca Bravo

**Asesores:**
Aldo Maciel Ruiz Arevalo
Jorge Luis Baca Bravo
Dayri Alejandra Cruz Melendrez

Ingeniería en Desarrollo de Software
Guadalajara, Jalisco, México — 05/03/2026

---

## Abstract

Cardiovascular diseases require timely diagnoses, but healthcare system saturation often delays the interpretation of electrocardiograms (ECGs). This project presents the development of a comprehensive clinical support platform based on the Human-in-the-Loop (HITL) paradigm, designed to optimize the triage and monitoring of cardiac patients. The technological ecosystem consists of a native mobile application (Kotlin) that allows patients to upload photographs of their ECG studies and receive digital medical prescriptions, alongside a web platform (React and Laravel) where medical specialists manage patient records and generate electronic prescriptions in strict compliance with the NOM-024-SSA3-2010 standard. The analytical core is a hybrid pipeline implemented in Python, composed of a layered image-processing module that detects the ECG grid, extracts the 12 standard leads, identifies the calibration pulse to convert pixel data to physical units (millivolts and seconds), and feeds the resulting normalized signals to a supervised classifier (XGBoost with optional 1D CNN). This computationally efficient approach—deliberately chosen over Vision Transformer architectures to reduce cloud cost and improve clinical interpretability—classifies images into four categories: Myocardial Infarction, Abnormal Heartbeat, History of Myocardial Infarction, and Normal cases. The physician then evaluates this prediction to authorize or deny the diagnosis, ensuring clinical and ethical accuracy. The infrastructure is deployed on Microsoft Azure to guarantee scalability, high availability, and the protection of medical data, incorporating 128-bit encryption to safeguard patient confidentiality during the transmission of prescriptions.

**Keywords:** electrocardiogram, supervised learning, signal extraction, medical triage, telemedicine, digital prescriptions, software development.

---

## Resumen

Las enfermedades cardiovasculares requieren diagnósticos oportunos, pero la saturación de los sistemas de salud frecuentemente retrasa la interpretación de los electrocardiogramas (ECG). Este proyecto presenta el desarrollo de una plataforma integral de soporte clínico bajo el paradigma Human-in-the-Loop (HITL), diseñada para optimizar el triaje y el seguimiento de pacientes cardiópatas. El ecosistema tecnológico se compone de una aplicación móvil nativa (Kotlin) que permite a los pacientes subir fotografías de sus estudios de ECG y recibir sus recetas médicas digitales, y una plataforma web (React y Laravel) donde los especialistas médicos gestionan expedientes y emiten dichas recetas electrónicas en estricto apego a la normatividad NOM-024-SSA3-2010.

El núcleo analítico de la solución es un pipeline híbrido desarrollado en Python que combina un módulo de procesamiento por capas para la detección del cuadriculado y las 12 derivaciones del ECG, la identificación del pulso de calibración para convertir los pixeles a unidades físicas reales (milivoltios y segundos), y un clasificador supervisado (XGBoost, opcionalmente reforzado con una red convolucional 1D ligera). Este enfoque computacionalmente eficiente —seleccionado deliberadamente en lugar de arquitecturas tipo Vision Transformer para reducir costo en la nube y mejorar la interpretabilidad clínica— procesa las imágenes y emite una clasificación preliminar en cuatro categorías: Infarto de Miocardio, Latidos Anormales, Historial de Infarto y Casos Normales. Posteriormente, el médico evalúa esta predicción para autorizar o denegar el diagnóstico, garantizando la precisión clínica y ética del proceso.

La infraestructura del sistema está desplegada en Microsoft Azure para asegurar la escalabilidad, alta disponibilidad y protección de los datos médicos, incorporando un cifrado de 128 bits para salvaguardar la confidencialidad en la transmisión de las recetas. La implementación de esta herramienta busca reducir los tiempos de respuesta diagnóstica, priorizar eficientemente los casos críticos y mejorar la adherencia al tratamiento por parte del paciente.

**Palabras clave:** electrocardiograma, aprendizaje supervisado, extracción de señal, triaje médico, telemedicina, recetas digitales, desarrollo de software.

---

## Índice

1. Abstract
2. Resumen
3. Introducción
4. Estado del Arte
5. Problemática
6. Investigación y Recolección de Información
7. Descripción general del proyecto
8. Usuarios Involucrados
9. Necesidad de Negocio
10. Impacto Social
11. Alineación Estratégica
12. Estudio de Factibilidad (Técnica, Económica, Operativa, Legal y Temporal)
13. Alcance
14. Límites y Restricciones (Fuera de Alcance) y Mejoras Futuras
15. Objetivos (General y Específicos)
16. Requerimientos del Sistema (Funcionales y No Funcionales)
17. Entregables del Proyecto
18. Supuestos, Limitaciones y Riesgos
19. Enfoque (Metodología, Mejores Prácticas, Arquitectura)
20. Organización del Proyecto (Roles, Comunicación, Control de Cambios)
21. Referencias

---

## Introducción

Las enfermedades cardiovasculares representan una de las principales causas de morbimortalidad a nivel global, haciendo que el diagnóstico temprano y preciso sea un factor crítico para la supervivencia y calidad de vida de los pacientes. El electrocardiograma (ECG) se mantiene como una de las herramientas diagnósticas fundamentales y más accesibles en la práctica clínica para evaluar la actividad eléctrica del corazón. Sin embargo, la interpretación ágil de estos estudios a menudo se ve obstaculizada por la saturación de los sistemas de salud y la disponibilidad inmediata de médicos especialistas, lo que puede retrasar la toma de decisiones clínicas y el inicio de tratamientos adecuados.

Para abordar esta problemática, el presente proyecto de titulación en Ingeniería de Software propone el desarrollo e implementación de un sistema integral de soporte clínico cardiológico. La solución plantea una plataforma digital accesible que optimiza el flujo de información entre el paciente y el médico especialista, integrando capacidades de Inteligencia Artificial (IA) bajo un enfoque ético de Human-in-the-Loop (HITL), donde la tecnología actúa como una herramienta de apoyo y el profesional de la salud conserva la autoridad diagnóstica final.

El ecosistema tecnológico se divide en tres interfaces principales diseñadas para satisfacer las necesidades específicas de sus usuarios. Por un lado, una aplicación móvil nativa desarrollada en Kotlin, orientada al paciente, que facilita la carga de imágenes de sus estudios de ECG y centraliza la consulta de sus recetas médicas digitales, tratamientos, dietas y recomendaciones médicas. Por otro lado, una plataforma web construida con una arquitectura de separación entre el cliente y el servidor, utilizando React para el frontend y el framework Laravel para el backend. Esta interfaz web provee al cardiólogo un panel de control robusto para la gestión de expedientes, evaluación de estudios y la emisión de recetas electrónicas en estricto apego a los requerimientos de la NOM-024-SSA3-2010.

El núcleo analítico de esta plataforma consiste en un pipeline híbrido de procesamiento por capas desarrollado en Python, que separa la extracción de la señal eléctrica de la clasificación supervisada. Este pipeline aplica primero una serie de capas de detección y limpieza para localizar el cuadriculado del ECG, las 12 derivaciones estándar y el pulso de calibración; con esta información transforma las coordenadas de píxeles en señales eléctricas medidas en milivoltios y segundos, generando una representación normalizada e invariante al tamaño y formato de la imagen original. Sobre esta representación se entrena un clasificador supervisado eficiente (XGBoost reforzado con una red convolucional 1D opcional) para distinguir las cuatro categorías clínicas principales: Infarto de Miocardio, Latidos Anormales, Historial de Infarto de Miocardio y Casos Normales. Este análisis preliminar se presenta al médico para su validación o corrección, agilizando el proceso de triaje y diagnóstico.

La decisión de utilizar un pipeline supervisado clásico en lugar de arquitecturas Transformer de última generación responde a tres criterios técnicos: (i) reducción significativa del costo computacional en la nube, permitiendo inferencia en CPU sin GPU dedicada; (ii) mayor interpretabilidad clínica del modelo, en línea con el paradigma HITL; y (iii) mejor desempeño con datasets de tamaño moderado como el utilizado en este proyecto.

Para garantizar la disponibilidad, escalabilidad y la gestión segura de la información médica sensible, toda la infraestructura del sistema, incluyendo la base de datos, las interfaces de programación de aplicaciones (APIs) y el despliegue del modelo predictivo, estará alojada en los servicios en la nube de Microsoft Azure. Asimismo, la transmisión de datos como las prescripciones médicas utilizará algoritmos de cifrado simétrico con longitudes de llave de al menos 128 bits, garantizando así el cumplimiento legal y la protección de los datos personales. Este proyecto busca demostrar cómo la convergencia del desarrollo de software moderno y el aprendizaje automático puede crear herramientas prácticas que mejoren la atención y el seguimiento de pacientes en el sector cardiológico.

---

## Estado del Arte

En la actualidad, la aplicación de la Inteligencia Artificial (IA) en la cardiología ha dado lugar a diversas herramientas comerciales y de investigación orientadas a optimizar el diagnóstico electrocardiográfico. El mercado de análisis de ECG con IA se divide principalmente en dos grandes enfoques: soluciones móviles enfocadas en el diagnóstico rápido ("on-the-go") y plataformas integrales en la nube enfocadas en la escalabilidad y precisión a gran escala. Dos de los principales referentes actuales que ilustran estos enfoques son PMcardio e Idoven.

### PMcardio: Triaje Móvil y Diagnóstico Rápido

PMcardio es una solución móvil diseñada para sistemas iOS y Android que utiliza IA para interpretar fotografías de electrocardiogramas (ECG) de 12 derivaciones impresos en papel. Su modelo es capaz de reconocer 49 patrones distintos, abarcando 36 diagnósticos centrales (como arritmias y bloqueos de conducción) y 12 mediciones de intervalos (como QTc, PR y QRS). Uno de sus mayores diferenciadores es su modelo Queen of Hearts™, el cual detecta infartos de miocardio oclusivos (OMI) y equivalentes a STEMI que suelen ser indetectables a simple vista.

Esta herramienta está diseñada para ofrecer una segunda opinión instantánea a médicos de urgencias, médicos generales y paramédicos en el punto de atención. Sin embargo, de acuerdo con un análisis comparativo, su enfoque presenta ciertas desventajas para el manejo hospitalario a largo plazo: su escalabilidad se encuentra limitada por el dispositivo, su nivel de seguridad y cumplimiento normativo es básico en comparación con arquitecturas más robustas, y la interpretabilidad de su IA es catalogada como "limitada", enfocándose más en emitir el resultado que en integrarse a un expediente clínico completo.

### Idoven (Willem TM): Escalabilidad e Investigación en la Nube

Idoven, a través de su plataforma Willem TM, se posiciona como una infraestructura de IA en cardiología basada puramente en la nube (SaaS). A diferencia de PMcardio, Idoven está diseñada para integrarse de forma bidireccional con sistemas de expedientes clínicos electrónicos (EMR) mediante APIs y es "neutra" en cuanto a dispositivos, procesando formatos digitales estandarizados (.JSON, .HL7, .DICOM, .PDF) provenientes de holters, wearables y monitores implantables.

Su IA identifica automáticamente 22 patrones cardíacos en un escenario multiclase y destaca fuertemente por sus capacidades predictivas, como la identificación de pacientes con alto riesgo de desarrollar fibrilación auricular persistente en un margen de 6 meses. Aunque su escalabilidad es muy alta y su nivel de cumplimiento de seguridad es avanzado, su interpretabilidad es solo moderada y su dependencia de señales digitales digitalizadas deja un vacío de accesibilidad para los entornos clínicos y pacientes que aún operan con estudios de ECG impresos en papel.

### CardioDetect: La Solución Híbrida Equilibrada

Frente a las limitaciones de los sistemas puramente móviles o puramente dependientes de señales digitales, el presente proyecto (CardioDetect) se posiciona de manera única en el mercado ofreciendo una arquitectura híbrida inteligente. Esta combina la accesibilidad de captura fotográfica mediante una aplicación móvil para el paciente, con el potente procesamiento y la gestión integral en la nube (Microsoft Azure) a través de una aplicación web para el médico.

Los diferenciadores clave que separan a este proyecto del estado del arte actual son:

1. **Pipeline híbrido por capas con extracción a unidades físicas:** A diferencia de las soluciones que tratan al ECG como una imagen genérica (clasificación visual de extremo a extremo), CardioDetect implementa un pipeline de procesamiento por capas que primero detecta el cuadriculado y las 12 derivaciones, identifica el pulso de calibración estándar (10 mm × 5 mm = 1 mV × 200 ms) y convierte las coordenadas de píxeles a señales en unidades físicas reales (milivoltios y segundos). Esta representación normalizada es invariante al tamaño, formato y resolución de la imagen original, lo que garantiza comparabilidad entre cualquier ECG procesado.

2. **Clasificador supervisado eficiente y explicable:** Sobre la representación física del ECG se entrena un clasificador supervisado (XGBoost reforzado opcionalmente con una red convolucional 1D ligera) alimentado con features clínicamente significativas extraídas mediante la librería `neurokit2` (frecuencia cardíaca, intervalos PR, QRS, QT, amplitudes R, elevación ST, entre otras). Esto proporciona alta interpretabilidad mediante valores SHAP, explicando el "porqué" del diagnóstico y facilitando la toma de decisiones informadas por parte del médico, sin requerir hardware especializado (GPU) en producción.

3. **Paradigma Human-in-the-Loop (HITL):** Mientras otras herramientas actúan casi como oráculos, CardioDetect utiliza la IA estrictamente como una herramienta de soporte al diagnóstico automatizado. El especialista mantiene siempre la autoridad y responsabilidad final para autorizar, denegar o corregir la predicción, garantizando el cumplimiento ético y clínico.

4. **Cumplimiento Normativo Integral (NOM-024-SSA3-2010 y Seguridad desde el Diseño):** A diferencia de soluciones de triaje simple, esta plataforma integra la gestión completa del expediente clínico y la prescripción médica. El sistema implementa una arquitectura de ciberseguridad Security by Design, integrando autenticación estricta (JWT), control de acceso basado en roles (RBAC) y cifrado de datos sensibles en tránsito y reposo mediante Azure Key Vault. Todo esto asegura el estricto cumplimiento de la NOM-024-SSA3-2010, requiriendo firma electrónica simple para la emisión de recetas, el uso de un cifrado simétrico de al menos 128 bits para el intercambio de datos y catálogos oficiales para medicamentos.

5. **Costo-Efectividad:** Mientras que las plataformas empresariales suelen tener costos de suscripción prohibitivos, esta solución plantea un modelo financieramente viable y escalable. Requiere una inversión inicial accesible y costos operativos mensuales en la nube (OPEX) sumamente bajos, estimados entre 40 y 85 USD mensuales para hospedar la API, la base de datos PostgreSQL, el microservicio de IA en Azure Container Apps y el almacenamiento Blob.

---

## Problemática

### El Cuello de Botella Clínico y Diagnóstico

Las enfermedades cardiovasculares (ECV) constituyen la principal causa de muerte a nivel mundial. En el contexto de los sistemas de salud actuales, particularmente en México y gran parte de América Latina, la atención oportuna de estas afecciones enfrenta un desafío logístico y operativo significativo. El electrocardiograma (ECG) es el estudio de primera línea para la detección de anomalías cardíacas, como el infarto de miocardio o diversas arritmias. Aunque la toma de un ECG es un procedimiento rápido, accesible y no invasivo, su correcta interpretación exige un alto nivel de especialización médica.

La problemática central del proyecto radica en el severo cuello de botella que existe en el triaje y diagnóstico cardiológico. Los sistemas de salud, tanto públicos como privados, frecuentemente operan bajo condiciones de saturación. Un paciente que se somete a un ECG en una clínica de primer nivel o en un laboratorio a menudo debe esperar horas, días o incluso semanas para que un cardiólogo especialista evalúe el trazado y emita un diagnóstico definitivo. En el caso de afecciones agudas o progresivas, este retraso en la interpretación se traduce directamente en un riesgo elevado para la vida del paciente o en un daño irreversible al músculo cardíaco.

### Fragmentación en el Seguimiento del Paciente

Desde la perspectiva del paciente, existe además una profunda fragmentación en el seguimiento clínico una vez que abandona el consultorio. Las indicaciones médicas, dietas, medicamentos y recomendaciones suelen entregarse en formatos físicos (papel) o de manera verbal, lo cual propicia extravíos o confusiones y dificulta enormemente la adherencia al tratamiento. Actualmente, el paciente no cuenta con un canal digital centralizado, accesible desde sus dispositivos móviles, que le permita gestionar sus estudios cardiológicos y consultar sus prescripciones médicas de manera clara, inmediata y segura.

### La Brecha Tecnológica y Operativa del Especialista

Desde el ámbito tecnológico, la falta de herramientas de soporte clínico integradas agrava dramáticamente esta situación. Si bien hoy en día existen algoritmos de inteligencia artificial capaces de analizar señales biomédicas, la mayoría de ellos operan de forma aislada y no están empaquetados en soluciones de software integrales que conecten de manera efectiva al paciente con el médico bajo un esquema de trabajo validado.

En la práctica clínica diaria, los especialistas carecen de plataformas web modernas que filtren y prioricen los casos urgentes mediante un análisis preliminar inteligente. Esta carencia los obliga a un flujo de trabajo ineficiente, donde deben revisar manualmente decenas de estudios rutinarios o normales antes de poder llegar a identificar los trazados críticos que requieren intervención inmediata.

---

## Investigación y Recolección de Información

Para fundamentar el problema, validar las necesidades de los usuarios y orientar las decisiones técnicas del proyecto, el equipo aplicó una estrategia de recolección de información que combina métodos documentales (fuentes secundarias) y métodos de campo (fuentes primarias). El objetivo fue garantizar que tanto la problemática como la solución propuesta estuvieran respaldadas por evidencia y no únicamente por supuestos.

### 1. Métodos de Investigación Aplicados

| Método | Descripción | Fuente / Instrumento |
|---|---|---|
| **Investigación documental** | Revisión de literatura científica, normatividad y soluciones comerciales existentes para construir el Estado del Arte y delimitar el problema. | Artículos (XGBoost, NeuroKit2, Pan-Tompkins), NOM-024-SSA3-2010, fichas técnicas de PMcardio e Idoven. |
| **Análisis de fuentes estadísticas** | Cuantificación de la magnitud del problema cardiovascular y de los tiempos de atención. | OMS, INEGI y Secretaría de Salud (estadísticas de morbimortalidad por enfermedades cardiovasculares). |
| **Entrevistas semiestructuradas a especialistas** | Conversaciones con el personal médico asesor del proyecto para comprender el flujo real de triaje, los requisitos de una receta válida y las expectativas sobre una herramienta de apoyo. | Guion de entrevista aplicado a los asesores con perfil clínico (Jorge Luis Baca Bravo, Dayri Alejandra Cruz Melendrez). |
| **Encuesta a usuarios potenciales** | Sondeo a pacientes y/o médicos generales sobre el acceso a estudios de ECG, los tiempos de espera y la disposición a usar una app de seguimiento. | Cuestionario estructurado (Google Forms). |
| **Análisis técnico del dataset** | Exploración del conjunto *ECG Images Dataset of Cardiac Patients* para validar la viabilidad de la extracción de señal y la distribución de clases. | EDA (Exploratory Data Analysis) sobre las imágenes de Mendeley Data. |

### 2. Principales Hallazgos

De la investigación documental y el análisis estadístico se confirmó que las enfermedades cardiovasculares son la principal causa de muerte en México y a nivel mundial, y que la interpretación del ECG depende de especialistas cuya disponibilidad limitada genera el cuello de botella descrito en la Problemática.

De las **entrevistas con los especialistas** se obtuvieron tres conclusiones que moldearon directamente el diseño:

- El valor real de una herramienta de IA en el contexto clínico no es "diagnosticar de forma autónoma", sino **priorizar y resaltar** los casos potencialmente graves para revisarlos primero (lo que validó el enfoque **Human-in-the-Loop**).
- Una receta electrónica solo es útil si es **legalmente válida**, lo que confirmó la necesidad de apegarse a la **NOM-024-SSA3-2010** (firma electrónica simple y catálogos oficiales de medicamentos).
- La **interpretabilidad** (poder explicar *por qué* el modelo sugiere una clase) es un requisito de confianza para el médico, lo que reforzó la elección de XGBoost + SHAP sobre arquitecturas de "caja negra".

Del **análisis del dataset** se verificó que las imágenes presentan el layout estándar 3×4 + ritmo y el pulso de calibración, confirmando la factibilidad del pipeline de extracción a unidades físicas.

> 📝 **Pendiente para el documento recepcional:** incorporar los resultados cuantitativos de la encuesta a usuarios (tamaño de muestra, gráficas de respuestas y porcentajes) y las minutas firmadas de las entrevistas, una vez completado el trabajo de campo. Los hallazgos anteriores se actualizarán con esos datos primarios.

---

## Descripción General del Proyecto

El presente proyecto consiste en el diseño, desarrollo e implementación de una plataforma de software integral basada en una arquitectura cliente-servidor, orientada a proporcionar un soporte clínico avanzado en el área de cardiología. El sistema facilita la evaluación diagnóstica y el seguimiento de electrocardiogramas (ECG) a partir de imágenes fotográficas capturadas desde dispositivos móviles, integrando como núcleo analítico un pipeline híbrido por capas combinado con un clasificador supervisado (XGBoost reforzado opcionalmente con una red convolucional 1D ligera). Todo el ecosistema opera bajo el paradigma ético de validación humana o Human-in-the-Loop (HITL), asegurando que la tecnología potencie la capacidad resolutiva del médico sin reemplazar su juicio clínico.

Para satisfacer las necesidades operativas, clínicas y de accesibilidad, la plataforma tecnológica se compone de distintos módulos interconectados de forma segura:

### 1. Aplicación Móvil para Pacientes (Kotlin)

Constituye la interfaz nativa orientada al usuario final, desarrollada para el sistema operativo Android. Su función principal es democratizar el acceso al triaje cardiológico permitiendo a los pacientes registrar su perfil y capturar o subir fotografías de sus estudios de ECG impresos en papel. Asimismo, la aplicación actúa como un canal digital y centralizado donde el paciente puede recibir y visualizar detalladamente sus recetas médicas electrónicas. En esta interfaz, el usuario puede consultar de manera simplificada sus planes de tratamiento, revisar el nombre del fármaco, las dosis exactas, la frecuencia, la vía de administración y las indicaciones complementarias dictadas por su especialista, fomentando así una mayor adherencia clínica. La aplicación móvil se limita a la captura y carga de la imagen; todo el procesamiento ocurre en el backend para garantizar consistencia y permitir la actualización del modelo sin republicar la aplicación.

### 2. Plataforma Web para Médicos (React) y Flujo de Recetas (NOM-024-SSA3-2010)

Diseñada como una Single Page Application (SPA), esta interfaz funciona como el panel de control (Dashboard) clínico y administrativo exclusivo para los especialistas. A través de este portal, el cardiólogo gestiona sus expedientes y visualiza tanto la imagen original del ECG enviada por el paciente como la predicción generada por la IA. De manera fundamental, este módulo incorpora un motor de prescripción que permite generar y emitir recetas médicas electrónicas en estricto apego normativo a la NOM-024-SSA3-2010. Para cumplir con la ley, el sistema exige que el médico utilice una firma electrónica simple (requiriendo una segunda contraseña exclusiva para firmar documentos) y obliga al llenado estructurado de la receta evitando textos libres mediante la vinculación con catálogos oficiales de medicamentos, dosis y vías de administración.

### 3. Módulo de Inteligencia Artificial (Pipeline en Python)

El componente analítico central reemplaza tanto a las redes neuronales convolucionales tradicionales monolíticas como a las arquitecturas Transformer de gran escala (las cuales fueron descartadas en una iteración previa del proyecto debido a su elevado costo computacional y baja interpretabilidad), por un **pipeline híbrido por capas** que separa la extracción de la señal del proceso de clasificación. Este pipeline opera de la siguiente manera:

- **Capas de detección estructural (1–9):** Cargan la imagen, identifican el bounding box del cuadriculado, detectan las baselines horizontales y los divisores de columna, y extraen los píxeles oscuros correspondientes a las 12 derivaciones estándar (I, II, III, aVR, aVL, aVF, V1, V2, V3, V4, V5, V6) más una eventual fila de ritmo (Extra).
- **Capa de calibración física:** Detecta el pulso de calibración estándar (10 mm × 5 mm = 1 mV × 200 ms) presente al inicio de cada fila del ECG y calcula la conversión de píxeles a milivoltios y segundos. Esto convierte cualquier coordenada de píxel en una unidad médica real, independientemente del tamaño o resolución de la imagen.
- **Capas de transformación a representación 1D:** Convierten los píxeles oscuros de cada celda en una serie temporal 1D normalizada (centroide por columna, centrado en la línea base, escalado y resampleado a 500 muestras fijas). Cada imagen se representa como una matriz fija de 13 derivaciones × 500 muestras, comparable entre cualquier ECG.
- **Capa de feature engineering clínico:** Mediante la librería `neurokit2`, se extraen ~360 features por imagen entre las cuales destacan: frecuencia cardíaca, variabilidad RR (SDNN, RMSSD), intervalos PR, duración QRS, intervalo QT, amplitud R, elevación/depresión del segmento ST, y entropía de la señal.
- **Clasificador supervisado:** Un modelo XGBoost (gradient boosting) entrenado sobre estas features clínicas, con la opción de combinarse en ensamble con una red convolucional 1D ligera (~500 K parámetros) si se requiere mayor precisión. Devuelve la clasificación preliminar en cuatro categorías clínicas: Infarto de Miocardio, Latidos Anormales, Historial de Infarto y Caso Normal, junto con un score de confianza por clase.
- **Localizador de anomalías:** Calcula un z-score por (derivación, muestra) comparando la señal del paciente contra la media y desviación estándar de la población Normal del dataset. Las regiones con `|z| ≥ 2` se mapean de regreso a coordenadas de píxel en la imagen original mediante un mecanismo de backreference espacial, permitiendo resaltar visualmente al médico dónde están las anomalías detectadas.

Gracias a este enfoque, el médico recibe un pre-diagnóstico claro, explicable y trazable que debe evaluar, autorizar o corregir (flujo HITL) antes de emitir una decisión clínica definitiva.

### 4. Backend, Infraestructura en la Nube y Ciberseguridad

Toda la orquestación de la plataforma —incluyendo la lógica de negocio, la interconexión entre la base de datos relacional y la comunicación de las interfaces (móvil, web e IA)— está centralizada en una API REST robusta desarrollada con el framework Laravel. El microservicio de IA en Python se expone como un endpoint HTTP independiente (FastAPI) y se comunica con Laravel mediante peticiones HTTP autenticadas. Para garantizar la escalabilidad y alta disponibilidad, la totalidad de la infraestructura se despliega en los servicios en la nube de Microsoft Azure (Container Apps para el microservicio de IA, App Service para Laravel, PostgreSQL Flexible Server para la base de datos, y Azure Blob Storage para las imágenes).

Dado que el sistema maneja datos personales sensibles e intercambia recetas médicas, implementa una arquitectura de ciberseguridad "Security by Design". Esto incluye el uso de un Web Application Firewall (WAF), control de acceso basado en roles (RBAC) y la autenticación estricta mediante tokens JWT. Adicionalmente, alineado a las exigencias normativas para registros electrónicos en salud, toda transmisión de datos (como el envío de la receta del servidor a la app del paciente) incorpora algoritmos de cifrado simétrico con longitudes de llave de al menos 128 bits, asegurando total confidencialidad e integridad de la información médica.

---

## Usuarios Involucrados

La plataforma está diseñada para distintos tipos de usuarios, cada uno con un perfil, características y necesidades específicas que determinan las funciones y las interfaces del sistema. Identificar a estos actores con precisión fue clave para definir los requerimientos y el control de acceso basado en roles (RBAC).

### Usuarios Directos

| Usuario | Perfil y características | Necesidades principales | Interfaz / Rol en el sistema |
|---|---|---|---|
| **Paciente cardiológico** | Persona de cualquier edad con un estudio de ECG impreso; conocimientos tecnológicos básicos; posee un teléfono Android con acceso a internet. Puede tener limitaciones de movilidad o vivir lejos del especialista. | Subir fácilmente la foto de su ECG; recibir un seguimiento claro; consultar sus recetas, dosis, dietas y recomendaciones sin ambigüedades; sentir que su información está protegida. | **App móvil (Kotlin/Android).** Rol con permisos sobre su propia información únicamente. |
| **Médico especialista (Cardiólogo)** | Profesional de la salud con alta especialización y poco tiempo disponible; revisa múltiples estudios al día; responsable legal del diagnóstico. | Priorizar los casos graves; ver un prediagnóstico interpretable junto a la imagen original con las anomalías resaltadas; validar/corregir la predicción (HITL); emitir recetas legalmente válidas de forma ágil. | **Plataforma web (React).** Rol con acceso solo a los expedientes de sus pacientes asignados. |
| **Médico general / de primer nivel** | Personal de salud en clínicas rurales o de primer contacto, sin subespecialidad en cardiología. | Obtener una segunda opinión de triaje rápida que le ayude a decidir si refiere al paciente con un especialista. | **Plataforma web (React).** Usuario clínico con permisos equivalentes o acotados según configuración. |

### Usuarios Indirectos / de Soporte

| Usuario | Perfil y características | Necesidades principales | Interfaz / Rol en el sistema |
|---|---|---|---|
| **Administrador del sistema** | Perfil técnico responsable de la operación de la plataforma. | Gestionar cuentas, roles y permisos; supervisar la disponibilidad, los logs y la seguridad; administrar catálogos (Cuadro Básico de Medicamentos). | **Backend / panel administrativo.** Rol con privilegios elevados de gestión, sin acceso clínico al contenido de los expedientes. |
| **Equipo de desarrollo** | Los tres integrantes del proyecto, encargados del mantenimiento y la evolución del sistema. | Acceso al código, a la infraestructura (Azure) y a la documentación técnica. | Repositorios, CI/CD y servicios de Azure. |

---

## Necesidad de Negocio

La necesidad principal del negocio es optimizar la eficiencia operativa en el flujo de diagnóstico y seguimiento cardiológico. Actualmente, las clínicas y especialistas enfrentan cuellos de botella debido al excesivo tiempo invertido en la revisión manual de electrocardiogramas rutinarios, lo que retrasa la identificación de afecciones críticas e impacta negativamente la capacidad de atención integral.

Para superar este obstáculo, se requiere urgentemente la implementación de una solución tecnológica que funcione como un sistema de triaje inteligente. El negocio demanda una plataforma que, mediante el uso de un pipeline híbrido por capas combinado con un clasificador supervisado eficiente, filtre y resalte visualmente los casos con posibles anomalías graves (como infartos de miocardio o arritmias). Proveer al especialista de un pre-diagnóstico automatizado y altamente interpretable le permitirá priorizar su atención en los casos de mayor riesgo y reducir significativamente los tiempos de respuesta.

Simultáneamente, el negocio necesita modernizar la entrega de planes de tratamiento a través de un canal móvil directo. Existe una necesidad crítica de digitalizar y centralizar la emisión y recepción de recetas médicas electrónicas, permitiendo que el médico las genere desde su portal web y el paciente las consulte de forma segura en su teléfono inteligente. Para que esta transición tecnológica sea comercial y legalmente viable, el sistema debe asegurar un estricto cumplimiento con la NOM-024-SSA3-2010, incorporando requerimientos de negocio innegociables como la firma electrónica simple para el personal médico, el uso del Cuadro Básico de Medicamentos y algoritmos de cifrado avanzado.

Al satisfacer estas necesidades, se disminuye el riesgo de abandono clínico por parte del paciente al ofrecerle mayor claridad en sus indicaciones. En última instancia, la incorporación de esta plataforma híbrida posiciona a la práctica médica como un servicio ágil, seguro e innovador, otorgándole una ventaja tecnológica y operativa en un mercado de salud altamente competitivo.

---

## Impacto Social

El desarrollo e implementación de esta plataforma tiene un impacto directo y profundo en la salud pública, especialmente al contextualizarse en la realidad del sistema de salud en México y gran parte de América Latina. Las enfermedades cardiovasculares continúan siendo la principal causa de muerte a nivel nacional y global. Frecuentemente, los hospitales públicos y las clínicas de especialidad operan bajo una saturación crítica, lo que genera tiempos de espera prolongados, a veces de semanas, para que un paciente reciba la interpretación de un electrocardiograma (ECG) por parte de un cardiólogo.

En este contexto de urgencia y limitación de recursos, los principales ejes de impacto social del proyecto son:

### 1. Democratización del Triaje Especializado

A diferencia de las soluciones tecnológicas de alto nivel que requieren la integración con costosos electrocardiógrafos digitales (formatos .DICOM o .HL7), esta plataforma elimina una inmensa barrera tecnológica y económica. Al permitir que un paciente con un teléfono inteligente o un médico general en una clínica rural capturen una fotografía de un ECG impreso en papel, se acerca la capacidad de prediagnóstico de alta especialidad a sectores vulnerables. La extracción de la señal a unidades físicas reales (mV y segundos) garantiza precisión y comparabilidad entre cualquier ECG procesado, brindando acceso a un triaje de clase mundial a poblaciones que usualmente enfrentan barreras geográficas o económicas para consultar a un cardiólogo de manera inmediata.

### 2. Reducción de la Mortalidad y Mitigación de Secuelas Clínicas

En las emergencias cardiológicas, como el infarto agudo de miocardio, la premisa médica dicta que "el tiempo es músculo". La ventana de tiempo para actuar y colocar un stent es sumamente reducida (idealmente menor a 90 minutos). El impacto social más crítico de CardioDetect es su capacidad para salvar vidas al agilizar el triaje. Al priorizar visualmente en el panel del médico aquellos casos que la IA detecta con anomalías graves, se facilita una intervención médica temprana. Esto no solo reduce la mortalidad, sino que disminuye drásticamente las secuelas incapacitantes, como la insuficiencia cardíaca, mejorando la calidad de vida a largo plazo de los pacientes y reduciendo la carga financiera sobre el sistema de salud público.

### 3. Prevención de Errores Médicos mediante Recetas Electrónicas Seguras

La mala caligrafía, las dosis ambiguas o la pérdida de indicaciones en papel son causas frecuentes de errores médicos y falta de adherencia al tratamiento. Al integrar la emisión de recetas médicas electrónicas directamente en la plataforma bajo los estrictos lineamientos de la NOM-024-SSA3-2010, el impacto social se traduce en una seguridad del paciente sin precedentes. El sistema obliga al médico a utilizar catálogos oficiales (Cuadro Básico de Medicamentos), eliminando ambigüedades en nombres de fármacos, vías de administración y dosis. Esto protege al paciente de reacciones adversas y garantiza que el tratamiento prescrito sea exactamente el que surtirá y consumirá.

### 4. Empoderamiento y Cultura de Prevención en el Paciente

Históricamente, existe una brecha de comunicación abismal una vez que el paciente abandona el consultorio. Al proporcionarle una aplicación móvil nativa donde puede visualizar de forma permanente, clara y cifrada sus planes de tratamiento y recetas digitales, el paciente deja de ser un sujeto pasivo. Este canal digital fomenta la alfabetización en salud, incrementa significativamente la adherencia a la medicación y promueve una cultura de cuidado continuo, dándole al paciente el control y la confianza necesarios para gestionar su propia recuperación.

---

## Alineación Estratégica

El desarrollo de esta plataforma de soporte clínico cardiológico se alinea estratégicamente con las directrices de transformación digital del sector salud (e-Health) y con la adopción de tecnologías de la Industria 4.0 aplicadas a servicios médicos. Este proyecto no solo responde a una necesidad clínica, sino que obedece a las siguientes estrategias y tendencias fundamentales a nivel nacional y global:

### 1. Transformación Digital en Salud, Telemedicina y Cumplimiento Normativo

El proyecto se alinea con la necesidad global y nacional de modernizar la infraestructura médica. Al proporcionar una aplicación móvil nativa (Kotlin) para los pacientes y una plataforma web (React/Laravel) para los médicos, el sistema impulsa la transición de expedientes y seguimientos físicos hacia un ecosistema digital interoperable. De manera crucial, la plataforma alinea sus operaciones con la política nacional de salud al integrar un motor de recetas médicas electrónicas en estricto cumplimiento con la NOM-024-SSA3-2010. Esto significa que el sistema obliga al uso de una firma electrónica simple por parte del médico, utiliza catálogos oficiales para evitar errores de prescripción e implementa algoritmos de cifrado simétrico avanzado (de al menos 128 bits) para el intercambio seguro de los datos personales. De esta forma, se promueve la descentralización de la atención y la comunicación asíncrona sin comprometer la seguridad ni el rigor legal.

### 2. Integración de Inteligencia Artificial Centrada en el Humano (HITL)

El sistema está profundamente alineado con la visión ética y estratégica de la IA en la medicina moderna. El proyecto adopta un enfoque pragmático y eficiente: en lugar de una arquitectura de gran escala (como Vision Transformers), implementa un pipeline híbrido por capas que extrae la señal eléctrica en unidades físicas reales y la combina con un clasificador supervisado (XGBoost reforzado con CNN 1D opcional) capaz de operar en CPU sin hardware especializado. Esta decisión técnica preserva la precisión clínica mientras reduce drásticamente el costo operativo. Implementado bajo el paradigma Human-in-the-Loop (HITL), el sistema garantiza que la tecnología potencie la capacidad resolutiva del cardiólogo, manteniendo en todo momento la responsabilidad clínica y legal de la autorización o corrección en manos del especialista humano.

### 3. Adopción de Arquitecturas Escalables y Nube (Cloud Computing)

Desde la perspectiva de la industria del software, el proyecto se alinea con las mejores prácticas arquitectónicas actuales. La decisión de utilizar un ecosistema tecnológico de separación de responsabilidades (cliente móvil, cliente web, servidor API y microservicio de IA) desplegado en su totalidad en la nube de Microsoft Azure, responde a la estrategia de crear sistemas de alta disponibilidad, seguros y elásticos. El uso específico de Azure Container Apps para el microservicio de IA, con autoscaling y scale-to-zero, optimiza los costos operativos sin sacrificar disponibilidad.

### 4. Alineación con los Objetivos de Desarrollo Sostenible (ODS)

A nivel macro, el proyecto contribuye directamente a las metas establecidas por la Organización de las Naciones Unidas (ONU) para el desarrollo global. Específicamente, impacta en el ODS 3 (Salud y Bienestar) al desarrollar herramientas tecnológicas que aceleran el triaje, promueven diagnósticos oportunos y ayudan a reducir la mortalidad provocada por enfermedades no transmisibles como las cardiovasculares. Simultáneamente, atiende el ODS 9 (Industria, Innovación e Infraestructura) al fomentar la investigación y desarrollo de software nacional, aplicando innovaciones en el campo del Machine Learning (gradient boosting y CNN 1D) para modernizar directamente la infraestructura tecnológica del sector salud.

---

## Estudio de Factibilidad

Antes y durante el desarrollo se evaluó la viabilidad del proyecto desde cinco dimensiones —técnica, económica, operativa, legal y temporal— para confirmar que la solución es realizable con los recursos, el tiempo y el marco normativo disponibles.

### 1. Factibilidad Técnica

El proyecto es técnicamente viable porque se construye sobre tecnologías maduras, ampliamente documentadas y de licencia permisiva, y porque deliberadamente evita requisitos de hardware costosos.

- **Tecnología disponible y probada:** todo el stack (Python, FastAPI, XGBoost, NeuroKit2, OpenCV, ONNX Runtime, Laravel, React, Kotlin) es de código abierto y cuenta con comunidades activas y documentación extensa.
- **Sin hardware especializado:** la decisión de usar un clasificador supervisado (XGBoost) en lugar de Vision Transformers permite **entrenar e inferir en CPU**, sin necesidad de GPU dedicada, lo que reduce drásticamente el costo y la complejidad.
- **Datos disponibles:** el conjunto *ECG Images Dataset of Cardiac Patients* (Mendeley) está disponible públicamente y ya fue validado mediante el pipeline de extracción a unidades físicas, lo que confirma la factibilidad del enfoque por capas.
- **Competencias del equipo:** los tres integrantes cubren las áreas necesarias (IA/Python, backend/seguridad, frontend web y móvil), respaldados por asesores técnicos y clínicos.
- **Infraestructura elástica:** Microsoft Azure ofrece servicios gestionados (Container Apps, App Service, PostgreSQL, Blob Storage, Key Vault) que cubren todas las necesidades de despliegue con alta disponibilidad.

### 2. Factibilidad Económica

El proyecto es económicamente viable gracias a un modelo de costos sumamente bajo, apoyado en software libre y en infraestructura en la nube de pago por uso con escalado a cero.

**Costos de inversión inicial (CAPEX):** prácticamente nulos. El equipo emplea su propio equipo de cómputo, todas las dependencias de software tienen licencias gratuitas (MIT, BSD, Apache) y el dataset es de acceso libre. Las cuentas de estudiante de Azure ofrecen créditos iniciales que cubren la fase de desarrollo.

**Costos operativos mensuales (OPEX) estimados en la nube:**

| Servicio de Azure | Función | Costo estimado (USD/mes) |
|---|---|---|
| Container Apps (scale-to-zero) | Microservicio de IA (FastAPI) | 5 – 15 |
| App Service (plan básico B1) | API REST (Laravel) | 13 – 15 |
| PostgreSQL Flexible Server (Burstable B1ms) | Base de datos relacional | 12 – 25 |
| Blob Storage | Almacenamiento de imágenes de ECG | 1 – 5 |
| Key Vault | Gestión de secretos y llaves | 1 – 3 |
| Container Registry (Basic) | Imágenes Docker del microservicio | 5 |
| Application Insights / monitoreo | Observabilidad y logs | 0 – 10 |
| **Total estimado** | | **≈ 40 – 85 USD/mes** |

La estrategia de **scale-to-zero** en Container Apps asegura que solo se pague por el cómputo de IA cuando hay inferencias activas, manteniendo el costo en el extremo inferior del rango durante periodos de baja demanda.

### 3. Factibilidad Operativa

El sistema es operativamente viable porque se integra al flujo de trabajo real del médico en lugar de imponer uno nuevo, y porque está diseñado para ser usado por personas con conocimientos tecnológicos básicos.

- **Flujo natural:** el paciente solo toma una foto; el médico recibe los casos priorizados y valida con un par de clics (autorizar/denegar/corregir). El paradigma HITL preserva la autoridad y la confianza del especialista, reduciendo la resistencia a la adopción.
- **Beneficios operativos medibles:** reducción de los tiempos de triaje, priorización de casos críticos, disminución de errores de prescripción (catálogos oficiales) y mayor adherencia del paciente al tratamiento.
- **Capacitación mínima:** las interfaces siguen diseños UX centrados en cada usuario; se entregará un Manual de Usuario para pacientes y médicos.
- **Mantenibilidad:** la arquitectura de microservicios permite actualizar el modelo de IA sin afectar al resto del sistema ni republicar la app móvil.

### 4. Factibilidad Legal

El proyecto es legalmente viable siempre que opere dentro de su alcance declarado (herramienta de apoyo académico bajo HITL, no dispositivo médico certificado). El marco normativo aplicable se identificó y se incorporó al diseño:

- **NOM-024-SSA3-2010:** regula los Sistemas de Expediente Clínico Electrónico. El sistema la cumple mediante firma electrónica simple (doble contraseña), catálogos oficiales de medicamentos (Cuadro Básico) y cifrado simétrico de al menos 128 bits para el intercambio de datos.
- **Ley General de Salud** y normatividad de la **Secretaría de Salud:** marco para la emisión de prescripciones.
- **Protección de datos personales (LFPDPPP):** al manejar datos personales sensibles de salud, se aplica RBAC, cifrado en tránsito (HTTPS) y en reposo, y gestión de secretos en Azure Key Vault (Security by Design).
- **Límite regulatorio explícito:** el sistema **no** cuenta con certificación COFEPRIS/FDA como dispositivo médico; la responsabilidad diagnóstica final recae siempre en el médico, lo que mantiene al proyecto dentro de un marco legal seguro para su fase académica.

### 5. Factibilidad Temporal (Cronograma)

El proyecto es temporalmente viable bajo una planeación ágil (Scrum) con sprints de 2 semanas, distribuida en fases a lo largo del año académico 2026. El siguiente cronograma resume las fases principales:

| Fase | Periodo (2026) | Entregable principal |
|---|---|---|
| **F0 — Investigación y planeación** | Marzo | Documento de proyecto, estado del arte, definición de alcance y backlog. |
| **F1 — Pipeline de IA (v1)** | Abril | Extracción de señal por capas + calibración a unidades físicas funcionando. |
| **F2 — Backend y base de datos** | Mayo | API REST en Laravel, esquema PostgreSQL, autenticación JWT/RBAC. |
| **F3 — Modelo y feature engineering** | Junio | Dataset supervisado, features con NeuroKit2, clasificador XGBoost entrenado y evaluado. |
| **F4 — Plataforma web y flujo HITL** | Julio – Agosto | Dashboard del médico, visualización de anomalías, validación de diagnóstico. |
| **F5 — Aplicación móvil** | Agosto – Septiembre | App Android para carga de ECG y visualización de recetas. |
| **F6 — Integración y motor de recetas (NOM-024)** | Septiembre – Octubre | Recetas electrónicas, firma simple, catálogos oficiales; integración end-to-end. |
| **F7 — Despliegue y seguridad** | Octubre – Noviembre | Despliegue completo en Azure, CI/CD, endurecimiento de seguridad. |
| **F8 — Pruebas, documentación y titulación** | Noviembre – Diciembre | Pruebas integrales, manuales, memoria recepcional y presentación final. |

> 📝 **Nota:** las fechas son una planeación de referencia ajustable en cada Sprint Planning. Para la versión final del documento conviene complementar esta tabla con un diagrama de Gantt detallado por sprint.

---

## Alcance

El presente proyecto abarca el diseño, desarrollo, entrenamiento, integración y despliegue de una plataforma de software cliente-servidor orientada al soporte del diagnóstico cardiológico y la gestión digital del paciente. El alcance funcional y tecnológico del sistema se define por los siguientes entregables:

### 1. Desarrollo del Pipeline de Inteligencia Artificial (Python)

- Construcción de un **pipeline por capas** para procesamiento de imágenes de ECG en Python que detecta el cuadriculado, las 12 derivaciones estándar y el pulso de calibración, convirtiendo la señal a unidades físicas (mV y segundos).
- Entrenamiento de un clasificador supervisado (**XGBoost** como modelo principal, opcionalmente reforzado con una red convolucional 1D ligera) utilizando el conjunto de datos *ECG Images Dataset of Cardiac Patients*.
- El modelo estará limitado a la clasificación preliminar de fotografías de electrocardiogramas en cuatro categorías exclusivas: Infarto de Miocardio, Latidos Anormales, Historial de Infarto de Miocardio y Normal.
- Desarrollo de un módulo de localización de anomalías mediante z-score contra la población Normal.
- Exportación del modelo a formato **ONNX** para inferencia rápida y portable en CPU.

### 2. Desarrollo de la Aplicación Móvil para Pacientes (Kotlin)

- Creación de una aplicación móvil nativa para el sistema operativo Android.
- Implementación de módulos para el registro de pacientes y la captura fotográfica o carga de estudios de ECG en formatos de imagen estándar (JPG/PNG).
- Desarrollo de un módulo visualizador de recetas médicas electrónicas, permitiendo al paciente consultar de manera simplificada sus dietas, recomendaciones y las instrucciones exactas de toma de medicamentos emitidas por su especialista.

### 3. Desarrollo de la Plataforma Web para Médicos (React)

- Creación de una aplicación web responsiva (Single Page Application) orientada al uso del especialista.
- Implementación de un panel de control clínico para visualizar el historial de los pacientes y desplegar el flujo de validación Human-in-the-Loop (HITL), permitiendo al médico autorizar, denegar o corregir el pre-diagnóstico.
- Visualización de la imagen original del ECG con resaltado de regiones anómalas detectadas por el modelo.
- Desarrollo de un motor de prescripción para la gestión y emisión de recetas médicas electrónicas en estricto apego a la normatividad oficial, asociando dietas, medicamentos y recomendaciones al expediente del paciente.

### 4. Backend, Infraestructura y Seguridad (Laravel y Azure)

- Desarrollo de una API RESTful centralizada con el framework Laravel para orquestar la comunicación entre las aplicaciones cliente, la base de datos relacional y el microservicio de IA.
- Despliegue del ecosistema completo en la nube de Microsoft Azure: Azure App Service para Laravel, Azure Container Apps para el microservicio de IA, PostgreSQL Flexible Server para la base de datos relacional, Azure Blob Storage para las imágenes de ECG, y Azure Key Vault para la gestión de secretos.
- Implementación de cifrado simétrico con longitudes de llave de al menos 128 bits para la transmisión segura de los datos personales y las recetas electrónicas entre la plataforma web y la aplicación móvil.

---

## Límites y Restricciones (Fuera de Alcance)

Para acotar el proyecto a un marco de desarrollo viable y asegurar el cumplimiento de las normativas vigentes, se establecen las siguientes limitaciones:

### 1. Limitaciones Clínicas y Legales

- **Herramienta de Soporte (No Diagnóstico Definitivo):** El sistema y su pipeline de IA están diseñados estrictamente como una herramienta de soporte informático bajo el esquema HITL. No sustituye el criterio humano, no cuenta con certificaciones como dispositivo médico por entidades regulatorias (como COFEPRIS o FDA), y la responsabilidad legal del diagnóstico final recae enteramente en el médico especialista.
- **Restricciones en la Emisión de Recetas (NOM-024-SSA3-2010):** El sistema limitará la creación de prescripciones a un formato estrictamente estructurado. No se permitirá la emisión de recetas con texto libre. Para cumplir con la ley, el médico estará obligado a utilizar catálogos oficiales (como el Cuadro Básico de Medicamentos) y a firmar la receta mediante una firma electrónica simple, requiriendo una segunda contraseña alfanumérica exclusiva para autorizar el documento.
- **Alcance Patológico de la IA:** El clasificador no está entrenado ni es capaz de detectar anomalías fuera de las cuatro clases contempladas (Infarto de Miocardio, Latidos Anormales, Historial de Infarto y Normal).

### 2. Limitaciones Tecnológicas y de Datos

- **Formatos de Entrada:** El pipeline procesará exclusivamente imágenes bidimensionales (fotografías JPG/PNG) de electrocardiogramas impresos en papel. Queda fuera del alcance el procesamiento de señales biomédicas crudas o formatos nativos de electrocardiógrafos digitales (XML, HL7, DICOM).
- **Calidad de Imagen:** La precisión del prediagnóstico estará condicionada a la calidad de la fotografía; imágenes con desenfoque extremo, mala iluminación o recortes de las derivaciones pueden generar resultados inexactos.
- **Layout del ECG:** El pipeline está optimizado para el layout estándar de 12 derivaciones organizadas en 3 filas × 4 columnas, más una fila opcional de ritmo. Layouts alternativos (6×2, 4×3) requerirán adaptaciones futuras.
- **Interoperabilidad Externa:** El sistema operará de forma aislada con su propia base de datos. En esta fase no se desarrollarán conexiones (mediante protocolos HL7 o FHIR) hacia Sistemas de Información Hospitalaria (HIS) o Expedientes Clínicos Electrónicos (ECE) de terceros.

### 3. Limitaciones Funcionales de las Interfaces

- **Plataformas Soportadas:** La aplicación móvil del paciente se limitará al ecosistema Android (Kotlin), sin contemplar una versión para iOS (Swift/Objective-C) en este alcance. De igual forma, el módulo para médicos será exclusivamente web, sin contar con una aplicación móvil nativa.
- **Seguimiento Activo de Medicación:** Aunque el paciente recibirá sus recetas digitales, la app funcionará únicamente como un visor informativo. No incluirá un sistema activo de rastreo de adherencia, tales como notificaciones push programadas, alarmas o confirmación de la toma de píldoras en tiempo real.

### 4. Mejoras Futuras (Trabajo a Futuro)

Las restricciones anteriores definen el alcance de esta fase, pero también trazan una hoja de ruta clara de evolución. Las siguientes mejoras se consideran viables para versiones posteriores del sistema:

- **Soporte multiplataforma:** desarrollar la versión **iOS** de la app del paciente y una app móvil nativa para el médico.
- **Ampliación del alcance clínico:** entrenar el modelo para detectar arritmias específicas (fibrilación auricular, bloqueos AV, bradicardia/taquicardia) más allá de las cuatro clases actuales, y soportar **layouts alternativos** de ECG (6×2, 4×3) y otras velocidades/escalas de papel.
- **Interoperabilidad hospitalaria:** integrar protocolos **HL7 / FHIR** y soporte de formatos **DICOM** para conectarse con Sistemas de Información Hospitalaria (HIS) y Expedientes Clínicos Electrónicos (ECE) de terceros.
- **Certificación regulatoria:** iniciar el proceso de validación clínica formal y la certificación como dispositivo médico (COFEPRIS) para otorgar valor diagnóstico legal.
- **Seguimiento activo de adherencia:** incorporar notificaciones push, recordatorios de medicación y confirmación de toma para mejorar la adherencia del paciente.
- **Modelos avanzados:** evaluar arquitecturas tipo Vision Transformer o ensambles más potentes conforme crezca el volumen de datos, manteniendo la interpretabilidad.
- **Integración con wearables:** ampliar la captura más allá de la fotografía hacia señales de holters y dispositivos vestibles.
- **Modo offline** en la app móvil para zonas con conectividad limitada.

---

## Objetivos

### Objetivo General

Desarrollar e implementar un sistema de software integral con arquitectura cliente-servidor para el soporte clínico cardiológico, integrando un pipeline híbrido por capas combinado con un clasificador supervisado eficiente (XGBoost reforzado opcionalmente con una red convolucional 1D ligera) bajo el paradigma Human-in-the-Loop. El sistema procesará y clasificará fotografías de electrocardiogramas (ECG) en cuatro categorías clínicas predefinidas, con la finalidad de optimizar los tiempos de triaje del médico especialista y centralizar el seguimiento digital del tratamiento del paciente, incluyendo la emisión y recepción de recetas médicas electrónicas en estricto apego a la normatividad NOM-024-SSA3-2010, garantizando la accesibilidad, seguridad confidencial y escalabilidad en la nube.

### Objetivos Específicos

Para alcanzar el objetivo general del proyecto, se establecen las siguientes metas técnicas e iterativas:

1. **Diseñar y entrenar el pipeline de Inteligencia Artificial:** Desarrollar el núcleo predictivo en Python implementando un pipeline por capas para la detección del cuadriculado, las 12 derivaciones y el pulso de calibración, junto con un clasificador supervisado (XGBoost reforzado opcionalmente con una red convolucional 1D ligera), utilizando el conjunto de datos clínico *ECG Images Dataset of Cardiac Patients*. Este pipeline deberá lograr clasificar las imágenes fotográficas de electrocardiogramas en cuatro categorías exclusivas: Infarto de Miocardio, Latidos Anormales, Historial de Infarto y Normal.
2. **Construir el backend centralizado:** Implementar una API RESTful y estructurar la base de datos relacional utilizando el framework Laravel, para gestionar de forma segura los perfiles de los usuarios, el almacenamiento de las imágenes médicas y la orquestación de los datos para las recetas electrónicas.
3. **Desarrollar la aplicación móvil nativa para pacientes:** Programar la interfaz cliente en lenguaje Kotlin para el ecosistema Android, habilitando módulos para que el paciente gestione su perfil, capture y suba fotografías de sus estudios de ECG, e incorporando un visualizador específico para la recepción y consulta detallada de sus recetas médicas digitales, esquemas de medicación, dietas y recomendaciones.
4. **Desarrollar la plataforma web para especialistas y el motor de prescripción:** Implementar una aplicación web responsiva (Single Page Application) utilizando React, que proporcione al cardiólogo un panel de control clínico para visualizar su lista de pacientes y revisar el historial de estudios. Este objetivo incluye desarrollar un módulo de prescripción que obligue al uso de una firma electrónica simple y a la selección de fármacos mediante catálogos oficiales (como el Cuadro Básico de Medicamentos), cumpliendo con los requisitos legales de la NOM-024-SSA3-2010.
5. **Implementar el flujo de validación diagnóstica (HITL):** Orquestar la comunicación entre el microservicio de IA y la plataforma web, permitiendo que la interfaz del médico despliegue el análisis preliminar de la imagen de forma interpretable (incluyendo el resaltado visual de regiones anómalas) y proporcione los controles necesarios para que el especialista autorice, deniegue o corrija la predicción.
6. **Desplegar la infraestructura y asegurar la transmisión de datos:** Configurar y alojar todos los componentes de la arquitectura distribuida (base de datos, servidor backend, microservicio de IA e interfaces) en los servicios en la nube de Microsoft Azure. Además, implementar algoritmos de cifrado simétrico con longitudes de llave de al menos 128 bits para garantizar la confidencialidad en el intercambio de información personal y las recetas transmitidas entre la plataforma y el dispositivo móvil.

---

## Requerimientos del Sistema

### 1. Requerimientos Funcionales (RF)

Los requerimientos funcionales detallan las acciones específicas que el sistema, a través de sus diferentes interfaces y módulos, debe permitir a los usuarios.

#### Módulo de Aplicación Móvil (Pacientes — Kotlin)

- **RF-M01 (Autenticación):** El sistema debe permitir al paciente registrarse, iniciar y cerrar sesión de manera segura.
- **RF-M02 (Gestión de Perfil):** El sistema debe permitir al paciente visualizar y editar su información personal básica.
- **RF-M03 (Carga de Estudios):** El sistema debe proveer una interfaz para que el paciente capture o suba desde su galería fotografías en formato de imagen (JPG/PNG) de sus electrocardiogramas (ECG).
- **RF-M04 (Visualización de Tratamiento):** El sistema debe mostrar al paciente, en modo de solo lectura, las dietas y recomendaciones generales asignadas por su médico.
- **RF-M05 (Recepción y Visualización de Recetas Electrónicas):** El sistema debe permitir al paciente recibir y visualizar sus recetas médicas digitales enviadas por el especialista, mostrando detalladamente el nombre del fármaco, la dosis exacta, la frecuencia, la vía de administración y las fechas de inicio y fin del tratamiento.

#### Módulo de Plataforma Web (Médicos — React)

- **RF-W01 (Autenticación Médica):** El sistema debe permitir al especialista iniciar sesión en un panel administrativo seguro.
- **RF-W02 (Gestión de Pacientes):** El sistema debe mostrar un listado de los pacientes asignados al médico, permitiéndole acceder al expediente clínico de cada uno.
- **RF-W03 (Visualización de Estudios e IA):** Al abrir un estudio, el sistema debe desplegar la fotografía original del ECG con resaltado visual de regiones anómalas detectadas por el modelo y, de forma contigua, mostrar el resultado preliminar (clase predicha, confianza por clase y feature importance).
- **RF-W04 (Validación HITL):** El sistema debe proporcionar al médico los controles necesarios para autorizar, denegar o corregir la clasificación emitida por el modelo predictivo, registrando quién y cuándo validó el estudio.
- **RF-W05 (Emisión de Recetas Electrónicas — NOM-024-SSA3-2010):** El sistema debe permitir al médico generar y emitir prescripciones digitales. Para ello, el sistema obligará a seleccionar los fármacos desde catálogos oficiales (como el Cuadro Básico de Medicamentos), validará el llenado estructurado de las dosis y vías de administración, y exigirá una firma electrónica simple mediante una segunda contraseña exclusiva para autorizar el documento.

#### Módulo de Backend e Inteligencia Artificial (Laravel y Python)

- **RF-B01 (Clasificación Multiclase):** El microservicio de IA, basado en el pipeline por capas + XGBoost (con CNN 1D opcional en ensamble), debe procesar la imagen del ECG y devolver una de cuatro clasificaciones posibles: Infarto de Miocardio, Latidos Anormales, Historial de MI o Normal, junto con un score de confianza por clase.
- **RF-B02 (Localización de Anomalías):** El microservicio debe retornar las regiones anómalas detectadas por derivación, mapeadas a coordenadas pixel sobre la imagen original, para que la plataforma web las resalte al médico.
- **RF-B03 (API RESTful):** El backend Laravel debe procesar todas las peticiones a través de endpoints seguros que comuniquen las interfaces cliente (móvil y web) con la base de datos y el microservicio de IA.

### 2. Requerimientos No Funcionales (RNF)

Los requerimientos no funcionales establecen los atributos de calidad, rendimiento, seguridad y las restricciones tecnológicas del ecosistema.

- **RNF-01 (Stack Tecnológico):** El sistema debe ser construido bajo la arquitectura definida: Kotlin para el cliente móvil Android, React para el cliente web SPA, Laravel (PHP) para el servidor API, y Python (FastAPI + ONNX Runtime) para el microservicio de Inteligencia Artificial basado en el pipeline por capas y un clasificador supervisado (XGBoost / CNN 1D ligera).
- **RNF-02 (Seguridad, Cifrado y Firma Electrónica):** Toda comunicación entre los clientes y el servidor debe realizarse sobre protocolos seguros (HTTPS). Para la protección de datos personales y la transmisión de las recetas electrónicas, el sistema debe incorporar algoritmos de cifrado simétrico con longitudes de llave de al menos 128 bits. La autenticación médica debe contemplar una estructura de doble contraseña (identificación y firma electrónica) conformada por caracteres alfanuméricos en cumplimiento con la NOM-024-SSA3-2010.
- **RNF-03 (Privacidad de Datos — RBAC):** El sistema debe implementar un Control de Acceso Basado en Roles (RBAC). Un paciente solo tendrá permisos para ver su propia información, mientras que el médico solo podrá acceder a los expedientes de los pacientes vinculados a su perfil.
- **RNF-04 (Infraestructura y Despliegue):** Todos los componentes del software, incluyendo la base de datos relacional, el servidor backend y el microservicio de IA, deben estar desplegados en los servicios en la nube de Microsoft Azure (Azure App Service, Azure Container Apps, PostgreSQL Flexible Server, Azure Blob Storage, Azure Key Vault).
- **RNF-05 (Disponibilidad y Rendimiento):** El servicio web y la API deben estar diseñados para mantener una alta disponibilidad. El tiempo de respuesta de la inferencia del pipeline de IA (desde que recibe la imagen hasta que devuelve la clasificación) no debe exceder un umbral razonable que interrumpa el flujo de trabajo del usuario, idealmente menor a 5 segundos en CPU.

---

## Entregables del Proyecto

### 1. Entregables de Software (Código Fuente y Aplicaciones)

- **Aplicación Móvil para Pacientes (APK):** Archivo instalable y código fuente nativo desarrollado en Kotlin para el sistema operativo Android. Incluye las interfaces de usuario para la captura fotográfica de electrocardiogramas y un módulo visor específico para la consulta detallada de tratamientos y la recepción de recetas médicas electrónicas.
- **Aplicación Web para Médicos (SPA):** Código fuente desarrollado en React y los archivos compilados listos para producción. Conforma el panel de control (Dashboard) clínico, el flujo de validación de diagnósticos (Human-in-the-Loop), el visualizador de regiones anómalas resaltadas sobre la imagen original, y el motor de prescripción que permite la emisión de recetas electrónicas en estricto apego a la NOM-024-SSA3-2010, obligando al uso de catálogos oficiales y a la firma electrónica simple.
- **Servidor Backend y API (Código Fuente):** Repositorio de código desarrollado en el framework Laravel (PHP) que contiene la lógica de negocio, las migraciones de la base de datos, la integración de algoritmos de cifrado simétrico de al menos 128 bits y los endpoints de la API RESTful.
- **Microservicio de Inteligencia Artificial (Código y Modelo):**
  - Código fuente del pipeline por capas en Python (módulos: `ecg_layered_analyzer.py`, `ecg_physical.py`, `ecg_inference.py`, `process_single_ecg.py`, `build_ecg_dataset.py`).
  - Microservicio FastAPI con endpoint `/predict` y dockerfile para despliegue en Azure Container Apps.
  - Modelo entrenado en formato ONNX para inferencia rápida en CPU.
  - Archivo `baseline.json` con la media y desviación estándar por (derivación, muestra) de la clase Normal, usado por el localizador de anomalías.
  - Notebooks de Jupyter para EDA, entrenamiento y evaluación del modelo (parte de la documentación académica).

### 2. Entregables de Infraestructura y Datos

- **Esquema de Base de Datos Relacional:** Scripts de migración y definición de la base de datos PostgreSQL alojada en Azure, incluyendo las tablas de usuarios, roles, expedientes médicos, registro de estudios, predicciones de IA y la estructura adaptada para soportar las prescripciones digitales y el Cuadro Básico de Medicamentos oficial.
- **Entorno de Producción en la Nube (Azure):** Configuración de los servicios desplegados en Microsoft Azure (App Service, Container Apps, PostgreSQL Flexible Server, Blob Storage, Key Vault, Container Registry) que mantienen el ecosistema operativo de forma segura y en alta disponibilidad.
- **Pipeline de CI/CD:** Workflow de GitHub Actions o Azure DevOps para el build, test y despliegue automatizado del microservicio de IA y los demás componentes.

### 3. Entregables de Documentación Técnica y Académica

- **Documento Recepcional (Memoria de Proyecto):** Documento académico formal que detalla el planteamiento del problema, la justificación, la metodología de desarrollo, los resultados obtenidos del pipeline y del clasificador, y el rigor legal de las recetas electrónicas.
- **Arquitectura del Sistema:** Diagramas técnicos, incluyendo el Diagrama de Arquitectura de Software, Diagrama Entidad-Relación (ERD) de la base de datos, los Diagramas de Casos de Uso y los Diagramas de Secuencia para los flujos críticos.
- **Manual de Usuario:** Guía visual y operativa dirigida a los pacientes (para el uso de la aplicación móvil y la lectura de sus recetas) y a los médicos especialistas (para la navegación, toma de decisiones con la IA y emisión formal de prescripciones en la plataforma web).
- **Documentación de la API (API Reference):** Documentación técnica (Swagger/OpenAPI) que describe los endpoints, los métodos HTTP, los parámetros requeridos y las estructuras de respuesta (JSON) para la comunicación del sistema.

---

## Supuestos, Limitaciones y Riesgos

### Supuestos

Se asumen las siguientes condiciones para el desarrollo y despliegue del proyecto:

1. **Disponibilidad del dataset:** Se asume que el conjunto de datos *ECG Images Dataset of Cardiac Patients* (Khan & Hussain, 2021) seguirá disponible públicamente en Mendeley Data durante toda la fase de desarrollo y entrenamiento del modelo.
2. **Calidad mínima de imagen del usuario:** Se asume que las fotografías subidas por los pacientes desde dispositivos Android tendrán al menos resolución VGA (640×480), nivel de iluminación adecuado y enfoque suficiente para que el pipeline pueda detectar el cuadriculado y las derivaciones.
3. **Acceso a internet del usuario:** Se asume que tanto pacientes como médicos disponen de conexión a internet estable para utilizar la plataforma. La aplicación móvil no contempla modo offline.
4. **Estandarización del ECG:** Se asume que los ECG procesados cumplen con el estándar internacional de 25 mm/s y 10 mm/mV con pulso de calibración estándar (10 mm × 5 mm). Velocidades o escalas alternativas (50 mm/s, 5 mm/mV) requerirán adaptación futura.
5. **Disponibilidad de servicios en la nube:** Se asume que los servicios de Microsoft Azure utilizados (App Service, Container Apps, PostgreSQL Flexible Server, Blob Storage, Key Vault) permanecerán disponibles bajo el SLA de 99.9% comprometido por Azure.
6. **Validación clínica externa:** Se asume que el equipo no realizará validación clínica formal con pacientes reales en esta fase, sino únicamente sobre el dataset existente. La validación clínica sería un paso posterior fuera del alcance.
7. **Licenciamiento de software:** Se asume que las dependencias de software utilizadas (PyTorch, XGBoost, neurokit2, FastAPI, Laravel, React, Kotlin SDK) mantendrán sus licencias permisivas (MIT, BSD, Apache) durante el proyecto.
8. **Disponibilidad del Cuadro Básico de Medicamentos:** Se asume que el catálogo oficial publicado por el Consejo de Salubridad General estará disponible en formato digital procesable durante el desarrollo.

### Limitaciones

Las limitaciones principales del proyecto son las descritas en la sección de "Límites y Restricciones (Fuera de Alcance)" del documento. Se sintetizan las más relevantes:

1. **Pipeline optimizado para layout 3×4:** La arquitectura del pipeline está calibrada para el layout estándar de 12 derivaciones organizadas en 3 filas × 4 columnas. Layouts alternativos (6×2, 4×3) o ECGs de derivaciones precordiales únicamente requerirán adaptaciones futuras.
2. **Solo 4 clases de diagnóstico:** El clasificador no detecta arritmias específicas (fibrilación auricular, bloqueos AV, bradicardia/taquicardia sinusal, etc.) más allá de las cuatro categorías generales del dataset utilizado.
3. **Sin certificación regulatoria:** El sistema no cuenta con certificación COFEPRIS, FDA o CE Mark, por lo que es estrictamente una herramienta de soporte académico/educativo bajo HITL, sin valor diagnóstico legal autónomo.
4. **Limitado a Android e interfaz web:** No hay soporte nativo para iOS ni aplicación móvil para médicos.
5. **Procesamiento síncrono:** El tiempo de inferencia (~2-5 s por imagen) hace que el sistema sea adecuado para triaje asíncrono pero no para uso en tiempo real continuo (monitoreo).

### Riesgos

A continuación se identifican los principales riesgos del proyecto y su estrategia de mitigación:

| ID | Riesgo | Probabilidad | Impacto | Estrategia de Mitigación |
|---|---|---|---|---|
| R-01 | Calidad del dataset insuficiente o sesgada | Media | Alto | Augmentar el dataset con técnicas de data augmentation (variación de brillo, rotación leve, ruido); validar distribución de clases; descartar imágenes con extracción fallida vía CSV de auditoría. |
| R-02 | Modelo con accuracy insuficiente (< 80%) | Media | Alto | Iniciar con XGBoost (baseline rápido); escalar a 1D CNN ensemble si se requiere; usar SHAP para identificar features problemáticas y refinar el feature engineering. |
| R-03 | Costo de Azure superior al presupuesto | Baja | Medio | Usar Azure Container Apps con scale-to-zero; monitorear gastos diarios con Azure Cost Management; tener plan de migración a VM single-tier si se requiere reducción agresiva. |
| R-04 | Cambio en la NOM-024-SSA3-2010 durante el desarrollo | Baja | Alto | Modularizar el motor de prescripción para que cambios normativos requieran ajustes localizados; consultar publicaciones del DOF mensualmente. |
| R-05 | Incompatibilidad de imágenes reales (fondo blanco, fotos sucias) con el pipeline | Alta | Medio | Implementar capas de preprocesamiento N1 (detección de papel), N2 (corrección de inclinación), N3 (limpieza); validar con imágenes reales del equipo médico colaborador. |
| R-06 | Vulnerabilidad de seguridad en APIs (data breach) | Baja | Crítico | Implementar JWT con expiración corta, rate limiting, auditoría de accesos; revisión de seguridad antes del despliegue (OWASP Top 10). |
| R-07 | Pérdida de un miembro del equipo | Baja | Alto | Documentación exhaustiva del código, pair programming en componentes críticos, repositorios accesibles a todo el equipo, plan de redundancia de roles. |
| R-08 | Demora en la entrega de notebooks de entrenamiento | Media | Medio | Sprints de 2 semanas con entregables claros; definición de MVP del modelo en sprint 1; iteración incremental. |
| R-09 | Resistencia del médico a usar la herramienta | Media | Alto | Diseño UX centrado en el médico; demostraciones tempranas con cardiólogos del equipo de asesoría; énfasis en HITL para preservar autoridad clínica. |
| R-10 | Dependencia de servicios externos (Mendeley, Azure, GitHub) | Baja | Medio | Mantener copias locales del dataset y respaldos en S3/Drive; documentar procedimientos de migración entre proveedores cloud. |

---

## Enfoque

### Metodología

El proyecto adoptará una metodología ágil basada en **Scrum** adaptada al equipo de tres integrantes y al contexto académico:

- **Sprints de 2 semanas:** Cada sprint inicia con planificación, define entregables verificables y termina con review + retrospectiva.
- **Daily standups asincrónicos:** Reportes diarios breves (Discord/WhatsApp) sobre avances, bloqueadores y planes del día. Daily presencial sincrónico una vez por semana.
- **Iteración incremental:** El pipeline se construye en versiones progresivas (v1 funcional con XGBoost básico → v2 con neurokit2 features → v3 con ensemble CNN), permitiendo validación temprana y ajustes rápidos.
- **Definition of Done (DoD):** Cada feature debe contar con (i) código en repositorio, (ii) pruebas básicas, (iii) documentación inline, (iv) revisión por al menos un compañero del equipo, y (v) integración exitosa con la rama principal.
- **Backlog gestionado en GitHub Projects:** Tableros con columnas Backlog → To Do → In Progress → Review → Done.

### Mejores Prácticas

El equipo se compromete a seguir las siguientes mejores prácticas durante todo el ciclo de desarrollo:

1. **Control de versiones con Git y GitFlow:** Branching estricto con `main` (producción), `develop` (integración), `feature/*` (nuevas funcionalidades) y `hotfix/*` (correcciones urgentes). Pull Requests obligatorios para fusiones a `develop` y `main`.
2. **Code Review:** Toda fusión a `develop` o `main` requiere al menos un Pull Request aprobado por otro miembro del equipo.
3. **Convenciones de código:**
   - Python: PEP 8, docstrings estilo Google, formateo con `black`, linting con `ruff`.
   - PHP/Laravel: PSR-12, formateo con `pint`, comentarios en métodos públicos.
   - JavaScript/React: ESLint con configuración estándar, formateo con Prettier.
   - Kotlin: ktlint, convenciones oficiales de JetBrains.
4. **Testing:**
   - Pipeline de IA: pruebas unitarias con `pytest` para cada capa del pipeline.
   - Backend: pruebas de integración con PHPUnit para cada endpoint.
   - Frontend: pruebas de componentes con Jest + React Testing Library.
   - Mobile: pruebas instrumentadas con JUnit + Espresso.
5. **Seguridad desde el diseño (Security by Design):**
   - Nunca commit de credenciales (uso de Azure Key Vault y archivos `.env` excluidos por `.gitignore`).
   - Validación estricta de inputs en todos los endpoints (Laravel Form Requests, Pydantic en FastAPI).
   - Cifrado en tránsito (HTTPS obligatorio) y en reposo (Azure Storage Encryption).
   - Autenticación JWT con expiración corta y refresh tokens rotatorios.
6. **Documentación viva:**
   - README.md actualizado en cada repositorio.
   - Documentación de la API mediante Swagger/OpenAPI auto-generada.
   - Diagramas en Draw.io o PlantUML versionados junto al código.
7. **Continuous Integration / Continuous Deployment (CI/CD):**
   - GitHub Actions ejecuta linter + tests en cada Pull Request.
   - Despliegue automático a entorno de staging al fusionar a `develop`.
   - Despliegue manual aprobado a producción al fusionar a `main`.

### Arquitectura

El proyecto adopta una arquitectura **distribuida por microservicios** con separación clara de responsabilidades:

```
┌─────────────────┐       ┌─────────────────┐
│  App Móvil      │       │  Web SPA        │
│  (Android)      │       │  (React)        │
│  Kotlin         │       │                 │
└────────┬────────┘       └────────┬────────┘
         │ HTTPS                   │ HTTPS
         │                         │
         └────────┬────────────────┘
                  ▼
         ┌────────────────────┐
         │  API REST (Laravel)│
         │  Azure App Service │
         │  Auth JWT, RBAC    │
         └─────┬───────┬──────┘
               │       │
        ┌──────┘       └─────────┐
        ▼                        ▼
┌─────────────────┐    ┌────────────────────┐
│ PostgreSQL      │    │ Microservicio IA   │
│ Flexible Server │    │ Python + FastAPI   │
│ (Azure)         │    │ Container Apps     │
└─────────────────┘    └────────┬───────────┘
                                │
                                ▼
                       ┌────────────────────┐
                       │  Azure Blob Storage│
                       │  (imágenes ECG)    │
                       └────────────────────┘
```

**Principios arquitectónicos adoptados:**

1. **Separation of Concerns:** Cada componente tiene una responsabilidad única y bien definida. El microservicio de IA solo procesa imágenes y devuelve predicciones; Laravel orquesta la lógica de negocio; los frontends solo manejan presentación e interacción.
2. **Stateless API:** Todos los endpoints REST son stateless; el estado se mantiene en la base de datos. Esto permite el escalado horizontal del microservicio de IA y de Laravel.
3. **Microservicio independiente para IA:** El módulo de IA está aislado en un container separado, permitiendo actualizar el modelo sin afectar al resto del sistema y escalar independientemente según la carga de inferencia.
4. **Cloud-Native:** Aprovechamiento de servicios gestionados de Azure (PaaS) en lugar de infraestructura autogestionada, reduciendo costos operativos y aumentando confiabilidad.
5. **Defensa en profundidad:** Múltiples capas de seguridad (HTTPS, JWT, RBAC, encryption at rest, WAF, secrets management).
6. **Observabilidad:** Logging centralizado con Application Insights, métricas de latencia, tasa de error y uso de recursos para detectar problemas proactivamente.
7. **API Contract First:** Definición de contratos OpenAPI/Swagger antes de la implementación, permitiendo desarrollo paralelo de frontend y backend.

---

## Organización del Proyecto

### Roles y Responsabilidades

El equipo de desarrollo está conformado por tres integrantes, con asignación clara de responsabilidades para garantizar paralelismo y especialización:

| Integrante | Rol Principal | Responsabilidades |
|---|---|---|
| **Diego Alejandro Elizalde Ortiz** | Project Manager + Módulo de IA | Coordinación general del proyecto, gestión del backlog y sprints. Diseño, implementación y entrenamiento del pipeline por capas en Python (`ecg_layered_analyzer.py`, `ecg_physical.py`, `ecg_inference.py`). Entrenamiento del clasificador (XGBoost / CNN 1D), exportación a ONNX, generación del baseline.json para anomalías. Documentación técnica del módulo de IA. Comunicación con asesores. |
| **Diego Baca Bravo** | Backend + Seguridad | Diseño e implementación de la API REST en Laravel, modelado y migraciones de la base de datos PostgreSQL, integración con el microservicio de IA. Implementación de autenticación JWT, RBAC, cifrado de datos en tránsito y reposo. Configuración de Azure Key Vault para secretos. Despliegue de Laravel en Azure App Service. Cumplimiento de NOM-024-SSA3-2010 a nivel backend (firma electrónica simple, validaciones de catálogos oficiales). |
| **Roman Armando Cruz Melendrez** | Frontend (Web + Mobile) | Diseño e implementación de la aplicación móvil Android en Kotlin (captura de fotos, visualización de recetas, autenticación). Diseño e implementación de la plataforma web en React (dashboard, visualización de estudios con anomalías resaltadas, motor de prescripción con UI). Coordinación visual con los diseños UX/UI proporcionados. Integración con la API REST del backend. |

**Responsabilidades compartidas:**

- Code review de Pull Requests cruzados (cada miembro revisa código de los otros dos al menos una vez por sprint).
- Documentación de la API en Swagger/OpenAPI (Diego Baca define endpoints, los otros miembros consumen y retroalimentan).
- Pruebas de integración end-to-end (todos participan en la validación del flujo completo).
- Presentaciones académicas y entregables documentales.

### Plan de Comunicación

La comunicación efectiva es crítica para un proyecto distribuido y multidisciplinario. Se establecen los siguientes canales y rituales:

#### Canales de Comunicación

| Canal | Propósito | Frecuencia |
|---|---|---|
| **Discord (servidor del equipo)** | Comunicación diaria asincrónica, hilos por componente (#ai, #backend, #frontend, #docs) | Continua |
| **WhatsApp (grupo del equipo)** | Notificaciones urgentes y coordinación rápida | Bajo demanda |
| **Reunión semanal sincrónica (Google Meet)** | Sprint planning, demos, retrospectivas | Lunes 18:00 hrs |
| **Reunión con asesores** | Avances, retroalimentación académica | Quincenal |
| **GitHub Issues + Discussions** | Bug tracking, discusiones técnicas asíncronas | Continua |
| **Email institucional** | Comunicación formal con asesores y formalización de entregables | Cuando aplique |

#### Rituales de Comunicación

1. **Daily Standup Asíncrono (Discord):** Cada miembro postea diariamente en el canal #standup respondiendo: ¿qué hice ayer? ¿qué haré hoy? ¿qué me bloquea?
2. **Weekly Sync (presencial o videollamada):** Lunes 18:00 hrs. Agenda fija: revisión de avances de la semana, planificación de la siguiente, identificación de riesgos.
3. **Sprint Review:** Cada 2 semanas se realiza una demo de los entregables del sprint, con grabación para los asesores.
4. **Sprint Retrospective:** Después del sprint review, identificación de qué funcionó, qué no, y acciones de mejora para el siguiente sprint.
5. **Code Review Inmediato:** Pull Requests deben revisarse en menos de 24 horas hábiles.
6. **Reuniones con asesores:** Quincenales (cada dos semanas), con presentación formal de avances y minutas con acuerdos.

#### Matriz de Escalamiento

| Tipo de Issue | Primer Respondedor | Escalamiento |
|---|---|---|
| Bug crítico en producción | Owner del componente | Project Manager → Asesor técnico |
| Decisión técnica no consensuada | Equipo en Weekly Sync | Asesor técnico |
| Cambio de alcance | Project Manager | Asesores académicos |
| Bloqueador externo (Azure, dataset, etc.) | Owner del componente | Project Manager |

### Control de Cambios

Los cambios sobre el alcance, arquitectura o entregables del proyecto se gestionan mediante un proceso formal para preservar la trazabilidad y evitar el scope creep:

#### Proceso de Solicitud de Cambio

1. **Identificación:** Cualquier miembro del equipo o asesor puede proponer un cambio mediante una *Issue* etiquetada como `change-request` en GitHub.
2. **Evaluación:** El Project Manager evalúa el impacto del cambio en las dimensiones:
   - Alcance funcional
   - Tiempo (cronograma de sprints)
   - Costo (Azure, licenciamiento)
   - Riesgo (técnico, normativo, de seguridad)
3. **Decisión:** En la siguiente Weekly Sync se discute y vota:
   - **Aceptado:** Se incorpora al backlog con prioridad asignada.
   - **Rechazado:** Se documenta la justificación en la Issue.
   - **Diferido:** Se incorpora al backlog para sprint futuro.
4. **Documentación:** Todo cambio aceptado se refleja en:
   - Backlog actualizado.
   - Documento de Arquitectura (si aplica).
   - Memoria del proyecto (registro de decisiones).
5. **Comunicación:** Cambios mayores (afectan alcance entregable o cronograma) se comunican formalmente a los asesores en la siguiente reunión.

#### Tipos de Cambio y Niveles de Aprobación

| Tipo de Cambio | Ejemplo | Aprobación Requerida |
|---|---|---|
| **Menor** | Refactor de un módulo, ajuste de UI | Owner del componente |
| **Medio** | Nuevo endpoint, cambio en base de datos | Acuerdo del equipo en Weekly Sync |
| **Mayor** | Cambio de tecnología, ampliación de alcance | Asesores académicos |
| **Crítico** | Cambio que afecta entregables finales o cronograma | Asesores académicos + comité de titulación |

#### Versionado y Trazabilidad

- **Versionado semántico:** Cada componente del software sigue SemVer (`MAJOR.MINOR.PATCH`).
- **Tags en Git:** Cada release se taggea (`v1.0.0`, `v1.1.0`, etc.) con notas de cambios (CHANGELOG.md).
- **Registro de Decisiones de Arquitectura (ADR):** Decisiones técnicas significativas se documentan en formato ADR (Architecture Decision Record) en el repositorio principal.
- **Registro de Cambios Normativos:** Si la NOM-024-SSA3-2010 es actualizada durante el proyecto, se registra el cambio y su impacto en un documento dedicado.

---

## Referencias

### Normatividad y Legislación

- Secretaría de Salud. (2010). *Norma Oficial Mexicana NOM-024-SSA3-2010, Que establece los objetivos funcionales y funcionalidades que deberán observar los productos de Sistemas de Expediente Clínico Electrónico para garantizar la interoperabilidad, procesamiento, interpretación, confidencialidad, seguridad y uso de estándares y catálogos de la información de los registros electrónicos en salud.* Diario Oficial de la Federación.
- Secretaría de Salud. *Ley General de Salud.*
- Consejo de Salubridad General. *Cuadro Básico de Medicamentos.*
- Secretaría de Economía. *Ley Federal sobre Metrología y Normalización.*

### Inteligencia Artificial y Conjuntos de Datos

- Khan, A. H., & Hussain, M. (2021). *ECG Images dataset of Cardiac Patients.* Mendeley Data, V2. doi: 10.17632/gwbz3fsgp8.2
- Chen, T., & Guestrin, C. (2016). *XGBoost: A Scalable Tree Boosting System.* Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining.
- Makowski, D., Pham, T., Lau, Z. J., Brammer, J. C., Lespinasse, F., Pham, H., Schölzel, C., & Chen, S. H. A. (2021). *NeuroKit2: A Python toolbox for neurophysiological signal processing.* Behavior Research Methods, 53, 1689–1696.
- Pan, J., & Tompkins, W. J. (1985). *A real-time QRS detection algorithm.* IEEE Transactions on Biomedical Engineering, BME-32(3), 230–236.

### Estado del Arte (Plataformas de Referencia)

- Powerful Medical. (2026). *PMcardio: AI that reads ECGs in seconds.* Recuperado de la plataforma oficial de Powerful Medical.
- Idoven. (2026). *Willem TM: Plataforma de IA potente y escalable para cardiología.* Recuperado de la plataforma oficial de Idoven.

### Estándares Tecnológicos y Médicos

- Health Level Seven International. *Health Level 7 (HL7) V3.0.*
- Organización Mundial de la Salud (OMS). *Clasificación Estadística Internacional de Enfermedades y Problemas Relacionados con la Salud, Décima Revisión (CIE-10).*
- Regenstrief Institute. *Logical Observation Identifiers Names and Codes (LOINC).*
- National Electrical Manufacturers Association (NEMA). *Digital Imaging and Communications in Medicine (DICOM).*
- Microsoft. *Azure Well-Architected Framework.* Documentación oficial de Microsoft.
- ISO/IEC 27001:2022. *Information security management systems — Requirements.*

### Herramientas de Desarrollo

- ONNX Runtime — Inferencia de modelos cross-platform optimizada.
- FastAPI — Framework web moderno y de alto rendimiento para Python.
- Laravel 11 — Framework PHP para desarrollo de APIs RESTful.
- React 18 — Biblioteca JavaScript para construcción de interfaces de usuario.
- Kotlin — Lenguaje oficial para desarrollo Android.
- Docker — Plataforma de contenedores para empaquetado y despliegue.
- GitHub Actions — Plataforma de CI/CD integrada con GitHub.
