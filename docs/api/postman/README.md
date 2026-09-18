# Colección de Postman de la API

`CardioDetect.postman_collection.json` se genera con `build-collection.mjs`. Para cambiar una prueba
se edita el generador y se vuelve a ejecutar; no se edita el JSON a mano.

```bash
node docs/api/postman/build-collection.mjs
```

## Carpetas

| Carpeta | Qué prueba |
|---|---|
| 00 Salud | `/health` responde en menos de 3 s |
| 01 Acceso del médico | Contraseña y después código del autenticador |
| 02 Seguridad negativa | Clave incorrecta, sin token, token alterado, código reutilizado, código incorrecto |
| 03 Pacientes | Lista, edición con cálculo de edad, fecha futura rechazada, nota clínica |
| 04 Estudios y HITL | Subida con la IA real, 422 sin imagen, detalle, corrección sin clase, autorización |
| 05 Recetas | Catálogo, clave inexistente, borrador, firma incorrecta, firma |
| 06 Paciente | Acceso del paciente, sus estudios y recetas, 403 al listar pacientes |
| 07 Citas | Días y horarios, reserva, choque de horario (409), cancelación |
| 08 Mensajes | El paciente pregunta anclando su ECG, mensaje vacío (422), respuesta del médico, acuse de lectura |

Las carpetas dependen de las anteriores: se ejecutan en orden.

## Ejecutar en local

El backend en memoria arranca sin autenticador configurado, y la colección lo registra
(`allow_enroll=true` en el entorno local). Por eso cada ejecución completa necesita un backend
recién iniciado.

```bash
npx newman@6 run docs/api/postman/CardioDetect.postman_collection.json \
  -e docs/api/postman/local.postman_environment.json \
  --env-var base_url=http://localhost:4000 \
  --env-var doctor_password=... --env-var doctor_signature=... --env-var patient_password=... \
  --env-var expect_ia=true
```

La carpeta 04 necesita el servicio de IA (`docker compose up` en `web/`). En GitHub Actions se
omite y se ejecutan las demás.

## Segundo factor

El pre-request de las verificaciones calcula el código TOTP con crypto-js a partir del secreto
que devuelve el primer login. Usarlo **sólo con cuentas de prueba**: guardar el secreto de una
cuenta real junto a su contraseña anula el segundo factor. Contra Azure hay que crear una cuenta
dedicada y pasar su secreto como `doctor_totp_secret` (y `allow_enroll` distinto de `true`).
