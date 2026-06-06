# Diseños de la Plataforma Web — CardioDetect (Figma)

Mockups **planos** (sin animación) de la plataforma web del **médico especialista** (React SPA), en formato **SVG** editable en Figma. Cada archivo es una pantalla de escritorio de **1440 × 1024 px** con barra lateral de navegación.

> Documentación de referencia para construir la UI. La presentación/prototipo navegable se arma después en Figma a partir de estas pantallas.

## Cómo abrirlos en Figma

1. Abre/crea un archivo de Figma.
2. **Arrastra los `.svg` al lienzo** (o `File ▸ Place image…`).
3. Se importan como **capas vectoriales y texto editable** (fuente Inter; si no está, Figma la sustituye o puedes instalarla).

## Pantallas

| # | Archivo | Pantalla | Requerimiento |
|---|---|---|---|
| 1 | `01-login.svg` | Inicio de sesión del médico | RF-W01 |
| 2 | `02-dashboard.svg` | Panel de control: KPIs + cola de triaje priorizada por IA | RF-W01 |
| 3 | `03-pacientes.svg` | Listado de pacientes (búsqueda, tabla, paginación) | RF-W02 |
| 4 | `04-expediente.svg` | Expediente clínico: resumen, historial de estudios y recetas | RF-W02 |
| 5 | `05-estudio-ia.svg` | Estudio + IA: ECG con anomalías resaltadas, confianza por clase, factores (SHAP) y validación HITL | RF-W03, RF-W04 |
| 6 | `06-receta.svg` | Emisión de receta: catálogo oficial + dosis estructurada | RF-W05 |
| 7 | `07-firma-modal.svg` | Modal de firma electrónica (segunda contraseña, NOM-024) | RF-W05 |

## Pantalla clave: `05-estudio-ia.svg`

Concentra el flujo **Human-in-the-Loop**:
- **Visor de ECG** con cuadriculado (escala 25 mm/s · 10 mm/mV), 12 derivaciones y **regiones anómalas resaltadas** (cajas rojas con etiqueta: "Elevación ST", "Onda Q patológica").
- **Análisis preliminar de IA**: clase predicha + confianza, con el aviso de que no es diagnóstico definitivo.
- **Confianza por clase** (4 barras) y **factores que más influyeron** (SHAP).
- **Controles de validación**: Autorizar / Corregir / Denegar, con nota de registro en bitácora de auditoría.

## Sistema de diseño

**Frame:** 1440 × 1024 px · **Sidebar:** 240 px · **Topbar:** 72 px · **Tipografía:** Inter · misma paleta que la app móvil.

| Token | Color | Uso |
|---|---|---|
| Primario | `#2F6BED` | Acciones, navegación activa, enlaces |
| Rojo cardio | `#E5484D` | Infarto, casos urgentes, anomalías, denegar |
| Verde | `#16A34A` | Normal, autorizar, validado |
| Ámbar | `#F59E0B` | Latidos anormales / historial, prioridad media |
| Fondo | `#F3F6FB` | Fondo del área de contenido |
| Superficie | `#FFFFFF` | Sidebar, topbar, tarjetas, tablas |
| Texto | `#14233A` · apagado `#6A7A93` · bordes `#E4EAF2` | |

## Notas

- Mockups **estáticos de alta fidelidad**; los datos (nombres, valores, porcentajes) son de ejemplo.
- En `05-estudio-ia.svg` el cuadriculado del ECG usa un patrón SVG; al importar a Figma puede convertirse en relleno de imagen, mientras que las cajas de anomalías y etiquetas siguen siendo vectores editables.
- Faltan (si los necesitas) los estados **vacío / carga / error** de cada pestaña, equivalentes a los de la app móvil.
