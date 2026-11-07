# Generador del Project Charter — CardioDetect

Genera `../Project Charter CardioDetect.docx` (v2.10, 25 de octubre de 2026) con `python-docx`, usando el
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
| `part1.py` | Portada, índice, resumen, abstract, introducción, estado del arte, problemática (con la evidencia de cada eje, sección 5.5). |
| `part2.py` | Descripción del proyecto, necesidad de negocio (justificación contrastada e indicadores de impacto), impacto, alineación (ODS y Programa Sectorial de Salud), alcance, límites, objetivos (con pregunta, hipótesis y matriz de congruencia), requerimientos. |
| `part3.py` | Metodología administrativa (sección 14, reducida en la v2.7 a lo aplicado) y enfoque técnico (sección 15). |
| `part4.py` | Entregables, estado actual y cambios (sección 17), riesgos, organización (minutas, registro de decisiones y solicitudes retroactivas en la sección 19). |
| `seccion20.py` … `seccion28.py` | Encuestas, entrevistas, encuesta C, costo por estudio, interesados/RACI/cronograma, gastos del proyecto, hitos/criterios de éxito/aprobación y las acciones de la matriz diagnóstica (secciones 20 a 28). `seccion28.py` guarda sus datos en listas para llevar el mismo contenido al Charter en Google Docs. |
| `part5.py` | Llama a las secciones 20 a 28 y escribe las referencias (sección 29). |
| `cover.png` | Logotipo del CETI extraído del documento original. |
| `analiza_csv.py` | Tabula los CSV de `datos-encuestas/` y escribe `encuestas.txt` con las frecuencias por reactivo. Es la fuente de los porcentajes de la sección 20. |
| `datos-encuestas/` | Exportaciones originales de los formularios: `encuesta-A-medicos.csv` (n = 26) y `encuesta-B-general.csv` (n = 30). |

## Convenciones al editar el contenido

- En los textos, `**negritas**` y `*cursivas*` se interpretan como marcado.
- `table(doc, headers, rows, widths)` — los `widths` van en centímetros y **deben
  sumar 15.9** (ancho útil de la página); hay un `assert` que lo verifica.
- Las leyendas `caption(doc, "Tabla N. …")` se **numeran solas** en orden de aparición: el
  número escrito en el código sólo identifica la tabla. Al final, `renumerar_referencias()`
  corrige las menciones «tabla N» del texto con la numeración final.
- Las viñetas usan `numId=1` de la plantilla; las listas numeradas requieren un
  `num_id` distinto por lista para que reinicien en 1.

## Datos de campo

Las secciones 20 a 23 están completas con los datos reales. Si se vuelven a levantar
datos, se reemplazan los CSV en `datos-encuestas/`, se corre `analiza_csv.py` y se
actualizan las frecuencias en `seccion20.py`.

> **Ojo con el reactivo 4 de la encuesta B:** salió publicado con una opción sin
> etiquetar, así que 21 de 30 respuestas quedaron como «Opción 1» y el reactivo no se
> interpreta (sección 20.4.1). Está registrado como solicitud de cambio SC-06.
