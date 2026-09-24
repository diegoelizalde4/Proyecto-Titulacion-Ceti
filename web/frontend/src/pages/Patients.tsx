// Pacientes: el nombre de cada uno a la vista y, junto a él, lo que se hace con
// un paciente (abrir el expediente, subir un ECG, escribirle, darle cita, hacerle
// una receta). Arriba, filtros por lo que está pendiente.
import { useEffect, useMemo, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api";
import { ClassBadge } from "../components/ClassBadge";
import { Icon } from "../components/Icon";
import { fmtDateTime, initials } from "../format";
import { avatarColor } from "./Inbox";

type Filter = "todos" | "pendientes" | "riesgo" | "mensajes" | "sin_app";
const FILTERS: Array<[Filter, string]> = [["todos", "Todos"], ["pendientes", "Por validar"], ["riesgo", "Infarto / historial"],
  ["mensajes", "Con mensajes"], ["sin_app", "Sin app"]];

const matches = (p: any, f: Filter) =>
  f === "todos" ? true
    : f === "pendientes" ? p.pending_studies > 0
      : f === "riesgo" ? p.last_result === "MI" || p.last_result === "PMI"
        : f === "mensajes" ? p.unread_messages > 0
          : !p.has_app;

export function Patients() {
  const [patients, setPatients] = useState<any[]>([]);
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState<Filter>("todos");
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState<string | null>(null);
  const [error, setError] = useState("");
  const fileRef = useRef<HTMLInputElement>(null);
  const target = useRef<string | null>(null);
  const nav = useNavigate();

  useEffect(() => {
    setLoading(true);
    const t = setTimeout(() => {
      api.patients(search).then((r) => setPatients(r.data)).catch(() => setError("No se pudo cargar la lista."))
        .finally(() => setLoading(false));
    }, 200);
    return () => clearTimeout(t);
  }, [search]);

  const shown = useMemo(() => patients.filter((p) => matches(p, filter))
    .sort((a, b) => a.full_name.localeCompare(b.full_name, "es")), [patients, filter]);
  const count = (f: Filter) => patients.filter((p) => matches(p, f)).length;

  function pickFile(patientId: string) {
    target.current = patientId;
    fileRef.current?.click();
  }

  async function upload(file: File) {
    const id = target.current;
    if (!id) return;
    setUploading(id); setError("");
    try {
      const study = await api.createStudy(id, file);
      nav(`/estudios/${study.id}`);
    } catch (e: any) {
      setError(e.message ?? "No se pudo subir el ECG.");
    } finally { setUploading(null); }
  }

  return (
    <div>
      <div className="patients-head">
        <div>
          <h1 style={{ margin: 0 }}>Pacientes</h1>
          <p className="muted" style={{ margin: "4px 0 0" }}>{patients.length} en tu lista</p>
        </div>
        <Link className="btn btn-primary" to="/pacientes/nuevo" style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
          <Icon name="userPlus" size={16} />Nuevo paciente</Link>
      </div>

      <div className="patients-tools">
        <input className="input" placeholder="Buscar por nombre o expediente…" aria-label="Buscar paciente"
          value={search} onChange={(e) => setSearch(e.target.value)} style={{ maxWidth: 360 }} />
        <div className="segmented" role="group" aria-label="Filtrar pacientes">
          {FILTERS.map(([k, l]) => (
            <button key={k} aria-pressed={filter === k} className={filter === k ? "on" : ""} onClick={() => setFilter(k)}>
              {l}{k !== "todos" && <span className="seg-count">{count(k)}</span>}
            </button>
          ))}
        </div>
      </div>
      {error && <div className="alert alert-error" style={{ marginBottom: 12 }}>{error}</div>}

      <input ref={fileRef} type="file" accept="image/jpeg,image/png,image/webp" hidden
        onChange={(e) => { const f = e.target.files?.[0]; e.target.value = ""; if (f) upload(f); }} />

      {loading ? <p className="muted">Cargando…</p> : shown.length === 0 ? (
        <div className="card"><p className="muted" style={{ margin: 0 }}>Sin pacientes que coincidan.</p></div>
      ) : (
        <ul className="patient-list">
          {shown.map((p) => (
            <li key={p.id} className="patient-card">
              <span className="wa-avatar" style={{ background: avatarColor(p.full_name) }} aria-hidden="true">
                {initials(p.full_name)}</span>
              <div className="patient-info">
                <Link to={`/pacientes/${p.id}`} className="patient-name">{p.full_name}</Link>
                <span className="muted small">
                  {p.record_number} · {p.age} años · {p.sex === "F" ? "Femenino" : "Masculino"}
                  {p.last_study_at && ` · último ECG ${fmtDateTime(p.last_study_at)}`}
                </span>
                <span className="patient-tags">
                  {p.last_result ? <ClassBadge cls={p.last_result} /> : <span className="chip chip-muted">Sin ECG</span>}
                  {p.pending_studies > 0 && <span className="chip chip-amber">{p.pending_studies} por validar</span>}
                  {p.unread_messages > 0 && <span className="chip chip-green">{p.unread_messages} sin leer</span>}
                  {!p.has_app && <span className="chip chip-muted">Sin app</span>}
                </span>
              </div>
              <div className="patient-actions" aria-label={`Acciones para ${p.full_name}`}>
                <Link className="btn btn-primary" to={`/pacientes/${p.id}`}>Expediente</Link>
                <button type="button" className="btn btn-ghost" disabled={uploading === p.id}
                  onClick={() => pickFile(p.id)} aria-label={`Subir ECG de ${p.full_name}`}>
                  <Icon name="activity" size={15} />{uploading === p.id ? "Analizando…" : "Subir ECG"}</button>
                <Link className="btn btn-ghost" to={`/mensajes?paciente=${p.id}`} aria-label={`Mensaje a ${p.full_name}`}>
                  <Icon name="chat" size={15} />Mensaje</Link>
                <Link className="btn btn-ghost" to={`/calendario?paciente=${p.id}`} aria-label={`Cita para ${p.full_name}`}>
                  <Icon name="calendar" size={15} />Cita</Link>
                <Link className="btn btn-ghost" to={`/pacientes/${p.id}?tab=recetas`} aria-label={`Receta para ${p.full_name}`}>
                  <Icon name="pill" size={15} />Receta</Link>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
