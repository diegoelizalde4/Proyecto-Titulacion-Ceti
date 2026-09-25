// Alerta urgente a pantalla completa.
//
// Cuando la IA prediagnostica un estudio de riesgo alto (infarto probable, FC o
// QTc en zona de peligro), el backend crea una alerta para cada médico con
// acceso al paciente y la avisa en el momento por GET /api/events. Esta capa
// cubre toda la pantalla y no se cierra con Escape ni con un clic afuera: el
// médico tiene que abrir el estudio o marcar que la vio, y eso queda en la
// bitácora. Si hay varias, se muestran una por una, la más antigua primero.
//
// Además: suena una alarma breve, el título de la pestaña parpadea y, si la
// pestaña no está a la vista y el navegador lo permite, sale un aviso del
// sistema. Si el flujo en tiempo real se corta, la consulta cada 30 s la trae.
import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, openEvents, type UrgentAlert } from "../api";
import { fmtDateTime } from "../format";
import { Icon } from "./Icon";

/** Evento de ventana para que la campana se actualice sin esperar su consulta. */
export const NOTIFICATIONS_CHANGED = "cd:notifications-changed";
const POLL_MS = 30_000;

/** Tres pitidos cortos. Los navegadores bloquean el audio hasta que el usuario interactúa con la página. */
function playAlarm() {
  try {
    const Ctx = window.AudioContext ?? (window as any).webkitAudioContext;
    if (!Ctx) return;
    const ctx: AudioContext = new Ctx();
    for (const t of [0, 0.35, 0.7]) {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.frequency.value = 880;
      osc.connect(gain);
      gain.connect(ctx.destination);
      const at = ctx.currentTime + t;
      gain.gain.setValueAtTime(0.0001, at);
      gain.gain.exponentialRampToValueAtTime(0.3, at + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0001, at + 0.25);
      osc.start(at);
      osc.stop(at + 0.3);
    }
    window.setTimeout(() => void ctx.close(), 1500);
  } catch { /* sin audio: la alerta visual basta */ }
}

function systemNotice(a: UrgentAlert) {
  if (!document.hidden || !("Notification" in window) || Notification.permission !== "granted") return;
  try {
    new Notification("Alerta: estudio de riesgo alto", {
      body: `${a.patient.full_name}: ${a.reasons.join(" · ")}`, tag: a.id, requireInteraction: true,
    });
  } catch { /* algunos navegadores sólo permiten avisos desde un service worker */ }
}

export function UrgentAlerts() {
  const [alerts, setAlerts] = useState<UrgentAlert[]>([]);
  const [busy, setBusy] = useState(false);
  const seen = useRef(new Set<string>());
  const nav = useNavigate();

  const load = useCallback(() => api.alerts().then(setAlerts).catch(() => {}), []);

  useEffect(() => {
    void load();
    const poll = window.setInterval(load, POLL_MS);
    const close = openEvents((event) => {
      window.dispatchEvent(new Event(NOTIFICATIONS_CHANGED));
      if (event === "alert") void load();
    });
    return () => { window.clearInterval(poll); close(); };
  }, [load]);

  // Una alerta nueva: alarma y aviso del sistema (una sola vez por alerta).
  useEffect(() => {
    const nuevas = alerts.filter((a) => !seen.current.has(a.id));
    if (nuevas.length === 0) return;
    nuevas.forEach((a) => seen.current.add(a.id));
    playAlarm();
    systemNotice(nuevas[nuevas.length - 1]);
  }, [alerts]);

  // Mientras haya alertas, el título de la pestaña parpadea.
  const hay = alerts.length > 0;
  useEffect(() => {
    if (!hay) return;
    const original = document.title;
    let on = false;
    const id = window.setInterval(() => { on = !on; document.title = on ? "⚠ Alerta urgente" : original; }, 1000);
    return () => { window.clearInterval(id); document.title = original; };
  }, [hay]);

  if (!hay) return null;
  const a = alerts[0];

  async function acknowledge(open: boolean) {
    setBusy(true);
    // El permiso para avisos del sistema necesita un clic del usuario: éste sirve.
    if ("Notification" in window && Notification.permission === "default")
      void Notification.requestPermission().catch(() => {});
    await api.ackAlert(a.id).catch(() => {});
    setAlerts((list) => list.filter((x) => x.id !== a.id));
    setBusy(false);
    window.dispatchEvent(new Event(NOTIFICATIONS_CHANGED));
    if (open) nav(`/estudios/${a.study_id}`);
  }

  return (
    <div className="urgent-overlay" role="alertdialog" aria-modal="true"
      aria-labelledby="urgent-title" aria-describedby="urgent-reasons">
      <div className="urgent-card">
        <div className="urgent-head">
          <span className="urgent-icon"><Icon name="alert" size={34} /></span>
          <span className="urgent-kicker">
            Alerta urgente{alerts.length > 1 ? ` · 1 de ${alerts.length}` : ""}
          </span>
        </div>
        <h1 id="urgent-title">Estudio de riesgo alto</h1>
        <p className="urgent-patient">
          <b>{a.patient.full_name}</b> · {a.patient.age} años · Exp. {a.patient.record_number}
        </p>
        <ul id="urgent-reasons" className="urgent-reasons">
          {a.reasons.map((r) => <li key={r}>{r}</li>)}
        </ul>
        <p className="urgent-note">
          Prediagnóstico de la IA sobre la foto subida el {fmtDateTime(a.study_created_at)}
          <br />Revísalo cuanto antes y comunícate con el paciente si hace falta.
        </p>
        <div className="urgent-actions">
          <button className="btn btn-urgent" autoFocus disabled={busy} onClick={() => acknowledge(true)}>
            Abrir estudio
          </button>
          <button className="btn btn-urgent-ghost" disabled={busy} onClick={() => acknowledge(false)}>
            Enterado, lo reviso en un momento
          </button>
        </div>
      </div>
    </div>
  );
}
