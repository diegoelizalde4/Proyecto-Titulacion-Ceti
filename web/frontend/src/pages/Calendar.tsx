import { useEffect, useState, type FormEvent } from "react";
import { useSearchParams } from "react-router-dom";
import { api } from "../api";
import { PatientPicker } from "../components/PatientPicker";
import { useFeedback } from "../components/Feedback";
import { addDays, fmtCalendarDate, fmtDateTime, fmtTime, localDate, weekday } from "../format";

const WEEKDAYS = ["Domingo", "Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado"];
const SHORT = ["Dom", "Lun", "Mar", "Mié", "Jue", "Vie", "Sáb"];
const WEEK_ORDER = [1, 2, 3, 4, 5, 6, 0];

const mondayOf = (date: string) => {
  const wd = weekday(date);
  return addDays(date, wd === 0 ? -6 : 1 - wd);
};

export function Calendar() {
  const today = localDate(new Date());
  const [weekStart, setWeekStart] = useState(mondayOf(today));
  const [appointments, setAppointments] = useState<any[]>([]);
  const [patients, setPatients] = useState<any[]>([]);
  const [error, setError] = useState("");
  // Desde la lista de pacientes («Cita») el paciente ya viene elegido.
  const [params] = useSearchParams();
  const [form, setForm] = useState({ patient_id: params.get("paciente") ?? "", date: today, time: "09:00", reason: "" });
  const [formNotice, setFormNotice] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const { confirm, toast } = useFeedback();

  const days = Array.from({ length: 7 }, (_, i) => addDays(weekStart, i));
  const load = () => api.appointments(weekStart, addDays(weekStart, 6))
    .then(setAppointments).catch(() => setError("No se pudo cargar el calendario."));

  useEffect(() => { load(); /* eslint-disable-next-line react-hooks/exhaustive-deps */ }, [weekStart]);
  useEffect(() => { api.patients().then((r) => setPatients(r.data)).catch(() => {}); }, []);

  async function create(e: FormEvent) {
    e.preventDefault();
    setBusy(true); setFormNotice(null);
    try {
      const created = await api.createAppointment({ ...form, reason: form.reason.trim() || undefined });
      setFormNotice({ ok: true, text: `Cita agendada con ${created.patient_name}: ${fmtDateTime(created.starts_at)}.` });
      setForm({ ...form, reason: "" });
      const target = mondayOf(form.date);
      if (target === weekStart) load(); else setWeekStart(target);
    } catch (err: any) {
      setFormNotice({ ok: false, text: err.message ?? "No se pudo agendar la cita." });
    } finally { setBusy(false); }
  }

  async function cancel(a: any) {
    const ok = await confirm({
      title: "¿Cancelar la cita?",
      message: <><b>{a.patient_name}</b> · {fmtDateTime(a.starts_at)}<br />
        El paciente recibirá un aviso en su app y el horario quedará libre.</>,
      confirmLabel: "Cancelar cita", cancelLabel: "No, mantenerla", danger: true,
    });
    if (!ok) return;
    try {
      await api.cancelAppointment(a.id);
      toast(`Cita de ${a.patient_name} cancelada. Se avisó al paciente.`);
    } catch (e: any) {
      toast(e.message ?? "No se pudo cancelar la cita.", "error");
    }
    load();
  }

  return (
    <div>
      <h1>Calendario</h1>
      {error && <div className="alert alert-error" style={{ marginBottom: 12 }}>{error}</div>}
      <div style={{ display: "grid", gridTemplateColumns: "minmax(0, 3fr) minmax(260px, 1fr)", gap: 16, alignItems: "start" }}>
        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
            <b>{fmtCalendarDate(days[0], "medium")} – {fmtCalendarDate(days[6], "medium")}</b>
            <div style={{ display: "flex", gap: 6 }}>
              <button className="btn btn-ghost" aria-label="Semana anterior" onClick={() => setWeekStart(addDays(weekStart, -7))}>←</button>
              <button className="btn btn-ghost" onClick={() => setWeekStart(mondayOf(today))}>Hoy</button>
              <button className="btn btn-ghost" aria-label="Semana siguiente" onClick={() => setWeekStart(addDays(weekStart, 7))}>→</button>
            </div>
          </div>
          <div className="week">
            {days.map((d) => {
              const dayAppointments = appointments.filter((a) => localDate(a.starts_at) === d);
              return (
                <div key={d} className={`day${d === today ? " today" : ""}`}>
                  <div style={{ fontSize: 12, fontWeight: 700, marginBottom: 8, color: d === today ? "var(--blue)" : "var(--text-2)" }}>
                    {SHORT[weekday(d)]} {Number(d.slice(8))}
                  </div>
                  {dayAppointments.length === 0 && <div className="muted" style={{ fontSize: 11 }}>Sin citas</div>}
                  {dayAppointments.map((a) => (
                    <div key={a.id} className={`appt${a.status === "cancelada" ? " cancelled" : ""}`}
                      title={a.reason ?? ""}>
                      <div style={{ fontWeight: 700 }}>{fmtTime(a.starts_at)}–{fmtTime(a.ends_at)}</div>
                      <div>{a.patient_name}</div>
                      {a.reason && <div className="muted">{a.reason}</div>}
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 4 }}>
                        <span className={`chip ${a.created_by === "patient" ? "" : "chip-muted"}`} style={{ fontSize: 10 }}>
                          {a.created_by === "patient" ? "Desde la app" : "Consultorio"}
                        </span>
                        {a.status === "confirmada" && (
                          <button onClick={() => cancel(a)} aria-label={`Cancelar la cita de ${a.patient_name}`}
                            style={{ border: "none", background: "none", color: "var(--red)", cursor: "pointer", fontSize: 12 }}>
                            Cancelar
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              );
            })}
          </div>
        </div>

        <form className="card" onSubmit={create}>
          <h3 style={{ marginTop: 0 }}>Agendar cita</h3>
          <div style={{ marginBottom: 10 }}>
            <PatientPicker patients={patients} value={form.patient_id}
              onChange={(patient_id) => setForm({ ...form, patient_id })} />
          </div>
          <label className="label">Fecha</label>
          <input className="input" type="date" required min={today} value={form.date} style={{ marginBottom: 10 }}
            onChange={(e) => setForm({ ...form, date: e.target.value })} />
          <label className="label">Hora</label>
          <input className="input" type="time" required step={900} value={form.time} style={{ marginBottom: 10 }}
            onChange={(e) => setForm({ ...form, time: e.target.value })} />
          <label className="label">Motivo</label>
          <input className="input" maxLength={300} value={form.reason} placeholder="Control, revisión de resultados…"
            onChange={(e) => setForm({ ...form, reason: e.target.value })} />
          {formNotice && <div className={`alert ${formNotice.ok ? "alert-success" : "alert-error"}`} style={{ marginTop: 10 }}>{formNotice.text}</div>}
          <button className="btn btn-primary" style={{ width: "100%", marginTop: 12 }} disabled={busy || !form.patient_id}>
            {busy ? "Agendando…" : "Agendar"}
          </button>
        </form>
      </div>

      <ScheduleEditor />
    </div>
  );
}

function ScheduleEditor() {
  const [schedule, setSchedule] = useState<any>(null);
  const [notice, setNotice] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => { api.schedule().then(setSchedule).catch(() => {}); }, []);
  if (!schedule) return null;

  const blocks: any[] = schedule.blocks;
  const update = (i: number, patch: Record<string, string>) =>
    setSchedule({ ...schedule, blocks: blocks.map((b, j) => (j === i ? { ...b, ...patch } : b)) });
  const add = (wd: number) =>
    setSchedule({ ...schedule, blocks: [...blocks, { weekday: wd, start: "09:00", end: "14:00" }] });
  const remove = (i: number) => setSchedule({ ...schedule, blocks: blocks.filter((_, j) => j !== i) });

  async function save() {
    setBusy(true); setNotice(null);
    try {
      const saved = await api.saveSchedule({ slot_minutes: Number(schedule.slot_minutes), blocks });
      setSchedule(saved);
      setNotice({ ok: true, text: "Horario guardado. La app de pacientes ya ofrece estos horarios." });
    } catch (err: any) {
      setNotice({ ok: false, text: err.message ?? "No se pudo guardar el horario." });
    } finally { setBusy(false); }
  }

  return (
    <div className="card" style={{ marginTop: 16 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 16 }}>
        <div>
          <h3 style={{ margin: 0 }}>Mi horario de atención</h3>
          <p className="muted small" style={{ margin: "4px 0 0" }}>
            Los pacientes sólo pueden pedir cita en estos horarios desde la app. Si el hueco está libre, la cita se confirma sola.
          </p>
        </div>
        <label style={{ display: "flex", alignItems: "center", gap: 8, whiteSpace: "nowrap" }}>
          <span className="label" style={{ margin: 0 }}>Duración de cita</span>
          <select className="input" style={{ width: 110 }} value={schedule.slot_minutes}
            onChange={(e) => setSchedule({ ...schedule, slot_minutes: Number(e.target.value) })}>
            {[15, 20, 30, 45, 60].map((m) => <option key={m} value={m}>{m} min</option>)}
          </select>
        </label>
      </div>

      <div style={{ marginTop: 12 }}>
        {WEEK_ORDER.map((wd) => {
          const dayBlocks = blocks.map((b, i) => ({ ...b, i })).filter((b) => b.weekday === wd);
          return (
            <div key={wd} className="list-row" style={{ display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
              <b style={{ width: 90 }}>{WEEKDAYS[wd]}</b>
              {dayBlocks.length === 0 && <span className="muted small">No atiende</span>}
              {dayBlocks.map((b) => (
                <span key={b.i} style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
                  <input className="input" type="time" step={900} style={{ width: 120 }} value={b.start}
                    aria-label={`${WEEKDAYS[wd]} inicio`} onChange={(e) => update(b.i, { start: e.target.value })} />
                  a
                  <input className="input" type="time" step={900} style={{ width: 120 }} value={b.end}
                    aria-label={`${WEEKDAYS[wd]} fin`} onChange={(e) => update(b.i, { end: e.target.value })} />
                  <button className="btn btn-ghost" style={{ padding: "6px 10px" }} aria-label="Quitar horario"
                    onClick={() => remove(b.i)}>✕</button>
                </span>
              ))}
              <button className="btn btn-ghost" style={{ padding: "6px 10px" }} onClick={() => add(wd)}>+ Horario</button>
            </div>
          );
        })}
      </div>
      {notice && <div className={`alert ${notice.ok ? "alert-success" : "alert-error"}`} style={{ marginTop: 12 }}>{notice.text}</div>}
      <button className="btn btn-primary" style={{ marginTop: 12 }} disabled={busy} onClick={save}>
        {busy ? "Guardando…" : "Guardar horario"}
      </button>
    </div>
  );
}
