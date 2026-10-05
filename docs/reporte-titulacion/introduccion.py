# -*- coding: utf-8 -*-
"""Introducción y justificación."""
from doclib import h1, p, tabla


def build(doc):
    introduccion(doc)
    justificacion(doc)


def introduccion(doc):
    h1(doc, "Introducción")
    p(doc, "El electrocardiograma (ECG) registra la actividad eléctrica del corazón en doce "
      "derivaciones y es el estudio con el que se detecta primero un infarto o una arritmia. Se "
      "toma en pocos minutos y cuesta poco. Lo difícil es leerlo: la interpretación exige "
      "práctica, y en los hospitales públicos y en las clínicas de primer nivel de México el "
      "trazado suele imprimirse en papel y esperar a que un médico con experiencia lo revise. "
      "Este reporte documenta CardioDetect, el prototipo que el equipo construyó para acortar esa "
      "espera sin quitarle al médico la última palabra.")
    p(doc, "El **tema** del proyecto es la aplicación de inteligencia artificial a la lectura de "
      "electrocardiogramas impresos. El **problema** tiene tres caras. La primera es clínica: un "
      "estudio puede esperar horas o días antes de que alguien lo interprete, y la precisión con "
      "que los médicos lo interpretan es baja y desigual (Cook et al., 2020). La segunda es "
      "tecnológica: las herramientas comerciales de análisis automático trabajan con señales "
      "digitales que las clínicas con electrocardiógrafos antiguos no tienen, o entregan un "
      "resultado sin explicar de dónde sale. La tercera es de seguimiento: las indicaciones y "
      "las recetas llegan al paciente en papel y se pierden. El capítulo I desarrolla el "
      "problema con los datos de las encuestas y entrevistas que el equipo aplicó.")
    p(doc, "El **objetivo** fue desarrollar un sistema que, a partir de una fotografía de la hoja "
      "impresa, proponga un prediagnóstico en cuatro clases, lo presente al médico junto con las "
      "zonas del trazado que lo motivaron y las mediciones del estudio, y registre su decisión "
      "antes de que el paciente vea el resultado. Alrededor de ese flujo se construyó lo "
      "necesario para usarlo en una clínica: expediente, citas, recetas con firma, mensajes y una "
      "aplicación para el paciente.")
    p(doc, "La **metodología** combinó Scrum para organizar el desarrollo en incrementos con "
      "Kanban para la operación diaria, objetivos medibles (OKR) para fijar metas, Design Thinking "
      "para las interfaces y el ciclo DMAIC de Six Sigma para controlar la calidad del modelo. "
      "Antes de programar se congelaron tres contratos: el esquema de la base de datos, la API "
      "REST y la interfaz del servicio de inteligencia artificial. La investigación fue aplicada "
      "y de tipo experimental en su parte técnica, y descriptiva en la parte de campo.")
    p(doc, "Del proyecto **se benefician** tres grupos. El médico recibe los estudios ordenados "
      "por riesgo y una segunda lectura con sus razones. El paciente sube su estudio desde el "
      "teléfono y consulta sus resultados validados, sus recetas y sus citas. La institución "
      "conserva un expediente trazable, con la bitácora de quién validó cada estudio.")
    p(doc, "El **nivel logrado** es el de un prototipo funcional desplegado en la nube. Los cuatro "
      "componentes operan integrados en Microsoft Azure y la aplicación Android se distribuye "
      "como archivo instalable. El sistema no es un dispositivo médico certificado y se presenta "
      "como herramienta de apoyo con fines académicos.")
    p(doc, "El **marco teórico** se apoya en cuatro ideas. El ECG impreso tiene un sistema de "
      "referencia físico (25 mm por segundo y 10 mm por milivoltio), y eso permite reconstruir la "
      "señal a partir de la imagen. Sobre la señal se pueden medir intervalos y amplitudes con "
      "algoritmos clásicos de procesamiento (Pan y Tompkins, 1985; Makowski et al., 2021). Un "
      "clasificador de árboles potenciados como XGBoost aprende bien con datos tabulares de tamaño "
      "moderado y corre en un procesador común (Chen y Guestrin, 2016). Y en medicina la "
      "inteligencia artificial debe proponer y el médico decidir, que es el principio "
      "*Human-in-the-Loop*.")
    p(doc, "El documento se organiza así. El **capítulo I** plantea el problema, los objetivos, "
      "las hipótesis y el estudio de viabilidad. El **capítulo II** reúne el estado del arte, la "
      "teoría que sostiene el proyecto y las tecnologías aplicadas. El **capítulo III** describe "
      "la observación del fenómeno, el cronograma, el diseño y la experimentación de cada etapa y "
      "las pruebas contra los requerimientos. El **capítulo IV** analiza los resultados, describe "
      "la puesta en marcha en Azure y presenta las conclusiones. Al final están las referencias, "
      "un glosario y los anexos.")


