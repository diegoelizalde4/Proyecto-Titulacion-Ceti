import { useEffect, useMemo, useState, type FormEvent } from "react";
import { api } from "../api";
import { fmtDateTime } from "../format";
import { useFeedback } from "../components/Feedback";
import { PasswordField } from "../components/PasswordField";
import { Announcements } from "./admin/Announcements";
import { Studies } from "./admin/Studies";

type Tab = "medicos" | "pacientes" | "estudios" | "anuncios" | "bitacora";

export function Admin() {
  const [tab, setTab] = useState<Tab>("medicos");
  const [doctors, setDoctors] = useState<any[]>([]);
  const [error, setError] = useState("");

  const loadDoctors = () => api.admin.doctors().then(setDoctors).catch((e) => setError(e.message));
  useEffect(() => { loadDoctors(); }, []);

  return (
    <div>
      <h1>Administración</h1>
      <p className="muted" style={{ marginTop: -8 }}>
        Alta de médicos, acceso a los expedientes y registro de cambios. Cada acción queda en la bitácora.
      </p>
      {error && <div className="alert alert-error" style={{ marginBottom: 12 }}>{error}</div>}
      <div className="tabs" role="tablist">
        {([["medicos", "Médicos"], ["pacientes", "Pacientes y acceso"], ["estudios", "Estudios"], ["anuncios", "Anuncios"],
          ["bitacora", "Bitácora"]] as const).map(([k, l]) => (
          <button key={k} role="tab" aria-selected={tab === k} className={`tab${tab === k ? " active" : ""}`}
            onClick={() => setTab(k)}>{l}</button>
        ))}
      </div>
      {tab === "medicos" && <Doctors doctors={doctors} reload={loadDoctors} />}
      {tab === "pacientes" && <PatientsAccess doctors={doctors} reloadDoctors={loadDoctors} />}
      {tab === "estudios" && <Studies />}
      {tab === "anuncios" && <Announcements />}
      {tab === "bitacora" && <Audit />}
    </div>
  );
}

// ---------------------------------------------------------------------------
const EMPTY_DOCTOR = { full_name: "", email: "", password: "", password_confirm: "", signature_password: "",
  signature_password_confirm: "", specialty: "", license_number: "", phone: "" };

