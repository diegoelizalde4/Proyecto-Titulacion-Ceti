# -*- coding: utf-8 -*-
"""Cifras de la última ejecución de las suites (21/09/2026). Actualizar aquí al volver a correrlas."""

PRUEBAS_INTRO = ("Estas son las cifras de la ejecución completa del 21 de septiembre de 2026, en la "
                 "computadora de desarrollo. Desde el 17 de septiembre, cuando se escribió el "
                 "Documento de Pruebas con 283, cada ronda de cambios agregó pruebas nuevas.")

PRUEBAS_FILAS = [
    ["Servicio de IA (pytest)", "127", "Todas aprobadas"],
    ["Backend (Vitest y supertest)", "196", "194 aprobadas y 2 omitidas"],
    ["Plataforma web (Vitest)", "54", "Todas aprobadas"],
    ["App móvil (Jest)", "65", "Todas aprobadas"],
    ["**Total**", "**442**", "**440 aprobadas**"],
]

PRUEBAS_NOTA = ("Las dos pruebas omitidas del backend necesitan el servicio de IA en ejecución y se "
                "activan con la variable IA_TEST_URL. Una prueba de la app superó su tiempo límite "
                "de cinco segundos cuando la computadora estaba ocupada con las demás suites, y pasó "
                "al repetirla sola; se registra como prueba inestable. Los escenarios de Cucumber y "
                "las pruebas de Playwright no se repitieron en esta ejecución; su último resultado, "
                "del 17 de septiembre, fue 3 y 2 aprobadas.")
