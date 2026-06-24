---
tipo: capitulo
capitulo: 0
titulo: Preliminares (Resumen / Abstract)
estado: 🟢 revisado
actualizado: 2026-06-22
---

# Preliminares

> Esta sección reúne el **Resumen** (español) y el **Abstract** (inglés) de la memoria. Ambos son
> autocontenidos: presentan el problema, la solución, el método y la contribución en un solo bloque.
> Fuente base: secciones *Resumen* y *Abstract* del [documento maestro](../../docs/CardioDetect_Proyecto.md),
> aquí desarrolladas y orientadas al relato del **desarrollo de software**.

## Resumen

Las enfermedades cardiovasculares constituyen la principal causa de morbimortalidad en México y
en el mundo, y su atención oportuna depende en gran medida de la interpretación ágil del
electrocardiograma (ECG). Sin embargo, la saturación de los sistemas de salud y la escasez de
cardiólogos disponibles generan un **cuello de botella en el triaje**: un trazado puede esperar
horas o días antes de ser evaluado por un especialista, retraso que en afecciones agudas se
traduce en daño irreversible al músculo cardíaco. A esta problemática se suma la fragmentación
del seguimiento del paciente, cuyas indicaciones y recetas se entregan en papel y dificultan la
adherencia al tratamiento.

La presente memoria documenta el desarrollo de **CardioDetect**, una plataforma integral de
soporte clínico cardiológico construida bajo el paradigma ético **Human-in-the-Loop (HITL)**, en
el que la inteligencia artificial emite un prediagnóstico y el médico conserva siempre la
autoridad diagnóstica final para autorizarlo, denegarlo o corregirlo. El sistema se compone de
cuatro componentes integrados sobre una arquitectura cliente-servidor: una **aplicación móvil
nativa (Kotlin/Android)** mediante la cual el paciente fotografía y sube sus estudios de ECG y
consulta sus recetas; una **plataforma web (React)** que ofrece al especialista un panel de
triaje, gestión de expedientes y un motor de prescripción electrónica en estricto apego a la
**NOM-024-SSA3-2010**; un **backend (Laravel + PostgreSQL)** que orquesta el flujo y aplica la
seguridad; y un **microservicio de inteligencia artificial (Python, FastAPI + ONNX)**.

El núcleo analítico es un **pipeline híbrido de procesamiento por capas** que, en lugar de tratar
el ECG como una imagen genérica, primero detecta el cuadriculado y las doce derivaciones
estándar, identifica el pulso de calibración (10 mm × 5 mm = 1 mV × 200 ms) y convierte las
coordenadas de píxeles a unidades físicas reales —milivoltios y segundos—, obteniendo una
representación normalizada e invariante al tamaño y formato de la fotografía. Sobre esa
representación se extraen características clínicamente significativas con `neurokit2` (frecuencia
cardíaca, intervalos PR, QRS y QT, amplitudes y elevación del segmento ST, entre otras) que
alimentan un **clasificador supervisado XGBoost** —reforzado opcionalmente con una red
convolucional 1D ligera— para distinguir cuatro categorías: Infarto de Miocardio, Latidos
Anormales, Historial de Infarto y Normal. Esta aproximación fue elegida deliberadamente frente a
arquitecturas tipo *Vision Transformer* por tres motivos: menor costo computacional (inferencia
en CPU, sin GPU dedicada), mayor interpretabilidad clínica (valores SHAP, coherente con HITL) y
mejor desempeño con un conjunto de datos de tamaño moderado.

Toda la infraestructura se despliega sobre **Microsoft Azure** para garantizar escalabilidad,
disponibilidad y protección de los datos médicos, incorporando control de acceso basado en roles
(RBAC), firma electrónica simple y cifrado simétrico de al menos 128 bits en la transmisión de
las recetas. La memoria expone el proceso de ingeniería completo —análisis, diseño de contratos
de integración, implementación por componentes, pruebas y despliegue— bajo una metodología Scrum,
con el propósito de demostrar cómo la convergencia del desarrollo de software moderno y el
aprendizaje supervisado puede producir herramientas prácticas que reduzcan los tiempos de
respuesta diagnóstica y mejoren el seguimiento del paciente cardiópata.

