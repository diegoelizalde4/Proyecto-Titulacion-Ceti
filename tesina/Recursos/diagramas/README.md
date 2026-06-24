# Diagramas (Mermaid)

Fuente de los diagramas del sistema en **Mermaid**. Son la fuente única de verdad; los mismos
diagramas están embebidos inline en los capítulos (Obsidian los renderiza nativamente), y aquí se
guardan como `.mmd` para **exportar a PNG/SVG** para el documento final en Word/PDF.

## Diagramas

| Archivo | Diagrama | Aparece en |
|---|---|---|
| `arquitectura-componentes.mmd` | Arquitectura de 4 componentes (C4 nivel 2) | Cap. 3 §3.5, Cap. 5 |
| `despliegue-azure.mmd` | Despliegue en Microsoft Azure | Cap. 3 §3.5, Cap. 8 |
| `secuencia-hitl.mmd` | Secuencia del flujo crítico HITL | Cap. 3 §3.5 |
| `pipeline-capas.mmd` | Pipeline por capas del módulo de IA | Cap. 3 §3.6, Cap. 6a |
| `piramide-pruebas.mmd` | Pirámide de pruebas (QA) | Cap. 3 §3.8 |

## Cómo exportar a PNG/SVG

**Opción A — Mermaid CLI (recomendada para automatizar):**
```bash
npm install -g @mermaid-js/mermaid-cli
# Exporta todos los .mmd de esta carpeta a SVG (fondo transparente)
for f in *.mmd; do mmdc -i "$f" -o "${f%.mmd}.svg" -b transparent; done
# O a PNG en alta resolución
for f in *.mmd; do mmdc -i "$f" -o "${f%.mmd}.png" -s 3; done
```

**Opción B — Obsidian:** instala el plugin *Mermaid Tools* / *Image Export*, o usa el botón de
exportar del bloque de diagrama renderizado.

**Opción C — Editor en línea:** pega el contenido del `.mmd` en https://mermaid.live y descarga PNG/SVG.

> Tras exportar, en el documento final (Word/PDF) referencia el `.svg`/`.png`. En Obsidian no hace
> falta: el bloque ```mermaid``` inline ya se ve.
