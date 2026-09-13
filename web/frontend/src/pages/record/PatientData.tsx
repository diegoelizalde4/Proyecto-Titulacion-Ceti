import { useState, type FormEvent } from "react";
import { api, ApiError } from "../../api";
import { ageFrom, fmtCalendarDate, fmtDateTime, localDate } from "../../format";
import {
  ActivationCode, BLOOD_TYPES, Field, MARITAL_STATUSES, binder, bmi, toForm, toPayload, toText,
} from "./patientForm";

export function PatientData({ patient, onSaved }: { patient: any; onSaved: (p: any) => void }) {
  const [editing, setEditing] = useState(false);
  const [form, setForm] = useState(() => toForm(patient));
  const [errors, setErrors] = useState<Record<string, string[]>>({});
  const [notice, setNotice] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const today = localDate(new Date());
  const bind = binder(form, setForm);

  function startEditing() {
    setForm(toForm(patient)); setErrors({}); setNotice(null); setEditing(true);
  }

  async function save(e: FormEvent) {
    e.preventDefault();
    setBusy(true); setErrors({}); setNotice(null);
    try {
      const updated = await api.updatePatient(patient.id, toPayload(form));
      onSaved(updated);
      setEditing(false);
      setNotice({ ok: true, text: "Datos del paciente guardados." });
    } catch (err) {
      const apiError = err as ApiError;
      setErrors(apiError.errors ?? {});
      setNotice({ ok: false, text: apiError.message || "No se pudieron guardar los datos." });
    } finally { setBusy(false); }
  }

  const agePreview = form.birth_date && form.birth_date <= today ? ageFrom(form.birth_date) : null;

  if (!editing) {
    const imc = bmi(patient.weight_kg, patient.height_cm);
    const emergency = patient.emergency_contact_name
      ? [patient.emergency_contact_name,
        patient.emergency_contact_relationship && `(${patient.emergency_contact_relationship})`,
        patient.emergency_contact_phone && `· ${patient.emergency_contact_phone}`].filter(Boolean).join(" ")
      : "—";
    return (
      <>
        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
            <h3 style={{ margin: 0 }}>Datos del paciente</h3>
            <button className="btn btn-ghost" onClick={startEditing}>Editar datos</button>
          </div>
          {notice && <div className={`alert ${notice.ok ? "alert-success" : "alert-error"}`} style={{ marginBottom: 12 }}>{notice.text}</div>}
          <div className="form-grid">
            <Info label="Nombre" value={patient.full_name} />
            <Info label="Expediente" value={patient.record_number} />
            <Info label="Fecha de nacimiento" value={patient.birth_date ? fmtCalendarDate(patient.birth_date) : "—"} />
            <Info label="Edad" value={`${patient.age} años`} />
            <Info label="Sexo" value={patient.sex === "F" ? "Femenino" : "Masculino"} />
            <Info label="CURP" value={patient.curp || "—"} />
            <Info label="Estado civil" value={patient.marital_status || "—"} />
            <Info label="Ocupación" value={patient.occupation || "—"} />
            <Info label="Teléfono" value={patient.phone || "—"} />
            <Info label="Correo" value={patient.email || "—"} />
            <Info label="Domicilio" value={patient.address || "—"} />
            <Info label="Contacto de emergencia" value={emergency} />
            <Info label="Tipo de sangre" value={patient.blood_type || "—"} />
            <Info label="Peso · talla" value={patient.weight_kg || patient.height_cm
              ? `${patient.weight_kg ?? "—"} kg · ${patient.height_cm ?? "—"} cm${imc ? ` · IMC ${imc}` : ""}` : "—"} />
            <Info label="Antecedentes personales patológicos" value={toText(patient.background) || "—"} />
            <Info label="Antecedentes heredofamiliares" value={toText(patient.family_history) || "—"} />
            <Info label="Alergias" value={toText(patient.allergies) || "—"} />
            <Info label="Medicamentos actuales" value={toText(patient.current_medications) || "—"} />
          </div>
        </div>
        <AppAccount patient={patient} onChange={onSaved} />
      </>
    );
  }

  return (
    <form className="card" onSubmit={save} noValidate>
      <h3 style={{ marginTop: 0 }}>Editar datos del paciente</h3>
      {notice && !notice.ok && <div className="alert alert-error" style={{ marginBottom: 12 }}>{notice.text}</div>}
      <div className="form-grid">
        <Field label="Nombre completo" htmlFor="full_name" error={errors.full_name}>
          <input className="input" {...bind("full_name")} required />
        </Field>
        <Field label="Sexo" htmlFor="sex" error={errors.sex}>
          <select className="input" {...bind("sex")}>
            <option value="F">Femenino</option>
            <option value="M">Masculino</option>
          </select>
        </Field>
        <Field label="Fecha de nacimiento" htmlFor="birth_date" error={errors.birth_date}
          hint={agePreview !== null ? `Edad calculada: ${agePreview} años` : "La edad se calcula sola."}>
          <input className="input" type="date" max={today} {...bind("birth_date")} />
        </Field>
        <Field label="CURP" htmlFor="curp" error={errors.curp}>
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
        <Field label="Teléfono" htmlFor="phone" error={errors.phone}>
          <input className="input" type="tel" placeholder="33 1234 5678" {...bind("phone")} />
        </Field>
        <Field label="Correo" htmlFor="email" error={errors.email}>
          <input className="input" type="email" placeholder="paciente@correo.mx" {...bind("email")} />
        </Field>
        <Field label="Domicilio" htmlFor="address" error={errors.address} full>
          <input className="input" {...bind("address")} />
        </Field>
        <Field label="Contacto de emergencia" htmlFor="emergency_contact_name" error={errors.emergency_contact_name}>
          <input className="input" placeholder="Nombre completo" {...bind("emergency_contact_name")} />
        </Field>
        <Field label="Parentesco" htmlFor="emergency_contact_relationship" error={errors.emergency_contact_relationship}>
          <input className="input" {...bind("emergency_contact_relationship")} />
        </Field>
        <Field label="Teléfono de emergencia" htmlFor="emergency_contact_phone" error={errors.emergency_contact_phone}>
          <input className="input" type="tel" {...bind("emergency_contact_phone")} />
        </Field>
        <Field label="Tipo de sangre" htmlFor="blood_type" error={errors.blood_type}>
          <select className="input" {...bind("blood_type")}>
            <option value="">No se sabe</option>
            {BLOOD_TYPES.map((b) => <option key={b} value={b}>{b}</option>)}
          </select>
        </Field>
        <Field label="Peso (kg)" htmlFor="weight_kg" error={errors.weight_kg}>
          <input className="input" inputMode="decimal" {...bind("weight_kg")} />
        </Field>
        <Field label="Talla (cm)" htmlFor="height_cm" error={errors.height_cm}>
          <input className="input" inputMode="numeric" {...bind("height_cm")} />
        </Field>
        <Field label="Antecedentes personales patológicos" htmlFor="background" hint="Separados por comas."
          error={errors.background} full>
          <input className="input" placeholder="Hipertensión, Diabetes tipo 2" {...bind("background")} />
        </Field>
        <Field label="Antecedentes heredofamiliares" htmlFor="family_history" hint="Separados por comas."
          error={errors.family_history} full>
          <input className="input" {...bind("family_history")} />
        </Field>
        <Field label="Alergias" htmlFor="allergies" hint="Separadas por comas." error={errors.allergies}>
          <input className="input" placeholder="Penicilina" {...bind("allergies")} />
        </Field>
        <Field label="Medicamentos actuales" htmlFor="current_medications" hint="Separados por comas."
          error={errors.current_medications}>
          <input className="input" {...bind("current_medications")} />
        </Field>
      </div>
      <div style={{ display: "flex", gap: 8, marginTop: 18 }}>
        <button className="btn btn-primary" type="submit" disabled={busy}>{busy ? "Guardando…" : "Guardar cambios"}</button>
        <button className="btn btn-ghost" type="button" disabled={busy} onClick={() => setEditing(false)}>Cancelar</button>
      </div>
    </form>
  );
}

