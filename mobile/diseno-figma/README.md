# Diseños de la App Móvil — CardioDetect (Figma)

Mockups de la aplicación móvil del **paciente** (Android / Kotlin) en formato **SVG**, listos para abrir y editar en **Figma**. Cada archivo es una pantalla de **390 × 844 px**.

## Cómo abrirlos en Figma

1. Abre un archivo de Figma (o crea uno nuevo).
2. **Arrastra los archivos `.svg` directamente al lienzo** (o `File ▸ Place image…` / `Ctrl/Cmd + Shift + K`).
3. Figma los importa como **capas vectoriales editables**: cada rectángulo, texto, ícono y grupo se puede mover, recolorear y modificar.
4. Sugerencia: selecciona cada SVG importado y usa `Frame selection` (Ctrl/Cmd + Alt + G) para convertirlo en un Frame de pantalla.

> Los textos se importan como texto editable (fuente **Roboto**). Si Figma no la tiene, instálala o cámbiala desde el panel de tipografía.

## Pantallas

| # | Archivo | Pantalla | Requerimiento |
|---|---|---|---|
| 1 | `01-login.svg` | Inicio de sesión | RF-M01 |
| 2 | `02-registro.svg` | Crear cuenta | RF-M01 |
| 3 | `03-inicio.svg` | Inicio / Dashboard | — |
| 4 | `04-subir-ecg.svg` | Subir / capturar ECG | RF-M03 |
| 5 | `05-mis-estudios.svg` | Lista de estudios y estados | RF-M03 |
| 6 | `06-recetas.svg` | Lista de recetas | RF-M05 |
| 7 | `07-receta-detalle.svg` | Detalle de receta (fármaco, dosis, frecuencia, vía, fechas) | RF-M05 |
| 8 | `08-perfil.svg` | Perfil del paciente | RF-M02 |

La visualización de dietas y recomendaciones (RF-M04) aparece como acceso en `03-inicio.svg`.

## Sistema de diseño

**Tamaño de frame:** 390 × 844 px · **Tipografía:** Roboto · **Esquinas:** 12–22 px

| Token | Color | Uso |
|---|---|---|
| Primario | `#2F6BED` | Botones, acentos, navegación activa |
| Rojo cardio | `#E5484D` | Logo (corazón), alertas, "Requiere atención" |
| Verde "Normal" | `#16A34A` | Estado normal, confirmaciones |
| Ámbar | `#F59E0B` | "En análisis", recordatorios |
| Fondo | `#F3F6FB` | Fondo de pantallas |
| Superficie | `#FFFFFF` | Tarjetas, inputs |
| Texto | `#14233A` | Texto principal |
| Texto apagado | `#6A7A93` | Texto secundario |
| Bordes | `#E4EAF2` | Bordes y divisores |

## Notas

- Son **mockups de referencia** (alta fidelidad visual), no el diseño final ni un design system completo de Figma. Sirven como punto de partida para construir componentes, variantes y prototipo.
- Iconografía dibujada de forma simple; puede reemplazarse por un set como Material Symbols o Lucide.
- Los datos mostrados (nombres, fechas, medicamentos) son de ejemplo.