def justificacion(doc):
    h1(doc, "Justificación")
    p(doc, "Las enfermedades cardiovasculares son la principal causa de muerte en el mundo. La "
      "Organización Mundial de la Salud estima 17.9 millones de defunciones al año (World Health "
      "Organization, 2021) y la World Heart Federation (2023) registró 20.5 millones en 2021, "
      "contra 12.1 millones en 1990. En México, las enfermedades del corazón causaron 189 210 "
      "defunciones en 2023, la primera causa de muerte del país, y tres de cada cuatro fueron "
      "cardiopatías isquémicas (Instituto Nacional de Estadística y Geografía, 2024). En un infarto "
      "el tiempo decide cuánto músculo se pierde, así que cualquier demora en leer el estudio pesa.")
    p(doc, "La demora tiene una causa medible. En la revisión sistemática de Cook et al. (2020), "
      "la precisión con que se interpreta un ECG fue de 42.0 % en estudiantes de medicina, de "
      "55.8 % en residentes, de 68.5 % en médicos en ejercicio y de 74.9 % en cardiólogos. Hay "
      "pocos especialistas y la lectura del resto es desigual. Un sistema que ordene los estudios "
      "por riesgo y señale dónde está la alteración ayuda a que el médico disponible atienda "
      "primero lo urgente.")
    p(doc, "Las herramientas que existen no cubren el caso de una clínica mexicana con "
      "electrocardiógrafo de papel. PMcardio interpreta fotografías y detecta el infarto por "
      "oclusión con un área bajo la curva de 0.94 (Herman et al., 2024), pero se usa como segunda "
      "opinión en el teléfono del médico y no se integra al expediente. Willem, de Idoven, se "
      "integra a expedientes clínicos, pero necesita la señal digital del equipo. El reto "
      "internacional PhysioNet 2024 se dedicó justamente a digitalizar ECG en papel, porque los "
      "algoritmos existentes no pueden aprender de ellos (Reyna et al., 2024). CardioDetect se "
      "ubica en ese hueco: parte de la fotografía, explica su propuesta y la integra al flujo "
      "clínico completo.")
    p(doc, "El proyecto es **viable** porque usa componentes de bajo costo. El modelo corre en "
      "procesador común, sin tarjeta gráfica, y la infraestructura desplegada gasta unos 40 "
      "dólares al mes, que cubre el crédito de estudiante; a precio de lista costaría entre 57 "
      "y 152 (sección 1.4). Es **relevante** porque el equipo lo contrastó con quienes "
      "viven el problema: en la encuesta a 26 médicos, el 61.5 % dijo no usar ningún software "
      "para los expedientes de sus pacientes cardiológicos, el 69.2 % consideró útil que el "
      "sistema marque las zonas anómalas del trazado y el 92.3 % pidió poder compartir el "
      "expediente con otro colega.")
    p(doc, "La información que produce el sistema sirve para tomar tres decisiones. El médico "
      "decide qué estudio revisar primero, a partir de la cola ordenada por riesgo. Decide "
      "también si confirma, rechaza o corrige la propuesta del modelo, con las mediciones y las "
      "derivaciones marcadas a la vista. La institución, por su parte, puede decidir con cifras "
      "si le conviene la herramienta: la sección 1.4 calcula el costo por estudio según el volumen.")
    tabla(doc, "Beneficiarios del proyecto y lo que reciben",
          ["Beneficiario", "Qué recibe", "Decisión que apoya"],
          [["Médico", "Cola de estudios ordenada por riesgo; prediagnóstico con probabilidad por "
                      "clase, zonas marcadas y mediciones", "Qué atender primero; confirmar o "
                      "corregir el diagnóstico"],
           ["Paciente", "Aplicación para subir el estudio, ver resultados validados, recetas y "
                        "citas; mensajes con su médico", "Seguir el tratamiento; acudir a tiempo"],
           ["Institución", "Expediente trazable, bitácora de validaciones, costo por estudio",
            "Adoptar o no la herramienta"]],
          [3.0, 7.5, 6.0])
