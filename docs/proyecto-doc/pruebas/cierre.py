# -*- coding: utf-8 -*-
"""Seccion 11 (resultados y plan) y referencias."""
from docx.shared import Cm

from doclib import caption, h1, h2, para, table


def build(doc):
    _resultados(doc)
    _plan(doc)
    _referencias(doc)


def _resultados(doc):
    h1(doc, "11. Resultados consolidados y plan de pruebas pendiente")
    h2(doc, "11.1 Resultados")
    table(doc,
          ["Tipo de prueba", "Ejecutadas", "Aprobadas", "Defectos o pendientes", "Fecha"],
          [["Unitarias", "127", "127", "1 defecto documentado (RF-M05)", "17/09/2026"],
           ["Integración", "151", "151", "1 defecto documentado (tiempo límite de la IA); 2 "
            "errores del contrato corregidos", "17/09/2026"],
           ["BDD (escenarios)", "3", "3", "—", "17/09/2026"],
           ["API por la red (Newman)", "49 aserciones", "49", "Sin ejecutar contra Azure",
            "17/09/2026"],
           ["Humo en local (humo.ps1)", "8", "7", "HU-07: X-Powered-By", "17/09/2026"],
           ["Humo tras despliegue en Azure", "5", "5", "—", "13/09/2026"],
           ["Sistema: navegador (Playwright)", "2", "2", "—", "17/09/2026"],
           ["Sistema: desempeño del modelo", "Validación 5 × 5 con 490 ECG distintos",
            "Exactitud 0.903", "Sensibilidad MI 0.60 (CP-28)", "27/09/2026"],
           ["Sistema: robustez", "32 condiciones × 12 imágenes", "31 con calibración ≥ 83 %",
            "1 fallida (rotación 12°)", "16/06/2026"],
           ["Sistema: rendimiento", "150 imágenes", "p95 534 ms", "Sin prueba de carga",
            "16/06/2026"],
           ["Sistema: punta a punta en Azure", "1 script", "Versión sin 2FA aprobada",
            "Versión con 2FA pendiente", "12/09/2026"],
           ["CI (GitHub Actions)", "8 trabajos", "Sintaxis válida; en verde desde el 05/10/2026",
            "Al 17/09 nunca se había ejecutado; en rojo del 24/09 al 05/10 por una prueba de "
            "Playwright (sección 1.1)", "17/09/2026"],
           ["Aceptación", "0", "—", "14 casos propuestos", "—"]],
          widths=[4.1, 3.0, 2.9, 4.1, 1.8], size=8.5)
    caption(doc, "Tabla 36. Resultados consolidados de las pruebas.")
    para(doc,
         "La evidencia sostiene cuatro afirmaciones. Cada componente hace lo especificado en sus "
         "unidades y en sus interfaces, con 283 pruebas automatizadas en verde y cobertura medida. "
         "Lo que se prueba en memoria vale también en PostgreSQL y Blob Storage, porque las mismas "
         "aserciones pasan contra ambas implementaciones. El modelo clasifica bien el conjunto de "
         "datos con el que se entrenó y no omite infartos en ninguna de las 25 particiones. Y el "
         "flujo HITL funciona en un navegador real, desde el primer acceso con autenticador hasta "
         "la autorización del prediagnóstico.")
    para(doc,
         "Implementar las pruebas propuestas tuvo un efecto que conviene destacar: en un solo día "
         "aparecieron cinco defectos que ninguna prueba anterior veía. Uno de ellos, el flujo de "
         "CI inválido, invalidaba una afirmación de la versión 1.0 de este documento.")
    para(doc,
         "La evidencia todavía no sostiene otras tres afirmaciones. No sabemos si el modelo "
         "conserva su desempeño con fotografías tomadas en consulta. No sabemos cómo se comporta "
         "el sistema con varios usuarios a la vez. Y, sobre todo, no sabemos si los médicos lo "
         "aceptan y si revisan el prediagnóstico con cuidado o lo autorizan por inercia. Las "
         "pruebas pendientes se ordenaron para responder esas preguntas.")


