import { useState, type ChangeEvent, type FormEvent, type ReactNode } from "react";
import { api, ApiError } from "../../api";
import { ageFrom, fmtCalendarDate, localDate } from "../../format";

const toText = (list: string[] = []) => list.join(", ");
const toList = (text: string) => text.split(",").map((s) => s.trim()).filter(Boolean);

function toForm(p: any) {
  return {
    full_name: p.full_name ?? "",
    sex: p.sex ?? "F",
    birth_date: p.birth_date ?? "",
    phone: p.phone ?? "",
    email: p.email ?? "",
    emergency_contact_name: p.emergency_contact_name ?? "",
    emergency_contact_phone: p.emergency_contact_phone ?? "",
    background: toText(p.background),
    allergies: toText(p.allergies),
  };
}
type PatientForm = ReturnType<typeof toForm>;

export function PatientData({ patient, onSaved }: { patient: any; onSaved: (p: any) => void }) {
  const [editing, setEditing] = useState(false);
  const [form, setForm] = useState<PatientForm>(() => toForm(patient));
  const [errors, setErrors] = useState<Record<string, string[]>>({});
  const [notice, setNotice] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const today = localDate(new Date());

  const bind = (key: keyof PatientForm) => ({
    value: form[key],
    onChange: (e: ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) =>
      setForm({ ...form, [key]: e.target.value }),
  });

  function startEditing() {
    setForm(toForm(patient)); setErrors({}); setNotice(null); setEditing(true);
  }

  async function save(e: FormEvent) {
    e.preventDefault();
    setBusy(true); setErrors({}); setNotice(null);
    try {
      const updated = await api.updatePatient(patient.id, {
        ...form, background: toList(form.background), allergies: toList(form.allergies),
      });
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
    return (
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
          <Info label="Teléfono" value={patient.phone || "—"} />
          <Info label="Correo" value={patient.email || "—"} />
          <Info label="Contacto de emergencia" value={patient.emergency_contact_name
            ? `${patient.emergency_contact_name}${patient.emergency_contact_phone ? ` · ${patient.emergency_contact_phone}` : ""}`
            : "—"} />
          <Info label="Antecedentes" value={toText(patient.background) || "—"} />
          <Info label="Alergias" value={toText(patient.allergies) || "—"} />
        </div>
      </div>
    );
  }

  return (
    <form className="card" onSubmit={save} noValidate>
      <h3 style={{ marginTop: 0 }}>Editar datos del paciente</h3>
      {notice && !notice.ok && <div className="alert alert-error" style={{ marginBottom: 12 }}>{notice.text}</div>}
      <div className="form-grid">
        <Field label="Nombre completo" error={errors.full_name}>
          <input className="input" {...bind("full_name")} required />
        </Field>
        <Field label="Sexo" error={errors.sex}>
          <select className="input" {...bind("sex")}>
            <option value="F">Femenino</option>
            <option value="M">Masculino</option>
          </select>
        </Field>
        <Field label="Fecha de nacimiento" error={errors.birth_date}
          hint={agePreview !== null ? `Edad calculada: ${agePreview} años` : "La edad se calcula sola."}>
          <input className="input" type="date" max={today} {...bind("birth_date")} />
        </Field>
        <Field label="Teléfono" error={errors.phone}>
          <input className="input" type="tel" placeholder="33 1234 5678" {...bind("phone")} />
        </Field>
        <Field label="Correo" error={errors.email}>
          <input className="input" type="email" placeholder="paciente@correo.mx" {...bind("email")} />
        </Field>
        <Field label="Contacto de emergencia" error={errors.emergency_contact_name}>
          <input className="input" placeholder="Nombre y parentesco" {...bind("emergency_contact_name")} />
        </Field>
        <Field label="Teléfono de emergencia" error={errors.emergency_contact_phone}>
          <input className="input" type="tel" {...bind("emergency_contact_phone")} />
        </Field>
        <div />
        <Field label="Antecedentes" hint="Separados por comas." error={errors.background} full>
          <input className="input" placeholder="Hipertensión, Diabetes tipo 2" {...bind("background")} />
        </Field>
        <Field label="Alergias" hint="Separadas por comas." error={errors.allergies} full>
          <input className="input" placeholder="Penicilina" {...bind("allergies")} />
        </Field>
      </div>
      <div style={{ display: "flex", gap: 8, marginTop: 18 }}>
        <button className="btn btn-primary" type="submit" disabled={busy}>{busy ? "Guardando…" : "Guardar cambios"}</button>
        <button className="btn btn-ghost" type="button" disabled={busy} onClick={() => setEditing(false)}>Cancelar</button>
      </div>
    </form>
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

function Field({ label, error, hint, full, children }:
  { label: string; error?: string[]; hint?: string; full?: boolean; children: ReactNode }) {
  return (
    <div style={{ gridColumn: full ? "1 / -1" : undefined }}>
      <label className="label">{label}</label>
      {children}
      {error?.length ? <div className="field-error">{error[0]}</div>
        : hint ? <div className="muted" style={{ fontSize: 12, marginTop: 4 }}>{hint}</div> : null}
    </div>
  );
}
