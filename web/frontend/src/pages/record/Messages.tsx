// Hilo de mensajes con el paciente.
//
// Un solo hilo por expediente: escriben el paciente y los médicos con acceso.
// Se puede anclar la respuesta a un estudio o a una receta, que es de lo que se
// pregunta en la práctica ("¿qué significa lo que salió en mi ECG?").
//
// Sin WebSockets: mientras la pestaña está abierta se relee cada 20 s. El
// backend corre con una réplica en Container Apps y una conexión permanente por
// médico no compensa para un mensaje cada varias horas.
import { useEffect, useRef, useState, type FormEvent } from "react";
import { api } from "../../api";
import { fmtDateTime } from "../../format";

const RECARGA_MS = 20_000;

export function Messages({ patient, studyId }: { patient: any; studyId?: string | null }) {
  const [thread, setThread] = useState<any[]>([]);
  const [prescriptions, setPrescriptions] = useState<any[]>([]);
  // Si se llegó desde «Explicar al paciente», el estudio ya viene seleccionado.
  const [anchor, setAnchor] = useState(studyId ? `study:${studyId}` : "");
  const [text, setText] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [loaded, setLoaded] = useState(false);
  const fin = useRef<HTMLDivElement>(null);

  useEffect(() => {
    let vivo = true;
    async function cargar(marcarLeidos: boolean) {
      try {
        const res = await api.messages(patient.id);
        if (!vivo) return;
        setThread(res.data);
        setLoaded(true);
        // Abrir el hilo cuenta como leerlo: si no, la campana seguiría marcando.
        if (marcarLeidos && res.unread > 0) await api.readMessages(patient.id);
      } catch {
        if (vivo) setError("No se pudo cargar la conversación.");
      }
    }
    cargar(true);
    const t = setInterval(() => cargar(true), RECARGA_MS);
    api.prescriptions(patient.id).then(setPrescriptions).catch(() => {});
    return () => { vivo = false; clearInterval(t); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [patient.id]);

  // Al llegar mensajes nuevos, el hilo se queda abajo, como cualquier conversación.
  useEffect(() => { fin.current?.scrollIntoView?.({ block: "nearest" }); }, [thread.length]);

  async function send(e: FormEvent) {
    e.preventDefault();
    const body = text.trim();
    if (!body) return;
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
    } catch (e: any) {
      setError(e.message ?? "No se pudo enviar el mensaje.");
    } finally { setBusy(false); }
  }

  return (
    <div className="card" style={{ marginTop: 16 }}>
      <h2 style={{ marginTop: 0 }}>Mensajes con {patient.full_name.split(" ")[0]}</h2>
      <p className="muted" style={{ marginTop: -8 }}>
        Los ve el paciente en su app. No es un canal de urgencias y no sustituye a la receta: lo que
        indiques aquí no lleva firma ni entra al cuadro básico.
      </p>

      {error && <div className="alert alert-error" style={{ marginBottom: 12 }}>{error}</div>}

      <div className="chat" data-testid="hilo">
        {!loaded && <p className="muted">Cargando…</p>}
        {loaded && thread.length === 0 && (
          <p className="muted">Todavía no hay mensajes. Escribe el primero.</p>
        )}
        {thread.map((m) => (
          <div key={m.id} className={`chat-row ${m.sender_role === "doctor" ? "mine" : "theirs"}`}>
            <div className="chat-bubble">
              {m.anchor && <div className="chat-anchor">📎 {m.anchor.label}</div>}
              <div className="chat-body">{m.body}</div>
              <div className="chat-meta">
                {m.sender_role === "doctor" ? m.sender_name : patient.full_name} · {fmtDateTime(m.created_at)}
                {m.sender_role === "doctor" && (m.read_at ? " · Leído" : " · Enviado")}
              </div>
            </div>
          </div>
        ))}
        <div ref={fin} />
      </div>

      <form onSubmit={send} style={{ marginTop: 14, display: "grid", gap: 8 }}>
        <select className="input" value={anchor} onChange={(e) => setAnchor(e.target.value)}
          aria-label="Anclar el mensaje a un estudio o receta">
          <option value="">Sin referencia</option>
          {(patient.studies ?? []).map((s: any) => (
            <option key={s.id} value={`study:${s.id}`}>ECG del {fmtDateTime(s.created_at)}</option>
          ))}
          {prescriptions.map((r) => (
            <option key={r.id} value={`rx:${r.id}`}>Receta del {fmtDateTime(r.created_at)}</option>
          ))}
        </select>
        <textarea className="input" rows={3} maxLength={2000} value={text} placeholder="Escribe tu respuesta…"
          aria-label="Mensaje" onChange={(e) => setText(e.target.value)} />
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <span className="muted" style={{ fontSize: 12 }}>{text.length}/2000</span>
          <button className="btn btn-primary" disabled={busy || !text.trim()}>
            {busy ? "Enviando…" : "Enviar"}
          </button>
        </div>
      </form>
    </div>
  );
}
