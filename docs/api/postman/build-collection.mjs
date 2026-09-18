// Genera la colección de Postman de la API de CardioDetect.
//
//   node docs/api/postman/build-collection.mjs
//
// Produce CardioDetect.postman_collection.json (importable en Postman y ejecutable
// con Newman). Los scripts se escriben aquí como funciones para que se lean y se
// revisen como código; al generar se convierten a texto.
import { writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));

/** Cuerpo de una función como líneas de script de Postman. */
const script = (fn) => {
  const src = fn.toString();
  const lines = src.slice(src.indexOf("{") + 1, src.lastIndexOf("}")).split("\n").filter((l) => l.trim());
  const indent = Math.min(...lines.map((l) => l.match(/^ */)[0].length));
  return lines.map((l) => l.slice(indent));
};
const url = (path) => {
  const [p, q] = path.split("?");
  return {
    raw: `{{base_url}}${path}`, host: ["{{base_url}}"], path: p.split("/").filter(Boolean),
    ...(q ? { query: q.split("&").map((kv) => { const [key, value] = kv.split("="); return { key, value }; }) } : {}),
  };
};
const req = (name, method, path, { auth, body, form, tests, pre } = {}) => ({
  name,
  event: [
    ...(pre ? [{ listen: "prerequest", script: { type: "text/javascript", exec: script(pre) } }] : []),
    ...(tests ? [{ listen: "test", script: { type: "text/javascript", exec: script(tests) } }] : []),
  ],
  request: {
    method,
    header: [
      ...(auth ? [{ key: "Authorization", value: `Bearer {{${auth}}}` }] : []),
      ...(body ? [{ key: "Content-Type", value: "application/json" }] : []),
    ],
    ...(body ? { body: { mode: "raw", raw: JSON.stringify(body, null, 2) } } : {}),
    ...(form ? { body: { mode: "formdata", formdata: form } } : {}),
    url: url(path),
  },
});
const folder = (name, description, item) => ({ name, description, item });

// ---------------------------------------------------------------------------
// Pre-request de verificación: código TOTP (RFC 6238, SHA-1, 30 s) con crypto-js,
// incluido en Postman. Va en la petición y no en la colección porque Postman
// ejecuta el script de colección antes que el de la petición.
// SÓLO para cuentas de prueba: calcular el código equivale a guardar el segundo
// factor junto a la contraseña.
// ---------------------------------------------------------------------------
const totpPre = (quien) => `
const cryptoJs = require("crypto-js");
const base32AHex = (b32) => {
  const abc = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
  let bits = "";
  for (const c of b32.replace(/=+$/, "").toUpperCase()) bits += abc.indexOf(c).toString(2).padStart(5, "0");
  let hex = "";
  for (let i = 0; i + 8 <= bits.length; i += 8) hex += parseInt(bits.substr(i, 8), 2).toString(16).padStart(2, "0");
  return hex;
};
const secret = pm.collectionVariables.get("${quien}_totp_secret") || pm.environment.get("${quien}_totp_secret");
if (!secret) throw new Error("Falta ${quien}_totp_secret: la cuenta ya tiene autenticador y el entorno no trae su secreto.");
const paso = Math.floor(Date.now() / 30000).toString(16).padStart(16, "0");
const hmac = cryptoJs.HmacSHA1(cryptoJs.enc.Hex.parse(paso), cryptoJs.enc.Hex.parse(base32AHex(secret))).toString();
const off = parseInt(hmac.slice(-1), 16);
const num = (parseInt(hmac.substr(off * 2, 8), 16) & 0x7fffffff) % 1000000;
pm.collectionVariables.set("totp_code", String(num).padStart(6, "0"));
`.trim().split("\n");

