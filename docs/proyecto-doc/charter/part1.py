# -*- coding: utf-8 -*-
"""Portada, indice, resumen, abstract, introduccion, estado del arte, problematica."""
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from charter_lib import (COVER_PNG, bullets, caption, code, h1, h1_sin_indice,
                         h2, h3, h4,
                         note, page_break, para, table, toc)

FECHA = "13 de septiembre de 2026"
VERSION = "Versión 2.5"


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
    line("Dayri Alejandra Cruz Melendrez", 11, space_after=16)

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
         "El núcleo analítico es un **pipeline híbrido por capas** desarrollado en Python "
         "que detecta el cuadriculado y las 12 derivaciones del ECG, identifica el pulso de "
         "calibración para convertir píxeles a unidades físicas reales (milivoltios y "
         "segundos), extrae características clínicas con neurokit2 y clasifica mediante "
         "**XGBoost** en cuatro categorías: Infarto de Miocardio, Latidos Anormales, "
         "Historial de Infarto y Casos Normales. Este enfoque, seleccionado deliberadamente "
         "en lugar de arquitecturas tipo Vision Transformer para reducir el costo en la nube "
         "y mejorar la interpretabilidad clínica, alcanza una exactitud de **0.949 ± 0.023** "
         "en validación cruzada de cinco particiones y una **sensibilidad de 1.000 para "
         "Infarto de Miocardio**, métrica priorizada por el costo clínico del falso negativo. "
         "El sistema incorpora además una compuerta de validez que rechaza imágenes que no "
         "son electrocardiogramas antes de emitir cualquier predicción.")
    para(doc,
         "La predicción nunca es definitiva: el médico la autoriza, deniega o corrige antes "
         "de que forme parte del expediente. La infraestructura se despliega en **Microsoft "
         "Azure** con persistencia en PostgreSQL, almacenamiento de imágenes con acceso "
         "controlado por enlaces firmados y cifrado de la información en tránsito. "
         "La gestión del proyecto combina **Scrum** como marco central, **Kanban/Lean** para "
         "la operación diaria, **OKR** para la definición de metas medibles, **Design "
         "Thinking** en el diseño de las interfaces y **Six Sigma (DMAIC)** como marco de "
         "calidad del modelo de inteligencia artificial.")
    para(doc,
         "La pertinencia de la solución se contrastó mediante dos encuestas: una dirigida a "
         "personal médico (n = 26) y otra a población general (n = 30). Los resultados "
         "confirman la brecha tecnológica —el 61.5 % del personal médico no utiliza software "
         "alguno para gestionar expedientes cardiológicos— y la fragmentación del seguimiento "
         "clínico, respaldan la explicabilidad como factor de aceptación (el 69.2 % valora el "
         "resaltado automático de anomalías) y revelan una demanda no contemplada en el "
         "alcance original: el 92.3 % necesita compartir el expediente para interconsulta.")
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
         "The analytical core is a **layered hybrid pipeline** implemented in Python that "
         "detects the ECG grid and the 12 standard leads, identifies the calibration pulse to "
         "convert pixel data into real physical units (millivolts and seconds), extracts "
         "clinically meaningful features with neurokit2, and classifies the signal with "
         "**XGBoost** into four categories: Myocardial Infarction, Abnormal Heartbeat, History "
         "of Myocardial Infarction, and Normal. This computationally efficient approach "
         "—deliberately chosen over Vision Transformer architectures to reduce cloud cost and "
         "improve clinical interpretability— reaches an accuracy of **0.949 ± 0.023** under "
         "five-fold cross-validation and a **recall of 1.000 for Myocardial Infarction**, the "
         "metric prioritized because of the clinical cost of a false negative. A signal "
         "validity gate rejects images that are not electrocardiograms before any prediction "
         "is issued.")
    para(doc,
         "The prediction is never final: the physician authorizes, rejects or corrects it "
         "before it becomes part of the clinical record. The infrastructure is deployed on "
         "**Microsoft Azure**, with PostgreSQL persistence, image storage protected by signed "
         "access links, and encryption of data in transit. Project management combines "
         "**Scrum** as the central framework, **Kanban/Lean** for daily operations, **OKRs** "
         "for measurable goal setting, **Design Thinking** for interface design, and **Six "
         "Sigma (DMAIC)** as the quality framework for the artificial intelligence module.")
    para(doc,
         "The relevance of the solution was assessed through two surveys: one addressed to "
         "medical practitioners (n = 26) and one to the general population (n = 30). The "
         "results confirm the technology gap —61.5 % of the medical respondents use no "
         "software at all to manage cardiology records— and the fragmentation of clinical "
         "follow-up; they support explainability as the key driver of acceptance (69.2 % value "
         "the automatic highlighting of anomalies); and they reveal a demand not contemplated "
         "in the original scope: 92.3 % need to share the patient record for peer consultation.")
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
        "**Pipeline híbrido por capas con extracción a unidades físicas.** A diferencia de "
        "las soluciones que tratan al ECG como una imagen genérica (clasificación visual de "
        "extremo a extremo), CardioDetect detecta primero el cuadriculado y las 12 "
        "derivaciones, identifica el pulso de calibración estándar (10 mm × 5 mm = 1 mV × "
        "200 ms) y convierte las coordenadas de píxeles a señales en unidades físicas "
        "reales. Esta representación es invariante al tamaño, formato y resolución de la "
        "imagen original, lo que garantiza comparabilidad entre cualquier ECG procesado.",
        "**Clasificador supervisado eficiente y explicable.** Sobre la representación física "
        "se entrena un clasificador XGBoost alimentado con características clínicamente "
        "significativas extraídas con neurokit2 (frecuencia cardíaca, intervalos PR, QRS y "
        "QT, amplitudes R, desnivel del segmento ST, entre otras). Esto proporciona alta "
        "interpretabilidad mediante valores SHAP y no requiere hardware especializado en "
        "producción.",
        "**Compuerta de validez de señal.** Antes de emitir cualquier predicción, el "
        "servicio verifica que la imagen contenga efectivamente un electrocardiograma "
        "legible; si no lo es, responde con un error explícito en lugar de una predicción "
        "sin fundamento. Es un control de seguridad clínica que las soluciones revisadas no "
        "documentan.",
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
        "operativos mensuales bajos: entre 56 y 150 USD para hospedar la API, la base de datos "
        "PostgreSQL, el microservicio de IA y el almacenamiento de imágenes, según el cálculo "
        "de la sección 24 sobre la configuración desplegada.",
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
               "56–150 USD/mes (sección 24)"],
          ],
          widths=[3.3, 4.0, 4.3, 4.3])
    caption(doc, "Tabla 1. Comparativa de CardioDetect frente al estado del arte.")


