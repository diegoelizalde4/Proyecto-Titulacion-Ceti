# CardioDetect — App móvil del paciente (Expo / React Native)

Prototipo móvil **del paciente**: inicia sesión, sube una foto de su ECG, ve el prediagnóstico de la
IA (validado por su médico) y sus recetas. Consume el **mismo backend** que la web
([`../../web/backend`](../../web/backend)) — no habla directo con la IA.

> **Stack (ADR-007):** el plan definía **Kotlin/Android**, pero este entorno no tiene JDK/Gradle/SDK y
> se necesitaba **ejecutar y verificar** la conexión con el backend. Se construyó en **React Native +
> Expo (TypeScript)**, que corre en web/Android/iOS desde una sola base. El scaffold Kotlin de `mobile/`
> queda como referencia.

## Flujo (pantallas)
Login → **Inicio** (saludo + subir ECG + último estudio) → **Mis estudios** → **Detalle del estudio**
(clase + confianza + hallazgos) → **Recetas** → **Perfil**. Navegación por tabs inferiores.

## 🔐 Usuario paciente (sembrado en el backend)
`paciente@cardiodetect.local` / `Paciente2026!` (vinculado al expediente de María López, que ya tiene
un estudio prediagnosticado como MI).

## ▶️ Correr y conectar con el backend
```bash
# 1) Backend (en otra terminal)
cd web/backend && npm install && npm run dev        # http://localhost:4000

# 2) App móvil
cd mobile/expo-app && npm install
npm run web            # abre en el navegador (http://localhost:8081)
# o: npm start  -> escanea el QR con Expo Go (Android/iOS)
```
- En **web**, la app llama a `http://localhost:4000/api` (CORS habilitado en el backend).
- En **dispositivo**, define `EXPO_PUBLIC_API_URL=http://<IP-de-tu-PC>:4000/api` (o `10.0.2.2` en el
  emulador Android) porque `localhost` apunta al teléfono.

**Verificado (2026-07-03):** login del paciente → `POST /api/auth/login 200`, `GET /api/me/studies 200`,
detalle del estudio con el prediagnóstico real del backend.

## ✅ Pruebas
```bash
npm run typecheck
npm test     # Jest: cliente de API (fetch mockeado) + lógica de etiquetas de clase
```
El CI ([`.github/workflows/ci.yml`](../../.github/workflows/ci.yml)) corre el job **mobile** (typecheck + test).
