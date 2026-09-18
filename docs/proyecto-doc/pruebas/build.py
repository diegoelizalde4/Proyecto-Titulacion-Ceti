# -*- coding: utf-8 -*-
"""Genera el documento de Pruebas de Software de CardioDetect.

Uso:  py build.py [ruta_salida.docx]
Se ejecuta con el venv de ai/ (python-docx).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import doclib
import portada
import unitarias
import integracion
import sistema
import aceptacion
import casos
import automatizacion
import cierre

OUT = (sys.argv[1] if len(sys.argv) > 1
       else r"D:\Proyecto Ceti\docs\proyecto-doc\CardioDetect_Pruebas.docx")


def main():
    doc = doclib.new_doc()
    portada.build(doc)
    unitarias.build(doc)
    integracion.build(doc)
    sistema.build(doc)
    aceptacion.build(doc)
    casos.build(doc)
    automatizacion.build(doc)
    cierre.build(doc)
    doclib.resolver_referencias(doc)
    destino = OUT
    try:
        doc.save(destino)
    except PermissionError:
        # El .docx esta abierto en Word; se escribe a un nombre alterno para no perder el build.
        raiz, ext = os.path.splitext(OUT)
        destino = raiz + "_NUEVO" + ext
        doc.save(destino)
        print("AVISO: el archivo destino esta abierto en Word.")
    print("OK ->", destino)
    print("parrafos:", len(doc.paragraphs), "| tablas:", len(doc.tables))


if __name__ == "__main__":
    main()