def _problematica(doc):
    h1(doc, "5. Problemática")

    h2(doc, "5.1 El cuello de botella clínico y diagnóstico")
    para(doc,
         "Las enfermedades cardiovasculares constituyen la principal causa de muerte a nivel "
         "mundial. En los sistemas de salud actuales, particularmente en México y gran parte "
         "de América Latina, la atención oportuna de estas afecciones enfrenta un desafío "
         "logístico y operativo significativo. El ECG es el estudio de primera línea para "
         "detectar anomalías cardíacas como el infarto de miocardio o diversas arritmias; "
         "aunque su toma es rápida, accesible y no invasiva, su correcta interpretación exige "
         "un alto nivel de especialización médica.")
    para(doc,
         "La problemática central radica en el severo cuello de botella que existe en el "
         "triaje y el diagnóstico cardiológico. Los sistemas de salud, públicos y privados, "
         "operan con frecuencia bajo condiciones de saturación. Un paciente que se somete a un "
         "ECG en una clínica de primer nivel a menudo debe esperar horas, días o incluso "
         "semanas para que un cardiólogo evalúe el trazado y emita un diagnóstico definitivo. "
         "En afecciones agudas o progresivas, ese retraso se traduce directamente en un riesgo "
         "elevado para la vida del paciente o en daño irreversible al músculo cardíaco.")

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