/** Estado de la cuenta de la app móvil y emisión del código de activación. */
function AppAccount({ patient, onChange }: { patient: any; onChange: (p: any) => void }) {
  const [issued, setIssued] = useState<{ code: string; expires_at: string } | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const status: string = patient.account_status ?? "sin_cuenta";
  const expired = status === "pendiente" && patient.activation_expires_at
    && new Date(patient.activation_expires_at).getTime() < Date.now();

  async function issue() {
    setBusy(true); setError("");
    try {
      const res = await api.issueActivationCode(patient.id);
      setIssued(res.activation);
      onChange({ account_status: res.account_status, activation_expires_at: res.activation_expires_at });
    } catch (err) {
      setError((err as ApiError).message || "No se pudo generar el código.");
    } finally { setBusy(false); }
  }

  return (
    <div className="card" style={{ marginTop: 16 }}>
      <h3 style={{ marginTop: 0 }}>Cuenta de la app móvil</h3>
      {status === "activa" && (
        <p style={{ margin: 0 }}><span className="chip chip-green">Activa</span>{" "}
          El paciente ya creó su contraseña y configuró su autenticador.</p>
      )}
      {status === "pendiente" && !issued && (
        <p style={{ marginTop: 0 }}><span className="chip chip-amber">Pendiente de activar</span>{" "}
          {expired ? "El código de activación venció."
            : patient.activation_expires_at ? `El código vence el ${fmtDateTime(patient.activation_expires_at)}.` : ""}
        </p>
      )}
      {status === "sin_cuenta" && (
        <p style={{ marginTop: 0 }}><span className="chip chip-muted">Sin cuenta</span>{" "}
          {patient.email ? "Genera un código para que el paciente active la app."
            : "Registra su correo en «Editar datos» para crearle una cuenta."}
        </p>
      )}
      {issued && <ActivationCode activation={issued} email={patient.email} />}
      {error && <div className="alert alert-error" role="alert" style={{ marginTop: 12 }}>{error}</div>}
      {status !== "activa" && (status === "pendiente" || patient.email) && (
        <button className="btn btn-ghost" style={{ marginTop: 12 }} disabled={busy} onClick={issue}>
          {busy ? "Generando…" : status === "pendiente" ? "Generar código nuevo" : "Crear cuenta y generar código"}
        </button>
      )}
    </div>
  );
}

function Info({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <div className="muted" style={{ fontSize: 12 }}>{label}</div>
      <div>{value}</div>
    </div>
  );
}
