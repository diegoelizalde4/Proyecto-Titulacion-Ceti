#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera CardioDetect_Enmaquetado.docx siguiendo la estructura de la
"Guia para creacion de enmaquetado": Ingenieria y Desarrollo (cinco temas
cada una), mas Calidad e Implementacion (cuatro temas cada una), resumen
general y tabla de evidencias.

Uso:  py build.py     (o con el venv: ../../../ai/.venv/Scripts/python.exe build.py)

Las imagenes salen de ../assets/png/. Si faltan, regenerarlas antes con
../make_assets.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import docxlib
import portada
import parte1
import parte2
import parte3
import parte4
import cierre

portada.build()
parte1.build()
parte2.build()
parte3.build()
parte4.build()
cierre.build()

HERE = os.path.dirname(os.path.abspath(__file__))
destino = os.path.join(HERE, "..", "CardioDetect_Enmaquetado.docx")
escrito = docxlib.save(destino)

s = docxlib.stats()
print("DOCX escrito:", os.path.abspath(escrito))
print(f"Figuras: {s['figuras']} · Tablas: {s['tablas']}")
