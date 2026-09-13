import { useEffect, useRef, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { api } from "../../api";
import { ClassBadge } from "../../components/ClassBadge";
import { Icon } from "../../components/Icon";
import { STATUS_LABEL, fmtDateTime, fmtSize } from "../../format";

// Los enlaces de descarga caducan a los 10 minutos: la lista se renueva antes.
const REFRESH_FILES_MS = 5 * 60 * 1000;

export function Expediente({ patient }: { patient: any }) {
  const [notes, setNotes] = useState<any[]>([]);
  const [files, setFiles] = useState<any[]>([]);
  const [body, setBody] = useState("");
  const [description, setDescription] = useState("");
  const [noteBusy, setNoteBusy] = useState(false);
  const [fileBusy, setFileBusy] = useState(false);
  const [noteError, setNoteError] = useState("");
  const [fileError, setFileError] = useState("");
  const fileRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    const loadFiles = () => api.files(patient.id).then(setFiles)
      .catch(() => setFileError("No se pudieron cargar los archivos."));
    api.notes(patient.id).then(setNotes).catch(() => setNoteError("No se pudieron cargar las notas."));
    loadFiles();
    const timer = setInterval(loadFiles, REFRESH_FILES_MS);
    return () => clearInterval(timer);
  }, [patient.id]);

  async function addNote(e: FormEvent) {
    e.preventDefault();
    setNoteBusy(true); setNoteError("");
    try {
      const note = await api.addNote(patient.id, body);
      setNotes([note, ...notes]);
      setBody("");
    } catch (err: any) {
      setNoteError(err.message ?? "No se pudo guardar la nota.");
    } finally { setNoteBusy(false); }
  }

  async function upload(file: File) {
    setFileBusy(true); setFileError("");
    try {
      const created = await api.uploadFile(patient.id, file, description);
      setFiles([created, ...files]);
      setDescription("");
    } catch (err: any) {
      setFileError(err.message ?? "No se pudo subir el archivo.");
    } finally { setFileBusy(false); }
  }

  return (
    <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
      {/* Notas clínicas */}
      <div className="card">
        <h3 style={{ marginTop: 0 }}>Notas clínicas</h3>
        <p className="muted small" style={{ marginTop: -6 }}>
          Sólo se ven en el portal médico. Se guardan con tu nombre, la fecha y la hora, y no se pueden editar.
        </p>
        <form onSubmit={addNote}>
          <textarea className="input" value={body} maxLength={5000} placeholder="Escribe la nota…"
            onChange={(e) => setBody(e.target.value)} />
          {noteError && <div className="field-error">{noteError}</div>}
          <button className="btn btn-primary" style={{ marginTop: 8 }} disabled={noteBusy || !body.trim()}>
            {noteBusy ? "Guardando…" : "Guardar nota"}
          </button>
        </form>
        <div style={{ marginTop: 12 }}>
          {notes.length === 0 ? <p className="muted small">Aún no hay notas.</p> : notes.map((n) => (
            <div key={n.id} className="list-row">
              <div className="muted" style={{ fontSize: 12, marginBottom: 4 }}>
                <b>{n.doctor_name}</b> · {fmtDateTime(n.created_at)}
              </div>
              <div style={{ whiteSpace: "pre-wrap", fontSize: 14 }}>{n.body}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Archivos */}
      <div className="card">
        <h3 style={{ marginTop: 0 }}>Archivos</h3>
        <p className="muted small" style={{ marginTop: -6 }}>
          Estudios de laboratorio, referencias o imágenes. PDF, JPG, PNG o WebP de hasta 15 MB.
        </p>
        <div style={{ display: "flex", gap: 8 }}>
          <input className="input" placeholder="Descripción (opcional)" value={description} maxLength={300}
            onChange={(e) => setDescription(e.target.value)} />
          <button className="btn btn-ghost" disabled={fileBusy} style={{ whiteSpace: "nowrap" }}
            onClick={() => fileRef.current?.click()}>{fileBusy ? "Subiendo…" : "Adjuntar archivo"}</button>
          <input ref={fileRef} type="file" hidden accept="application/pdf,image/jpeg,image/png,image/webp"
            onChange={(e) => {
              const file = e.target.files?.[0];
              e.target.value = "";
              if (file) upload(file);
            }} />
        </div>
        {fileError && <div className="field-error">{fileError}</div>}
        <div style={{ marginTop: 12 }}>
          {files.length === 0 ? <p className="muted small">No hay archivos adjuntos.</p> : files.map((f) => (
            <div key={f.id} className="list-row" style={{ display: "flex", gap: 10, alignItems: "flex-start" }}>
              <span style={{ color: "var(--blue)", marginTop: 2 }}>
                <Icon name={f.content_type === "application/pdf" ? "file" : "image"} />
              </span>
              <div style={{ minWidth: 0 }}>
                <a href={f.download_url} target="_blank" rel="noreferrer" style={{ fontWeight: 600, wordBreak: "break-word" }}>
                  {f.file_name}
                </a>
                {f.description && <div style={{ fontSize: 13 }}>{f.description}</div>}
                <div className="muted" style={{ fontSize: 12 }}>
                  {fmtSize(f.size_bytes)} · {f.uploaded_by_name} · {fmtDateTime(f.created_at)}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Electrocardiogramas */}
      <div className="card" style={{ gridColumn: "1 / -1" }}>
        <h3 style={{ marginTop: 0 }}>Electrocardiogramas</h3>
        <p className="muted small" style={{ marginTop: -6 }}>
          Las fotos de ECG se conservan 90 días. El prediagnóstico y tu validación quedan en el expediente.
        </p>
        {patient.studies.length === 0 ? <p className="muted small">Este paciente aún no tiene estudios.</p> : (
          <div className="ecg-grid">
            {patient.studies.map((s: any) => (
              <Link key={s.id} to={`/estudios/${s.id}`} className="ecg-thumb">
                <img src={s.image_url} alt="Trazado del ECG" loading="lazy"
                  onError={(e) => { e.currentTarget.style.visibility = "hidden"; }} />
                <div style={{ padding: "8px 10px", fontSize: 12 }}>
                  <div style={{ fontWeight: 600 }}>{fmtDateTime(s.created_at)}</div>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 4 }}>
                    <span className="muted">{STATUS_LABEL[s.status] ?? s.status}</span>
                    {(s.final_class ?? s.predicted_class) && <ClassBadge cls={s.final_class ?? s.predicted_class} />}
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