**Palabras clave:** electrocardiograma, aprendizaje supervisado, extracción de señal,
procesamiento por capas, triaje médico, Human-in-the-Loop, telemedicina, recetas electrónicas,
NOM-024-SSA3-2010, desarrollo de software.

---

## Abstract

Cardiovascular diseases are the leading cause of morbidity and mortality in Mexico and worldwide,
and their timely care depends largely on the prompt interpretation of the electrocardiogram (ECG).
However, the saturation of healthcare systems and the shortage of available cardiologists create a
**triage bottleneck**: an ECG tracing may wait hours or days before a specialist evaluates it, a
delay that—in acute conditions—translates into irreversible damage to the cardiac muscle. This
problem is compounded by the fragmentation of patient follow-up, where indications and
prescriptions are delivered on paper, hindering treatment adherence.

This thesis documents the development of **CardioDetect**, a comprehensive cardiac clinical-support
platform built upon the ethical **Human-in-the-Loop (HITL)** paradigm, in which artificial
intelligence issues a preliminary diagnosis while the physician always retains final diagnostic
authority to authorize, deny, or correct it. The system comprises four integrated components over a
client–server architecture: a **native mobile application (Kotlin/Android)** through which patients
photograph and upload their ECG studies and consult their prescriptions; a **web platform (React)**
that provides specialists with a triage dashboard, medical-record management, and an electronic
prescription engine in strict compliance with the **NOM-024-SSA3-2010** standard; a **backend
(Laravel + PostgreSQL)** that orchestrates the workflow and enforces security; and an **artificial
intelligence microservice (Python, FastAPI + ONNX)**.

The analytical core is a **hybrid layered image-processing pipeline** that, rather than treating the
ECG as a generic image, first detects the grid and the twelve standard leads, identifies the
calibration pulse (10 mm × 5 mm = 1 mV × 200 ms), and converts pixel coordinates into real physical
units—millivolts and seconds—yielding a normalized representation that is invariant to the size and
format of the photograph. From this representation, clinically meaningful features are extracted with
`neurokit2` (heart rate; PR, QRS, and QT intervals; amplitudes; ST-segment elevation; among others)
to feed a **supervised XGBoost classifier**—optionally reinforced with a lightweight 1D convolutional
neural network—that distinguishes four categories: Myocardial Infarction, Abnormal Heartbeat, History
of Myocardial Infarction, and Normal. This approach was deliberately chosen over Vision Transformer
architectures for three reasons: lower computational cost (CPU-only inference, no dedicated GPU),
greater clinical interpretability (SHAP values, consistent with HITL), and better performance on a
moderately sized dataset.

The entire infrastructure is deployed on **Microsoft Azure** to ensure scalability, availability, and
protection of medical data, incorporating role-based access control (RBAC), simple electronic
signature, and symmetric encryption of at least 128 bits for prescription transmission. The thesis
presents the complete engineering process—analysis, design of integration contracts, component-wise
implementation, testing, and deployment—under a Scrum methodology, aiming to demonstrate how the
convergence of modern software development and supervised learning can produce practical tools that
reduce diagnostic response times and improve the follow-up of cardiac patients.

**Keywords:** electrocardiogram, supervised learning, signal extraction, layered processing, medical
triage, Human-in-the-Loop, telemedicine, electronic prescriptions, NOM-024-SSA3-2010, software
development.

## Enlaces
- Capítulo siguiente: [[01-Introduccion]] · Índice: [[00-Indice-Tesina]]
- Conceptos: [[hitl]] · [[pipeline-por-capas]] · [[xgboost]] · [[nom-024]]
