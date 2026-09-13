import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { api, ApiError } from "../api";
import { ageFrom, localDate } from "../format";
import {
  ActivationCode, BLOOD_TYPES, Field, MARITAL_STATUSES, binder, bmi, toForm, toPayload,
} from "./record/patientForm";

export function NewPatient() {
  const [form, setForm] = useState(() => toForm());
  const [errors, setErrors] = useState<Record<string, string[]>>({});
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [created, setCreated] = useState<any>(null);
  const today = localDate(new Date());
  const bind = binder(form, setForm);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setBusy(true); setErrors({}); setError("");
    try {
      setCreated(await api.createPatient(toPayload(form)));
      window.scrollTo?.(0, 0);
    } catch (err) {
      const apiError = err as ApiError;
      setErrors(apiError.errors ?? {});
      setError(apiError.message || "No se pudo registrar al paciente.");
      window.scrollTo?.(0, 0);
    } finally { setBusy(false); }
  }

  if (created) {
    return (
      <div>
        <h1>Paciente registrado</h1>
        <div className="card" style={{ maxWidth: 680 }}>
          <div className="alert alert-success" style={{ marginBottom: 16 }}>
            {created.full_name} quedó registrado con el expediente <b>{created.record_number}</b>.
          </div>
          <ActivationCode activation={created.activation} email={created.email} />
          <div style={{ display: "flex", gap: 8, marginTop: 20 }}>
            <Link className="btn btn-primary" to={`/pacientes/${created.id}`}>Abrir expediente</Link>
            <button className="btn btn-ghost" type="button"
              onClick={() => { setCreated(null); setForm(toForm()); }}>Registrar otro paciente</button>
          </div>
        </div>
      </div>
    );
  }

  const age = form.birth_date && form.birth_date <= today ? ageFrom(form.birth_date) : null;
  const imc = bmi(Number(form.weight_kg.replace(",", ".")), Number(form.height_cm));

  return (
    <form onSubmit={submit} noValidate style={{ maxWidth: 980 }}>
      <h1 style={{ marginBottom: 4 }}>Nuevo paciente</h1>
      <p className="muted" style={{ marginTop: 0 }}>
        Los campos con <span className="req">*</span> son obligatorios. Con el correo se crea la cuenta del paciente
        para la app móvil.
      </p>
      {error && <div className="alert alert-error" role="alert" style={{ marginBottom: 12 }}>{error}</div>}

      <section className="card form-section">
        <h3>Identificación</h3>
        <div className="form-grid">
          <Field label="Nombre completo" htmlFor="full_name" error={errors.full_name} required full>
            <input className="input" placeholder="Nombre(s) y apellidos" autoComplete="off" {...bind("full_name")} />
          </Field>
          <Field label="Fecha de nacimiento" htmlFor="birth_date" error={errors.birth_date} required
            hint={age !== null ? `Edad: ${age} años` : undefined}>
            <input className="input" type="date" max={today} {...bind("birth_date")} />
          </Field>
          <Field label="Sexo" htmlFor="sex" error={errors.sex} required>
            <select className="input" {...bind("sex")}>
              <option value="">Selecciona…</option>
              <option value="F">Femenino</option>
              <option value="M">Masculino</option>
            </select>
          </Field>
          <Field label="CURP" htmlFor="curp" error={errors.curp} hint="18 caracteres.">
            <input className="input" maxLength={18} style={{ textTransform: "uppercase" }} {...bind("curp")} />
          </Field>
          <Field label="Estado civil" htmlFor="marital_status" error={errors.marital_status}>
            <select className="input" {...bind("marital_status")}>
              <option value="">—</option>
              {MARITAL_STATUSES.map((m) => <option key={m} value={m}>{m}</option>)}
            </select>
          </Field>
          <Field label="Ocupación" htmlFor="occupation" error={errors.occupation}>
            <input className="input" {...bind("occupation")} />
          </Field>
        </div>
      </section>

      <section className="card form-section">
        <h3>Contacto</h3>
        <div className="form-grid">
          <Field label="Correo electrónico" htmlFor="email" error={errors.email} required
            hint="El paciente lo usará para entrar a la app.">
            <input className="input" type="email" placeholder="paciente@correo.mx" autoComplete="off" {...bind("email")} />
          </Field>
          <Field label="Teléfono" htmlFor="phone" error={errors.phone} required>
            <input className="input" type="tel" placeholder="33 1234 5678" {...bind("phone")} />
          </Field>
          <Field label="Domicilio" htmlFor="address" error={errors.address} full>
            <input className="input" placeholder="Calle y número, colonia, municipio, estado" {...bind("address")} />
          </Field>
          <Field label="Contacto de emergencia" htmlFor="emergency_contact_name" error={errors.emergency_contact_name}>
            <input className="input" placeholder="Nombre completo" {...bind("emergency_contact_name")} />
          </Field>
          <Field label="Parentesco" htmlFor="emergency_contact_relationship" error={errors.emergency_contact_relationship}>
            <input className="input" placeholder="Hija, esposo…" {...bind("emergency_contact_relationship")} />
          </Field>
          <Field label="Teléfono de emergencia" htmlFor="emergency_contact_phone" error={errors.emergency_contact_phone}>
            <input className="input" type="tel" {...bind("emergency_contact_phone")} />
          </Field>
        </div>
      </section>

      <section className="card form-section">
        <h3>Datos clínicos</h3>
        <div className="form-grid form-grid-3">
          <Field label="Tipo de sangre" htmlFor="blood_type" error={errors.blood_type}>
            <select className="input" {...bind("blood_type")}>
              <option value="">No se sabe</option>
              {BLOOD_TYPES.map((b) => <option key={b} value={b}>{b}</option>)}
            </select>
          </Field>
          <Field label="Peso (kg)" htmlFor="weight_kg" error={errors.weight_kg}>
            <input className="input" inputMode="decimal" placeholder="70.5" {...bind("weight_kg")} />
          </Field>
          <Field label="Talla (cm)" htmlFor="height_cm" error={errors.height_cm}
            hint={imc ? `IMC: ${imc}` : undefined}>
            <input className="input" inputMode="numeric" placeholder="165" {...bind("height_cm")} />
          </Field>
        </div>
        <div className="form-grid" style={{ marginTop: 14 }}>
          <Field label="Antecedentes personales patológicos" htmlFor="background" error={errors.background}
            hint="Separados por comas." full>
            <input className="input" placeholder="Hipertensión, Diabetes tipo 2" {...bind("background")} />
          </Field>
          <Field label="Antecedentes heredofamiliares" htmlFor="family_history" error={errors.family_history}
            hint="Separados por comas." full>
            <input className="input" placeholder="Infarto (padre), Diabetes (madre)" {...bind("family_history")} />
          </Field>
          <Field label="Alergias" htmlFor="allergies" error={errors.allergies} hint="Separadas por comas.">
            <input className="input" placeholder="Penicilina" {...bind("allergies")} />
          </Field>
          <Field label="Medicamentos actuales" htmlFor="current_medications" error={errors.current_medications}
            hint="Separados por comas.">
            <input className="input" placeholder="Losartán 50 mg c/24 h" {...bind("current_medications")} />
          </Field>
        </div>
      </section>

      <div style={{ display: "flex", gap: 8, margin: "18px 0 8px" }}>
        <button className="btn btn-primary" type="submit" disabled={busy}>
          {busy ? "Registrando…" : "Registrar paciente"}
        </button>
        <Link className="btn btn-ghost" to="/pacientes">Cancelar</Link>
      </div>
    </form>
  );
}
