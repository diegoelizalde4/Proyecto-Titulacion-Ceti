---
tipo: capitulo
capitulo: 1
titulo: Introducción
estado: 🟢 revisado
actualizado: 2026-06-22
---

# Capítulo 1 — Introducción

> Presenta el contexto, el problema, la justificación, los objetivos y el alcance del proyecto, y
> cierra con el mapa de la memoria. Fuente base: secciones *Introducción*, *Problemática*,
> *Objetivos* y *Alcance* del [documento maestro](../../docs/CardioDetect_Proyecto.md), aquí
> desarrolladas como relato de desarrollo de software.

## 1.1 Contexto y antecedentes

Las enfermedades cardiovasculares (ECV) representan, de acuerdo con la Organización Mundial de la
Salud, la principal causa de muerte a nivel mundial, y en México mantienen de forma sostenida los
primeros lugares de mortalidad según las estadísticas de la Secretaría de Salud y el INEGI. En este
panorama, el **electrocardiograma (ECG)** se conserva como el estudio de primera línea para la
detección de anomalías cardíacas —entre ellas el infarto agudo de miocardio y diversas
arritmias—, gracias a que su obtención es rápida, no invasiva y de bajo costo. El ECG registra la
actividad eléctrica del corazón en doce derivaciones estándar impresas sobre papel milimetrado
calibrado (típicamente a 25 mm/s y 10 mm/mV), formato que el [[ecg|electrocardiograma]] ha mantenido
prácticamente sin cambios durante décadas y que sigue siendo el lenguaje común de la cardiología.

No obstante, mientras la **toma** del ECG es sencilla, su **interpretación** exige un alto grado de
especialización. En la práctica clínica cotidiana de México y América Latina, la disponibilidad
inmediata de cardiólogos es limitada y los sistemas de salud —públicos y privados— operan con
frecuencia en condiciones de saturación. El resultado es una brecha entre la velocidad con que se
generan los estudios y la velocidad con que pueden ser leídos por un experto.

En paralelo, la última década ha consolidado a la **inteligencia artificial (IA)** como herramienta
de apoyo al diagnóstico electrocardiográfico, con soluciones comerciales como *PMcardio* (triaje
móvil) e *Idoven/Willem™* (plataforma en la nube). Sin embargo, estas herramientas tienden a los
extremos —o son puramente móviles con interpretabilidad limitada, o dependen de señales digitales
estandarizadas (HL7, DICOM) que dejan fuera a los entornos que aún trabajan con **ECG impresos en
papel**—. Este vacío de accesibilidad y explicabilidad es el punto de partida de la presente memoria.

## 1.2 Planteamiento del problema

El problema que aborda este proyecto puede descomponerse en tres dimensiones complementarias,
identificadas a partir de investigación documental, análisis estadístico y entrevistas con
especialistas clínicos asesores:

1. **El cuello de botella clínico y diagnóstico.** Un paciente al que se le practica un ECG en una
   clínica de primer nivel frecuentemente debe esperar horas, días o semanas a que un cardiólogo
   evalúe el trazado. En afecciones agudas o progresivas, ese retraso eleva el riesgo vital y puede
   ocasionar daño miocárdico irreversible. Los especialistas, además, carecen de plataformas que
   **prioricen** los casos críticos, por lo que deben revisar manualmente decenas de estudios
   rutinarios antes de identificar los trazados urgentes.

2. **La fragmentación en el seguimiento del paciente.** Una vez fuera del consultorio, las
   indicaciones, dietas y recetas suelen entregarse en papel o de forma verbal, lo que propicia
   extravíos, confusiones y baja adherencia al tratamiento. El paciente no dispone de un canal
   digital centralizado y seguro para gestionar sus estudios y consultar sus prescripciones.

3. **La brecha tecnológica y operativa del especialista.** Aunque existen algoritmos capaces de
   analizar señales biomédicas, la mayoría operan de forma aislada y no están empaquetados en
   soluciones de software integrales que conecten al paciente con el médico bajo un esquema de
   trabajo clínicamente validado y normativamente conforme.

De este análisis se deriva la **pregunta de desarrollo** que guía el proyecto: *¿es posible
construir una plataforma de software integral, económicamente viable y conforme a la normativa
mexicana, que —partiendo únicamente de una fotografía de un ECG impreso— ofrezca al médico un
prediagnóstico interpretable y agilice el triaje, sin sustituir su juicio clínico?*

## 1.3 Justificación

La pertinencia del proyecto se sostiene en tres planos:

- **Impacto social y clínico.** Al ofrecer un análisis preliminar que prioriza los casos críticos,
  el sistema busca reducir los tiempos de respuesta diagnóstica y mitigar las secuelas derivadas de
  la demora. Al centralizar recetas y recomendaciones en una aplicación móvil, busca mejorar la
  adherencia al tratamiento y empoderar al paciente en el cuidado de su salud.

- **Aporte técnico.** La contribución central es un **pipeline híbrido por capas** que extrae la
  señal a **unidades físicas** antes de clasificar, en contraste con los enfoques de clasificación
  visual de extremo a extremo. Esta decisión —documentada en [[ADR-001-clasificador-xgboost]]—
  prioriza la interpretabilidad (valores SHAP sobre features clínicas) y la eficiencia (inferencia
  en CPU sin GPU dedicada), alineándose con el paradigma [[hitl|Human-in-the-Loop]] y con un modelo
  de operación en la nube de bajo costo (estimado entre 40 y 85 USD mensuales).

