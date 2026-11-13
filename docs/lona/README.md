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

## Versión 2: resultados al centro

Misma medida y mismo encabezado. El centro queda sólo para resultados: cuatro recuadros con dibujos
para cualquier persona («9 de cada 10», «6 de cada 10», «14 de 18», «3 segundos»), la tabla
«¿Se cumplieron los objetivos?» con su estado y las hipótesis, y los resultados del modelo (indicadores,
matriz de confusión y datos de entrenamiento). La metodología con su diagrama pasa a la columna
derecha, con los logos de las tecnologías debajo. La columna izquierda no cambia.

| Archivo | Para qué |
|---|---|
| `Lona-CardioDetect-v2.pdf`, `Lona-CardioDetect-v2.png`, `Lona-CardioDetect-v2-vista.png` | Lo mismo que la versión 1. |
| `contenido-v2.mjs` | Textos de la versión 2; la columna izquierda y las referencias se toman de `contenido.mjs`. |
| `logos/` | Logos de las tecnologías (Devicon, licencia MIT; ver `logos/LEEME.md`). |
| `figma-plugin-v2/` | Plugin local que arma la versión 2. |

El estado de cada objetivo sale de la tabla «Cumplimiento de los objetivos específicos» del Reporte de
titulación (sección 4.1.4). En Figma está en la página **Lona v2 · resultados al centro** del mismo
archivo. Por el límite de tamaño del conector se armó en dos llamadas (`figma-mcp-v2-a.js` y
`figma-mcp-v2-b.js`) y los logos se subieron aparte como SVG. En el centro Figma bajó 1 pt el texto
para que cupiera, porque mide las fuentes un poco más anchas que Chromium.

```bash
node docs/lona/build.mjs v2
```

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
