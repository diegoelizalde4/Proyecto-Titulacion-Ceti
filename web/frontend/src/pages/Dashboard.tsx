import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { ClassBadge } from "../components/ClassBadge";
import { addDays, fmtDateTime, localDate } from "../format";

// Paleta categórica validada (skill dataviz: CVD ΔE ≥ 9.1 entre vecinos, fondo claro).
// Orden fijo: el color sigue a la clase, nunca a su posición en el mes.
const SERIES = [
  { key: "MI", label: "Infarto (MI)", color: "#2a78d6" },
  { key: "HB", label: "Latido anormal", color: "#eb6834" },
  { key: "PMI", label: "Historial MI", color: "#1baf7a" },
  { key: "Normal", label: "Normal", color: "#eda100" },
  { key: "Otra", label: "Categorías agregadas", color: "#e87ba4" },
];
const VALIDATION = [
  { key: "authorize", label: "Autorizó", color: "#2a78d6" },
  { key: "correct", label: "Corrigió", color: "#eb6834" },
  { key: "deny", label: "Denegó", color: "#1baf7a" },
];
const SINGLE = "#2a78d6";

export function Dashboard() {
  const [months, setMonths] = useState(6);
  const [stats, setStats] = useState<any>(null);
  const [error, setError] = useState("");
  const [upcoming, setUpcoming] = useState<any[]>([]);

  useEffect(() => {
    setError("");
    api.dashboardStats(months).then(setStats).catch(() => setError("No se pudieron cargar las estadísticas."));
  }, [months]);
  useEffect(() => {
    const today = localDate(new Date());
    api.appointments(today, addDays(today, 7))
      .then((list) => setUpcoming(list.filter((a) => a.status === "confirmada" && new Date(a.ends_at) > new Date())))
      .catch(() => {});
  }, []);

  const t = stats?.totals;
  const c = stats?.concordance;
  const vh = stats?.validation_hours;

  return (
    <div className="dash">
      <div className="dash-head">
        <div>
          <h1 style={{ marginBottom: 0 }}>Panel</h1>
          <p className="muted" style={{ margin: "4px 0 0" }}>Actividad clínica y desempeño de la IA en tus pacientes.</p>
        </div>
        <div className="segmented" role="group" aria-label="Periodo">
          {[3, 6, 12].map((m) => (
            <button key={m} aria-pressed={months === m} className={months === m ? "on" : ""} onClick={() => setMonths(m)}>
              {m} meses</button>
          ))}
        </div>
      </div>
      {error && <div className="alert alert-error">{error}</div>}

      <div className="tiles">
        <Tile label="Pacientes" value={t?.patients} />
        <Tile label="Estudios en 30 días" value={t?.studies_last_30_days} sub={t ? `${t.studies} en total` : ""} />
        <Tile label="Pendientes de validar" value={t?.pending_validation} sub="prediagnósticos sin decisión"
          link={t?.pending_validation ? "#cola" : undefined} />
        <Tile label="Concordancia IA–médico" value={c?.agreement_rate == null ? "—" : `${Math.round(c.agreement_rate * 100)} %`}
          sub={t ? `sobre ${t.validated} validados` : ""} />
        <Tile label="Tiempo hasta validar" value={vh?.median == null ? "—" : fmtHours(vh.median)}
          sub={vh?.p90 == null ? "mediana" : `mediana · 90 % en ${fmtHours(vh.p90)}`} />
      </div>

      <div className="dash-grid">
        <section className="card span-2">
          <ChartHead title="Diagnósticos por mes"
            subtitle="Clase final del médico cuando validó; si no, la predicha por la IA." />
          {stats ? <StackedColumns data={stats.by_month} /> : <Skeleton h={260} />}
        </section>

        <section className="card" id="cola">
          <ChartHead title="Cola de riesgo" subtitle="Último resultado MI o PMI, o estudios sin validar." />
          {!stats ? <Skeleton h={260} /> : stats.risk_queue.length === 0 ? <p className="muted small">Nada pendiente.</p> : (
            <ul className="risk-list">
              {stats.risk_queue.map((r: any) => (
                <li key={r.patient_id}>
                  <Link to={r.study_id ? `/estudios/${r.study_id}` : `/pacientes/${r.patient_id}`}>
                    <span style={{ minWidth: 0 }}>
                      <b>{r.full_name}</b>
                      <span className="muted small">{r.record_number}
                        {r.pending_studies > 0 && ` · ${r.pending_studies} por validar desde ${fmtDateTime(r.oldest_pending_at)}`}</span>
                    </span>
                    {r.last_result && <ClassBadge cls={r.last_result} />}
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="card">
          <ChartHead title="Decisión del médico sobre la IA" subtitle="Cómo se resolvieron los prediagnósticos validados." />
          {!stats ? <Skeleton h={120} /> : <ValidationBar c={c} />}
        </section>

        <section className="card">
          <ChartHead title="Derivaciones con más hallazgos" subtitle="Anomalías marcadas por la IA, por derivación." />
          {!stats ? <Skeleton h={200} /> : <HBars data={stats.anomaly_leads.map((l: any) => ({ label: l.lead, value: l.count }))}
            empty="Sin anomalías en el periodo." unit="hallazgo" />}
        </section>

        <section className="card">
          <ChartHead title="Confianza del modelo" subtitle="Probabilidad de la clase predicha en cada estudio." />
          {!stats ? <Skeleton h={200} /> : <Columns data={stats.confidence_histogram} />}
        </section>

        <section className="card span-3">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h3 style={{ margin: 0 }}>Próximas citas</h3>
            <Link to="/calendario">Ver calendario</Link>
          </div>
          {upcoming.length === 0 ? <p className="muted small">No tienes citas en los próximos 7 días.</p> : (
            <div className="appt-strip">
              {upcoming.slice(0, 6).map((a) => (
                <div key={a.id} className="appt-card">
                  <span className="muted small">{fmtDateTime(a.starts_at)}</span>
                  <b>{a.patient_name}</b>
                  {a.reason && <span className="muted small">{a.reason}</span>}
                  {a.created_by === "patient" && <span className="chip" style={{ alignSelf: "flex-start" }}>Desde la app</span>}
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}

const fmtHours = (h: number) => (h < 1 ? `${Math.max(1, Math.round(h * 60))} min` : h < 48 ? `${h.toFixed(1)} h` : `${Math.round(h / 24)} días`);

function Tile({ label, value, sub, link }: { label: string; value: any; sub?: string; link?: string }) {
  const body = (
    <>
      <div className="muted" style={{ fontSize: 13 }}>{label}</div>
      <div className="tile-value">{value ?? "—"}</div>
      {sub && <div className="muted small">{sub}</div>}
    </>
  );
  return link ? <a href={link} className="card tile tile-link">{body}</a> : <div className="card tile">{body}</div>;
}

function ChartHead({ title, subtitle }: { title: string; subtitle: string }) {
  return (
    <div style={{ marginBottom: 12 }}>
      <h3 style={{ margin: 0 }}>{title}</h3>
      <div className="muted small">{subtitle}</div>
    </div>
  );
}

function Skeleton({ h }: { h: number }) {
  return <div className="skeleton" style={{ height: h }} />;
}

function Legend({ items }: { items: { label: string; color: string }[] }) {
  return (
    <div className="legend">
      {items.map((s) => <span key={s.label}><i style={{ background: s.color }} />{s.label}</span>)}
    </div>
  );
}

/** Tooltip que sigue al puntero dentro de un contenedor relativo. */
function useTip() {
  const [tip, setTip] = useState<{ x: number; y: number; content: React.ReactNode } | null>(null);
  const show = (e: React.MouseEvent, content: React.ReactNode) => {
    const box = (e.currentTarget.closest(".chart") as HTMLElement).getBoundingClientRect();
    setTip({ x: e.clientX - box.left, y: e.clientY - box.top, content });
  };
  const node = tip && <div className="tip" style={{ left: tip.x, top: tip.y }}>{tip.content}</div>;
  return { show, hide: () => setTip(null), node };
}

function StackedColumns({ data }: { data: any[] }) {
  const [table, setTable] = useState(false);
  const { show, hide, node } = useTip();
  const max = Math.max(1, ...data.map((d) => d.total));
  const ticks = niceTicks(max);
  const top = ticks[ticks.length - 1];
  const H = 220;

  if (data.every((d) => d.total === 0)) return <p className="muted small">Sin estudios en el periodo.</p>;

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
        <Legend items={SERIES} />
        <button className="link-btn" onClick={() => setTable(!table)}>{table ? "Ver gráfica" : "Ver tabla"}</button>
      </div>
      {table ? (
        <table className="table" style={{ marginTop: 8 }}>
          <thead><tr><th>Mes</th>{SERIES.map((s) => <th key={s.key}>{s.label}</th>)}<th>Total</th></tr></thead>
          <tbody>{data.map((d) => (
            <tr key={d.month}><td>{d.label}</td>{SERIES.map((s) => <td key={s.key}>{d[s.key]}</td>)}<td><b>{d.total}</b></td></tr>
          ))}</tbody>
        </table>
      ) : (
        <div className="chart" style={{ height: H + 28 }} onMouseLeave={hide}>
          <div className="y-axis" style={{ height: H }}>
            {ticks.map((v) => <span key={v} style={{ bottom: `${(v / top) * 100}%` }}>{v}</span>)}
          </div>
          <div className="plot" style={{ height: H }}>
            {ticks.map((v) => <div key={v} className="grid-line" style={{ bottom: `${(v / top) * 100}%` }} />)}
            <div className="cols">
              {data.map((d) => (
                <div key={d.month} className="col-slot"
                  onMouseMove={(e) => show(e, (
                    <>
                      <b>{d.label}</b> · {d.total} estudio{d.total === 1 ? "" : "s"}
                      {SERIES.filter((s) => d[s.key] > 0).map((s) => (
                        <div key={s.key} className="tip-row"><i style={{ background: s.color }} />{s.label}<b>{d[s.key]}</b></div>
                      ))}
                    </>
                  ))}>
                  <div className="stack" style={{ height: `${(d.total / top) * 100}%` }}>
                    {SERIES.filter((s) => d[s.key] > 0).map((s) => (
                      <div key={s.key} className="seg" style={{ flexGrow: d[s.key], background: s.color }} />
                    ))}
                  </div>
                  {d.total > 0 && <span className="col-value" style={{ bottom: `calc(${(d.total / top) * 100}% + 4px)` }}>{d.total}</span>}
                  <span className="x-label">{d.label}</span>
                </div>
              ))}
            </div>
          </div>
          {node}
        </div>
      )}
    </div>
  );
}

function ValidationBar({ c }: { c: any }) {
  const { show, hide, node } = useTip();
  const total = c.authorize + c.correct + c.deny;
  if (total === 0) return <p className="muted small">Aún no validas estudios en este periodo.</p>;
  return (
    <div>
      <Legend items={VALIDATION} />
      <div className="chart" onMouseLeave={hide} style={{ marginTop: 10 }}>
        <div className="segbar">
          {VALIDATION.filter((v) => c[v.key] > 0).map((v) => (
            <div key={v.key} style={{ flexGrow: c[v.key], background: v.color }}
              onMouseMove={(e) => show(e, <><b>{v.label}</b> · {c[v.key]} ({Math.round((c[v.key] / total) * 100)} %)</>)} />
          ))}
        </div>
        {node}
      </div>
      <div className="seg-values">
        {VALIDATION.map((v) => (
          <span key={v.key}><b>{Math.round((c[v.key] / total) * 100)} %</b> <span className="muted">{v.label.toLowerCase()} ({c[v.key]})</span></span>
        ))}
      </div>
      {c.top_corrections.length > 0 && (
        <div style={{ marginTop: 12 }}>
          <div className="muted small" style={{ marginBottom: 4 }}>Correcciones más frecuentes</div>
          {c.top_corrections.map((x: any) => (
            <div key={x.pair} className="small" style={{ display: "flex", justifyContent: "space-between" }}>
              <span>{x.pair}</span><b>{x.count}</b>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function HBars({ data, empty, unit }: { data: { label: string; value: number }[]; empty: string; unit: string }) {
  const { show, hide, node } = useTip();
  if (data.length === 0) return <p className="muted small">{empty}</p>;
  const max = Math.max(...data.map((d) => d.value));
  return (
    <div className="chart hbars" onMouseLeave={hide}>
      {data.map((d) => (
        <div key={d.label} className="hbar-row" onMouseMove={(e) => show(e, <><b>{d.label}</b> · {d.value} {unit}{d.value === 1 ? "" : "s"}</>)}>
          <span className="hbar-label">{d.label}</span>
          <span className="hbar-track">
            <span className="hbar" style={{ width: `${(d.value / max) * 100}%`, background: SINGLE }} />
          </span>
          <span className="hbar-value">{d.value}</span>
        </div>
      ))}
      {node}
    </div>
  );
}

function Columns({ data }: { data: { label: string; count: number }[] }) {
  const { show, hide, node } = useTip();
  const total = data.reduce((s, d) => s + d.count, 0);
  if (total === 0) return <p className="muted small">Sin predicciones en el periodo.</p>;
  const max = Math.max(...data.map((d) => d.count));
  const H = 150;
  return (
    <div className="chart" style={{ height: H + 40 }} onMouseLeave={hide}>
      <div className="plot" style={{ height: H, marginLeft: 0 }}>
        <div className="cols">
          {data.map((d) => (
            <div key={d.label} className="col-slot"
              onMouseMove={(e) => show(e, <><b>{d.label}</b> · {d.count} estudio{d.count === 1 ? "" : "s"} ({Math.round((d.count / total) * 100)} %)</>)}>
              <div className="stack" style={{ height: `${(d.count / max) * 100}%` }}>
                {d.count > 0 && <div className="seg" style={{ flexGrow: 1, background: SINGLE }} />}
              </div>
              <span className="col-value" style={{ bottom: `calc(${(d.count / max) * 100}% + 4px)` }}>{d.count}</span>
              <span className="x-label">{d.label}</span>
            </div>
          ))}
        </div>
      </div>
      {node}
    </div>
  );
}

/** Marcas del eje Y en números redondos (0, 2, 4…). */
function niceTicks(max: number): number[] {
  const step = [1, 2, 5, 10, 20, 50, 100, 200, 500].find((s) => max / s <= 4) ?? 1000;
  const top = Math.ceil(max / step) * step;
  return Array.from({ length: top / step + 1 }, (_, i) => i * step);
}
