# -*- coding: utf-8 -*-
"""Genera el Project Charter actualizado de CardioDetect.

Uso:  python build_charter.py [ruta_salida.docx]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import charter_lib
import part1
import part2
import part3
import part4
import part5

OUT = (sys.argv[1] if len(sys.argv) > 1
       else r"D:\Proyecto Ceti\docs\proyecto-doc\Project Charter CardioDetect.docx")


def main():
    doc = charter_lib.new_doc()
    part1.build(doc)
    part2.build(doc)
    part3.build(doc)
    part4.build(doc)
    part5.build(doc)
    charter_lib.renumerar_referencias(doc)
    doc.save(OUT)
    print("OK ->", OUT)
    print("parrafos:", len(doc.paragraphs), "| tablas:", len(doc.tables))


if __name__ == "__main__":
    main()
