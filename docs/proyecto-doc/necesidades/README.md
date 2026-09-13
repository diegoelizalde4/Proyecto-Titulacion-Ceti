# Generador del documento de Necesidades — CardioDetect

Genera `../CardioDetect_Necesidades.docx`: el inventario de lo que el proyecto necesita
para completarse, desplegarse y sostenerse. No describe lo que el sistema hace (eso es
el Documento Técnico) ni lo que se comprometió a entregar (eso es el Project Charter).

## Uso

```bash
py build.py
```

Para hornear el índice con números de página y sacar un PDF de revisión:

```bash
powershell -File actualizar_indice_y_pdf.ps1 -Docx "..\CardioDetect_Necesidades.docx" -Pdf ".\necesidades.pdf"
```

## Estructura

| Archivo | Contenido |
|---|---|
| `doclib.py` | Plantilla y helpers, copiados del generador del Charter para que este documento sea independiente. |
| `portada.py` | Portada, índice, propósito (§1) y la necesidad que el proyecto atiende (§2). |
| `metodologicas.py` | **Necesidades metodológicas (§3)** — la sección con el énfasis, pedida por el asesor metodológico. |
| `funcionales.py` | Necesidades funcionales (§4), del módulo de IA (§5) y de datos y fuentes de evidencia (§6). |
| `operativas.py` | Infraestructura (§7), seguridad (§8), económicas (§9), conocimiento (§10) y académicas (§11). |
| `prioridad.py` | Bloqueantes y las dos cadenas críticas (§12), dependencias (§13) y cierre (§14). |
| `verifica_conteos.py` | Lee el .docx y recuenta las necesidades por categoría y prioridad. |

## Convención de identificadores

`N-M` metodológicas · `N-F` funcionales · `N-IA` inteligencia artificial · `N-D` datos
y fuentes de evidencia · `N-I` infraestructura · `N-S` seguridad · `N-E` económicas ·
`N-C` conocimiento y personas · `N-A` académicas.

Cada fila lleva cinco columnas: **ID, Necesidad, Por qué se necesita, Origen y
Prioridad**. La prioridad sólo admite `Bloqueante`, `Importante` o `Posterior`; la
columna Origen debe apuntar a una fuente real (un pendiente de la auditoría, una
solicitud de cambio del Charter o una decisión registrada).

## Al editar

Los totales de la tabla 20 (§14) y las cifras de §12 están escritos a mano y **se
desincronizan en cuanto añades o quitas una necesidad**. Después de cada cambio:

```bash
py build.py && py verifica_conteos.py
```

y ajusta los números de `prioridad.py` con lo que reporte el verificador. Los anchos de
las tablas van en centímetros y deben sumar 15.9; hay un `assert` que lo comprueba.

## Fuentes del contenido

`docs/CONTEXTO-DESPLIEGUE.md` (pendientes P0/P1 y auditoría del módulo móvil del
2026-09-08), las trece solicitudes de cambio de las secciones 20 y 21 del Project
Charter, el estado real del código y los registros de decisión de arquitectura.
