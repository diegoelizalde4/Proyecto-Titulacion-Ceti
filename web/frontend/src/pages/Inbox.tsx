// Bandeja de mensajes: a la izquierda los pacientes (la conversación más reciente
// arriba, con el último mensaje y los no leídos) y a la derecha el chat con el
// que se elija. La selección vive en la URL (?paciente=<id>) para que un aviso
// de la campana abra directo la conversación.
import { useEffect, useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api } from "../api";
import { CLINIC_TZ, initials } from "../format";
import { ClassBadge } from "../components/ClassBadge";
import { ChatThread } from "../components/ChatThread";

const RECARGA_MS = 30_000;
const COLORS = ["#2F6BED", "#16A34A", "#7C3AED", "#E5484D", "#F59E0B", "#0EA5E9", "#DB2777", "#0F766E"];

export function avatarColor(name: string) {
  let h = 0;
  for (const ch of name) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return COLORS[h % COLORS.length];
}

/** Hora si es de hoy, «Ayer», el día de la semana esta semana o la fecha. */
function whenLabel(iso: string) {
  const d = new Date(iso);
  const key = (x: Date) => x.toLocaleDateString("en-CA", { timeZone: CLINIC_TZ });
  const now = new Date();
  if (key(d) === key(now)) return d.toLocaleTimeString("es-MX", { hour: "2-digit", minute: "2-digit", timeZone: CLINIC_TZ });
  if (key(d) === key(new Date(now.getTime() - 864e5))) return "Ayer";
  if (now.getTime() - d.getTime() < 6 * 864e5) return d.toLocaleDateString("es-MX", { weekday: "long", timeZone: CLINIC_TZ });
  return d.toLocaleDateString("es-MX", { day: "2-digit", month: "2-digit", year: "2-digit", timeZone: CLINIC_TZ });
}

const norm = (s: string) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();

export function Inbox() {
  const [threads, setThreads] = useState<any[] | null>(null);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [params, setParams] = useSearchParams();
  const selected = params.get("paciente");
  const [patient, setPatient] = useState<any>(null);

  const loadThreads = () => api.messageThreads().then((t) => { setThreads(t); setError(""); })
    .catch(() => setError("No se pudieron cargar las conversaciones."));
  useEffect(() => {
    loadThreads();
    const t = setInterval(loadThreads, RECARGA_MS);
    return () => clearInterval(t);
  }, []);

  useEffect(() => {
    setPatient(null);
    if (selected) api.patient(selected).then(setPatient).catch(() => setPatient(undefined));
  }, [selected]);

  const shown = useMemo(() => {
    const q = norm(query.trim());
    return (threads ?? []).filter((t) => !q || norm(`${t.full_name} ${t.record_number}`).includes(q));
  }, [threads, query]);
  const current = (threads ?? []).find((t) => t.patient_id === selected);

  return (
    <div className={`inbox${selected ? " has-chat" : ""}`}>
      <aside className="inbox-list" aria-label="Conversaciones">
        <div className="inbox-head">
          <h2>Mensajes</h2>
          <input className="inbox-search" placeholder="Buscar paciente" aria-label="Buscar paciente"
            value={query} onChange={(e) => setQuery(e.target.value)} />
        </div>
        {error && <div className="alert alert-error" style={{ margin: 10 }}>{error}</div>}
        {threads === null && !error && <p className="muted" style={{ padding: 16 }}>Cargando…</p>}
        {threads && shown.length === 0 && <p className="muted" style={{ padding: 16 }}>Sin pacientes que coincidan.</p>}
        <ul>
          {shown.map((t) => (
            <li key={t.patient_id}>
              <button type="button" className={`inbox-item${t.patient_id === selected ? " active" : ""}`}
                onClick={() => setParams({ paciente: t.patient_id })} aria-current={t.patient_id === selected}>
                <span className="wa-avatar" style={{ background: avatarColor(t.full_name) }} aria-hidden="true">
                  {initials(t.full_name)}</span>
                <span className="inbox-text">
                  <span className="inbox-line">
                    <b>{t.full_name}</b>
                    {t.last && <span className={`inbox-when${t.unread ? " unread" : ""}`}>{whenLabel(t.last.created_at)}</span>}
                  </span>
                  <span className="inbox-line">
                    <span className="inbox-snippet">
                      {t.last ? `${t.last.sender_role === "doctor" ? "Tú: " : ""}${t.last.body}`
                        : t.has_app ? "Sin mensajes" : "Sin mensajes · aún no activa la app"}
                    </span>
                    {t.unread > 0 && <span className="inbox-badge" aria-label={`${t.unread} sin leer`}>{t.unread}</span>}
                  </span>
                </span>
              </button>
            </li>
          ))}
        </ul>
      </aside>

      <section className="inbox-chat">
        {!selected ? (
          <div className="inbox-empty">
            <b>Mensajes con tus pacientes</b>
            <span className="muted">Elige una conversación a la izquierda. Los pacientes escriben desde su app.</span>
          </div>
        ) : patient === undefined ? (
          <div className="inbox-empty"><span className="muted">No se encontró al paciente.</span></div>
        ) : !patient ? (
          <div className="inbox-empty"><span className="muted">Cargando…</span></div>
        ) : (
          <>
            <header className="inbox-chat-head">
              <button type="button" className="inbox-back" onClick={() => setParams({})} aria-label="Volver a las conversaciones">←</button>
              <span className="wa-avatar" style={{ background: avatarColor(patient.full_name) }} aria-hidden="true">
                {initials(patient.full_name)}</span>
              <span style={{ minWidth: 0, flex: 1 }}>
                <b style={{ display: "block" }}>{patient.full_name}</b>
                <span className="muted small">{patient.record_number} · {patient.age} años</span>
              </span>
              {patient.last_result && <ClassBadge cls={patient.last_result} />}
              <Link className="btn btn-ghost" style={{ padding: "6px 12px" }} to={`/pacientes/${patient.id}`}>Ver expediente</Link>
            </header>
            {current && !current.has_app && (
              <div className="inbox-warning">Este paciente aún no activa la app: verá tus mensajes cuando la active.</div>
            )}
            <ChatThread patient={patient} onActivity={loadThreads} />
          </>
        )}
      </section>
    </div>
  );
}
