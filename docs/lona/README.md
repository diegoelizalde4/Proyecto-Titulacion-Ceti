# Lona de CardioDetect (120 × 90 cm)

Lona para la presentación del proyecto, con la estructura de la plantilla del CETI: encabezado con
título, autores y asesores; columna izquierda con resumen, problemática, objetivos e hipótesis;
columna central con metodología y resultados; columna derecha con figuras, conclusiones y referencias.

| Archivo | Para qué |
|---|---|
| `Lona-CardioDetect.pdf` | Para la imprenta: una hoja de 120 × 90 cm con texto vectorial. |
| `Lona-CardioDetect.png` | Imagen de 6804 × 5102 px (144 ppi a tamaño real). |
| `Lona-CardioDetect-vista.png` | Vista previa ligera. |
| `figma-plugin/` | Arma la lona en Figma con capas editables. |
| `contenido.mjs` | Todos los textos y cifras. Se edita aquí y se regenera. |

## Abrirla en Figma

Ya está creada en Figma: [Lona CardioDetect 120 x 90 cm](https://www.figma.com/design/xAFz6iOWkWTYeRQcEvgoXS)
(borradores de la cuenta de Figma del equipo, 6 de noviembre de 2026). Se armó con el conector de
Figma ejecutando `figma-mcp.js` y subiendo `ceti-logo.png` aparte.

Para volver a armarla en otro archivo hace falta la app de escritorio de Figma (la versión web no
carga plugins locales).

1. Abre o crea un archivo de diseño.
2. Menú **Plugins → Development → Import plugin from manifest…** y elige `figma-plugin/manifest.json`.
3. Ejecuta **Plugins → Development → Lona CardioDetect**. Aparece un marco de 3402 × 2551 px.

Escala del marco: 1 px = 1 pt (72 ppi), así que 3402 × 2551 px son 120 × 90 cm y el tamaño de letra
que muestra Figma es el impreso. Para imprimir desde Figma, exporta el marco como PDF.

## Regenerar

```bash
node docs/lona/build.mjs
```

El script mide cada tarjeta en Chromium (Playwright de `web/frontend`), reparte el espacio sobrante
y avisa si algún texto no cabe. Después escribe el HTML, el PNG, el PDF y el código para Figma con la
misma geometría.
