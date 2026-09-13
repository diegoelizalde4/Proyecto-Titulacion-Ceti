# Generador del Project Charter — CardioDetect

Genera `../Project Charter CardioDetect.docx` (v2.0) con `python-docx`, usando el
`Project Charter.docx` original como **plantilla** (de ahí salen estilos, fuentes,
numeración y tamaño de página A4).

## Uso

```bash
py build_charter.py
```

Escribe el `.docx` en `../Project Charter CardioDetect.docx`. Se le puede pasar otra
ruta de salida como primer argumento.

El índice se inserta como **campo TOC de Word** con `updateFields` activado: al abrir
el documento Word lo genera solo. Si se quiere dejarlo "horneado" (con números de
página ya escritos en el archivo) y de paso exportar un PDF, se usa el script de
PowerShell que abre el documento en Word, actualiza los campos y lo guarda —el mismo
que se empleó para verificar el resultado.

## Estructura

| Archivo | Contenido |
|---|---|
| `charter_lib.py` | Plantilla, helpers (`h1`…`h4`, `para`, `bullets`, `table`, `code`, `toc`, `note`) y pie de página con numeración. |
| `part1.py` | Portada, índice, resumen, abstract, introducción, estado del arte, problemática. |
| `part2.py` | Descripción del proyecto, necesidad de negocio, impacto, alineación, alcance, límites, objetivos, requerimientos. |
| `part3.py` | Metodología administrativa (§14) y enfoque técnico (§15). |
| `part4.py` | Entregables, estado actual y cambios (§17), riesgos, organización. |
| `seccion20.py` | Resultados de las encuestas (§20), con los datos ya cargados. |
| `part5.py` | Entrevista al cardiólogo (§21) y referencias. |
| `cover.png` | Logotipo del CETI extraído del documento original. |
| `analiza_csv.py` | Tabula los CSV de `datos-encuestas/` y escribe `encuestas.txt` con las frecuencias por reactivo. Es la fuente de los porcentajes de §20. |
| `datos-encuestas/` | Exportaciones originales de los formularios: `encuesta-A-medicos.csv` (n = 26) y `encuesta-B-general.csv` (n = 30). |

## Convenciones al editar el contenido

- En los textos, `**negritas**` y `*cursivas*` se interpretan como marcado.
- `table(doc, headers, rows, widths)` — los `widths` van en centímetros y **deben
  sumar 15.9** (ancho útil de la página); hay un `assert` que lo verifica.
- Las viñetas usan `numId=1` de la plantilla; las listas numeradas requieren un
  `num_id` distinto por lista para que reinicien en 1.

## Pendiente de rellenar

La sección **21** (entrevista al cardiólogo) está construida con su ficha técnica, el
guion de 7 bloques y las tablas de captura, pero **sin datos**: se sustituyen donde
aparece el marcador `PEND` en `part5.py`.

La sección **20** ya está completa con los resultados reales. Si se vuelven a levantar
datos, se reemplazan los CSV en `datos-encuestas/`, se corre `analiza_csv.py` y se
actualizan las frecuencias en `seccion20.py`.

> **Ojo con el reactivo 4 de la encuesta B:** salió publicado con una opción sin
> etiquetar, así que 21 de 30 respuestas quedaron como «Opción 1» y el reactivo no se
> interpreta (§20.4.1). Está registrado como solicitud de cambio SC-06.
