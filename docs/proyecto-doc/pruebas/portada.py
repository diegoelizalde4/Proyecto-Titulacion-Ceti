# -*- coding: utf-8 -*-
"""Portada, indice, proposito y estrategia general (secciones 1 y 2)."""
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from doclib import (COVER_PNG, caption, h1, h1_sin_indice, h2, note, page_break,
                    para, table, toc)

FECHA = "6 de noviembre de 2026"
VERSION = "Versión 1.3"


def build(doc):
    _portada(doc)
    _indice(doc)
    _proposito(doc)
    _estrategia(doc)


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

    line("CardioDetect", 26, bold=True, space_after=4)
    line("Pruebas de Software", 20, bold=True, space_after=8)
    line("Evidencias de las pruebas unitarias, de integración y de sistema, y estrategia "
         "de pruebas de aceptación", 12, space_after=22)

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
    note(doc, "El índice se genera a partir de los títulos del documento. Si se modifica el "
              "contenido, haga clic sobre la tabla y pulse F9 para actualizar los números de "
              "página.")
    doc.add_paragraph()
    toc(doc)
    page_break(doc)


def _proposito(doc):
    h1(doc, "1. Propósito y alcance")
    para(doc,
         "Este documento reúne las evidencias de las pruebas que el equipo aplicó a CardioDetect "
         "y explica por qué se diseñaron así. Cubre tres contextos: pruebas unitarias, pruebas de "
         "integración y pruebas de usuario o aceptación. Para los dos primeros hay evidencia "
         "ejecutable en el repositorio. Las pruebas de aceptación con médicos todavía no se han "
         "realizado, así que para ese contexto el documento plantea la estrategia y los casos de "
         "prueba que se aplicarán.")
    para(doc,
         "Además de los tres contextos pedidos, se documentan la prueba de humo, las pruebas de "
         "sistema, el catálogo de casos de prueba, la matriz de trazabilidad y la automatización "
         "con GitHub Actions y Postman.")

    h2(doc, "1.1 Qué cambió en las versiones 1.1, 1.2 y 1.3")
    para(doc,
         "La versión 1.0 de este documento, del mismo 17 de septiembre, dejó como propuestas "
         "varias pruebas que no dependían de personas ajenas al equipo ni de credenciales de "
         "producción. Ese mismo día las implementamos y ejecutamos. Se añadieron 110 pruebas "
         "automatizadas: unitarias de cifrado, bloqueo, edad, anomalías y pantallas de la app; "
         "control de acceso entre médicos; recetas; contrato del almacén contra PostgreSQL 16; "
         "almacenamiento contra el emulador de Azure; integración con el contenedor real de la "
         "IA; contrato OpenAPI; dos pruebas de navegador con Playwright; la colección de Postman "
         "y el script de humo.")
    para(doc,
         "Esas pruebas encontraron cinco defectos reales, descritos en las secciones 3, 4, 5 y 10. El "
         "más grave no estaba en el sistema sino en el flujo de GitHub Actions: su archivo nunca "
         "fue YAML válido, así que el CI no se había ejecutado jamás. La versión 1.0 afirmaba lo "
         "contrario y esta versión lo corrige.")
    para(doc,
         "La versión 1.2, del 5 de octubre, corrige la evidencia del desempeño del modelo. El 27 "
         "de septiembre una evaluación extendida encontró que el conjunto de datos repite "
         "archivos: sus 927 imágenes son 490 electrocardiogramas distintos. Las particiones por "
         "imagen ponían copias de la prueba en el entrenamiento, así que las cifras de la sección "
         "6.1 estaban infladas. La sección presenta ahora la evaluación con cada "
         "electrocardiograma una sola vez, y el caso CP-28, que pedía una sensibilidad para "
         "infarto de al menos 0.95, pasa a fallido: sin copias es de 0.60.")
    para(doc,
         "La versión 1.3, del 6 de noviembre, registra lo que pasó después sin cambiar las "
         "ejecuciones descritas en las secciones 3 a 10, que siguen siendo las del 17 de "
         "septiembre. Las suites crecieron con cada ronda de cambios hasta 512 pruebas "
         "automatizadas: 150 del módulo de IA, 222 del backend, 69 de la web y 71 de la app. La "
         "integración continua corrió por primera vez en GitHub después de la corrección del "
         "archivo; estuvo en rojo del 24 de septiembre al 5 de octubre por una prueba de "
         "Playwright que buscaba un enlace ambiguo tras el rediseño de la lista de pacientes, un "
         "defecto de la prueba y no de la aplicación, y desde el 5 de octubre pasa sus ocho "
         "trabajos. El caso CP-28 sigue fallido porque el modelo no se ha reentrenado. La "
         "ventana de aceptación con el aplicativo se fijó del 19 al 30 de octubre; al 6 de "
         "noviembre sus resultados no están registrados en el repositorio, así que la sección 7 "
         "conserva los casos como propuestos.")

    h2(doc, "1.2 Cómo se obtuvo la evidencia")
    para(doc,
         "Las cifras no se copiaron de reportes anteriores. El 17 de septiembre de 2026 ejecutamos "
         "todas las suites en la computadora de desarrollo, con Windows 10, Docker Desktop, un "
         "PostgreSQL 16 y el emulador Azurite en contenedores, y la imagen de la IA que se "
         "desplegó en Azure. Los resultados de robustez, rendimiento y desempeño del modelo "
         "proceden de los reportes que generaron los scripts de validación de la IA en junio de "
         "2026, y las verificaciones en Azure, de las bitácoras del 13 de septiembre.")
    table(doc,
          ["Suite", "Herramienta", "Pruebas", "Resultado"],
          [["Módulo de IA", "pytest + pytest-cov", "94", "94 aprobadas; cobertura 60 %"],
           ["Backend", "Vitest + Supertest; PostgreSQL 16 y Azurite", "150", "148 aprobadas y 2 "
            "omitidas (a); cobertura 83 %"],
           ["Backend con la IA real", "Vitest contra el contenedor web-ia", "2", "2 aprobadas"],
           ["Backend (BDD)", "Cucumber", "3 escenarios, 19 pasos", "3 aprobados"],
           ["Web", "Vitest + Testing Library", "13", "13 aprobadas; cobertura 50 %"],
           ["Web en navegador", "Playwright (Chromium)", "2", "2 aprobadas"],
           ["App móvil", "Jest + Testing Library", "21", "21 aprobadas; cobertura 21 %"],
           ["**Total de pruebas**", "", "**283**", "**283 aprobadas, 0 fallidas** (b)"],
           ["API por la red", "Postman + Newman", "34 peticiones", "49 aserciones aprobadas"],
           ["Humo en local", "infra/azure/humo.ps1", "8 comprobaciones", "7 correctas, **1 "
            "falla** (sección 5.3)"]],
          widths=[3.3, 5.2, 2.9, 4.5], size=8.5)
    caption(doc, "Tabla 1. Ejecución del 17 de septiembre de 2026. (a) Las 2 omitidas son las de "
                 "la IA real, que sólo corren con ella y figuran en la fila siguiente. (b) Dos "
                 "pruebas están marcadas como fallo esperado: pasan mientras el defecto que "
                 "documentan siga presente (secciones 3.5 y 4.2).")

    h2(doc, "1.3 Estado de cada tipo de prueba")
    para(doc,
         "La tabla siguiente resume qué se hizo y qué falta. «Realizada» significa que existe "
         "evidencia ejecutable o una bitácora con fecha. «Parcial» indica que la prueba existe "
         "pero no cubre todo su alcance. «Propuesta» quiere decir que aún no se ha ejecutado.")
    table(doc,
          ["Tipo de prueba", "Estado", "Evidencia principal", "Sección"],
          [["Unitarias y TDD", "Realizada", "127 pruebas en cuatro componentes, con cobertura "
            "medida", "3"],
           ["Integración", "Realizada", "151 pruebas y 3 escenarios BDD; PostgreSQL 16, Azurite, "
            "IA real y contrato OpenAPI", "4"],
           ["Humo", "Realizada", "Paso en CI; verificación en Azure del 13 de septiembre; "
            "humo.ps1 en local", "5"],
           ["Sistema", "Parcial", "Modelo, robustez, rendimiento, Playwright; falta la punta a "
            "punta en Azure con autenticador, carga y seguridad", "6"],
           ["Usuario o aceptación", "Propuesta", "Sin sesiones con médicos; protocolo, criterios "
            "y 14 casos", "7"],
           ["Casos de prueba y matriz", "Realizada", "51 casos y matriz de trazabilidad", "8 y 9"],
           ["GitHub Actions", "Corregida", "El flujo era inválido y nunca corrió; ahora tiene 8 "
            "trabajos, aún sin ejecutarse en GitHub", "10.1"],
           ["Postman", "Realizada", "34 peticiones y 49 aserciones con Newman", "10.2"]],
          widths=[3.6, 2.2, 8.6, 1.5], size=9)
    caption(doc, "Tabla 2. Estado de las pruebas por tipo.")