// ---------------------------------------------------------------------------
// Scripts reutilizados por el acceso en dos pasos.
// ---------------------------------------------------------------------------
const loginTests = (quien) => new Function("pm", `
  pm.test("Responde 200", () => pm.response.to.have.status(200));
  const body = pm.response.json();
  pm.test("La contraseña sola no entrega sesión", () => {
    pm.expect(body).to.not.have.property("access_token");
    pm.expect(body.mfa_token).to.be.a("string");
  });
  if (body.mfa_setup_required) {
    // Primer acceso: el servidor propone el secreto. Sólo se acepta registrarlo
    // en entornos marcados para ello (cuentas de prueba), nunca en una cuenta real.
    pm.test("El entorno permite registrar el autenticador de esta cuenta", () =>
      pm.expect(pm.environment.get("allow_enroll"), "allow_enroll").to.eql("true"));
    pm.collectionVariables.set("${quien}_totp_secret", body.secret);
  }
  pm.collectionVariables.set("${quien}_mfa_token", body.mfa_token);
`);

const verifyTests = (quien) => new Function("pm", `
  pm.test("Responde 200 con sesión", () => {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json().access_token).to.be.a("string");
  });
  const body = pm.response.json();
  pm.collectionVariables.set("${quien}_token", body.access_token);
  pm.collectionVariables.set("${quien}_used_code", pm.collectionVariables.get("totp_code"));
  pm.test("Rol ${quien === "doctor" ? "doctor" : "patient"}", () =>
    pm.expect(body.user.role).to.eql("${quien === "doctor" ? "doctor" : "patient"}"));
`);

// Convierte las funciones construidas con new Function a script de Postman.
const fnScript = (f) => f.toString().split("\n").slice(2, -1).map((l) => l.replace(/^ {2}/, ""));
const reqF = (name, method, path, opts) => {
  const r = req(name, method, path, { ...opts, tests: undefined, pre: undefined });
  r.event = [
    ...(opts.preF ? [{ listen: "prerequest", script: { type: "text/javascript", exec: opts.preF } }] : []),
    ...(opts.testsF ? [{ listen: "test", script: { type: "text/javascript", exec: fnScript(opts.testsF) } }] : []),
  ];
  return r;
};

