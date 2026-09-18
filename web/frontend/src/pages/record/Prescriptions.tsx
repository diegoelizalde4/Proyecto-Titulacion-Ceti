import { useEffect, useState, type FormEvent } from "react";
import { api } from "../../api";
import { fmtDateTime } from "../../format";

const ROUTES = ["Oral", "Sublingual", "Intramuscular", "Intravenosa", "Subcutánea", "Tópica", "Inhalada"];
const OTHER = "OTRO";
const emptyItem = () => ({ medication_key: "", medication_name: "", dose: "", frequency: "", route: "Oral", duration: "" });

export function Prescriptions({ patient, studyId }: { patient: any; studyId: string | null }) {
  const [list, setList] = useState<any[]>([]);
  const [meds, setMeds] = useState<any[]>([]);
  const [creating, setCreating] = useState(Boolean(studyId));
  const [items, setItems] = useState([emptyItem()]);
  const [linkedStudy, setLinkedStudy] = useState(studyId ?? "");
  const [general, setGeneral] = useState("");
  const [diet, setDiet] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [signing, setSigning] = useState<any>(null);
  const [signPassword, setSignPassword] = useState("");
  const [signError, setSignError] = useState("");

  const load = () => api.prescriptions(patient.id).then(setList).catch(() => setError("No se pudieron cargar las recetas."));

  useEffect(() => {
    load();
    api.medications().then((r: any) => setMeds(Array.isArray(r) ? r : r.data ?? [])).catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [patient.id]);

  const medName = (it: any) => {
    if (it.medication_key === OTHER) return `${it.medication_name} (fuera del cuadro básico)`;
    const m = meds.find((x) => x.key === it.medication_key);
    return m ? `${m.name} · ${m.presentation}` : (it.medication_name ?? it.medication_key);
  };
  const catalog = meds.filter((m) => m.key !== OTHER);
  const updateItem = (i: number, patch: Record<string, string>) =>
    setItems(items.map((it, j) => (j === i ? { ...it, ...patch } : it)));
  const complete = items.every((it) => it.medication_key && it.dose.trim() && it.frequency.trim() && it.duration.trim()
    && (it.medication_key !== OTHER || it.medication_name.trim().length >= 2));

  function resetForm() {
    setItems([emptyItem()]); setGeneral(""); setDiet(""); setLinkedStudy(""); setCreating(false);
  }

  async function save(e: FormEvent) {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      const rx = await api.createPrescription({
        patient_id: patient.id,
        study_id: linkedStudy || null,
        general_instructions: general.trim() || undefined,
        diet_recommendations: diet.trim() || undefined,
        items: items.map(({ medication_name, ...it }) =>
          it.medication_key === OTHER ? { ...it, medication_name: medication_name.trim() } : it),
      });
      resetForm();
      await load();
      setSigning(rx); // se ofrece firmar en cuanto se guarda
    } catch (err: any) {
      setError(err.message ?? "No se pudo guardar la receta.");
    } finally { setBusy(false); }
  }

  async function sign(e: FormEvent) {
    e.preventDefault();
    setSignError("");
    try {
      await api.signPrescription(signing.id, signPassword);
      setSigning(null); setSignPassword("");
      await load();
    } catch (err: any) {
      setSignError(err.status === 401 ? "La contraseña de firma no es correcta." : err.message);
    }
  }

  return (
    <div>
      <div className="card" style={{ marginBottom: 16 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <h3 style={{ margin: 0 }}>Recetas de {patient.full_name}</h3>
            <p className="muted small" style={{ margin: "4px 0 0" }}>
              El paciente ve sus recetas firmadas en la app móvil.
            </p>
          </div>
          {!creating && <button className="btn btn-primary" onClick={() => setCreating(true)}>Nueva receta</button>}
        </div>

        {creating && (
          <form onSubmit={save} style={{ marginTop: 16 }}>
            {items.map((it, i) => (
              <div key={i} style={{ display: "grid", gridTemplateColumns: "2.2fr 1fr 1.2fr 1fr 1fr auto", gap: 8, marginBottom: 8 }}>
                <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                  <select className="input" value={it.medication_key} aria-label="Medicamento"
                    onChange={(e) => updateItem(i, { medication_key: e.target.value })}>
                    <option value="">Medicamento del cuadro básico…</option>
                    {catalog.map((m) => <option key={m.key} value={m.key}>{m.name} · {m.presentation}</option>)}
                    <option value={OTHER}>Otro (escribir nombre)…</option>
                  </select>
                  {it.medication_key === OTHER && (
                    <input className="input" autoFocus aria-label="Nombre del medicamento" maxLength={120}
                      placeholder="Nombre, concentración y presentación" value={it.medication_name}
                      onChange={(e) => updateItem(i, { medication_name: e.target.value })} />
                  )}
                </div>
                <input className="input" placeholder="Dosis" value={it.dose} onChange={(e) => updateItem(i, { dose: e.target.value })} />
                <input className="input" placeholder="Frecuencia" value={it.frequency} onChange={(e) => updateItem(i, { frequency: e.target.value })} />
                <select className="input" value={it.route} aria-label="Vía" onChange={(e) => updateItem(i, { route: e.target.value })}>
                  {ROUTES.map((r) => <option key={r}>{r}</option>)}
                </select>
                <input className="input" placeholder="Duración" value={it.duration} onChange={(e) => updateItem(i, { duration: e.target.value })} />
                <button type="button" className="btn btn-ghost" aria-label="Quitar medicamento" disabled={items.length === 1}
                  onClick={() => setItems(items.filter((_, j) => j !== i))}>✕</button>
              </div>
            ))}
            <button type="button" className="btn btn-ghost" onClick={() => setItems([...items, emptyItem()])}>
              + Agregar medicamento
            </button>
            {items.some((it) => it.medication_key === OTHER) && (
              <p className="muted small" style={{ margin: "8px 0 0" }}>
                La NOM-024 pide usar el catálogo oficial cuando el fármaco existe en él. Usa «Otro» sólo para lo que no está en el cuadro básico.
              </p>
            )}

            <div className="form-grid" style={{ marginTop: 14 }}>
              <div>
                <label className="label">Indicaciones generales</label>
                <textarea className="input" value={general} onChange={(e) => setGeneral(e.target.value)} />
              </div>
              <div>
                <label className="label">Recomendaciones de dieta</label>
                <textarea className="input" value={diet} onChange={(e) => setDiet(e.target.value)} />
              </div>
              <div>
                <label className="label">Estudio de ECG relacionado (opcional)</label>
                <select className="input" value={linkedStudy} onChange={(e) => setLinkedStudy(e.target.value)}>
                  <option value="">Ninguno</option>
                  {patient.studies.map((s: any) => (
                    <option key={s.id} value={s.id}>ECG del {fmtDateTime(s.created_at)}</option>
                  ))}
                </select>
              </div>
            </div>
            {error && <div className="alert alert-error" style={{ marginTop: 12 }}>{error}</div>}
            <div style={{ display: "flex", gap: 8, marginTop: 14 }}>
              <button className="btn btn-primary" disabled={busy || !complete}>{busy ? "Guardando…" : "Guardar y firmar"}</button>
              <button type="button" className="btn btn-ghost" onClick={resetForm}>Cancelar</button>
            </div>
          </form>
        )}
      </div>

      <div className="card">
        {list.length === 0 ? <p className="muted">Este paciente no tiene recetas.</p> : list.map((rx) => (
          <div key={rx.id} className="list-row">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
              <div>
                <b>Receta del {fmtDateTime(rx.created_at)}</b>
                {rx.doctor_name && <div className="muted small">Recetó: {rx.doctor_name}</div>}
              </div>
              <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                {rx.status === "signed"
                  ? <span className="chip chip-green">Firmada {rx.signed_at ? `· ${fmtDateTime(rx.signed_at)}` : ""}</span>
                  : <>
                    <span className="chip chip-amber">Borrador</span>
                    <button className="btn btn-primary" style={{ padding: "6px 12px" }} onClick={() => setSigning(rx)}>Firmar</button>
                  </>}
              </div>
            </div>
            <ul style={{ margin: "8px 0 0", paddingLeft: 18, fontSize: 14 }}>
              {rx.items.map((it: any, i: number) => (
                <li key={i}><b>{medName(it)}</b> — {it.dose}, {it.frequency}, vía {it.route.toLowerCase()}, durante {it.duration}</li>
              ))}
            </ul>
            {rx.general_instructions && <div className="small" style={{ marginTop: 6 }}><b>Indicaciones:</b> {rx.general_instructions}</div>}
            {rx.diet_recommendations && <div className="small"><b>Dieta:</b> {rx.diet_recommendations}</div>}
          </div>
        ))}
      </div>

      {signing && (
        <div className="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="firma-titulo">
          <form className="card modal" onSubmit={sign}>
            <h3 id="firma-titulo" style={{ marginTop: 0 }}>Firmar receta</h3>
            <p className="muted small">
              Escribe tu contraseña de firma. Es distinta de la de acceso y deja constancia de que emites esta receta (NOM-024).
            </p>
            <input className="input" type="password" autoFocus value={signPassword} placeholder="Contraseña de firma"
              onChange={(e) => setSignPassword(e.target.value)} />
            {signError && <div className="field-error">{signError}</div>}
            <div style={{ display: "flex", gap: 8, marginTop: 14 }}>
              <button className="btn btn-primary" disabled={!signPassword}>Firmar</button>
              <button type="button" className="btn btn-ghost"
                onClick={() => { setSigning(null); setSignPassword(""); setSignError(""); }}>Más tarde</button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
