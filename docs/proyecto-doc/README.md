# Documento Técnico del Proyecto (`cardiodetect_documento.docx`)

Documento técnico de CardioDetect (~107 páginas, 60 figuras, 58 tablas). **Se genera por
código**: no se edita el `.docx` a mano, porque cualquier cambio manual se pierde en la
siguiente regeneración.

## Cómo regenerarlo

```bash
pip install python-docx pymupdf pillow      # una sola vez
py make_assets.py                           # regenera assets/png/ (~50 imágenes)
py build_docx.py                            # escribe cardiodetect_documento.docx
```

En Windows con el venv del módulo de IA:

```bash
"../../ai/.venv/Scripts/python.exe" make_assets.py
"../../ai/.venv/Scripts/python.exe" build_docx.py
```

> Si el `.docx` está abierto en Word, `build_docx.py` no puede sobrescribirlo y guarda en
> `cardiodetect_documento_NUEVO.docx` avisando por consola. Cierra Word y vuelve a ejecutarlo.

## Estructura

| Archivo | Qué es |
|---|---|
| `build_docx.py` | **Fuente de verdad del documento.** Genera el `.docx` con `python-docx`. |
| `make_assets.py` | Regenera `assets/png/` desde las fuentes versionadas (SVG, notebook, muestras). |
| `assets/*.svg` | Diagramas del documento (fuente editable). |
| `assets/png/` | Imágenes generadas. **En `.gitignore`** salvo `ia-*.jpg` (ver abajo). |
| `cardiodetect_documento.docx` | Salida versionada, para entregar. |

Secciones: 1 Enmaquetado · 2 Ingeniería · 3 Arquitectura · 4 Tecnologías · 5 Base de datos ·
6 API · 7 Backend · 8 Modelo de IA · 9 Frontend · 10 Integración · 11 Autenticación ·
12 CRUD · 13 Validaciones · 14 Referencias.

## Sobre las imágenes

`assets/png/` no se versiona (política del repo: no versionar binarios derivados). Se
reconstruye con `make_assets.py` a partir de fuentes versionadas:

- `assets/*.svg` → diagramas (`diag-*`)
- `web/diseno-figma/*.svg` → pantallas web (`fe-*`)
- `mobile/diseno-figma/*.svg` → pantallas móviles (`mob-*`)
- `ai/notebooks/CardioDetect_Modelo_IA.ipynb` → gráficas del modelo (`nb-*`)
- `ai/samples/` → entrada del pipeline (`ia-input.jpg`)

**Excepción:** `ia-capas.jpg`, `ia-calibracion.jpg`, `ia-waveforms.jpg` e `ia-mi-overlay.jpg`
**sí se versionan**, porque su fuente (`tesina/Recursos/pipeline/`) no está en el repo.

## Notas de toolchain

Este generador sustituye al flujo anterior (`gen_docx.py` → `.fodt` → LibreOffice), que exigía
LibreOffice y cairosvg. Ahora sólo hacen falta `python-docx`, `pymupdf` y `pillow`. La
rasterización de SVG usa **PyMuPDF** (no requiere cairo, que no está disponible en Windows sin
instalar binarios nativos).

Para añadir una figura: coloca/actualiza su fuente, regístrala en `make_assets.py` y llama a
`image("nombre.png", ancho_cm, "Pie de figura.")` en `build_docx.py`.
