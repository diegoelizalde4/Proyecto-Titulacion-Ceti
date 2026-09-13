// Step definitions (BDD) del flujo HITL. Importan el app COMPILADO (dist/) y lo
// ejercitan con supertest, sin necesitar servidor ni IA reales (la IA se stubbea).
import assert from "node:assert/strict";
import { Given, When, Then, Before } from "@cucumber/cucumber";
import request from "supertest";
import { createApp } from "../../../dist/app.js";
import { config } from "../../../dist/config.js";
import { store } from "../../../dist/store/index.js";
import { signAccess } from "../../../dist/auth/jwt.js";

// Nota: el estudio sembrado ya trae predicción; para subidas nuevas, la IA real
// puede no estar arriba. Los escenarios de subida usan el estudio sembrado del
// paciente para no depender del microservicio de IA en BDD.

Before(function () {
  this.app = createApp();
  this.token = null;
  this.patientId = null;
  this.studyId = null;
  this.prescriptionId = null;
});

async function authHeader(w) {
  return { Authorization: `Bearer ${w.token}` };
}

// El acceso con contraseña + autenticador se prueba en tests/auth.test.ts; aquí
// se parte de la sesión ya iniciada del médico sembrado.
Given("que inicio sesión como el médico especial", async function () {
  const doctor = await store.findUserByEmail(config.specialUser.email);
  assert.ok(doctor);
  this.token = signAccess(doctor);
});

Given("tengo un paciente asignado", async function () {
  const res = await request(this.app).get("/api/patients").set(await authHeader(this));
  assert.equal(res.status, 200);
  assert.ok(res.body.data.length > 0);
  this.patientId = res.body.data[0].id;
});

When("subo una imagen de ECG del paciente", async function () {
  // Usa el estudio sembrado (ya prediagnosticado) del paciente para independizar
  // el BDD del microservicio de IA. Verifica el detalle del estudio.
  const rec = await request(this.app).get(`/api/patients/${this.patientId}`).set(await authHeader(this));
  this.studyId = rec.body.studies[0].id;
  const detail = await request(this.app).get(`/api/studies/${this.studyId}`).set(await authHeader(this));
  this.study = detail.body;
});

Then("el estudio queda {string} con una clase predicha", async function (status) {
  assert.equal(this.study.status, status);
  assert.ok(this.study.prediction.predicted_class);
});

When("autorizo el prediagnóstico", async function () {
  const res = await request(this.app).post(`/api/studies/${this.studyId}/validate`)
    .set(await authHeader(this)).send({ action: "authorize" });
  assert.equal(res.status, 200);
  this.validation = res.body;
});

When("corrijo el prediagnóstico a {string}", async function (cls) {
  const res = await request(this.app).post(`/api/studies/${this.studyId}/validate`)
    .set(await authHeader(this)).send({ action: "correct", corrected_class: cls });
  assert.equal(res.status, 200);
  this.validation = res.body;
});

Then("el estudio queda {string}", async function (status) {
  const detail = await request(this.app).get(`/api/studies/${this.studyId}`).set(await authHeader(this));
  assert.equal(detail.body.status, status);
});

Then("la clase final coincide con la predicha por la IA", function () {
  assert.equal(this.validation.final_class, this.study.prediction.predicted_class);
});

Then("la clase final es {string}", function (cls) {
  assert.equal(this.validation.final_class, cls);
});

When("creo una receta con un medicamento del catálogo", async function () {
  const meds = await request(this.app).get("/api/medications").set(await authHeader(this));
  const key = meds.body[0].key;
  const res = await request(this.app).post("/api/prescriptions").set(await authHeader(this)).send({
    patient_id: this.patientId,
    items: [{ medication_key: key, dose: "1 tableta", frequency: "Cada 24 h", route: "Oral", duration: "30 días" }],
  });
  assert.equal(res.status, 201);
  this.prescriptionId = res.body.id;
  this.prescription = res.body;
});

Then("la receta queda en estado {string}", function (status) {
  assert.equal(this.prescription.status, status);
});

When("firmo la receta con mi contraseña de firma", async function () {
  const res = await request(this.app).post(`/api/prescriptions/${this.prescriptionId}/sign`)
    .set(await authHeader(this)).send({ signature_password: config.specialUser.signaturePassword });
  assert.equal(res.status, 200);
  this.prescription = res.body;
});
