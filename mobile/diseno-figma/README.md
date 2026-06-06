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

## Estados de error

Un estado de error por cada pantalla/pestaña, con el patrón adecuado a cada caso:

| # | Archivo | Pantalla | Tipo de error |
|---|---|---|---|
| 9 | `09-login-error.svg` | Login | Validación: credenciales incorrectas (campos en rojo + banner) |
| 10 | `10-registro-error.svg` | Registro | Validación: correo ya registrado y contraseñas no coinciden |
| 11 | `11-inicio-error.svg` | Inicio | Sin conexión a internet + Reintentar |
| 12 | `12-subir-ecg-error.svg` | Subir ECG | El pipeline no detectó la señal (con causas y reintento) |
| 13 | `13-mis-estudios-error.svg` | Mis estudios | Error del servidor (500) + Reintentar |
| 14 | `14-recetas-error.svg` | Recetas | Error al cargar la lista + Reintentar |
| 15 | `15-receta-detalle-error.svg` | Detalle de receta | Receta no disponible + Reintentar / Volver |
| 16 | `16-perfil-error.svg` | Perfil | Error al cargar el perfil + Reintentar |

**Patrones usados:** validación en línea (borde rojo + texto de ayuda + ícono) en formularios; banner de error para mensajes contextuales; estado de error a pantalla completa con ilustración, mensaje y acción "Reintentar" en las pestañas de datos. Color de error `#E5484D`, fondo `#FDECEC`.

## Estados de carga (loading / skeleton)

Mientras se obtienen los datos, cada pantalla muestra un esqueleto (bloques gris claro con degradado tipo *shimmer*) conservando el encabezado y la navegación.

| # | Archivo | Pantalla |
|---|---|---|
| 17 | `17-inicio-loading.svg` | Inicio (skeleton del dashboard) |
| 18 | `18-mis-estudios-loading.svg` | Mis estudios (skeleton de lista) |
| 19 | `19-recetas-loading.svg` | Recetas (skeleton de lista) |
| 20 | `20-receta-detalle-loading.svg` | Detalle de receta (skeleton) |
| 21 | `21-perfil-loading.svg` | Perfil (skeleton) |
| 22 | `22-subir-ecg-analizando.svg` | Procesando ECG: pasos del pipeline + barra de progreso |

> `22-subir-ecg-analizando.svg` es un estado de carga especial: muestra el avance real del pipeline (imagen recibida → cuadriculado → extracción de señal → clasificación con IA).

## Estados vacíos (empty states)

| # | Archivo | Pantalla | Mensaje |
|---|---|---|---|
| 23 | `23-mis-estudios-vacio.svg` | Mis estudios | "Aún no tienes estudios" + Subir mi primer ECG |
| 24 | `24-recetas-vacio.svg` | Recetas | "Aún no tienes recetas" (las envía el médico) |
| 25 | `25-inicio-bienvenida.svg` | Inicio | Bienvenida de usuario nuevo + "¿Cómo funciona?" |

## Resumen del set

Cada pestaña cuenta con sus estados: **normal**, **error**, **carga** y, donde aplica, **vacío**. En total **25 pantallas**.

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
