// Conversación con un paciente, con el aspecto de un chat de mensajería: los
// mensajes del médico a la derecha en verde, los del paciente a la izquierda,
// separados por día, con ✓ (enviado) y ✓✓ azul (leído). Enter envía y
// Mayús+Enter hace un salto de línea.
//
// Un solo hilo por expediente: escriben el paciente y los médicos con acceso.
// Se puede anclar el mensaje a un estudio o a una receta (📎), que es de lo que se
// pregunta en la práctica ("¿qué significa lo que salió en mi ECG?").
//
// Sin WebSockets: mientras está abierta se relee cada 20 s. El backend corre con
// una réplica en Container Apps y una conexión permanente por médico no compensa
// para un mensaje cada varias horas.
import { Fragment, useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react";
import { api } from "../api";
import { CLINIC_TZ, fmtDateTime } from "../format";

const RECARGA_MS = 20_000;

const dayKey = (iso: string) => new Date(iso).toLocaleDateString("en-CA", { timeZone: CLINIC_TZ });
const hour = (iso: string) =>
  new Date(iso).toLocaleTimeString("es-MX", { hour: "2-digit", minute: "2-digit", timeZone: CLINIC_TZ });

/** «Hoy», «Ayer» o la fecha, como en los separadores de un chat. */
export function dayLabel(iso: string) {
  const today = dayKey(new Date().toISOString());
  const yest = dayKey(new Date(Date.now() - 864e5).toISOString());
  const k = dayKey(iso);
  if (k === today) return "Hoy";
  if (k === yest) return "Ayer";
  return new Date(iso).toLocaleDateString("es-MX", { day: "numeric", month: "long", year: "numeric", timeZone: CLINIC_TZ });
}

interface Props {
  patient: { id: string; full_name: string; studies?: any[] };
  /** Estudio que ya viene anclado (p. ej. desde «Explicar al paciente»). */
  studyId?: string | null;
  /** Avisa que el hilo cambió (se envió o se leyó algo), para refrescar la bandeja. */
  onActivity?: () => void;
}

export function ChatThread({ patient, studyId, onActivity }: Props) {
  const [thread, setThread] = useState<any[]>([]);
  const [prescriptions, setPrescriptions] = useState<any[]>([]);
  const [anchor, setAnchor] = useState(studyId ? `study:${studyId}` : "");
  const [text, setText] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [loaded, setLoaded] = useState(false);
  const fin = useRef<HTMLDivElement>(null);

  useEffect(() => {
    let vivo = true;
    setLoaded(false); setThread([]); setError("");
    async function cargar() {
      try {
        const res = await api.messages(patient.id);
        if (!vivo) return;
        setThread(res.data);
        setLoaded(true);
        // Abrir el hilo cuenta como leerlo: si no, la campana seguiría marcando.
        if (res.unread > 0) { await api.readMessages(patient.id); onActivity?.(); }
      } catch {
        if (vivo) setError("No se pudo cargar la conversación.");
      }
    }
    cargar();
    const t = setInterval(cargar, RECARGA_MS);
    api.prescriptions(patient.id).then(setPrescriptions).catch(() => {});
    return () => { vivo = false; clearInterval(t); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [patient.id]);

  useEffect(() => { setAnchor(studyId ? `study:${studyId}` : ""); }, [studyId, patient.id]);

  // Al llegar mensajes nuevos, el hilo se queda abajo, como cualquier conversación.
  useEffect(() => { fin.current?.scrollIntoView?.({ block: "nearest" }); }, [thread.length]);

  async function send(e?: FormEvent) {
    e?.preventDefault();
    const body = text.trim();
    if (!body || busy) return;
    setBusy(true); setError("");
    try {
      const [kind, id] = anchor ? anchor.split(":") : [];
      await api.sendMessage(patient.id, {
        body,
        ...(kind === "study" ? { study_id: id } : {}),
        ...(kind === "rx" ? { prescription_id: id } : {}),
      });
      setText(""); setAnchor("");
      setThread((await api.messages(patient.id)).data);
      onActivity?.();
    } catch (e: any) {
      setError(e.message ?? "No se pudo enviar el mensaje.");
    } finally { setBusy(false); }
  }

  function onKey(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); }
  }

  return (
    <div className="wa">
      <div className="wa-thread" data-testid="hilo">
        <div className="wa-notice">
          Los mensajes los ve el paciente en su app. No es un canal de urgencias y no sustituye a la receta: lo
          que indiques aquí no lleva firma ni entra al cuadro básico.
        </div>
        {error && <div className="alert alert-error">{error}</div>}
        {!loaded && !error && <p className="muted wa-empty">Cargando…</p>}
        {loaded && thread.length === 0 && <p className="muted wa-empty">Todavía no hay mensajes. Escribe el primero.</p>}
        {thread.map((m, i) => {
          const mine = m.sender_role === "doctor";
          const newDay = i === 0 || dayKey(thread[i - 1].created_at) !== dayKey(m.created_at);
          return (
            <Fragment key={m.id}>
              {newDay && <div className="wa-day">{dayLabel(m.created_at)}</div>}
              <div className={`wa-row ${mine ? "mine" : "theirs"}`}>
                <div className="wa-bubble" title={fmtDateTime(m.created_at)}>
                  {mine && <div className="wa-author">{m.sender_name}</div>}
                  {m.anchor && <div className="wa-anchor">📎 {m.anchor.label}</div>}
                  <span className="wa-body">{m.body}</span>
                  <span className="wa-meta">
                    {hour(m.created_at)}
                    {mine && (
                      <span className={`wa-check${m.read_at ? " read" : ""}`}
                        aria-label={m.read_at ? "Leído" : "Enviado"} title={m.read_at ? "Leído" : "Enviado"}>
                        {m.read_at ? "✓✓" : "✓"}<span className="sr-only">{m.read_at ? "Leído" : "Enviado"}</span>
                      </span>
                    )}
                  </span>
                </div>
              </div>
            </Fragment>
          );
        })}
        <div ref={fin} />
      </div>

      <form className="wa-composer" onSubmit={send}>
        <select className="wa-attach" value={anchor} onChange={(e) => setAnchor(e.target.value)}
          aria-label="Anclar el mensaje a un estudio o receta" title="Anclar a un estudio o receta">
          <option value="">📎 Sin referencia</option>
          {(patient.studies ?? []).map((s: any) => (
            <option key={s.id} value={`study:${s.id}`}>ECG del {fmtDateTime(s.created_at)}</option>
          ))}
          {prescriptions.map((r) => (
            <option key={r.id} value={`rx:${r.id}`}>Receta del {fmtDateTime(r.created_at)}</option>
          ))}
        </select>
        <textarea className="wa-input" rows={1} maxLength={2000} value={text} placeholder="Escribe un mensaje"
          aria-label="Mensaje" onChange={(e) => setText(e.target.value)} onKeyDown={onKey} />
        <button className="wa-send" disabled={busy || !text.trim()} aria-label="Enviar" title="Enviar">
          <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M2 21l21-9L2 3v7l15 2-15 2z" /></svg>
        </button>
      </form>
    </div>
  );
}
