# -*- coding: utf-8 -*-
"""Portada, resumen, abstract e índices."""
import os

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

from doclib import HERE, centrado, indice, indice_de, p, salto, titulo_sin_indice

LOGO = os.path.join(HERE, "CETI_Logo.png")
TITULO = ("CardioDetect: plataforma de apoyo al diagnóstico cardiológico que clasifica "
          "electrocardiogramas a partir de una fotografía, con validación médica")
AUTORES = ["Diego Alejandro Elizalde Ortiz", "Roman Armando Cruz Melendrez", "Diego Baca Bravo"]
FECHA = "Guadalajara, Jalisco, octubre de 2026"


def build(doc):
    portada(doc)
    resumen(doc)
    abstract(doc)
    indices(doc)


def portada(doc):
    # Logo del CETI que puso el equipo en la portada (6 de octubre), al tamaño con que lo dejó en
    # Word: 8.73 × 6.75 cm. El resumen empieza en hoja nueva por su propio título, sin un párrafo
    # de salto que dejaría una hoja en blanco si la portada llena la página.
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.add_run().add_picture(LOGO, width=Cm(8.73))
    centrado(doc, "Centro de Enseñanza Técnica Industrial", 14, bold=True, despues=2)
    centrado(doc, "Nivel Superior", 12, despues=30)
    centrado(doc, "Modalidad de titulación", 11, despues=0)
    centrado(doc, "Reporte de proyecto o prototipo de aplicación del conocimiento", 12, bold=True, despues=30)
    centrado(doc, TITULO, 16, bold=True, despues=36)
    centrado(doc, "Presentan", 11, despues=2)
    for a in AUTORES:
        centrado(doc, a, 12, despues=0)
    centrado(doc, "Para obtener el título de", 11, despues=0)
    centrado(doc, "Ingeniería en Desarrollo de Software", 12, bold=True, despues=36)
    centrado(doc, FECHA, 11, despues=0)


def resumen(doc):
    titulo_sin_indice(doc, "Resumen", nueva_pagina=True)
    p(doc, "Las enfermedades del corazón son la primera causa de muerte en México: en 2023 "
      "ocasionaron 189 210 defunciones (INEGI, 2024). El electrocardiograma es el estudio con el "
      "que se detectan primero, pero en muchas clínicas todavía sale impreso en papel y su lectura "
      "depende de que haya un médico con experiencia disponible. La precisión mediana con que los "
      "médicos interpretan un electrocardiograma es de 54 %, y la de los cardiólogos, de 74.9 % "
      "(Cook et al., 2020). Este reporte describe CardioDetect, un prototipo que toma la "
      "fotografía de esa hoja, reconstruye las doce derivaciones como señal en milivoltios y "
      "segundos, mide lo que el electrocardiógrafo imprime en el encabezado (frecuencia, PR, QRS, "
      "QT y ejes) y propone uno de cuatro diagnósticos: infarto agudo de miocardio, latido "
      "anormal, historial de infarto o normal. La propuesta nunca llega sola al paciente: el "
      "médico la autoriza, la rechaza o la corrige (esquema *Human-in-the-Loop*).")
    p(doc, "El sistema se construyó en cuatro componentes: un servicio de inteligencia artificial "
      "en Python con XGBoost, una API REST en Node.js con PostgreSQL, un panel web en React para "
      "el médico y una aplicación Android en React Native para el paciente. Todo opera en "
      "Microsoft Azure. El trabajo se organizó con Scrum y con contratos de integración "
      "definidos antes de programar. El modelo se entrenó con 927 imágenes del conjunto de datos "
      "de Khan y Hussain (2021), que resultaron ser 490 electrocardiogramas distintos. Evaluado "
      "con cada electrocardiograma una sola vez, obtuvo una exactitud de 0.903 ± 0.019 en "
      "validación cruzada repetida y una sensibilidad de 0.60 para el infarto agudo, su punto "
      "débil, porque el conjunto sólo tiene 30 infartos distintos. Con 20 fotografías "
      "reales subidas desde la aplicación, las dos que no eran electrocardiogramas se rechazaron y "
      "14 de 18 hojas se leyeron en su formato correcto. Frente a lo que imprimió el "
      "electrocardiógrafo, la frecuencia difirió en unos 3 latidos por minuto y el QRS en unos "
      "10 ms. Se aplicaron tres encuestas (dos a médicos y una a población general) y dos "
      "entrevistas, y se ejecutan 512 pruebas "
      "automatizadas. El prototipo demuestra que una fotografía basta para ofrecer al médico un "
      "prediagnóstico interpretable; su alcance clínico sigue limitado a cuatro clases y a un "
      "conjunto de datos de un solo hospital.")
    p(doc, "**Palabras clave:** electrocardiograma, inteligencia artificial, digitalización de "
      "señales, XGBoost, validación médica, telemedicina.")
    salto(doc)


def abstract(doc):
    titulo_sin_indice(doc, "Abstract")
    p(doc, "Heart disease is the leading cause of death in Mexico: in 2023 it caused 189,210 "
      "deaths (INEGI, 2024). The electrocardiogram is the first test used to detect it, but in "
      "many clinics it is still printed on paper, and reading it depends on an experienced "
      "physician being available. Physicians interpret electrocardiograms with a median accuracy "
      "of 54%, and cardiologists with 74.9% (Cook et al., 2020). This report describes "
      "CardioDetect, a prototype that takes a photograph of that sheet, rebuilds the twelve leads "
      "as a signal in millivolts and seconds, measures what the electrocardiograph prints in its "
      "header (rate, PR, QRS, QT and axes) and proposes one of four diagnoses: acute myocardial "
      "infarction, abnormal heartbeat, history of infarction or normal. The proposal never "
      "reaches the patient on its own: the physician approves, rejects or corrects it "
      "(Human-in-the-Loop).")
    p(doc, "The system was built as four components: a Python artificial intelligence service "
      "with XGBoost, a Node.js REST API with PostgreSQL, a React web dashboard for the physician "
      "and a React Native Android app for the patient, all running on Microsoft Azure. The work "
      "was organized with Scrum and with integration contracts defined before coding. The model "
      "was trained on 927 images from the Khan and Hussain (2021) dataset, which turned out to be "
      "490 distinct electrocardiograms. Evaluated with each electrocardiogram only once, it "
      "reached an accuracy of 0.903 ± 0.019 in repeated cross-validation and a sensitivity of "
      "0.60 for acute infarction, its weak point, because the dataset holds only 30 distinct "
      "infarctions. With 20 real photographs uploaded from the app, the two that were not "
      "electrocardiograms were rejected and 14 of 18 sheets were read in their correct layout. "
      "Against the values printed by the electrocardiograph, heart rate differed by about 3 beats "
      "per minute and QRS duration by about 10 ms. Three surveys (two of physicians and one of "
      "the general public) and two interviews were carried out, and 512 automated tests run on "
      "every change. The prototype shows that a "
      "photograph is enough to give the physician an interpretable pre-diagnosis; its clinical "
      "scope is still limited to four classes and to a dataset from a single hospital.")
    p(doc, "**Keywords:** electrocardiogram, artificial intelligence, signal digitization, "
      "XGBoost, human-in-the-loop, telemedicine.")
    salto(doc)


def indices(doc):
    titulo_sin_indice(doc, "Índice")
    indice(doc)
    salto(doc)
    titulo_sin_indice(doc, "Índice de tablas")
    indice_de(doc, "Tabla")
    salto(doc)
    titulo_sin_indice(doc, "Índice de figuras")
    indice_de(doc, "Figura")