// ---------------------------------------------------------------------------
const collection = {
  info: {
    name: "CardioDetect API",
    description: "Pruebas de la API REST de CardioDetect (docs/api/openapi.yaml). Generada por build-collection.mjs; "
      + "ver docs/api/postman/README.md. Ejecutar las carpetas en orden: cada una deja variables para las siguientes.",
    schema: "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
  },
  variable: [],
  item: [
    folder("00 Salud", "Prueba de humo: el backend responde.", [
      req("GET /health", "GET", "/health", {
        tests: () => {
          pm.test("Responde 200 en menos de 3 s", () => {
            pm.response.to.have.status(200);
            pm.expect(pm.response.responseTime).to.be.below(3000);
          });
          pm.test("Informa el estado de la IA", () => pm.expect(pm.response.json().ia_connected).to.be.a("boolean"));
          if (pm.environment.get("expect_ia") === "true")
            pm.test("La IA está conectada", () => pm.expect(pm.response.json().ia_connected).to.eql(true));
        },
      }),
    ]),

    folder("01 Acceso del médico", "Acceso en dos pasos (RF-W01, RNF-02).", [
      reqF("Login con contraseña", "POST", "/api/auth/login", {
        body: { email: "{{doctor_email}}", password: "{{doctor_password}}" }, testsF: loginTests("doctor"),
      }),
      reqF("Verificar código del autenticador", "POST", "/api/auth/mfa/verify", {
        body: { mfa_token: "{{doctor_mfa_token}}", code: "{{totp_code}}" },
        preF: totpPre("doctor"), testsF: verifyTests("doctor"),
      }),
      req("GET /api/me", "GET", "/api/me", {
        auth: "doctor_token",
        tests: () => {
          pm.test("Devuelve el perfil del médico", () => {
            pm.response.to.have.status(200);
            pm.expect(pm.response.json().role).to.eql("doctor");
          });
        },
      }),
    ]),

    folder("02 Seguridad negativa", "Lo que el sistema debe rechazar (RNF-02, RNF-03).", [
      req("Login con contraseña incorrecta", "POST", "/api/auth/login", {
        body: { email: "{{doctor_email}}", password: "clave-incorrecta" },
        tests: () => { pm.test("Responde 401", () => pm.response.to.have.status(401)); },
      }),
      req("Pacientes sin token", "GET", "/api/patients", {
        tests: () => { pm.test("Responde 401", () => pm.response.to.have.status(401)); },
      }),
      req("Pacientes con token alterado", "GET", "/api/patients", {
        pre: () => {
          const t = pm.collectionVariables.get("doctor_token") || "a.b.c";
          pm.collectionVariables.set("tampered_token", t.slice(0, -3) + (t.endsWith("AAA") ? "BBB" : "AAA"));
        },
        auth: "tampered_token",
        tests: () => { pm.test("Responde 401", () => pm.response.to.have.status(401)); },
      }),
      reqF("Login para probar el segundo paso", "POST", "/api/auth/login", {
        body: { email: "{{doctor_email}}", password: "{{doctor_password}}" },
        testsF: new Function("pm", `
  pm.test("Pide el código", () => pm.expect(pm.response.json().mfa_required).to.eql(true));
  pm.collectionVariables.set("doctor_mfa_token", pm.response.json().mfa_token);
`),
      }),
      req("Reutilizar el código ya usado", "POST", "/api/auth/mfa/verify", {
        body: { mfa_token: "{{doctor_mfa_token}}", code: "{{doctor_used_code}}" },
        tests: () => {
          pm.test("Un código TOTP no sirve dos veces: 401", () => pm.response.to.have.status(401));
          pm.test("No entrega sesión", () => pm.expect(pm.response.json()).to.not.have.property("access_token"));
        },
      }),
      req("Código con formato válido pero incorrecto", "POST", "/api/auth/mfa/verify", {
        pre: () => {
          const usado = pm.collectionVariables.get("doctor_used_code") || "000000";
          pm.collectionVariables.set("wrong_code", String((Number(usado) + 500000) % 1000000).padStart(6, "0"));
        },
        body: { mfa_token: "{{doctor_mfa_token}}", code: "{{wrong_code}}" },
        tests: () => { pm.test("Responde 401", () => pm.response.to.have.status(401)); },
      }),
    ]),

    folder("03 Pacientes", "Expediente (RF-W02).", [
      req("Listar pacientes", "GET", "/api/patients", {
        auth: "doctor_token",
        tests: () => {
          pm.test("Responde 200 con pacientes", () => {
            pm.response.to.have.status(200);
            pm.expect(pm.response.json().data).to.be.an("array").that.is.not.empty;
          });
          const lista = pm.response.json().data;
          const maria = lista.find((p) => p.record_number === "EXP-001023") || lista[0];
          pm.collectionVariables.set("patient_id", maria.id);
        },
      }),
      req("Editar fecha de nacimiento", "PUT", "/api/patients/{{patient_id}}", {
        auth: "doctor_token", body: { birth_date: "1968-03-14", blood_type: "O+" },
        tests: () => {
          pm.test("Responde 200", () => pm.response.to.have.status(200));
          pm.test("Calcula la edad desde la fecha", () => {
            const hoy = new Date();
            let edad = hoy.getFullYear() - 1968;
            if (hoy.getMonth() + 1 < 3 || (hoy.getMonth() + 1 === 3 && hoy.getDate() < 14)) edad--;
            pm.expect(pm.response.json().age).to.eql(edad);
          });
        },
      }),
      req("Fecha de nacimiento futura", "PUT", "/api/patients/{{patient_id}}", {
        auth: "doctor_token", body: { birth_date: "2999-01-01" },
        tests: () => { pm.test("Responde 422", () => pm.response.to.have.status(422)); },
      }),
      req("Agregar nota clínica", "POST", "/api/patients/{{patient_id}}/notes", {
        auth: "doctor_token", body: { body: "Nota creada por la colección de Postman." },
        tests: () => {
          pm.test("Responde 201", () => pm.response.to.have.status(201));
          pm.test("El servidor fija autor y fecha", () => {
            pm.expect(pm.response.json().doctor_name).to.be.a("string").and.not.empty;
            pm.expect(Date.parse(pm.response.json().created_at)).to.be.a("number");
          });
        },
      }),
    ]),

    folder("04 Estudios y HITL", "Subida, prediagnóstico y validación (RF-M03, RF-B01, RF-W04). Requiere la IA.", [
      req("Subir ECG", "POST", "/api/studies", {
        auth: "doctor_token",
        form: [
          { key: "patient_id", value: "{{patient_id}}", type: "text" },
          { key: "image", type: "file", src: "ai/samples/dataset_MI_ejemplo.jpg" },
        ],
        tests: () => {
          pm.test("Crea el estudio", () => pm.response.to.have.status(201));
          const s = pm.response.json();
          pm.test("Queda prediagnosticado con una clase válida", () => {
            pm.expect(s.status).to.eql("prediagnosticado");
            pm.expect(["MI", "HB", "PMI", "Normal"]).to.include(s.prediction.predicted_class);
          });
          pm.test("Responde en menos de 5 s (RNF-05)", () => pm.expect(pm.response.responseTime).to.be.below(5000));
          pm.collectionVariables.set("study_id", s.id);
          pm.collectionVariables.set("predicted_class", s.prediction && s.prediction.predicted_class);
        },
      }),
      req("Subir sin imagen", "POST", "/api/studies", {
        auth: "doctor_token", form: [{ key: "patient_id", value: "{{patient_id}}", type: "text" }],
        tests: () => { pm.test("Responde 422", () => pm.response.to.have.status(422)); },
      }),
      req("Abrir el estudio", "GET", "/api/studies/{{study_id}}", {
        auth: "doctor_token",
        tests: () => {
          pm.test("Responde 200 con anomalías y enlace de imagen", () => {
            pm.response.to.have.status(200);
            pm.expect(pm.response.json().prediction.anomalies).to.be.an("array");
            pm.expect(pm.response.json().image_url).to.include("t=");
          });
        },
      }),
      req("Corregir sin clase corregida", "POST", "/api/studies/{{study_id}}/validate", {
        auth: "doctor_token", body: { action: "correct" },
        tests: () => { pm.test("Responde 422", () => pm.response.to.have.status(422)); },
      }),
      req("Autorizar el prediagnóstico", "POST", "/api/studies/{{study_id}}/validate", {
        auth: "doctor_token", body: { action: "authorize" },
        tests: () => {
          pm.test("Responde 200", () => pm.response.to.have.status(200));
          pm.test("La clase final es la predicha", () =>
            pm.expect(pm.response.json().final_class).to.eql(pm.collectionVariables.get("predicted_class")));
        },
      }),
    ]),

    folder("05 Recetas", "Receta electrónica con firma (RF-W05, RF-M04).", [
      req("Catálogo de medicamentos", "GET", "/api/medications", {
        auth: "doctor_token",
        tests: () => {
          pm.test("Incluye Losartán (0501)", () =>
            pm.expect(pm.response.json().map((m) => m.key)).to.include("0501"));
        },
      }),
      req("Receta con medicamento fuera del catálogo", "POST", "/api/prescriptions", {
        auth: "doctor_token",
        body: { patient_id: "{{patient_id}}", items: [{ medication_key: "9999", dose: "1", frequency: "1", route: "oral", duration: "1" }] },
        tests: () => { pm.test("Responde 422", () => pm.response.to.have.status(422)); },
      }),
      req("Crear receta", "POST", "/api/prescriptions", {
        auth: "doctor_token",
        body: {
          patient_id: "{{patient_id}}", diet_recommendations: "Dieta baja en sodio.",
          items: [{ medication_key: "0501", dose: "50 mg", frequency: "cada 24 horas", route: "oral", duration: "30 días" }],
        },
        tests: () => {
          pm.test("Queda en borrador", () => {
            pm.response.to.have.status(201);
            pm.expect(pm.response.json().status).to.eql("draft");
          });
          pm.collectionVariables.set("prescription_id", pm.response.json().id);
        },
      }),
      req("Firmar con contraseña incorrecta", "POST", "/api/prescriptions/{{prescription_id}}/sign", {
        auth: "doctor_token", body: { signature_password: "no-es-la-firma" },
        tests: () => { pm.test("Responde 401", () => pm.response.to.have.status(401)); },
      }),
      req("Firmar la receta", "POST", "/api/prescriptions/{{prescription_id}}/sign", {
        auth: "doctor_token", body: { signature_password: "{{doctor_signature}}" },
        tests: () => {
          pm.test("Queda firmada con fecha", () => {
            pm.response.to.have.status(200);
            pm.expect(pm.response.json().status).to.eql("signed");
            pm.expect(pm.response.json().signed_at).to.be.a("string");
          });
        },
      }),
    ]),

    folder("06 Paciente", "App móvil del paciente (RF-M01, RF-M05, RNF-03).", [
      reqF("Login del paciente", "POST", "/api/auth/login", {
        body: { email: "{{patient_email}}", password: "{{patient_password}}" }, testsF: loginTests("patient"),
      }),
      reqF("Verificar código del paciente", "POST", "/api/auth/mfa/verify", {
        body: { mfa_token: "{{patient_mfa_token}}", code: "{{totp_code}}", device_name: "Newman" },
        preF: totpPre("patient"), testsF: verifyTests("patient"),
      }),
      req("Mis estudios", "GET", "/api/me/studies", {
        auth: "patient_token",
        tests: () => {
          pm.test("Responde 200 con una lista", () => {
            pm.response.to.have.status(200);
            pm.expect(pm.response.json()).to.be.an("array");
          });
        },
      }),
      req("Mis recetas", "GET", "/api/me/prescriptions", {
        auth: "patient_token",
        tests: () => {
          const rx = pm.response.json().find((r) => r.id === pm.collectionVariables.get("prescription_id"));
          pm.test("Ve la receta firmada con su dieta (RF-M04, RF-M05)", () => {
            pm.expect(rx, "receta de la carpeta 05").to.be.an("object");
            pm.expect(rx.status).to.eql("signed");
            pm.expect(rx.diet_recommendations).to.eql("Dieta baja en sodio.");
          });
        },
      }),
      req("Listar pacientes del médico", "GET", "/api/patients", {
        auth: "patient_token",
        tests: () => { pm.test("RBAC: responde 403", () => pm.response.to.have.status(403)); },
      }),
    ]),

    folder("07 Citas", "Citas pedidas desde la app.", [
      req("Días con disponibilidad", "GET", "/api/me/appointment-days?days=14", {
        auth: "patient_token",
        tests: () => {
          pm.test("Responde 200", () => pm.response.to.have.status(200));
          const dia = pm.response.json().days.find((d) => d.available > 0);
          pm.test("Hay al menos un día con horarios", () => pm.expect(dia).to.be.an("object"));
          pm.collectionVariables.set("appointment_date", dia && dia.date);
        },
      }),
      req("Horarios del día", "GET", "/api/me/appointment-slots?date={{appointment_date}}", {
        auth: "patient_token",
        tests: () => {
          pm.test("Responde 200 con horarios", () => pm.expect(pm.response.json().slots).to.not.be.empty);
          // El último del día: es el que menos probablemente ya pasó.
          const slots = pm.response.json().slots;
          pm.collectionVariables.set("slot_starts_at", slots[slots.length - 1].starts_at);
        },
      }),
      req("Pedir cita", "POST", "/api/me/appointments", {
        auth: "patient_token", body: { starts_at: "{{slot_starts_at}}", reason: "Prueba de Newman" },
        tests: () => {
          pm.test("Queda confirmada", () => {
            pm.response.to.have.status(201);
            pm.expect(pm.response.json().status).to.eql("confirmada");
          });
          pm.collectionVariables.set("appointment_id", pm.response.json().id);
        },
      }),
      req("Pedir el mismo horario otra vez", "POST", "/api/me/appointments", {
        auth: "patient_token", body: { starts_at: "{{slot_starts_at}}" },
        tests: () => { pm.test("Responde 409", () => pm.response.to.have.status(409)); },
      }),
      req("Cancelar la cita", "POST", "/api/appointments/{{appointment_id}}/cancel", {
        auth: "patient_token",
        tests: () => {
          pm.test("Queda cancelada", () => {
            pm.response.to.have.status(200);
            pm.expect(pm.response.json().status).to.eql("cancelada");
          });
        },
      }),
    ]),
    folder("08 Mensajes", "Conversación entre el paciente y su médico.", [
      req("El paciente pregunta sobre su ECG", "POST", "/api/me/messages", {
        auth: "patient_token",
        body: { body: "¿Qué significa lo que salió en mi electrocardiograma?" },
        // La referencia al estudio sólo se agrega si la carpeta 04 corrió: en CI
        // no hay servicio de IA y esa carpeta se omite, pero el hilo debe probarse igual.
        pre: () => {
          const id = pm.collectionVariables.get("study_id");
          const conEstudio = /^[0-9a-f]{8}-[0-9a-f]{4}-/.test(id || "");
          pm.collectionVariables.set("hay_estudio", conEstudio ? "si" : "no");
          const cuerpo = { body: "¿Qué significa lo que salió en mi electrocardiograma?" };
          if (conEstudio) cuerpo.study_id = id;
          pm.request.body.update({ mode: "raw", raw: JSON.stringify(cuerpo) });
        },
        tests: () => {
          pm.test("Queda registrado como del paciente", () => {
            pm.response.to.have.status(201);
            pm.expect(pm.response.json().sender_role).to.eql("patient");
          });
          if (pm.collectionVariables.get("hay_estudio") === "si") {
            pm.test("Conserva la referencia al ECG", () =>
              pm.expect(pm.response.json().study_id).to.eql(pm.collectionVariables.get("study_id")));
          }
        },
      }),
      req("Mensaje vacío", "POST", "/api/me/messages", {
        auth: "patient_token", body: { body: "   " },
        tests: () => { pm.test("Responde 422", () => pm.response.to.have.status(422)); },
      }),
      req("El médico ve el hilo sin leer", "GET", "/api/patients/{{patient_id}}/messages", {
        auth: "doctor_token",
        tests: () => {
          const r = pm.response.json();
          pm.test("El médico ve el mensaje sin leer", () => {
            pm.response.to.have.status(200);
            pm.expect(r.unread).to.be.above(0);
          });
          if (pm.collectionVariables.get("hay_estudio") === "si") {
            pm.test("Con el anclaje ya resuelto", () =>
              pm.expect(r.data[r.data.length - 1].anchor.kind).to.eql("study"));
          }
        },
      }),
      req("El médico responde", "POST", "/api/patients/{{patient_id}}/messages", {
        auth: "doctor_token", body: { body: "Lo revisamos en tu próxima cita." },
        tests: () => {
          pm.test("Queda registrado como del médico", () => {
            pm.response.to.have.status(201);
            pm.expect(pm.response.json().sender_role).to.eql("doctor");
          });
        },
      }),
      req("El médico marca leído", "POST", "/api/patients/{{patient_id}}/messages/read", {
        auth: "doctor_token",
        tests: () => {
          pm.test("Marca los del paciente", () => {
            pm.response.to.have.status(200);
            pm.expect(pm.response.json().read).to.be.above(0);
          });
        },
      }),
      req("El paciente ve la respuesta", "GET", "/api/me/messages", {
        auth: "patient_token",
        tests: () => {
          const r = pm.response.json();
          pm.test("Su hilo trae la respuesta del médico sin leer", () => {
            pm.response.to.have.status(200);
            pm.expect(r.unread).to.eql(1);
            pm.expect(r.data[r.data.length - 1].sender_role).to.eql("doctor");
          });
        },
      }),
    ]),

  ],
};

writeFileSync(join(HERE, "CardioDetect.postman_collection.json"), JSON.stringify(collection, null, 2) + "\n");
console.log("OK -> CardioDetect.postman_collection.json");
