"""Genera los PNG de la app móvil a partir del logo (PyMuPDF renderiza SVG)."""
import pathlib
import warnings

warnings.filterwarnings("ignore")
import fitz  # noqa: E402

ROOT = pathlib.Path(r"D:\Proyecto Ceti")
BRAND = ROOT / "shared" / "brand"
ASSETS = ROOT / "mobile" / "expo-app" / "assets"
PREVIEW = pathlib.Path(r"C:\Users\diego\AppData\Local\Temp\claude\D--Proyecto-Ceti\4c7770ab-5340-4880-be45-bca3b6727044\scratchpad")

HEART = ("M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104"
         "C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z")
LINE = "M86 242H176L204 188L240 322L282 132L314 242H426"
NAVY = "#14233A"


def mark(scale: float, line: bool = True, fill: str = "#E5484D", size: int = 1024) -> str:
    # Centro del corazón en el sistema de 512: (256, 257).
    tx, ty = size / 2 - 256 * scale, size / 2 - 257 * scale
    body = f'<g transform="translate({tx:.1f} {ty:.1f}) scale({scale})"><path fill="{fill}" d="{HEART}"/>'
    if line:
        body += (f'<path fill="none" stroke="#FFFFFF" stroke-width="30" stroke-linecap="round" '
                 f'stroke-linejoin="round" d="{LINE}"/>')
    return body + "</g>"


def svg(body: str, w: int = 1024, h: int = 1024) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>'


def render(svg_text: str, path: pathlib.Path, width: int) -> None:
    doc = fitz.open(stream=svg_text.encode("utf-8"), filetype="svg")
    page = doc[0]
    zoom = width / page.rect.width
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=True)
    pix.save(str(path))
    print(f"{path.name}: {pix.width}x{pix.height}")


app_icon = (BRAND / "app-icon.svg").read_text(encoding="utf-8")
render(app_icon, ASSETS / "icon.png", 1024)
render(app_icon, ASSETS / "favicon.png", 48)
# Ícono adaptativo de Android: el sistema recorta el primer plano a una forma;
# el corazón ocupa ~52 % del lienzo para quedar dentro de la zona segura (66 %).
render(svg(f'<rect width="1024" height="1024" fill="{NAVY}"/>'), ASSETS / "android-icon-background.png", 1024)
render(svg(mark(1.3)), ASSETS / "android-icon-foreground.png", 1024)
render(svg(mark(1.3, line=False, fill="#FFFFFF")), ASSETS / "android-icon-monochrome.png", 1024)
render(svg(mark(1.6)), ASSETS / "splash-icon.png", 1024)

# Vistas previas para revisar a ojo.
render((BRAND / "mascota-cardi.svg").read_text(encoding="utf-8"), PREVIEW / "preview-mascota.png", 400)
render(app_icon, PREVIEW / "preview-icon.png", 256)
