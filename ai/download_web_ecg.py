"""
Descarga ejemplos REALES de ECG de baja calidad / no tan limpios desde
Wikimedia Commons (licencias abiertas), para probar y documentar la extraccion
de senal en imagenes que NO son tan limpias como el dataset central.

- Resuelve la URL directa, la licencia y la atribucion via la API de Commons.
- Descarga a data/web_ecg/ (gitignored) y escribe SOURCES.md con atribucion.
- Curado para cubrir distintos retos: foto de papel, scan historico, distinta
  resolucion/layout, compresion, etc.

USO:
    python download_web_ecg.py
    python download_web_ecg.py --out data/web_ecg

NOTA: las imagenes son de terceros (Wikimedia Commons). Se usan con fines
academicos respetando su licencia; ver SOURCES.md generado.
"""
from __future__ import annotations
import argparse, json, re, subprocess, sys, urllib.parse
from pathlib import Path

# Wikimedia exige un User-Agent identificable con contacto; los genericos los bloquea.
UA = ("CardioDetect/1.0 (https://github.com/diegoelizalde4/Proyecto-Titulacion-Ceti; "
      "academic titulacion) curl")

# Archivos curados (titulo en Commons) -> reto que representan.
CURATED = {
    "File:12 lead ECG of a 26 year old male.jpg": "12-deriv real, baja resolucion",
    "File:Ekg normal bionerd.jpg":                "foto de papel de ECG (no escaneo)",
    "File:ECG 001.jpg":                           "trazo real, contraste/ruido distinto",
    "File:Myocardial infarction ECG.png":         "MI, layout/origen distinto",
    "File:ST elevation myocardial infarction ECG.jpg": "STEMI, fuente clinica distinta",
    "File:E345 (CardioNetworks ECGpedia).jpg":    "12-deriv clinico real (ECGpedia)",
    "File:American practitioner (1912) (14597420440).jpg": "scan historico (1912), muy degradado",
    "File:12 lead ECG.jpg":                       "12-deriv real de alta resolucion",
}


def api_info(title: str) -> dict | None:
    q = urllib.parse.quote(title)
    url = (f"https://commons.wikimedia.org/w/api.php?action=query&titles={q}"
           f"&prop=imageinfo&iiprop=url|size|mime|extmetadata&format=json")
    try:
        out = subprocess.run(["curl", "-s", url, "-H", f"User-Agent: {UA}"],
                             capture_output=True, text=True, timeout=40).stdout
        pages = json.loads(out).get("query", {}).get("pages", {})
        ii = next(iter(pages.values())).get("imageinfo", [None])[0]
        return ii
    except Exception as e:
        print(f"  ! API fallo para {title}: {e}")
        return None


def clean_html(s: str) -> str:
    return re.sub(r"<[^>]+>", "", s or "").strip()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("data/web_ecg"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    rows = []
    for title, challenge in CURATED.items():
        print(f"- {title}")
        ii = api_info(title)
        if not ii or not ii.get("url"):
            print("  (sin info, omitido)"); continue
        ext = "." + ii["mime"].split("/")[-1].replace("jpeg", "jpg")
        slug = re.sub(r"[^a-zA-Z0-9]+", "_", title[5:].rsplit(".", 1)[0]).strip("_").lower()
        dest = args.out / f"{slug}{ext}"
        em = ii.get("extmetadata", {})
        lic = clean_html(em.get("LicenseShortName", {}).get("value", "?"))
        artist = clean_html(em.get("Artist", {}).get("value", "?"))[:120]
        r = subprocess.run(["curl", "-s", "-L", "--retry", "4", "--retry-delay", "2",
                            "-o", str(dest), ii["url"], "-H", f"User-Agent: {UA}"],
                           capture_output=True, text=True)
        ok = dest.exists() and dest.stat().st_size > 5000
        print(f"  -> {dest.name}  {ii.get('width')}x{ii.get('height')}  {lic}  "
              f"{'OK' if ok else 'FALLO'}")
        if ok:
            rows.append({"archivo": dest.name, "reto": challenge, "licencia": lic,
                         "autor": artist, "fuente": ii["url"],
                         "pagina": "https://commons.wikimedia.org/wiki/" +
                                   urllib.parse.quote(title)})

    # SOURCES.md con atribucion
    md = ["# Fuentes de imagenes de ECG de la web (data/web_ecg/)",
          "",
          "Imagenes de terceros descargadas de **Wikimedia Commons** para probar y documentar la",
          "extraccion de senal en ECG de baja calidad / no tan limpios. Uso academico, respetando",
          "la licencia de cada una. Generado por `download_web_ecg.py`.", ""]
    for r in rows:
        md += [f"## {r['archivo']}",
               f"- **Reto:** {r['reto']}",
               f"- **Licencia:** {r['licencia']}",
               f"- **Autor:** {r['autor']}",
               f"- **Pagina:** {r['pagina']}",
               f"- **Archivo:** {r['fuente']}", ""]
    (args.out / "SOURCES.md").write_text("\n".join(md), encoding="utf-8")
    print(f"\nDescargadas {len(rows)} imagenes en {args.out}. Atribucion en SOURCES.md")


if __name__ == "__main__":
    main()
