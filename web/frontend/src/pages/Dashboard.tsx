// Panel del médico: lo que tiene que atender, en orden.
//
// Al centro, la cola de riesgo: los estudios sin validar, primero los de riesgo
// alto (infarto probable, FC o QTc fuera de rango) y, dentro de cada nivel, los
// que llevan más tiempo esperando. Al lado, lo del día: citas, mensajes sin leer
// y recetas en borrador. Sin estadísticas: el panel contesta «¿qué atiendo primero?».
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { ClassBadge } from "../components/ClassBadge";
import { CLINIC_TZ, fmtTime, initials } from "../format";
import { avatarColor } from "./Inbox";

type Filter = "todos" | "alta" | "media" | "baja" | "sin_leer";
const FILTERS: Array<[Filter, string]> = [["todos", "Todos"], ["alta", "Riesgo alto"], ["media", "Medio"],
  ["baja", "Bajo"], ["sin_leer", "Foto sin leer"]];
const RISK_LABEL: Record<string, string> = { alta: "Alto", media: "Medio", baja: "Bajo" };

/** «hace 5 min», «hace 3 h», «hace 2 días». */
export function ago(iso: string, now = Date.now()) {
  const m = Math.max(0, Math.round((now - Date.parse(iso)) / 60000));
  if (m < 1) return "ahora";
  if (m < 60) return `hace ${m} min`;
  const h = Math.round(m / 60);
  if (h < 24) return `hace ${h} h`;
  const d = Math.round(h / 24);
  return `hace ${d} ${d === 1 ? "día" : "días"}`;
}

const plural = (n: number, one: string, many: string) => `${n} ${n === 1 ? one : many}`;

