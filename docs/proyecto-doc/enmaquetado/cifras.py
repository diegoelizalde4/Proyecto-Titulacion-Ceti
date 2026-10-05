# -*- coding: utf-8 -*-
"""Cifras de la última ejecución de las suites (05/10/2026). Actualizar aquí al volver a correrlas."""

PRUEBAS_INTRO = ("Estas son las cifras de la ejecución completa del 5 de octubre de 2026, en la "
                 "computadora de desarrollo, con los mismos comandos que la integración continua. "
                 "Desde el 17 de septiembre, cuando se escribió el Documento de Pruebas con 283, "
                 "cada ronda de cambios agregó pruebas nuevas.")

PRUEBAS_FILAS = [
    ["Servicio de IA (pytest)", "150", "Todas aprobadas; cobertura 64 %"],
    ["Backend (Vitest y supertest)", "224", "222 aprobadas y 2 omitidas"],
    ["Plataforma web (Vitest)", "69", "Todas aprobadas"],
    ["App móvil (Jest)", "71", "Todas aprobadas"],
    ["**Total**", "**514**", "**512 aprobadas**"],
]

PRUEBAS_NOTA = ("Las dos pruebas omitidas del backend necesitan el servicio de IA en ejecución y se "
                "activan con la variable IA_TEST_URL. Dos pruebas de la app superaron su tiempo límite "
                "de cinco segundos cuando la computadora estaba ocupada con otras tareas, y pasaron "
                "al repetirlas solas; se registran como pruebas inestables. En la misma ejecución "
                "pasaron los 3 escenarios de Cucumber y las 2 pruebas de Playwright.")
