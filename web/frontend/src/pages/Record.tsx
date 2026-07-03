import { useEffect, useRef, useState } from "react";
import { Link, useParams, useNavigate } from "react-router-dom";
import { api } from "../api";

export function Record() {
  const { id } = useParams();
  const nav = useNavigate();
  const [rec, setRec] = useState<any>(null);
  const [error, setError] = useState("");
  const [uploading, setUploading] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  function load() { api.patient(id!).then(setRec).catch(() => setError("No se pudo cargar el expediente.")); }
  useEffect(load, [id]);

  async function upload(file: File) {
    setUploading(true); setError("");
    try {
      const study = await api.createStudy(id!, file);
      nav(`/estudios/${study.id}`);
    } catch (e: any) {
      setError(e.message ?? "No se pudo procesar el estudio.");
    } finally { setUploading(false); }
  }

  if (error) return <div className="alert alert-error">{error}</div>;
  if (!rec) return <p className="muted">Cargando…</p>;

  return (
    <div>
      <Link to="/pacientes" className="muted">← Pacientes</Link>
      <h1 style={{ marginTop: 8 }}>{rec.full_name}</h1>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 2fr", gap: 16 }}>
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Ficha</h3>
          <Field k="Expediente" v={rec.record_number} />
          <Field k="Edad" v={`${rec.age} años`} />
          <Field k="Sexo" v={rec.sex === "F" ? "Femenino" : "Masculino"} />
          <Field k="Antecedentes" v={rec.background.join(", ") || "—"} />
          <Field k="Alergias" v={rec.allergies.join(", ") || "—"} />
        </div>
        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h3 style={{ margin: 0 }}>Estudios de ECG</h3>
            <button className="btn btn-primary" disabled={uploading}
              onClick={() => fileRef.current?.click()}>
              {uploading ? "Analizando con IA…" : "Subir ECG"}
            </button>
            <input ref={fileRef} type="file" accept="image/*" hidden
              onChange={(e) => e.target.files?.[0] && upload(e.target.files[0])} />
          </div>
          {rec.studies.length === 0 ? (
            <p className="muted" style={{ marginTop: 16 }}>Este paciente aún no tiene estudios.</p>
          ) : (
            <ul style={{ listStyle: "none", padding: 0, marginTop: 12 }}>
              {rec.studies.map((s: any) => (
                <li key={s.id} style={{ borderTop: "1px solid #EEF2F8", padding: "10px 0",
                  display: "flex", justifyContent: "space-between" }}>
                  <Link to={`/estudios/${s.id}`}>Estudio {new Date(s.created_at).toLocaleString()}</Link>
                  <span className="muted">{s.status}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}

function Field({ k, v }: { k: string; v: string }) {
  return (
    <div style={{ marginBottom: 10 }}>
      <div className="muted" style={{ fontSize: 12 }}>{k}</div>
      <div>{v}</div>
    </div>
  );
}
