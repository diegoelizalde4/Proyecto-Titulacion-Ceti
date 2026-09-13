import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { ClassBadge } from "../components/ClassBadge";

export function Patients() {
  const [patients, setPatients] = useState<any[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const t = setTimeout(() => {
      api.patients(search).then((r) => setPatients(r.data)).finally(() => setLoading(false));
    }, 200);
    return () => clearTimeout(t);
  }, [search]);

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 16 }}>
        <h1>Pacientes</h1>
        <Link className="btn btn-primary" to="/pacientes/nuevo">Nuevo paciente</Link>
      </div>
      <input className="input" placeholder="Buscar por nombre o expediente…"
        value={search} onChange={(e) => setSearch(e.target.value)}
        style={{ maxWidth: 360, marginBottom: 16 }} />
      <div className="card">
        {loading ? <p className="muted">Cargando…</p> :
          patients.length === 0 ? <p className="muted">Sin pacientes que coincidan.</p> : (
          <table style={{ width: "100%", borderCollapse: "collapse" }}>
            <thead><tr style={{ textAlign: "left", color: "var(--text-2)", fontSize: 13 }}>
              <th style={{ padding: 8 }}>Paciente</th><th>Expediente</th><th>Edad</th><th>Último resultado</th></tr></thead>
            <tbody>
              {patients.map((p) => (
                <tr key={p.id} style={{ borderTop: "1px solid #EEF2F8" }}>
                  <td style={{ padding: 8 }}><Link to={`/pacientes/${p.id}`}>{p.full_name}</Link></td>
                  <td>{p.record_number}</td>
                  <td>{p.age}</td>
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
