# Despliegue de la app móvil — CardioDetect

Cómo poner la app en manos de los evaluadores. Dos vías desde el mismo código:
un **APK** (recomendada) y una **aplicación web instalable** (respaldo).

> **Requisito previo común:** el backend tiene que estar desplegado y accesible por HTTPS.
> La app necesita su URL en `EXPO_PUBLIC_API_URL`. Sin eso apunta a `localhost` (web) o a
> `10.0.2.2` (emulador de Android), y en un teléfono real no encuentra nada.

---

## Vía A · APK (recomendada)

El APK da acceso a la cámara nativa y al recorte del sistema, que es donde se juega la calidad de
la fotografía del ECG. Además deja abierta la puerta al escáner de documento (ML Kit), que sólo
existe en nativo.

### Qué hace falta una sola vez

1. Una **cuenta de Expo** (gratuita) en [expo.dev](https://expo.dev).
2. Instalar la herramienta y entrar:

```bash
npm install -g eas-cli
eas login
```

3. Vincular el proyecto (crea el `projectId` en `app.json`):

```bash
cd mobile/expo-app
eas init
```

### Cada vez que se genera un APK

1. Poner la URL real del backend en `eas.json`, perfil `preview`:

```json
"preview": {
  "distribution": "internal",
  "android": { "buildType": "apk" },
  "env": { "EXPO_PUBLIC_API_URL": "https://cardiodetect-api.azurewebsites.net/api" }
}
```

2. Lanzar el build (corre en la nube de Expo, entre 10 y 20 minutos):

```bash
eas build --platform android --profile preview
```

3. Al terminar, EAS devuelve un **enlace de descarga**. Ese enlace es lo que se comparte con los
   evaluadores.

### Qué debe hacer el evaluador

Abrir el enlace desde el teléfono Android, descargar el `.apk` y aceptar el aviso de **instalar
aplicaciones de origen desconocido**. Android muestra una advertencia; conviene avisarles antes para
que no se asusten.

### Subir la versión

Al publicar un APK nuevo hay que incrementar `android.versionCode` en `app.json`. Si no, algunos
teléfonos se niegan a instalar encima.

---

## Vía B · Aplicación web instalable (respaldo)

Sale del mismo código y se publica junto al frontend, así que cuesta muy poco tenerla. Sirve para
que alguien pruebe sin instalar nada, y para iPhone, donde el APK no aplica.

```bash
cd mobile/expo-app
EXPO_PUBLIC_API_URL=https://cardiodetect-api.azurewebsites.net/api npx expo export --platform web
```

Genera una carpeta `dist/` con archivos estáticos. Se sirve igual que el frontend web (Static Web
App, Blob con sitio estático o el mismo nginx). Chrome en Android ofrece «Instalar aplicación».

**Limitación que conviene tener presente:** en web, `allowsEditing` no hace nada, así que **no hay
recorte**. La foto se sube tal cual. Por eso es respaldo y no la vía principal.

---

## Comparación

| | APK | Web instalable |
|---|---|---|
| Recorte de la imagen | Sí, el del sistema | No |
| Cámara | Nativa | Vía navegador |
| Escáner de documento (futuro) | Posible | Imposible |
| Sesión | SecureStore | Almacenamiento del navegador |
| Publicar una corrección | Build nuevo y reinstalar | Subir estáticos |
| Fricción para el evaluador | Aviso de origen desconocido | Ninguna |

**Nota sobre los datos:** en ninguna de las dos vías se guardan datos clínicos en el dispositivo.
Los expedientes, los estudios y las predicciones viven en PostgreSQL, en el servidor. Lo único que
se guarda en el aparato es el token de sesión.

---

## Pendientes conocidos

- La sesión **no persiste** todavía: el token vive en memoria y se pierde al cerrar la app
  (P0-M3 del contexto de despliegue). Conviene resolverlo antes de repartir el APK.
- El paciente **no ve la imagen** de su ECG en el detalle del estudio (P1-M4). Al añadirla hay que
  anteponer el host de la API, porque `image_url` llega como ruta relativa con token firmado.
- Faltan las pantallas de registro, detalle de receta y bienvenida, y los estados de error, carga y
  vacío de los diseños.
- El botón físico de atrás de Android cierra la app: la navegación no usa `BackHandler`.
