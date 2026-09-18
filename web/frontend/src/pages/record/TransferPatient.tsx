// Transferir al paciente a otro médico titular.
//
// Sólo lo ve el titular. El nuevo médico recibe el aviso en su campana y el
// paciente en su app. Por defecto el médico actual conserva acceso compartido
// (puede seguir consultando lo que atendió); si lo desmarca, deja de ver el
// expediente en cuanto confirma.
import { useEffect, useState, type FormEvent } from "react";
import { api } from "../../api";

export function TransferPatient({ patient, onClose, onDone }: {
  patient: any;
  onClose: () => void;
  onDone: (result: { toName: string; keepAccess: boolean }) => void;
}) {
  const [doctors, setDoctors] = useState<any[] | null>(null);
  const [to, setTo] = useState("");
  const [keep, setKeep] = useState(true);
  const [reason, setReason] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.doctorDirectory().then((list) => { setDoctors(list); setTo(list[0]?.id ?? ""); })
      .catch(() => setError("No se pudo cargar la lista de médicos."));
  }, []);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") onClose(); };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      await api.transferPatient(patient.id, { to_doctor_id: to, keep_access: keep, reason: reason.trim() || undefined });
      onDone({ toName: doctors?.find((d) => d.id === to)?.full_name ?? "", keepAccess: keep });
    } catch (err: any) {
      setError(err.errors?.to_doctor_id?.[0] ?? err.message ?? "No se pudo transferir.");
    } finally { setBusy(false); }
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <form className="card modal" style={{ width: "min(520px, 94vw)" }} role="dialog" aria-modal="true"
        aria-labelledby="transfer-title" onClick={(e) => e.stopPropagation()} onSubmit={submit}>
        <h3 id="transfer-title" style={{ marginTop: 0 }}>Transferir a {patient.full_name}</h3>
        <p className="muted small" style={{ marginTop: 0 }}>
          El médico que elijas pasa a ser el titular: recibe sus estudios, citas y mensajes. Se le avisa en su
          panel y al paciente en su app.
        </p>
        {doctors === null && !error && <p className="muted">Cargando médicos…</p>}
        {doctors?.length === 0 && (
          <div className="alert alert-error">No hay otros médicos activos registrados. Pide al administrador que dé de alta uno.</div>
        )}
        {doctors && doctors.length > 0 && (
          <>
            <label className="label" htmlFor="transfer-to">Nuevo médico titular</label>
            <select id="transfer-to" className="input" value={to} onChange={(e) => setTo(e.target.value)}>
              {doctors.map((d) => <option key={d.id} value={d.id}>{d.full_name}{d.specialty ? ` · ${d.specialty}` : ""}</option>)}
            </select>
            <label className="label" htmlFor="transfer-reason" style={{ marginTop: 12 }}>Motivo (opcional)</label>
            <input id="transfer-reason" className="input" value={reason} maxLength={300}
              placeholder="Ej.: cambio de turno, interconsulta con cardiología" onChange={(e) => setReason(e.target.value)} />
            <label style={{ display: "flex", gap: 8, alignItems: "flex-start", marginTop: 14, fontSize: 14 }}>
              <input type="checkbox" checked={keep} onChange={(e) => setKeep(e.target.checked)} style={{ marginTop: 3 }} />
              <span>Conservar acceso al expediente
                <span className="muted small" style={{ display: "block" }}>
                  {keep ? "Lo seguirás viendo como médico con acceso compartido."
                    : "Dejarás de ver este expediente en cuanto confirmes."}</span>
              </span>
            </label>
          </>
        )}
        {error && <div className="alert alert-error" style={{ marginTop: 10 }}>{error}</div>}
        <div style={{ display: "flex", justifyContent: "flex-end", gap: 8, marginTop: 18 }}>
          <button type="button" className="btn btn-ghost" onClick={onClose}>Cancelar</button>
          <button className={`btn ${keep ? "btn-primary" : "btn-danger"}`} disabled={busy || !to}>
            {busy ? "Transfiriendo…" : "Transferir"}</button>
        </div>
      </form>
    </div>
  );
}