export function Dashboard() {
  const { user } = useAuth();
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState("");
  const [filter, setFilter] = useState<Filter>("todos");

  const load = () => api.dashboardOverview().then((d) => { setData(d); setError(""); })
    .catch(() => setError("No se pudo cargar el panel."));
  useEffect(() => {
    load();
    const t = window.setInterval(load, 60_000);
    return () => window.clearInterval(t);
  }, []);

  const c = data?.counts;
  const queue: any[] = (data?.queue ?? []).filter((q: any) =>
    filter === "todos" ? true : filter === "sin_leer" ? q.status === "no_procesado" : q.risk === filter);
  const first = (user?.full_name ?? "").replace(/^(Dra?\.?\s+)/i, "").split(" ")[0];
  const today = new Date().toLocaleDateString("es-MX", { weekday: "long", day: "numeric", month: "long", timeZone: CLINIC_TZ });

  return (
    <div className="today">
      <div className="today-head">
        <div>
          <h1 style={{ margin: 0 }}>Hola{first ? `, ${first}` : ""}</h1>
          <p className="muted" style={{ margin: "4px 0 0", textTransform: "none" }}>
            {today[0].toUpperCase() + today.slice(1)}
            {c && ` · ${c.pending === 0 ? "No tienes estudios por validar" : plural(c.pending, "estudio por validar", "estudios por validar")}`}
          </p>
        </div>
      </div>
      {error && <div className="alert alert-error">{error}</div>}

      {c && (
        <div className="today-chips" aria-label="Resumen de hoy">
          <button type="button" className={`today-chip danger${filter === "alta" ? " on" : ""}`} onClick={() => setFilter("alta")}>
            <b>{c.high_risk}</b> de riesgo alto</button>
          <button type="button" className={`today-chip${filter === "todos" ? " on" : ""}`} onClick={() => setFilter("todos")}>
            <b>{c.pending}</b> por validar</button>
          {c.unreadable_photos > 0 && (
            <button type="button" className={`today-chip warn${filter === "sin_leer" ? " on" : ""}`} onClick={() => setFilter("sin_leer")}>
              <b>{c.unreadable_photos}</b> {c.unreadable_photos === 1 ? "foto que la IA no leyó" : "fotos que la IA no leyó"}</button>
          )}
          <Link className="today-chip" to="/mensajes"><b>{c.unread_messages}</b> mensajes sin leer</Link>
          <Link className="today-chip" to="/calendario"><b>{c.appointments_today}</b> citas hoy</Link>
          {c.drafts > 0 && <a className="today-chip" href="#borradores"><b>{c.drafts}</b> recetas en borrador</a>}
        </div>
      )}

      <div className="today-grid">
        <section className="card" id="cola" aria-labelledby="cola-title">
          <div className="queue-head">
            <div>
              <h2 id="cola-title" style={{ margin: 0 }}>Cola de riesgo</h2>
              <p className="muted small" style={{ margin: "2px 0 0" }}>
                Estudios sin validar. Primero los de riesgo alto; en cada nivel, los que llevan más tiempo esperando.
              </p>
            </div>
            <div className="segmented" role="group" aria-label="Filtrar la cola">
              {FILTERS.map(([k, l]) => (
                <button key={k} aria-pressed={filter === k} className={filter === k ? "on" : ""} onClick={() => setFilter(k)}>{l}</button>
              ))}
            </div>
          </div>

          {!data ? <p className="muted">Cargando…</p> : queue.length === 0 ? (
            <p className="muted" style={{ padding: "18px 0" }}>
              {filter === "todos" ? "Nada pendiente: no hay estudios sin validar." : "No hay estudios con este filtro."}
            </p>
          ) : (
            <ul className="queue">
              {queue.map((q) => (
                <li key={q.study_id} className={`queue-item risk-${q.risk}`}>
                  <span className={`risk-pill risk-${q.risk}`}>{q.status === "no_procesado" ? "Sin leer" : RISK_LABEL[q.risk]}</span>
                  <span className="wa-avatar" style={{ background: avatarColor(q.full_name), width: 38, height: 38, fontSize: 13 }}
                    aria-hidden="true">{initials(q.full_name)}</span>
                  <div className="queue-main">
                    <div className="queue-name">
                      <Link to={`/pacientes/${q.patient_id}`}><b>{q.full_name}</b></Link>
                      <span className="muted small">{q.age != null ? `${q.age} años` : ""}{q.sex ? ` · ${q.sex === "F" ? "F" : "M"}` : ""} · {q.record_number}</span>
                    </div>
                    <div className="queue-reasons">
                      {q.reasons.map((r: string) => <span key={r} className="reason">{r}</span>)}
                      <span className="muted small">subido {ago(q.created_at)}</span>
                    </div>
                  </div>
                  <div className="queue-side">
                    {q.predicted_class && <ClassBadge cls={q.predicted_class} />}
                    <div className="queue-actions">
                      <Link className="btn btn-primary" to={`/estudios/${q.study_id}`}>Revisar</Link>
                      <Link className="btn btn-ghost" to={`/mensajes?paciente=${q.patient_id}`}>Mensaje</Link>
                    </div>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>

        <div className="today-side">
          <section className="card">
            <div className="side-head"><h3>Citas de hoy</h3><Link to="/calendario" className="small">Calendario</Link></div>
            {!data ? <p className="muted small">Cargando…</p> : data.today.length === 0 ? (
              <p className="muted small">No tienes citas hoy.</p>
            ) : (
              <ul className="side-list">
                {data.today.map((a: any) => (
                  <li key={a.id}>
                    <span className="side-time">{fmtTime(a.starts_at)}</span>
                    <span style={{ minWidth: 0 }}>
                      <Link to={`/pacientes/${a.patient_id}`}><b>{a.patient_name}</b></Link>
                      {a.reason && <span className="muted small side-sub">{a.reason}</span>}
                    </span>
                    {a.created_by === "patient" && <span className="chip" style={{ fontSize: 10 }}>App</span>}
                  </li>
                ))}
              </ul>
            )}
          </section>

          <section className="card">
            <div className="side-head"><h3>Mensajes sin leer</h3><Link to="/mensajes" className="small">Bandeja</Link></div>
            {!data ? <p className="muted small">Cargando…</p> : data.messages.length === 0 ? (
              <p className="muted small">Estás al día.</p>
            ) : (
              <ul className="side-list">
                {data.messages.map((m: any) => (
                  <li key={m.patient_id}>
                    <Link to={`/mensajes?paciente=${m.patient_id}`} className="side-msg">
                      <span className="side-msg-top"><b>{m.full_name}</b><span className="inbox-badge">{m.unread}</span></span>
                      <span className="muted small side-sub">{m.body}</span>
                      <span className="muted small">{ago(m.created_at)}</span>
                    </Link>
                  </li>
                ))}
              </ul>
            )}
          </section>

          {data?.drafts?.length > 0 && (
            <section className="card" id="borradores">
              <div className="side-head"><h3>Recetas en borrador</h3></div>
              <ul className="side-list">
                {data.drafts.map((d: any) => (
                  <li key={d.id}>
                    <Link to={`/pacientes/${d.patient_id}?tab=recetas`}><b>{d.full_name}</b></Link>
                    <span className="muted small">{ago(d.created_at)}</span>
                  </li>
                ))}
              </ul>
            </section>
          )}
        </div>
      </div>
    </div>
  );
}
