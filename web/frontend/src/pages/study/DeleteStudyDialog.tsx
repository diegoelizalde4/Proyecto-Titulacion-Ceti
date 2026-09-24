// Eliminar un estudio que no debió subirse: una foto indebida tomada con la
// cámara, algo que no es un ECG, la foto equivocada o un duplicado. La usan el
// médico (pantalla del estudio) y el administrador (pestaña «Estudios»).
// El motivo es obligatorio y queda en la bitácora.
import { useEffect, useRef, useState } from "react";
import { api } from "../../api";

export const DELETE_REASONS: Array<{ key: string; label: string; hint: string }> = [
  { key: "foto_indebida", label: "Foto indebida", hint: "Se usó la cámara para algo que no corresponde." },
  { key: "no_es_ecg", label: "No es un electrocardiograma", hint: "Otra hoja, un documento o una imagen sin trazo." },
  { key: "foto_equivocada", label: "Foto equivocada", hint: "Es de otro paciente o de otra fecha." },
  { key: "duplicado", label: "Duplicado", hint: "El mismo ECG ya está subido." },
];

export function DeleteStudyDialog({ studyId, onClose, onDeleted }:
  { studyId: string; onClose: () => void; onDeleted: () => void }) {
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const cancelRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    cancelRef.current?.focus();
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape" && !busy) onClose(); };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [onClose, busy]);

  async function remove() {
    setBusy(true); setError("");
    try { await api.deleteStudy(studyId, reason); onDeleted(); }
    catch (e: any) { setError(e.message); setBusy(false); }
  }

  return (
    <div className="modal-backdrop" onClick={() => !busy && onClose()}>
      <div className="card modal" role="alertdialog" aria-modal="true" aria-labelledby="delete-study-title"
        onClick={(e) => e.stopPropagation()}>
        <h3 id="delete-study-title" style={{ marginTop: 0 }}>¿Eliminar este estudio?</h3>
        <p className="muted" style={{ fontSize: 14, lineHeight: 1.5, marginTop: -4 }}>
          Se borran la foto y el análisis de la IA, y no se pueden recuperar. El paciente recibe un aviso de que se
          quitó. Queda en la bitácora quién lo eliminó y por qué.
        </p>
        <fieldset style={{ border: 0, padding: 0, margin: 0 }}>
          <legend className="label">Motivo</legend>
          {DELETE_REASONS.map((r) => (
            <label key={r.key} style={{ display: "flex", gap: 10, alignItems: "flex-start", padding: "8px 10px",
              borderRadius: 8, cursor: "pointer", background: reason === r.key ? "var(--red-soft)" : undefined }}>
              <input type="radio" name="delete-reason" value={r.key} checked={reason === r.key}
                onChange={() => setReason(r.key)} style={{ marginTop: 3 }} />
              <span><b style={{ fontSize: 14 }}>{r.label}</b><br /><span className="muted small">{r.hint}</span></span>
            </label>
          ))}
        </fieldset>
        {error && <div className="alert alert-error" style={{ marginTop: 10 }}>{error}</div>}
        <div style={{ display: "flex", justifyContent: "flex-end", gap: 8, marginTop: 16 }}>
          <button ref={cancelRef} type="button" className="btn btn-ghost" disabled={busy} onClick={onClose}>No, volver</button>
          <button type="button" className="btn btn-danger" disabled={!reason || busy} onClick={remove}>
            {busy ? "Eliminando…" : "Eliminar estudio"}</button>
        </div>
      </div>
    </div>
  );
}
