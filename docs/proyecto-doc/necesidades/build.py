# -*- coding: utf-8 -*-
"""Genera el documento de Necesidades del Proyecto de CardioDetect.

Uso:  py build.py [ruta_salida.docx]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import doclib
import metodologicas
import funcionales
import operativas
import portada
import prioridad

OUT = (sys.argv[1] if len(sys.argv) > 1
       else r"D:\Proyecto Ceti\docs\proyecto-doc\CardioDetect_Necesidades.docx")


def main():
    doc = doclib.new_doc()
    portada.build(doc)
    metodologicas.build(doc)
    funcionales.build(doc)
    operativas.build(doc)
    prioridad.build(doc)
    destino = OUT
    try:
        doc.save(destino)
    except PermissionError:
        # El .docx esta abierto en Word; se escribe a un nombre alterno para no perder el build.
        raiz, ext = os.path.splitext(OUT)
        destino = raiz + "_NUEVO" + ext
        doc.save(destino)
        print("AVISO: el archivo destino esta abierto en Word.")
        print("       Cierra Word y vuelve a ejecutar para escribir al nombre canonico.")
    print("OK ->", destino)
    print("parrafos:", len(doc.paragraphs), "| tablas:", len(doc.tables))


if __name__ == "__main__":
    main()
