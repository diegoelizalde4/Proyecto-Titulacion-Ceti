import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { ClassBadge } from "../components/ClassBadge";
import { addDays, fmtDateTime, localDate } from "../format";

export function Dashboard() {
  const [patients, setPatients] = useState<any[]>([]);
  const [upcoming, setUpcoming] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.patients().then((r) => setPatients(r.data)).finally(() => setLoading(false));
    const today = localDate(new Date());
    api.appointments(today, addDays(today, 7))
      .then((list) => setUpcoming(list.filter((a) => a.status === "confirmada" && new Date(a.ends_at) > new Date())))
      .catch(() => {});
  }, []);

  const withMI = patients.filter((p) => p.last_result === "MI").length;

  return (
    <div>
      <h1>Panel</h1>
      <p className="muted" style={{ marginTop: -8 }}>Resumen de tu actividad clínica.</p>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 16, marginBottom: 24 }}>
        <Stat label="Pacientes" value={patients.length} />
        <Stat label="Con hallazgo MI" value={withMI} accent="var(--red)" />
        <Stat label="Estudios recientes" value={patients.filter((p) => p.last_study_at).length} />
      </div>
      <div className="card" style={{ marginBottom: 16 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <h3 style={{ margin: 0 }}>Próximas citas</h3>
          <Link to="/calendario">Ver calendario</Link>
        </div>
        {upcoming.length === 0 ? <p className="muted small">No tienes citas en los próximos 7 días.</p> : upcoming.slice(0, 5).map((a) => (
          <div key={a.id} className="list-row" style={{ display: "flex", justifyContent: "space-between" }}>
            <span><b>{a.patient_name}</b>{a.reason ? <span className="muted"> · {a.reason}</span> : null}</span>
            <span className="muted">{fmtDateTime(a.starts_at)}</span>
          </div>
        ))}
      </div>
      <div className="card">
        <h3 style={{ marginTop: 0 }}>Pacientes recientes</h3>
        {loading ? <p className="muted">Cargando…</p> : (
          <table style={{ width: "100%", borderCollapse: "collapse" }}>
            <thead><tr style={{ textAlign: "left", color: "var(--text-2)", fontSize: 13 }}>
              <th style={{ padding: 8 }}>Paciente</th><th>Expediente</th><th>Último resultado</th></tr></thead>
            <tbody>
              {patients.map((p) => (
                <tr key={p.id} style={{ borderTop: "1px solid #EEF2F8" }}>
                  <td style={{ padding: 8 }}><Link to={`/pacientes/${p.id}`}>{p.full_name}</Link></td>
                  <td>{p.record_number}</td>
                  <td>{p.last_result ? <ClassBadge cls={p.last_result} /> : <span className="muted">—</span>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}

function Stat({ label, value, accent }: { label: string; value: number; accent?: string }) {
  return (
    <div className="card">
      <div className="muted" style={{ fontSize: 13 }}>{label}</div>
      <div style={{ fontSize: 32, fontWeight: 800, color: accent ?? "var(--navy)" }}>{value}</div>
    </div>
  );
}
