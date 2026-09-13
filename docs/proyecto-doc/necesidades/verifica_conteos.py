# -*- coding: utf-8 -*-
"""Cuenta las necesidades y sus prioridades directamente del docx generado."""
import collections
import os
import re
import sys

import docx

BASE = r"D:\Proyecto Ceti\docs\proyecto-doc"
CANON = os.path.join(BASE, "CardioDetect_Necesidades.docx")
ALTERNO = os.path.join(BASE, "CardioDetect_Necesidades_NUEVO.docx")

# Si el generador cayo al nombre alterno (Word tenia abierto el canonico), se lee el mas reciente.
ruta = sys.argv[1] if len(sys.argv) > 1 else CANON
if len(sys.argv) == 1 and os.path.exists(ALTERNO):
    if not os.path.exists(CANON) or os.path.getmtime(ALTERNO) > os.path.getmtime(CANON):
        ruta = ALTERNO
print("Leyendo:", os.path.basename(ruta), "\n")

d = docx.Document(ruta)

vistos = {}
for t in d.tables:
    for row in t.rows:
        cells = [c.text.strip() for c in row.cells]
        if not cells:
            continue
        m = re.fullmatch(r"N-(M|F|IA|D|I|S|E|C|A)\d{2}", cells[0])
        if not m and len(cells) >= 5:
            m = re.fullmatch(r"N-(M|F|IA|D|I|S|E|C|A)\d{2}", cells[0].replace("*", ""))
        if m and len(cells) >= 5:
            prio = cells[4].replace("*", "").strip()
            vistos[cells[0].replace("*", "")] = (m.group(1), prio)

por_cat = collections.defaultdict(lambda: collections.Counter())
for nid, (cat, prio) in vistos.items():
    por_cat[cat][prio] += 1

orden = ["M", "F", "IA", "D", "I", "S", "E", "C", "A"]
tot = collections.Counter()
print("%-6s %11s %11s %11s %7s" % ("CAT", "Bloqueante", "Importante", "Posterior", "Total"))
for c in orden:
    cc = por_cat[c]
    n = sum(cc.values())
    print("%-6s %11d %11d %11d %7d"
          % ("N-" + c, cc["Bloqueante"], cc["Importante"], cc["Posterior"], n))
    tot.update(cc)
print("%-6s %11d %11d %11d %7d"
      % ("TOTAL", tot["Bloqueante"], tot["Importante"], tot["Posterior"], sum(tot.values())))

otras = [k for k, v in vistos.items()
         if v[1] not in ("Bloqueante", "Importante", "Posterior")]
if otras:
    print("\n!! prioridad no reconocida:", [(k, vistos[k][1]) for k in otras])
print("\nIDs detectados:", len(vistos))