def _plan(doc):
    h2(doc, "11.2 Plan de pruebas pendiente")
    para(doc,
         "El plan respeta la fase F8 del plan de desarrollo, de noviembre a diciembre de 2026, y "
         "coloca antes lo que desbloquea a lo demás. Lo que se completó el 17 de septiembre salió "
         "de la lista. La prueba de aceptación va al final porque exige que las correcciones ya "
         "estén desplegadas.")
    table(doc,
          ["Orden", "Actividad", "Casos", "Periodo propuesto", "Requisito previo"],
          [["1", "Subir los cambios y confirmar la primera ejecución verde del CI en GitHub; "
            "proteger la rama master", "GA-06, GA-07", "22 – 26 sep", "—"],
           ["2", "Corregir los defectos encontrados: tiempo límite de la IA, nombre y vía en las "
            "recetas de la app, encabezado X-Powered-By", "CP-37b, CP-45, CP-50", "22 sep – 3 oct",
            "—"],
           ["3", "Añadir el paso HITL a e2e-v2.ps1 y ejecutarlo con autenticador; humo.ps1 contra "
            "Azure", "CP-42, SP-01, HU-01 a 08", "29 sep – 10 oct", "Autenticador configurado y "
            "autorización para Azure"],
           ["4", "Pruebas de pantallas restantes de la app y documentar en OpenAPI notas, archivos, "
            "perfil, horario y citas", "—", "6 – 17 oct", "—"],
           ["5", "Pruebas de seguridad", "SP-04 a 06", "20 – 31 oct", "Paso 2 terminado"],
           ["6", "Validación externa con fotos de celular y prueba de carga", "SP-02, SP-03",
            "3 – 14 nov", "50 fotos etiquetadas por un cardiólogo"],
           ["7", "Piloto de instrumentos de aceptación", "N-M12, N-M13", "3 – 14 nov",
            "Cuestionario de confianza redactado"],
           ["8", "Prueba de aceptación con médicos y pacientes", "UAT-M01 a M08, UAT-P01 a P06",
            "17 – 28 nov", "Pasos 2, 3 y 7 terminados"],
           ["9", "Corrección de defectos y repetición de casos afectados", "Según bitácora",
            "1 – 12 dic", "Decisión de la [[tabla:decision]]"]],
          widths=[1.2, 5.3, 3.3, 2.6, 3.5], size=8.5)
    caption(doc, "Tabla 37. Plan de pruebas pendiente.")


def _referencias(doc):
    h1(doc, "Referencias")
    refs = [
        "Bangor, A., Kortum, P. T., & Miller, J. T. (2008). An empirical evaluation of the "
        "System Usability Scale. *International Journal of Human-Computer Interaction, 24*(6), "
        "574–594. https://doi.org/10.1080/15230500802205776",
        "Beck, K. (2003). *Test-driven development: By example*. Addison-Wesley.",
        "Brooke, J. (1996). SUS: A \"quick and dirty\" usability scale. En P. W. Jordan, B. "
        "Thomas, B. A. Weerdmeester, & I. L. McClelland (Eds.), *Usability evaluation in "
        "industry* (pp. 189–194). Taylor & Francis.",
        "Cohn, M. (2009). *Succeeding with agile: Software development using Scrum*. "
        "Addison-Wesley.",
        "International Organization for Standardization. (2021). *ISO/IEC/IEEE 29119-3:2021. "
        "Software and systems engineering. Software testing. Part 3: Test documentation*. ISO.",
        "Khan, A. H., & Hussain, M. (2021). *ECG images dataset of cardiac patients* (Versión 2) "
        "[Conjunto de datos]. Mendeley Data. https://doi.org/10.17632/gwbz3fsgp8.2",
        "M'Raihi, D., Machani, S., Pei, M., & Rydell, J. (2011). *TOTP: Time-based one-time "
        "password algorithm* (RFC 6238). Internet Engineering Task Force. "
        "https://doi.org/10.17487/RFC6238",
        "Nielsen, J., & Landauer, T. K. (1993). A mathematical model of the finding of "
        "usability problems. En *Proceedings of the INTERACT '93 and CHI '93 Conference on Human "
        "Factors in Computing Systems* (pp. 206–213). ACM. https://doi.org/10.1145/169059.169166",
    ]
    for r in refs:
        p = para(doc, r, align_justify=False)
        p.paragraph_format.left_indent = Cm(1.27)
        p.paragraph_format.first_line_indent = Cm(-1.27)