def _estrategia(doc):
    h1(doc, "2. Estrategia general de pruebas")
    para(doc,
         "CardioDetect tiene cuatro componentes: el servicio de IA en Python, el backend en "
         "Node.js con Express, la aplicación web en React y la aplicación móvil del paciente en "
         "React Native con Expo. Se comunican por HTTP con contratos escritos en "
         "docs/api/openapi.yaml y docs/api/ia-openapi.yaml. La estrategia de pruebas sigue esa "
         "división: cada componente tiene su propia suite y los contratos marcan dónde empiezan "
         "las pruebas de integración.")

    h2(doc, "2.1 Niveles y herramientas")
    table(doc,
          ["Nivel", "IA (Python)", "Backend (Node)", "Web (React)", "Móvil (Expo)"],
          [["Unitaria", "pytest", "Vitest", "Vitest + Testing Library", "Jest + Testing Library"],
           ["Integración", "pytest + TestClient de FastAPI", "Vitest + Supertest; PostgreSQL 16; "
            "Azurite; IA real; Cucumber; Newman", "Vitest con API simulada", "Jest con red simulada"],
           ["Humo", "Paso de CI con Docker y curl", "humo.ps1", "humo.ps1", "Instalación del APK"],
           ["Sistema", "Scripts de validación, robustez y CV repetida",
            "e2e-v2.ps1 contra Azure", "Playwright; e2e-v2.ps1", "Prueba en Galaxy M35"],
           ["Aceptación", "No aplica por separado", "Propuesta (sección 7)",
            "Propuesta (sección 7)", "Propuesta (sección 7)"]],
          widths=[2.3, 3.4, 3.6, 3.3, 3.3], size=8.5)
    caption(doc, "Tabla 3. Herramientas de prueba por nivel y componente.")

    h2(doc, "2.2 Por qué esta distribución")
    para(doc,
         "Seguimos la forma de pirámide que describe Cohn (2009): muchas pruebas unitarias, "
         "rápidas y baratas, un número menor de pruebas de integración y pocas de sistema. La "
         "razón práctica es que el proyecto lo programa en los hechos una sola persona. Una "
         "prueba unitaria que falla señala el módulo exacto; una prueba de punta a punta que falla "
         "obliga a revisar cuatro componentes y la nube.")
    para(doc,
         "Hubo dos excepciones deliberadas. En el backend pesan más las pruebas de integración que "
         "las unitarias, porque casi toda su lógica consiste en validar peticiones, aplicar "
         "permisos por rol y guardar datos; probar esas funciones aisladas diría poco. En el módulo "
         "de IA, las pruebas de código no bastan para saber si el modelo sirve. Por eso se "
         "complementaron con pruebas de sistema sobre el conjunto de datos completo, que miden "
         "sensibilidad por clase y tolerancia a fotografías degradadas.")
    para(doc,
         "La inteligencia artificial se sustituyó por un doble de prueba en las pruebas del "
         "backend. El servicio real tarda cerca de 20 segundos en arrancar y medio segundo por "
         "imagen, y su resultado depende del modelo entrenado. Con el doble, las pruebas del "
         "backend comprueban la orquestación y no la calidad del modelo, que se mide aparte.")

    h2(doc, "2.3 Criterios de entrada y salida")
    para(doc,
         "Un cambio entra a pruebas cuando compila y pasa la verificación de tipos de TypeScript "
         "(npm run typecheck). Sale de pruebas cuando las cinco suites terminan sin fallos en el "
         "flujo de GitHub Actions. Para un despliegue a Azure se añadió un criterio más: la prueba "
         "de humo posterior debe responder con el modelo cargado y con la contraseña sola sin "
         "abrir sesión. Para la entrega final, la sección 7.3 fija los criterios de aceptación.")
