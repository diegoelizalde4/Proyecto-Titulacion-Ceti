# Tesina — CardioDetect (vault de Obsidian)

Memoria recepcional del desarrollo de **CardioDetect**, plataforma HITL de clasificación
de ECG. Estructura **híbrida (Opción C)**: capítulos lineales que **transcluyen** notas
atómicas reutilizables. Escribes el conocimiento una vez y lo ensamblas en la tesina.

## Cómo abrirlo en Obsidian

1. **Abre el repositorio completo como vault** (`File → Open folder as vault →` raíz del repo
   `Proyecto Ceti`). Así los enlaces `[[wikilink]]` internos y los enlaces a `docs/` funcionan.
2. Empieza por [[00-Indice-Tesina]] — es el MOC (mapa de contenido) navegable.

## Las dos capas

| Capa | Carpeta | Qué es |
|---|---|---|
| **Presentación** | `Tesina/` | Capítulos lineales de la memoria. Transcluyen notas con `![[nota]]`. |
| **Conocimiento** | `Notas/` | Notas atómicas: conceptos, decisiones (ADR), componentes. Se escriben una vez. |
| **Proceso** | `Bitacora/` | Diario por sprint. Evidencia real del desarrollo (muy valorado por el sínodo). |
| **Activos** | `Recursos/` | Imágenes, diagramas, capturas. |
| **Plantillas** | `_plantillas/` | Esqueletos de capítulo, ADR, nota diaria y concepto. |

## Flujo de trabajo

1. Cuando aprendas/decidas algo → nota atómica en `Notas/` (usa una plantilla).
2. Cuando avances en el sprint → entrada en `Bitacora/`.
3. El capítulo en `Tesina/` solo **enlaza o transcluye** esas notas + añade el hilo narrativo.

## No dupliques

El **documento maestro** ([CardioDetect_Proyecto.md](../docs/CardioDetect_Proyecto.md)) y el
**Plan de Desarrollo** ([PLAN_DESARROLLO.md](../docs/PLAN_DESARROLLO.md)) ya tienen alcance,
factibilidad, RF/RNF, riesgos y roadmap. **Enlázalos**, no los copies. La tesina aporta el
*relato del desarrollo*: qué se construyó, cómo, qué decisiones se tomaron y qué resultó.

## Exportar a documento final

Para compilar los capítulos en un solo documento (Word/PDF) en orden, usa el plugin
**Longform** o **Pandoc** (`pandoc Tesina/0*.md -o tesina.docx`). El orden lo da el prefijo
numérico de cada capítulo.

## Estado global

Marca cada capítulo/nota con `estado:` en su frontmatter: `🔴 pendiente`, `🟡 borrador`,
`🟢 revisado`. Consulta el avance en [[00-Indice-Tesina]].
