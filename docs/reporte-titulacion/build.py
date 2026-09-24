# -*- coding: utf-8 -*-
"""Genera el reporte de titulación (modalidad: reporte de proyecto o prototipo de
aplicación del conocimiento) según la sección 4.1 de la Guía de estilo de los
documentos de titulación del CETI.

    ai/.venv/Scripts/python.exe docs/reporte-titulacion/build.py
    powershell -File docs/reporte-titulacion/actualizar_indice_y_pdf.ps1

El primero escribe el .docx; el segundo abre el documento en Word, actualiza el
índice, las listas de tablas y figuras y los números de página, y exporta el PDF."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cap1, cap2, cap3, cap4, cierre, introduccion, preliminares  # noqa: E402
from doclib import HERE, nuevo  # noqa: E402

SALIDA = os.path.join(HERE, "CardioDetect_Reporte_de_Proyecto.docx")


def main():
    doc = nuevo()
    for parte in (preliminares, introduccion, cap1, cap2, cap3, cap4, cierre):
        parte.build(doc)
    try:
        doc.save(SALIDA)
        print("Guardado:", SALIDA)
    except PermissionError:
        alt = SALIDA.replace(".docx", "_NUEVO.docx")
        doc.save(alt)
        print("El .docx está abierto en Word; guardado como", alt)


if __name__ == "__main__":
    main()
