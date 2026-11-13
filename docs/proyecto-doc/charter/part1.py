# -*- coding: utf-8 -*-
"""Portada, indice, resumen, abstract, introduccion, estado del arte, problematica."""
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from charter_lib import (COVER_PNG, bullets, caption, code, h1, h1_sin_indice,
                         h2, h3, h4,
                         note, page_break, para, table, toc)

FECHA = "12 de noviembre de 2026"
VERSION = "Versión 2.11"


def build(doc):
    _portada(doc)
    _indice(doc)
    _resumen(doc)
    _abstract(doc)
    _introduccion(doc)
    _estado_arte(doc)
    _problematica(doc)


def _portada(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(COVER_PNG, width=Cm(8.0))

    def line(text, size, bold=False, space_after=6, color=None):
        q = doc.add_paragraph()
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = q.add_run(text)
        r.font.size = Pt(size)
        r.bold = bold
        if color:
            r.font.color.rgb = color
        q.paragraph_format.space_after = Pt(space_after)
        q.paragraph_format.line_spacing = 1.15
        return q

    line("", 6)
    line("Centro de Enseñanza Técnica Industrial", 12)
    line("Ingeniería en Desarrollo de Software", 12, space_after=18)

    line("CardioDetect", 30, bold=True, space_after=4)
    line("Plataforma de soporte clínico cardiológico para la clasificación "
         "de electrocardiogramas mediante inteligencia artificial bajo el "
         "paradigma Human-in-the-Loop", 13, space_after=18)

    line("Project Charter (Acta de Constitución del Proyecto)", 12, bold=True,
         space_after=24)

    line("Autores", 11, bold=True, space_after=2)
    line("Diego Alejandro Elizalde Ortiz", 11, space_after=2)
    line("Roman Armando Cruz Melendrez", 11, space_after=2)
    line("Diego Baca Bravo", 11, space_after=16)

    line("Asesores", 11, bold=True, space_after=2)
    line("Aldo Maciel Ruiz Arévalo", 11, space_after=2)
    line("Jorge Luis Baca Bravo", 11, space_after=2)
    line("Dayri Alejandra Cruz Melendrez", 11, space_after=2)
    line("Blanca Ruth Sandoval Alvarez", 11, space_after=16)

    line("Guadalajara, Jalisco, México", 11, space_after=2)
    line(FECHA + "  ·  " + VERSION, 11, space_after=2,
         color=RGBColor(0x66, 0x66, 0x66))
    page_break(doc)


def _indice(doc):
    h1_sin_indice(doc, "Índice")
    note(doc, "El índice se genera automáticamente a partir de los títulos del "
              "documento. Si se modifica el contenido, basta con hacer clic sobre la "
              "tabla y pulsar F9 para actualizar los números de página.")
    doc.add_paragraph()
    toc(doc)
    page_break(doc)


def _resumen(doc):
    h1(doc, "1. Resumen")
    para(doc,
         "Las enfermedades cardiovasculares requieren diagnósticos oportunos, pero la "
         "saturación de los sistemas de salud frecuentemente retrasa la interpretación "
         "de los electrocardiogramas (ECG). Este proyecto presenta el desarrollo de "
         "**CardioDetect**, una plataforma integral de soporte clínico bajo el paradigma "
         "**Human-in-the-Loop (HITL)**, diseñada para optimizar el triaje y el seguimiento "
         "de pacientes cardiópatas. El ecosistema se compone de una **aplicación móvil** "
         "para el paciente, que permite subir fotografías de estudios de ECG impresos en "
         "papel y consultar recetas médicas digitales, y una **plataforma web** donde el "
         "especialista gestiona expedientes, valida el prediagnóstico y emite recetas "
         "electrónicas tomando como referencia la NOM-024-SSA3-2012.")
    para(doc,
         "El núcleo analítico es un **lector de fotografías** desarrollado en Python con "
         "visión por computadora clásica. Ubica el papel milimétrico, sigue cada fila de trazo, "
         "reconoce el formato de la hoja y mide la ganancia con el pulso de calibración para "
         "convertir el trazo a milivoltios y segundos. Sobre esa señal mide frecuencia, "
         "intervalos y ejes, extrae características clínicas con NeuroKit2 y clasifica con "
         "**XGBoost** en cuatro categorías: Infarto de Miocardio, Latidos Anormales, Historial "
         "de Infarto y Normal. El enfoque se eligió en lugar de arquitecturas tipo Vision "
         "Transformer para reducir el costo en la nube y mejorar la interpretabilidad. "
         "Evaluado con 490 electrocardiogramas distintos, el modelo alcanza una exactitud de "
         "**0.903 ± 0.019** en validación cruzada repetida, pero su sensibilidad para infarto "
         "es de **0.60**: el conjunto de datos sólo tiene 30 infartos distintos, y ése es el "
         "punto débil declarado del proyecto. Antes de clasificar, el servicio rechaza las "
         "fotografías que no muestran un electrocardiograma legible.")
    para(doc,
         "La predicción nunca es definitiva: el médico la autoriza, deniega o corrige antes "
         "de que forme parte del expediente. El paciente no ve el prediagnóstico de la IA; "
         "recibe el resultado validado y, si el estudio parece grave, un aviso con las "
         "precauciones que debe tomar. El sistema está desplegado en **Microsoft Azure**, con "
         "Container Apps, PostgreSQL y Blob Storage, y la aplicación del paciente se distribuye "
         "como APK de Android. La gestión combina **Scrum** como marco central, **Kanban** para "
         "el flujo de trabajo, **OKR** para las metas medibles, **Design Thinking** en las "
         "interfaces y el ciclo **DMAIC** de Six Sigma para la calidad del modelo.")
    para(doc,
         "La pertinencia de la solución se contrastó con tres encuestas, dos a personal médico "
         "(n = 26 y n = 6) y una a población general (n = 30), y con dos entrevistas a "
         "médicos. Los resultados confirman la brecha tecnológica —el 61.5 % del personal "
         "médico no utiliza software alguno para gestionar expedientes cardiológicos— y la "
         "fragmentación del seguimiento clínico, respaldan la explicabilidad como factor de "
         "aceptación (el 69.2 % valora el resaltado automático de anomalías) y revelaron una "
         "demanda no contemplada en el alcance original: el 92.3 % necesita compartir el "
         "expediente para interconsulta, función que se añadió en septiembre.")
    para(doc,
         "**Palabras clave:** electrocardiograma, aprendizaje supervisado, extracción de "
         "señal, triaje médico, telemedicina, recetas electrónicas, Human-in-the-Loop, "
         "desarrollo de software.")


def _abstract(doc):
    h1(doc, "2. Abstract")
    para(doc,
         "Cardiovascular diseases require timely diagnosis, yet the saturation of healthcare "
         "systems frequently delays the interpretation of electrocardiograms (ECGs). This "
         "project presents the development of **CardioDetect**, a comprehensive clinical "
         "support platform based on the **Human-in-the-Loop (HITL)** paradigm, designed to "
         "optimize the triage and follow-up of cardiac patients. The ecosystem comprises a "
         "**mobile application** that allows patients to upload photographs of printed ECG "
         "studies and consult their digital prescriptions, and a **web platform** where "
         "specialists manage clinical records, validate the preliminary assessment and issue "
         "electronic prescriptions using the Mexican NOM-024-SSA3-2012 standard as a reference.")
    para(doc,
         "The analytical core is a **photo reader** implemented in Python with classical "
         "computer vision. It locates the ECG grid paper, tracks each trace row, recognizes the "
         "sheet layout and measures the gain from the calibration pulse to convert the trace "
         "into millivolts and seconds. On that signal it measures heart rate, intervals and "
         "axes, extracts clinical features with NeuroKit2 and classifies the record with "
         "**XGBoost** into four categories: Myocardial Infarction, Abnormal Heartbeat, History "
         "of Myocardial Infarction, and Normal. This approach was chosen over Vision "
         "Transformer architectures to reduce cloud cost and improve interpretability. "
         "Evaluated on 490 distinct electrocardiograms, the model reaches an accuracy of "
         "**0.903 ± 0.019** under repeated cross-validation, but its recall for myocardial "
         "infarction is **0.60**: the dataset holds only 30 distinct infarction records, and "
         "this is the project's declared weak point. Before classifying, the service rejects "
         "photographs that do not show a readable electrocardiogram.")
    para(doc,
         "The prediction is never final: the physician authorizes, rejects or corrects it "
         "before it becomes part of the clinical record. Patients do not see the AI "
         "pre-assessment; they receive the validated result and, when a study looks serious, a "
         "warning with the precautions to take. The system is deployed on **Microsoft Azure** "
         "with Container Apps, PostgreSQL and Blob Storage, and the patient app is distributed "
         "as an Android APK. Project management combines **Scrum** as the central framework, "
         "**Kanban** for the flow of work, **OKRs** for measurable goals, **Design Thinking** "
         "for the interfaces, and the Six Sigma **DMAIC** cycle for model quality.")
    para(doc,
         "The relevance of the solution was assessed through three surveys, two addressed to "
         "medical practitioners (n = 26 and n = 6) and one to the general population (n = 30), "
         "and through two interviews with physicians. The results confirm the technology gap "
         "—61.5 % of the medical respondents use no software at all to manage cardiology "
         "records— and the fragmentation of clinical follow-up; they support explainability as "
         "the key driver of acceptance (69.2 % value the automatic highlighting of anomalies); "
         "and they revealed a demand not contemplated in the original scope: 92.3 % need to "
         "share the patient record for peer consultation, a feature added in September.")
    para(doc,
         "**Keywords:** electrocardiogram, supervised learning, signal extraction, medical "
         "triage, telemedicine, electronic prescriptions, human-in-the-loop, software "
         "development.")


def _introduccion(doc):
    h1(doc, "3. Introducción")
    para(doc,
         "Las enfermedades cardiovasculares representan una de las principales causas de "
         "morbimortalidad a nivel global, lo que convierte al diagnóstico temprano y preciso "
         "en un factor crítico para la supervivencia y la calidad de vida de los pacientes. "
         "El electrocardiograma (ECG) sigue siendo una de las herramientas diagnósticas más "
         "fundamentales y accesibles de la práctica clínica para evaluar la actividad "
         "eléctrica del corazón. Sin embargo, su interpretación ágil se ve obstaculizada por "
         "la saturación de los sistemas de salud y la disponibilidad limitada de médicos "
         "especialistas, lo que retrasa la toma de decisiones clínicas y el inicio de "
         "tratamientos adecuados.")
    para(doc,
         "Para abordar esta problemática, el presente proyecto de titulación en Ingeniería "
         "en Desarrollo de Software propone **CardioDetect**: un sistema integral de soporte "
         "clínico cardiológico que optimiza el flujo de información entre el paciente y el "
         "especialista integrando capacidades de inteligencia artificial bajo un enfoque "
         "ético de **Human-in-the-Loop (HITL)**, donde la tecnología actúa como herramienta "
         "de apoyo y el profesional de la salud conserva la autoridad diagnóstica final.")
    para(doc,
         "El ecosistema tecnológico se divide en tres interfaces principales. Una "
         "**aplicación móvil** orientada al paciente facilita la carga de imágenes de sus "
         "estudios de ECG y centraliza la consulta de sus recetas médicas digitales, "
         "tratamientos, dietas y recomendaciones. Una **plataforma web** construida con "
         "separación entre cliente y servidor provee al cardiólogo un panel de control para "
         "la gestión de expedientes, la evaluación de estudios y la emisión de recetas "
         "electrónicas tomando como referencia la NOM-024-SSA3-2012. Un **microservicio de inteligencia "
         "artificial** independiente concentra todo el análisis de la imagen y expone un "
         "contrato estable de predicción.")
    para(doc,
         "El núcleo analítico consiste en un pipeline híbrido de procesamiento por capas "
         "desarrollado en Python que separa la **extracción de la señal eléctrica** de la "
         "**clasificación supervisada**. El pipeline localiza el cuadriculado del ECG, las 12 "
         "derivaciones estándar y el pulso de calibración; con esa información transforma "
         "las coordenadas de píxeles en señales medidas en milivoltios y segundos, generando "
         "una representación normalizada e invariante al tamaño y formato de la imagen "
         "original. Sobre esa representación se entrena un clasificador supervisado eficiente "
         "que distingue cuatro categorías clínicas. El análisis preliminar se presenta al "
         "médico para su validación o corrección, agilizando el triaje sin sustituir el "
         "juicio clínico.")
    para(doc,
         "La decisión de utilizar un pipeline supervisado clásico en lugar de arquitecturas "
         "Transformer de última generación responde a tres criterios técnicos: (i) reducción "
         "significativa del costo computacional en la nube, permitiendo inferencia en CPU sin "
         "GPU dedicada; (ii) mayor interpretabilidad clínica del modelo, en línea con el "
         "paradigma HITL; y (iii) mejor desempeño con conjuntos de datos de tamaño moderado "
         "como el utilizado en este proyecto.")
    para(doc,
         "Este documento constituye el **Project Charter** o acta de constitución del "
         "proyecto: define el problema, el alcance, los objetivos, los requerimientos, los "
         "entregables, la organización del equipo, la metodología administrativa empleada y "
         "los mecanismos de control de cambios. La presente versión actualiza la versión inicial "
         "para reflejar las decisiones técnicas y de gestión tomadas durante la ejecución; "
         "dichos cambios se detallan en la sección 17.")


def _estado_arte(doc):
    h1(doc, "4. Estado del Arte")
    para(doc,
         "La aplicación de la inteligencia artificial en cardiología ha dado lugar a diversas "
         "herramientas comerciales y de investigación orientadas a optimizar el diagnóstico "
         "electrocardiográfico. El mercado se divide principalmente en dos enfoques: "
         "soluciones móviles centradas en el diagnóstico rápido en el punto de atención y "
         "plataformas integrales en la nube centradas en la escalabilidad. Dos referentes "
         "ilustran ambos extremos: PMcardio e Idoven.")

    h2(doc, "4.1 PMcardio: triaje móvil y diagnóstico rápido")
    para(doc,
         "PMcardio es una solución móvil para iOS y Android que interpreta fotografías de "
         "electrocardiogramas de 12 derivaciones impresos en papel. Su modelo reconoce 49 "
         "patrones distintos, que abarcan 36 diagnósticos centrales (como arritmias y bloqueos "
         "de conducción) y 12 mediciones de intervalos (QTc, PR, QRS). Su mayor diferenciador "
         "es el modelo Queen of Hearts, que detecta infartos de miocardio oclusivos (OMI) y "
         "equivalentes a STEMI que suelen ser indetectables a simple vista.")
    para(doc,
         "La herramienta ofrece una segunda opinión instantánea a médicos de urgencias, "
         "médicos generales y paramédicos en el punto de atención. Sin embargo, para el "
         "manejo hospitalario a largo plazo su escalabilidad queda limitada por el "
         "dispositivo, su cumplimiento normativo es básico frente a arquitecturas más "
         "robustas, y su interpretabilidad es limitada: se enfoca en emitir el resultado más "
         "que en integrarse a un expediente clínico completo.")

    h2(doc, "4.2 Idoven (Willem): escalabilidad e investigación en la nube")
    para(doc,
         "Idoven, a través de su plataforma Willem, se posiciona como una infraestructura de "
         "IA cardiológica basada puramente en la nube (SaaS). A diferencia de PMcardio, se "
         "integra de forma bidireccional con sistemas de expediente clínico electrónico "
         "mediante APIs y es neutra respecto al dispositivo, procesando formatos digitales "
         "estandarizados (JSON, HL7, DICOM, PDF) provenientes de holters, wearables y "
         "monitores implantables.")
    para(doc,
         "Su modelo identifica automáticamente 22 patrones cardíacos en un escenario "
         "multiclase y destaca por sus capacidades predictivas, como la identificación de "
         "pacientes con alto riesgo de desarrollar fibrilación auricular persistente en un "
         "margen de seis meses. Aunque su escalabilidad y su nivel de cumplimiento de "
         "seguridad son altos, su interpretabilidad es moderada y su dependencia de señales "
         "ya digitalizadas deja un vacío de accesibilidad para los entornos clínicos que aún "
         "operan con estudios impresos en papel.")

    h2(doc, "4.3 CardioDetect: la solución híbrida equilibrada")
    para(doc,
         "Frente a las limitaciones de los sistemas puramente móviles o puramente "
         "dependientes de señales digitales, CardioDetect combina la accesibilidad de la "
         "captura fotográfica mediante una aplicación móvil con el procesamiento y la "
         "gestión integral en la nube a través de una plataforma web para el médico. Los "
         "diferenciadores clave son los siguientes:")
    bullets(doc, [
        "**Lectura de la foto con extracción a unidades físicas.** A diferencia de las "
        "soluciones que tratan al ECG como una imagen genérica (clasificación visual de "
        "extremo a extremo), CardioDetect ubica primero el papel milimétrico y las filas de "
        "trazo, reconoce el formato de la hoja (3×4 o 6×2, con o sin tiras de ritmo) y mide la "
        "ganancia con el pulso de calibración, que puede venir a 10, 5, 20 o 2.5 mm/mV. Con "
        "esas escalas convierte el trazo a milivoltios y segundos, una representación que no "
        "depende del tamaño ni de la resolución de la fotografía.",
        "**Clasificador supervisado eficiente y explicable.** Sobre la representación física "
        "se entrena un clasificador XGBoost alimentado con características clínicamente "
        "significativas extraídas con neurokit2 (frecuencia cardíaca, intervalos PR, QRS y "
        "QT, amplitudes R, desnivel del segmento ST, entre otras). Esto proporciona alta "
        "interpretabilidad mediante valores SHAP y no requiere hardware especializado en "
        "producción.",
        "**Compuertas de validez.** Antes de emitir cualquier predicción, el servicio "
        "verifica en cada paso que la imagen contenga un electrocardiograma legible: papel "
        "milimétrico, filas completas, 12 derivaciones y latidos medibles. Si algo falla, "
        "responde con el motivo en lugar de una predicción sin fundamento. Es un control de "
        "seguridad clínica que las soluciones revisadas no documentan.",
        "**Paradigma Human-in-the-Loop.** Mientras otras herramientas actúan casi como "
        "oráculos, CardioDetect utiliza la IA estrictamente como soporte: el especialista "
        "mantiene siempre la autoridad y la responsabilidad final para autorizar, denegar o "
        "corregir la predicción, y cada decisión queda registrada con autor y fecha.",
        "**Referencia normativa y seguridad desde el diseño.** La plataforma integra la "
        "gestión del expediente y la prescripción médica con autenticación estricta, control "
        "de acceso basado en roles y protección de datos sensibles, tomando como referencia la "
        "NOM-024-SSA3-2012: autenticación de usuarios, autorización por roles y catálogos "
        "oficiales de medicamentos. El cifrado simétrico de al menos 128 bits es una decisión "
        "de diseño del proyecto. La receta se firma con firma electrónica simple, mientras que "
        "la norma pide firma electrónica avanzada; esa diferencia se declara como limitación "
        "en la sección 11.1.",
        "**Costo-efectividad.** Frente a los costos de suscripción de las plataformas "
        "empresariales, la solución plantea una inversión inicial accesible y costos "
        "operativos mensuales bajos. En septiembre, la configuración desplegada gastó unos 40 "
        "USD al mes; a precio de lista, sin los servicios gratuitos de la suscripción de "
        "estudiante, el cálculo de la sección 24 da entre 57 y 152 USD.",
    ])

    h2(doc, "4.4 Comparativa de las plataformas de referencia")
    table(doc,
          ["Criterio", "PMcardio", "Idoven (Willem)", "CardioDetect"],
          [
              ["Entrada principal", "Foto de ECG impreso",
               "Señal digital (JSON, HL7, DICOM)", "Foto de ECG impreso"],
              ["Cobertura diagnóstica", "49 patrones", "22 patrones",
               "4 clases (MI, HB, PMI, Normal)"],
              ["Interpretabilidad", "Limitada", "Moderada",
               "Alta (features clínicas + SHAP)"],
              ["Escalabilidad", "Limitada por el dispositivo", "Muy alta (nube)",
               "Alta (contenedores en la nube)"],
              ["Validación humana explícita", "Segunda opinión informal",
               "Integrada al flujo clínico", "HITL obligatorio y auditado"],
              ["Expediente y receta", "No", "Integración con sistemas externos",
               "Sí, con referencia a la NOM-024-SSA3-2012"],
              ["Costo", "Suscripción comercial", "Suscripción empresarial",
               "40 USD/mes medidos; 57–152 USD/mes a precio de lista (secciones 24 y 26)"],
          ],
          widths=[3.3, 4.0, 4.3, 4.3])
    caption(doc, "Tabla 1. Comparativa de CardioDetect frente al estado del arte.")


def _problematica(doc):
    h1(doc, "5. Problemática")

    h2(doc, "5.1 El cuello de botella clínico y diagnóstico")
    para(doc,
         "Las enfermedades cardiovasculares son la principal causa de muerte en el mundo: la "
         "Organización Mundial de la Salud estima 17.9 millones de defunciones al año (World "
         "Health Organization, 2021). En México, las enfermedades del corazón causaron 189 210 "
         "defunciones en 2023 y fueron la primera causa de muerte del país (INEGI, 2024). El ECG "
         "es el estudio de primera línea para detectar el infarto de miocardio y las arritmias. "
         "Su toma es rápida, barata y no invasiva, pero su lectura exige experiencia.")
    para(doc,
         "La lectura es el punto débil del proceso. En la revisión sistemática de Cook et al. "
         "(2020), la precisión mediana con que los médicos interpretan un ECG fue de 54 %, y la "
         "de los cardiólogos, de 74.9 %. Si el especialista no está disponible, el estudio "
         "espera; si lo lee alguien con menos experiencia, crece el riesgo de error. En las "
         "afecciones agudas cualquiera de los dos se traduce en daño al músculo cardíaco o en "
         "riesgo para la vida del paciente.")
    para(doc,
         "El equipo no midió cuánto espera un paciente la interpretación de su estudio. La "
         "versión inicial de este documento hablaba de esperas de días o semanas sin un dato "
         "que lo respaldara, y la encuesta A confirmó esa percepción sólo a medias: el 50.0 % "
         "del personal médico dijo que la lectura manual de un ECG de rutina le resta tiempo de "
         "atención directa y el 30.8 % lo negó (sección 20.3.1). El tiempo de lectura con y sin "
         "prediagnóstico se mide en la validación con el aplicativo (SC-19, indicador I-1 de "
         "la sección 7.2).")

    h2(doc, "5.2 Fragmentación en el seguimiento del paciente")
    para(doc,
         "Desde la perspectiva del paciente existe una profunda fragmentación en el "
         "seguimiento clínico una vez que abandona el consultorio. Las indicaciones médicas, "
         "dietas, medicamentos y recomendaciones suelen entregarse en papel o de manera "
         "verbal, lo que propicia extravíos y confusiones y dificulta la adherencia al "
         "tratamiento. El paciente no cuenta con un canal digital centralizado, accesible "
         "desde sus dispositivos móviles, que le permita gestionar sus estudios cardiológicos "
         "y consultar sus prescripciones de manera clara, inmediata y segura.")

    h2(doc, "5.3 La brecha tecnológica y operativa del especialista")
    para(doc,
         "La falta de herramientas de soporte clínico integradas agrava la situación. Si bien "
         "existen algoritmos capaces de analizar señales biomédicas, la mayoría opera de forma "
         "aislada y no está empaquetada en soluciones de software integrales que conecten al "
         "paciente con el médico bajo un esquema de trabajo validado.")
    para(doc,
         "En la práctica clínica diaria, los especialistas carecen de plataformas web "
         "modernas que filtren y prioricen los casos urgentes mediante un análisis preliminar "
         "inteligente. Esta carencia los obliga a un flujo de trabajo ineficiente, en el que "
         "deben revisar manualmente decenas de estudios rutinarios o normales antes de "
         "identificar los trazados críticos que requieren intervención inmediata.")

    h2(doc, "5.4 Síntesis de la problemática")
    table(doc,
          ["Actor", "Problema observado", "Consecuencia"],
          [
              ["Paciente",
               "Espera prolongada por la interpretación del ECG; indicaciones en papel que se "
               "extravían o se malinterpretan.",
               "Riesgo clínico por diagnóstico tardío y baja adherencia al tratamiento."],
              ["Médico especialista",
               "Revisión manual de estudios mayoritariamente normales; sin priorización "
               "automática ni soporte interpretativo.",
               "Tiempo de especialista consumido en casos de bajo valor clínico."],
              ["Institución de salud",
               "Sin trazabilidad digital del flujo estudio–diagnóstico–prescripción.",
               "Imposibilidad de auditar tiempos de respuesta y de cumplir la NOM-024-SSA3-2012."],
          ],
          widths=[3.0, 6.6, 6.3])
    caption(doc, "Tabla 2. Síntesis de la problemática por actor involucrado.")

    h2(doc, "5.5 Evidencia que sostiene la problemática")
    para(doc,
         "La tabla reúne, para cada eje del problema, la evidencia publicada y la que levantó "
         "el equipo en campo, y separa lo confirmado de lo que sigue sin medirse.")
    table(doc,
          ["Eje del problema", "Evidencia", "Fuente", "Estado"],
          [
              ["Carga de la enfermedad",
               "17.9 millones de muertes al año en el mundo. En México, 189 210 en 2023, "
               "primera causa de muerte.",
               "World Health Organization (2021); INEGI (2024)", "Documentado"],
              ["Error en la lectura del ECG",
               "Precisión mediana de 54 % en médicos y de 74.9 % en cardiólogos. En la "
               "encuesta C, tres de seis médicos eligieron el error como el problema que la "
               "herramienta resuelve mejor.",
               "Cook et al. (2020); sección 23", "Documentado"],
              ["Demora por la lectura manual",
               "El 50.0 % percibe que la lectura le resta tiempo de atención y el 30.8 % lo "
               "niega. En la encuesta C, dos de seis eligieron la demora.",
               "Secciones 20.3.1 y 23", "Confirmado a medias; tiempo sin medir (SC-19)"],
              ["Fragmentación del seguimiento",
               "El 69.2 % recibe siempre o con frecuencia a pacientes sin su historial, y el "
               "57.7 % ve en la falta de apego al tratamiento la causa principal de recaídas.",
               "Sección 20.3.1", "Confirmado"],
              ["Falta de herramientas digitales",
               "El 61.5 % no usa ningún software para los expedientes cardiológicos. El médico "
               "en formación entrevistado recibe en papel los 10 a 30 ECG que lee cada semana.",
               "Secciones 20.3.1 y 21", "Confirmado"],
          ],
          widths=[3.0, 6.4, 3.3, 3.2], size=8.5)
    caption(doc, "Tabla 103. Evidencia de cada eje de la problemática.")
    para(doc,
         "Con esta evidencia el problema queda planteado sobre tres ejes confirmados, que son el "
         "error de lectura, la fragmentación del seguimiento y la falta de herramientas "
         "digitales, y uno que sigue como hipótesis: que la lectura manual retrasa la atención. "
         "La justificación de la sección 7.1 y los indicadores de la sección 7.2 respetan esa "
         "distinción.")
