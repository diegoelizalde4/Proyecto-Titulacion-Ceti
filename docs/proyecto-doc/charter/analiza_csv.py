# -*- coding: utf-8 -*-
"""Tabula las respuestas de las dos encuestas."""
import collections
import csv
import io
import os
import sys

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos-encuestas")
FILES = [("MEDICOS", "encuesta-A-medicos.csv"),
         ("GENERAL", "encuesta-B-general.csv")]

out = io.StringIO()
for tag, fname in FILES:
    path = os.path.join(BASE, fname)
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    header, data = rows[0], [r for r in rows[1:] if any(c.strip() for c in r)]
    print("=" * 78, file=out)
    print("%s  ·  %s  ·  n = %d  ·  %d columnas" % (tag, fname, len(data), len(header)),
          file=out)
    print("=" * 78, file=out)
    for i, q in enumerate(header):
        if i == 0:
            continue
        vals = [r[i].strip() for r in data if i < len(r)]
        counts = collections.Counter(v for v in vals if v)
        blank = sum(1 for v in vals if not v)
        print("\n[%02d] %s" % (i, q.strip()), file=out)
        if len(counts) > 8 or max(len(k) for k in counts) > 45:
            print("    (respuesta abierta, %d respuestas)" % sum(counts.values()), file=out)
            for v in vals:
                if v:
                    print("      - " + v, file=out)
        else:
            total = sum(counts.values())
            for k, c in counts.most_common():
                print("      %-45s %3d  (%4.1f%%)" % (k, c, 100.0 * c / total), file=out)
        if blank:
            print("      (sin respuesta: %d)" % blank, file=out)
    print(file=out)

txt = out.getvalue()
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "encuestas.txt")
with open(dest, "w", encoding="utf-8") as fh:
    fh.write(txt)
# La consola de Windows usa cp1252 y no traga todos los caracteres del volcado.
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
print(txt)
print("Volcado escrito en:", dest)
