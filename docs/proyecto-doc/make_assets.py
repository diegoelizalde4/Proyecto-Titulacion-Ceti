#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Regenera TODAS las imágenes que consume build_docx.py en assets/png/.

Uso:  py make_assets.py        (luego: py build_docx.py)

Las imágenes de assets/png/ están en .gitignore (política del repo: no versionar
binarios derivados), por lo que hay que regenerarlas tras clonar. Este script las
reconstruye a partir de fuentes que SÍ están versionadas:

  - docs/proyecto-doc/assets/*.svg  -> diagramas del documento
  - web/diseno-figma/*.svg          -> pantallas de la plataforma web (fe-*)
  - mobile/diseno-figma/*.svg       -> pantallas de la app móvil (mob-*)
  - ai/notebooks/*.ipynb            -> gráficas del modelo de IA (nb-*)
  - ai/samples/*.jpg                -> imagen de entrada del pipeline

EXCEPCIÓN: las 4 imágenes del pipeline (ia-capas, ia-calibracion, ia-waveforms,
ia-mi-overlay) provienen de tesina/Recursos/pipeline/, que NO está versionado; por
eso esas .jpg sí se versionan en assets/png/ (excepción en .gitignore) y el script
las respeta si ya existen.

Dependencias:  pip install pymupdf pillow
"""
import base64
import io
import json
import os
import sys

try:
    import pymupdf
    from PIL import Image
except ImportError:
    sys.exit("Faltan dependencias. Instala:  pip install pymupdf pillow")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "assets", "png")
os.makedirs(OUT, exist_ok=True)

_n = [0]


def _save(im, name, fmt="PNG", quality=85):
    path = os.path.join(OUT, name)
    if fmt == "JPEG":
        im.save(path, "JPEG", quality=quality, optimize=True)
    else:
        im.save(path, "PNG", optimize=True)
    _n[0] += 1
    print(f"  {name:24} {im.size[0]}x{im.size[1]}  {os.path.getsize(path)//1024} KB")


def svg_to_png(svg_path, name, scale=1.5, max_w=1600):
    """Rasteriza un SVG con PyMuPDF (alta fidelidad, sin cairo)."""
    if not os.path.exists(svg_path):
        print(f"  [!] falta fuente: {svg_path}")
        return
    doc = pymupdf.open(svg_path)
    pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(scale, scale))
    im = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    _save(im, name)


def main():
    print("1) Diagramas del documento (assets/*.svg)")
    A = os.path.join(HERE, "assets")
    for stem in ["diag-arquitectura", "diag-erd", "diag-flujo-hitl", "diag-navegacion",
                 "diag-seguridad", "diag-integracion", "diag-pruebas-ci", "diag-backend",
                 "diag-stack", "diag-api", "diag-estados",
                 "screen-web-dashboard", "screen-web-estudio", "screen-mobile-subirecg"]:
        svg_to_png(os.path.join(A, stem + ".svg"), stem + ".png", scale=1.5)

    print("2) Pantallas web (web/diseno-figma/*.svg)")
    W = os.path.join(ROOT, "web", "diseno-figma")
    web = [("01-login", "fe-login"), ("02-dashboard", "fe-dashboard"),
           ("03-pacientes", "fe-pacientes"), ("04-expediente", "fe-expediente"),
           ("05-estudio-ia", "fe-estudio"), ("06-receta", "fe-receta"),
           ("07-firma-modal", "fe-firma"), ("08-login-error", "fe-login-error"),
           ("12-estudio-ia-error", "fe-estudio-error"), ("13-receta-error", "fe-receta-error"),
           ("14-firma-error", "fe-firma-error"),
           ("18-estudio-ia-analizando", "fe-analizando"), ("20-dashboard-vacio", "fe-vacio")]
    for src, name in web:
        svg_to_png(os.path.join(W, src + ".svg"), name + ".png", scale=1.4, max_w=1500)

    print("3) Pantallas móviles (mobile/diseno-figma/*.svg)")
    M = os.path.join(ROOT, "mobile", "diseno-figma")
    mob = [("03-inicio", "mob-inicio"), ("05-mis-estudios", "mob-estudios"),
           ("06-recetas", "mob-recetas"), ("22-subir-ecg-analizando", "mob-analizando")]
    for src, name in mob:
        svg_to_png(os.path.join(M, src + ".svg"), name + ".png", scale=2.0, max_w=800)

    print("4) Gráficas del modelo (ai/notebooks/CardioDetect_Modelo_IA.ipynb)")
    nb_path = os.path.join(ROOT, "ai", "notebooks", "CardioDetect_Modelo_IA.ipynb")
    # Orden de aparición de las figuras en el notebook.
    nb_names = ["nb-dataset", "nb-pipeline", "nb-domaingap", "nb-signal-gap", "nb-quality-web",
                "nb-preproc", "nb-extractor", "nb-features", "nb-pca", "nb-validez",
                "nb-confusion", "nb-recall-cv", "nb-shap", "nb-mlcomp"]
    if os.path.exists(nb_path):
        nb = json.load(open(nb_path, encoding="utf-8"))
        i = 0
        for cell in nb["cells"]:
            for o in cell.get("outputs", []):
                png = o.get("data", {}).get("image/png")
                if png and i < len(nb_names):
                    im = Image.open(io.BytesIO(base64.b64decode(png))).convert("RGB")
                    if im.width > 1400:
                        im = im.resize((1400, round(im.height * 1400 / im.width)), Image.LANCZOS)
                    _save(im, nb_names[i] + ".png")
                    i += 1
        if i != len(nb_names):
            print(f"  [!] se esperaban {len(nb_names)} figuras y se extrajeron {i}"
                  f" (¿cambió el notebook? revisa nb_names)")
    else:
        print(f"  [!] falta el notebook: {nb_path}")

    print("5) Entrada del pipeline (ai/samples/)")
    src = os.path.join(ROOT, "ai", "samples", "dataset_MI_ejemplo.jpg")
    if os.path.exists(src):
        im = Image.open(src).convert("RGB")
        if im.width > 1400:
            im = im.resize((1400, round(im.height * 1400 / im.width)), Image.LANCZOS)
        _save(im, "ia-input.jpg", fmt="JPEG", quality=82)
    else:
        print(f"  [!] falta {src}")

    print("6) Imágenes del pipeline (versionadas; fuente en tesina/Recursos/pipeline/)")
    pipeline = os.path.join(ROOT, "tesina", "Recursos", "pipeline")
    jobs = [("ejemplo_layers.jpg", "ia-capas.jpg", 1500),
            ("ecg_visualization_calibration.jpg", "ia-calibracion.jpg", 1200),
            ("ecg_visualization_waveforms.jpg", "ia-waveforms.jpg", 1400),
            ("clase_MI_overlay.jpg", "ia-mi-overlay.jpg", 1500)]
    for src_name, name, max_w in jobs:
        s = os.path.join(pipeline, src_name)
        if os.path.exists(s):
            im = Image.open(s).convert("RGB")
            if im.width > max_w:
                im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
            _save(im, name, fmt="JPEG", quality=82)
        elif os.path.exists(os.path.join(OUT, name)):
            print(f"  {name:24} (ya presente; versionada, fuente no disponible)")
        else:
            print(f"  [!] falta {name} y su fuente {s}")

    print(f"\nListo: {_n[0]} imágenes escritas en {OUT}")
    print("Siguiente paso:  py build_docx.py")


if __name__ == "__main__":
    main()