function Doctors({ doctors, reload }: { doctors: any[]; reload: () => void }) {
  const [creating, setCreating] = useState(false);
  const [editing, setEditing] = useState<any>(null);
  const [transfer, setTransfer] = useState<any>(null);
  const [passwords, setPasswords] = useState<any>(null);
  const [notice, setNotice] = useState<{ ok: boolean; text: string } | null>(null);
  const { confirm } = useFeedback();

  async function act(fn: () => Promise<any>, ok: string) {
    setNotice(null);
    try { await fn(); setNotice({ ok: true, text: ok }); reload(); }
    catch (e: any) { setNotice({ ok: false, text: e.message }); }
  }

  return (
    <div>
      {notice && <div className={`alert ${notice.ok ? "alert-success" : "alert-error"}`} style={{ marginBottom: 12 }}>{notice.text}</div>}
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
          <h3 style={{ margin: 0 }}>Médicos ({doctors.length})</h3>
          <button className="btn btn-primary" onClick={() => setCreating(true)}>Nuevo médico</button>
        </div>
        <div style={{ overflowX: "auto" }}>
          <table className="table">
            <thead><tr>
              <th>Médico</th><th>Especialidad</th><th>Cédula</th><th>Pacientes</th><th>Autenticador</th><th>Estado</th><th />
            </tr></thead>
            <tbody>
              {doctors.map((d) => (
                <tr key={d.id} style={{ opacity: d.active ? 1 : 0.6 }}>
                  <td><b>{d.full_name}</b><div className="muted small">{d.email}</div></td>
                  <td>{d.specialty ?? "—"}</td>
                  <td>{d.license_number ?? "—"}</td>
                  <td>{d.principal_patients} principal{d.principal_patients === 1 ? "" : "es"}
                    {d.shared_patients > 0 && <div className="muted small">{d.shared_patients} compartido{d.shared_patients === 1 ? "" : "s"}</div>}</td>
                  <td>{d.has_authenticator ? <span className="chip chip-green">Configurado</span> : <span className="chip chip-amber">Pendiente</span>}</td>
                  <td>{d.active ? <span className="chip chip-green">Activo</span> : <span className="chip chip-muted">Desactivado</span>}</td>
                  <td>
                    <div className="row-actions">
                      <button className="btn btn-ghost" onClick={() => setEditing(d)}>Editar</button>
                      <button className="btn btn-ghost" onClick={() => setPasswords(d)}>Contraseñas</button>
                      <button className="btn btn-ghost" disabled={d.principal_patients === 0 || doctors.length < 2}
                        onClick={() => setTransfer(d)}>Transferir pacientes</button>
                      <button className="btn btn-ghost" disabled={!d.has_authenticator} onClick={async () => {
                        if (await confirm({ title: `¿Reiniciar el autenticador de ${d.full_name}?`,
                          message: "Lo configurará de nuevo en su próximo acceso.", confirmLabel: "Reiniciar" }))
                          act(() => api.admin.resetAuthenticator(d.id), `Autenticador de ${d.full_name} reiniciado.`);
                      }}>Reiniciar autenticador</button>
                      <button className={`btn ${d.active ? "btn-ghost danger-text" : "btn-ghost"}`} onClick={async () => {
                        if (!d.active || await confirm({ title: `¿Desactivar a ${d.full_name}?`,
                          message: "No podrá iniciar sesión hasta que lo actives de nuevo.", confirmLabel: "Desactivar", danger: true }))
                          act(() => api.admin.updateDoctor(d.id, { active: !d.active }),
                            d.active ? `${d.full_name} desactivado.` : `${d.full_name} activado.`);
                      }}>{d.active ? "Desactivar" : "Activar"}</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {creating && <DoctorForm title="Nuevo médico" initial={EMPTY_DOCTOR} withPasswords
        onClose={() => setCreating(false)}
        onSubmit={async (body) => { await api.admin.createDoctor(body); setCreating(false);
          setNotice({ ok: true, text: `Alta registrada: ${body.full_name}. Configurará su autenticador al entrar por primera vez.` }); reload(); }} />}
      {editing && <DoctorForm title={`Editar a ${editing.full_name}`}
        initial={{ full_name: editing.full_name, email: editing.email, specialty: editing.specialty ?? "",
          license_number: editing.license_number ?? "", phone: editing.phone ?? "" }}
        onClose={() => setEditing(null)}
        onSubmit={async (body) => { await api.admin.updateDoctor(editing.id, body); setEditing(null);
          setNotice({ ok: true, text: "Datos actualizados." }); reload(); }} />}
      {passwords && <PasswordsForm doctor={passwords} onClose={() => setPasswords(null)}
        onDone={() => { setPasswords(null); setNotice({ ok: true, text: "Contraseñas actualizadas." }); }} />}
      {transfer && <TransferForm from={transfer} doctors={doctors.filter((d) => d.id !== transfer.id && d.active)}
        onClose={() => setTransfer(null)}
        onDone={(n, to) => { setTransfer(null); setNotice({ ok: true, text: `${n} paciente(s) transferido(s) a ${to}.` }); reload(); }} />}
    </div>
  );
}

function Modal({ title, children, onClose }: { title: string; children: React.ReactNode; onClose: () => void }) {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") onClose(); };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);
  return (
    <div className="modal-backdrop" role="dialog" aria-modal="true" aria-label={title} onClick={onClose}>
      <div className="card modal" style={{ width: "min(560px, 94vw)" }} onClick={(e) => e.stopPropagation()}>
        <h3 style={{ marginTop: 0 }}>{title}</h3>
        {children}
      </div>
    </div>
  );
}

function Field({ label, name, value, onChange, errors, type = "text", required = false }: any) {
  return (
    <div>
      <label className="label" htmlFor={`f-${name}`}>{label}{required && <span className="req"> *</span>}</label>
      {type === "password"
        ? <PasswordField id={`f-${name}`} value={value} required={required} invalid={Boolean(errors?.[name])}
            onChange={(v) => onChange(name, v)} />
        : <input id={`f-${name}`} className="input" type={type} value={value} required={required}
            onChange={(e) => onChange(name, e.target.value)} autoComplete="off" />}
      {errors?.[name] && <div className="field-error">{errors[name][0]}</div>}
    </div>
  );
}

// Cada contraseña se escribe dos veces: el administrador la teclea por otra
// persona y un error de dedo dejaría al médico sin poder entrar (o firmar).
const PASSWORD_PAIRS = [
  ["password", "password_confirm", "La confirmación no coincide con la contraseña de acceso."],
  ["signature_password", "signature_password_confirm", "La confirmación no coincide con la contraseña de firma."],
] as const;

/** Errores de confirmación y el cuerpo sin los campos «_confirm». */
function checkPasswordPairs(form: Record<string, string>) {
  const errors: Record<string, string[]> = {};
  for (const [field, confirmField, message] of PASSWORD_PAIRS)
    if ((form[field] ?? "") !== (form[confirmField] ?? "")) errors[confirmField] = [message];
  const body = Object.fromEntries(Object.entries(form).filter(([k]) => !k.endsWith("_confirm")));
  return { errors, body };
}

function DoctorForm({ title, initial, withPasswords = false, onClose, onSubmit }:
  { title: string; initial: any; withPasswords?: boolean; onClose: () => void; onSubmit: (b: any) => Promise<void> }) {
  const [form, setForm] = useState(initial);
  const [errors, setErrors] = useState<Record<string, string[]>>({});
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (k: string, v: string) => setForm({ ...form, [k]: v });

  async function submit(e: FormEvent) {
    e.preventDefault();
    setErrors({}); setError("");
    const { errors: mismatch, body } = checkPasswordPairs(form);
    if (withPasswords && Object.keys(mismatch).length) { setErrors(mismatch); return; }
    setBusy(true);
    try { await onSubmit(withPasswords ? body : form); }
    catch (err: any) { setErrors(err.errors ?? {}); setError(err.message); }
    finally { setBusy(false); }
  }

  return (
    <Modal title={title} onClose={onClose}>
      <form onSubmit={submit}>
        <div className="form-grid">
          <Field label="Nombre completo" name="full_name" value={form.full_name} onChange={set} errors={errors} required />
          <Field label="Correo" name="email" type="email" value={form.email} onChange={set} errors={errors} required />
          <Field label="Especialidad" name="specialty" value={form.specialty} onChange={set} errors={errors} />
          <Field label="Cédula profesional" name="license_number" value={form.license_number} onChange={set} errors={errors} />
          <Field label="Teléfono" name="phone" value={form.phone} onChange={set} errors={errors} />
          {withPasswords && <>
            <span />
            <Field label="Contraseña de acceso" name="password" type="password" value={form.password} onChange={set} errors={errors} required />
            <Field label="Confirmar contraseña de acceso" name="password_confirm" type="password" value={form.password_confirm} onChange={set} errors={errors} required />
            <Field label="Contraseña de firma" name="signature_password" type="password" value={form.signature_password} onChange={set} errors={errors} required />
            <Field label="Confirmar contraseña de firma" name="signature_password_confirm" type="password" value={form.signature_password_confirm} onChange={set} errors={errors} required />
          </>}
        </div>
        {withPasswords && <p className="muted small">Mínimo 10 caracteres con letras y números. La de firma debe ser distinta: se usa para firmar recetas (NOM-024). Entrégalas al médico por un canal seguro.</p>}
        {error && <div className="alert alert-error" style={{ marginTop: 10 }}>{error}</div>}
        <div style={{ display: "flex", gap: 8, marginTop: 14 }}>
          <button className="btn btn-primary" disabled={busy}>{busy ? "Guardando…" : "Guardar"}</button>
          <button type="button" className="btn btn-ghost" onClick={onClose}>Cancelar</button>
        </div>
      </form>
    </Modal>
  );
}

function PasswordsForm({ doctor, onClose, onDone }: { doctor: any; onClose: () => void; onDone: () => void }) {
  const [form, setForm] = useState({ password: "", password_confirm: "", signature_password: "", signature_password_confirm: "" });
  const [errors, setErrors] = useState<Record<string, string[]>>({});
  const [error, setError] = useState("");
  const set = (k: string, v: string) => setForm({ ...form, [k]: v });

  async function submit(e: FormEvent) {
    e.preventDefault();
    setErrors({}); setError("");
    const { errors: mismatch, body: all } = checkPasswordPairs(form);
    if (Object.keys(mismatch).length) { setErrors(mismatch); return; }
    const body = Object.fromEntries(Object.entries(all).filter(([, v]) => v));
    try { await api.admin.setPasswords(doctor.id, body); onDone(); }
    catch (err: any) { setErrors(err.errors ?? {}); setError(err.message); }
  }
  return (
    <Modal title={`Contraseñas de ${doctor.full_name}`} onClose={onClose}>
      <form onSubmit={submit}>
        <p className="muted small" style={{ marginTop: 0 }}>Deja en blanco la que no quieras cambiar.</p>
        <div className="form-grid">
          <Field label="Nueva contraseña de acceso" name="password" type="password" value={form.password} onChange={set} errors={errors} />
          <Field label="Confirmar contraseña de acceso" name="password_confirm" type="password" value={form.password_confirm} onChange={set} errors={errors} />
          <Field label="Nueva contraseña de firma" name="signature_password" type="password" value={form.signature_password} onChange={set} errors={errors} />
          <Field label="Confirmar contraseña de firma" name="signature_password_confirm" type="password" value={form.signature_password_confirm} onChange={set} errors={errors} />
        </div>
        {error && <div className="alert alert-error" style={{ marginTop: 10 }}>{error}</div>}
        <div style={{ display: "flex", gap: 8, marginTop: 14 }}>
          <button className="btn btn-primary" disabled={!form.password && !form.signature_password}>Guardar</button>
          <button type="button" className="btn btn-ghost" onClick={onClose}>Cancelar</button>
        </div>
      </form>
    </Modal>
  );
}

function TransferForm({ from, doctors, onClose, onDone }:
  { from: any; doctors: any[]; onClose: () => void; onDone: (n: number, to: string) => void }) {
  const [to, setTo] = useState(doctors[0]?.id ?? "");
  const [keep, setKeep] = useState(true);
  const [error, setError] = useState("");

  async function submit(e: FormEvent) {
    e.preventDefault();
    try {
      const r = await api.admin.transfer(from.id, to, keep);
      onDone(r.transferred, doctors.find((d) => d.id === to)?.full_name ?? "");
    } catch (err: any) { setError(err.message); }
  }
  return (
    <Modal title={`Transferir pacientes de ${from.full_name}`} onClose={onClose}>
      <form onSubmit={submit}>
        <p className="muted small" style={{ marginTop: 0 }}>
          Los {from.principal_patients} pacientes de los que es médico principal pasarán al médico elegido, con su expediente,
          estudios y recetas. Las citas ya agendadas no cambian.
        </p>
        <label className="label" htmlFor="to-doctor">Nuevo médico principal</label>
        <select id="to-doctor" className="input" value={to} onChange={(e) => setTo(e.target.value)}>
          {doctors.map((d) => <option key={d.id} value={d.id}>{d.full_name}{d.specialty ? ` · ${d.specialty}` : ""}</option>)}
        </select>
        <label style={{ display: "flex", gap: 8, alignItems: "center", marginTop: 12, fontSize: 14 }}>
          <input type="checkbox" checked={keep} onChange={(e) => setKeep(e.target.checked)} />
          {from.full_name} conserva acceso a esos expedientes
        </label>
        {error && <div className="alert alert-error" style={{ marginTop: 10 }}>{error}</div>}
        <div style={{ display: "flex", gap: 8, marginTop: 14 }}>
          <button className="btn btn-primary" disabled={!to}>Transferir</button>
          <button type="button" className="btn btn-ghost" onClick={onClose}>Cancelar</button>
        </div>
      </form>
    </Modal>
  );
}

// ---------------------------------------------------------------------------
function PatientsAccess({ doctors, reloadDoctors }: { doctors: any[]; reloadDoctors: () => void }) {
  const [patients, setPatients] = useState<any[]>([]);
  const [query, setQuery] = useState("");
  const [error, setError] = useState("");

  const load = () => api.admin.patients().then(setPatients).catch((e) => setError(e.message));
  useEffect(() => { load(); }, []);

  const filtered = useMemo(() => {
    const q = query.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
    return patients.filter((p) => !q || `${p.full_name} ${p.record_number}`
      .normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().includes(q));
  }, [patients, query]);

  async function change(fn: () => Promise<any[]>, patientId: string) {
    setError("");
    try {
      const docs = await fn();
      setPatients((list) => list.map((p) => (p.id === patientId ? { ...p, doctors: docs } : p)));
      reloadDoctors();
    } catch (e: any) { setError(e.message); }
  }

  return (
    <div className="card">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, marginBottom: 10 }}>
        <h3 style={{ margin: 0 }}>Pacientes ({patients.length})</h3>
        <input className="input" style={{ maxWidth: 320 }} placeholder="Buscar por nombre o expediente…"
          aria-label="Buscar paciente" value={query} onChange={(e) => setQuery(e.target.value)} />
      </div>
      <p className="muted small" style={{ marginTop: 0 }}>
        El médico principal recibe las citas y las notificaciones del paciente. Los médicos con acceso compartido ven y
        atienden el expediente completo.
      </p>
      {error && <div className="alert alert-error" style={{ marginBottom: 10 }}>{error}</div>}
      <div style={{ overflowX: "auto" }}>
        <table className="table">
          <thead><tr><th>Paciente</th><th>Médicos con acceso</th><th>Compartir con</th><th>Hacer principal</th></tr></thead>
          <tbody>
            {filtered.map((p) => {
              const ids = new Set(p.doctors.map((d: any) => d.doctor_id));
              const available = doctors.filter((d) => d.active && !ids.has(d.id));
              return (
                <tr key={p.id}>
                  <td><b>{p.full_name}</b><div className="muted small">{p.record_number}</div></td>
                  <td>
                    <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                      {p.doctors.map((d: any) => (
                        <span key={d.doctor_id} className={`chip ${d.is_principal ? "chip-green" : "chip-muted"}`}>
                          {d.is_principal ? "★ " : ""}{d.full_name}
                          {!d.is_principal && (
                            <button className="chip-x" aria-label={`Quitar acceso a ${d.full_name}`}
                              onClick={() => change(() => api.admin.removeDoctor(p.id, d.doctor_id), p.id)}>×</button>
                          )}
                        </span>
                      ))}
                    </div>
                  </td>
                  <td>
                    <select className="input" value="" aria-label={`Compartir ${p.full_name} con`} disabled={available.length === 0}
                      onChange={(e) => e.target.value && change(() => api.admin.addDoctor(p.id, e.target.value), p.id)}>
                      <option value="">{available.length ? "Elegir médico…" : "Todos tienen acceso"}</option>
                      {available.map((d) => <option key={d.id} value={d.id}>{d.full_name}</option>)}
                    </select>
                  </td>
                  <td>
                    <select className="input" value="" aria-label={`Médico principal de ${p.full_name}`}
                      onChange={(e) => e.target.value && change(() => api.admin.addDoctor(p.id, e.target.value, true), p.id)}>
                      <option value="">Cambiar principal…</option>
                      {doctors.filter((d) => d.active && d.id !== p.doctors.find((x: any) => x.is_principal)?.doctor_id)
                        .map((d) => <option key={d.id} value={d.id}>{d.full_name}</option>)}
                    </select>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
const ACTIONS: Record<string, string> = {
  admin_doctor_created: "Alta de médico", admin_doctor_updated: "Edición de médico",
  admin_doctor_disabled: "Médico desactivado", admin_doctor_password: "Cambio de contraseñas",
  admin_doctor_mfa_reset: "Autenticador reiniciado", admin_patient_shared: "Paciente compartido",
  admin_patient_principal: "Cambio de médico principal", admin_patient_unshared: "Acceso retirado",
  login: "Inicio de sesión", login_failed: "Contraseña incorrecta", mfa_failed: "Código incorrecto",
  login_disabled: "Intento con cuenta desactivada",
  "study_deleted:foto_indebida": "Estudio eliminado: foto indebida",
  "study_deleted:no_es_ecg": "Estudio eliminado: no es un ECG",
  "study_deleted:foto_equivocada": "Estudio eliminado: foto equivocada",
  "study_deleted:duplicado": "Estudio eliminado: duplicado",
};

function Audit() {
  const [entries, setEntries] = useState<any[]>([]);
  useEffect(() => { api.admin.audit(100).then(setEntries).catch(() => {}); }, []);
  const label = (a: string) => ACTIONS[a] ?? (a.startsWith("admin_transfer:") ? `Transferencia de ${a.split(":")[1]} pacientes` : a);
  return (
    <div className="card">
      <h3 style={{ marginTop: 0 }}>Últimos 100 eventos</h3>
      <table className="table">
        <thead><tr><th>Fecha</th><th>Usuario</th><th>Acción</th><th>Registro</th></tr></thead>
        <tbody>
          {entries.map((e, i) => (
            <tr key={i}>
              <td className="muted small" style={{ whiteSpace: "nowrap" }}>{fmtDateTime(e.at)}</td>
              <td>{e.actor}</td><td>{label(e.action)}</td><td className="muted small">{e.entity}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