- **Relevancia académica.** Como proyecto de titulación en Ingeniería en Desarrollo de Software, la
  memoria integra de extremo a extremo el ciclo de desarrollo —análisis, diseño de contratos de
  integración, implementación de cuatro componentes heterogéneos, pruebas y despliegue— bajo una
  metodología ágil, demostrando la convergencia entre ingeniería de software y aprendizaje
  supervisado en un dominio de alto impacto y exigencia normativa.

## 1.4 Objetivos

### Objetivo general

Desarrollar e implementar un sistema de software integral con arquitectura cliente-servidor para el
soporte clínico cardiológico, que integre un [[pipeline-por-capas|pipeline híbrido por capas]] con un
clasificador supervisado eficiente ([[xgboost|XGBoost]], reforzado opcionalmente con una CNN 1D
ligera) bajo el paradigma [[hitl|Human-in-the-Loop]]. El sistema procesará y clasificará fotografías
de electrocardiogramas en cuatro categorías clínicas, con el fin de optimizar los tiempos de triaje
del especialista y centralizar el seguimiento digital del paciente —incluyendo la emisión y
recepción de recetas electrónicas conforme a la [[nom-024|NOM-024-SSA3-2010]]—, garantizando
accesibilidad, confidencialidad y escalabilidad en la nube.

### Objetivos específicos

1. **Diseñar y entrenar el pipeline de IA**: implementar en Python la detección del cuadriculado, las
   doce derivaciones y el pulso de calibración, más un clasificador supervisado entrenado sobre el
   *ECG Images Dataset of Cardiac Patients*, capaz de clasificar en cuatro categorías exclusivas
   (Infarto de Miocardio, Latidos Anormales, Historial de Infarto y Normal). → [[06-Desarrollo-IA]]
2. **Construir el backend centralizado**: una API RESTful y una base de datos relacional en Laravel
   para gestionar usuarios, almacenar imágenes médicas y orquestar las recetas. → [[06-Desarrollo-Backend]]
3. **Desarrollar la aplicación móvil nativa para pacientes** en Kotlin (Android): perfil, captura y
   subida de ECG, y visualización de recetas, medicación, dietas y recomendaciones. → [[06-Desarrollo-Web-Movil]]
4. **Desarrollar la plataforma web para especialistas y el motor de prescripción** en React,
   incluyendo el módulo de recetas con firma electrónica simple y catálogos oficiales (NOM-024). → [[06-Desarrollo-Web-Movil]]
5. **Implementar el flujo de validación diagnóstica (HITL)**: orquestar la comunicación IA↔web para
   desplegar el análisis interpretable (con resaltado de anomalías) y los controles de
   autorizar/denegar/corregir. → [[hitl]]
6. **Desplegar la infraestructura y asegurar la transmisión de datos** en Microsoft Azure, con
   cifrado simétrico de al menos 128 bits para el intercambio de información y recetas. → [[08-Despliegue]]

## 1.5 Alcance y delimitaciones

El proyecto contempla el desarrollo de los cuatro componentes descritos y su integración en un flujo
funcional de punta a punta (subir ECG → inferir → validar → recetar), desplegado en la nube. Quedan
**fuera del alcance**, de forma deliberada, los siguientes puntos:

- **Clínicas y legales.** El sistema es una **herramienta de apoyo de uso académico**, no un
  dispositivo médico certificado (COFEPRIS/FDA); el prediagnóstico siempre queda supeditado a la
  validación del médico bajo el esquema HITL.
- **Tecnológicas y de datos.** Solo se procesan imágenes en formato **JPG/PNG** de ECG impresos
  (no se admiten DICOM, HL7 ni XML); el clasificador se restringe a las **cuatro clases** del
  dataset utilizado; la entrega móvil se limita a la plataforma **Android** (no iOS).
- **Funcionales.** El panel del especialista es exclusivamente **web** y la captura del paciente,
  exclusivamente **móvil**.

Estas delimitaciones, junto con los supuestos y riesgos del proyecto, se detallan en el
[[04-Analisis-Requerimientos|capítulo de análisis]] y en el documento maestro.

## 1.6 Estructura del documento

La memoria se organiza de la siguiente manera. El **Capítulo 2** establece el marco teórico y el
estado del arte (ECG, HITL, aprendizaje supervisado, NOM-024 y soluciones comparables). El
**Capítulo 3** describe la metodología de trabajo (Scrum, roles, fases y el principio de "contratos
primero"). El **Capítulo 4** presenta el análisis y los requerimientos funcionales y no funcionales.
El **Capítulo 5** detalla el diseño del sistema: arquitectura, modelo de datos y los contratos de
integración. El **Capítulo 6**, dividido en tres partes ([[06-Desarrollo-IA|IA]],
[[06-Desarrollo-Backend|backend]] y [[06-Desarrollo-Web-Movil|web/móvil]]), documenta la
implementación de cada componente. El **Capítulo 7** expone la estrategia de pruebas y los resultados
—incluidas las métricas del modelo—. El **Capítulo 8** cubre el despliegue en Azure. Finalmente, el
**Capítulo 9** ofrece conclusiones, lecciones aprendidas y trabajo futuro, seguido de referencias y
anexos en el **Capítulo 10**.

## Referencias cruzadas
- Doc maestro: [Introducción / Problemática / Objetivos / Alcance](../../docs/CardioDetect_Proyecto.md)
- Conceptos: [[hitl]] · [[ecg]] · [[pipeline-por-capas]] · [[nom-024]]
- Siguiente: [[02-Marco-Teorico]]
