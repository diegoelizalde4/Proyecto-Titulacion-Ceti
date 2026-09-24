// Mediciones del trazo que calcula la IA sobre la foto: lo mismo que imprime un
// electrocardiógrafo en el encabezado (frecuencia, PR, QRS, QT/QTc y ejes).
// Se marcan los valores fuera del rango habitual de un adulto; la interpretación
// es del médico.

interface M {
  hr_bpm: number | null; rr_ms: number | null; pr_ms: number | null; qrs_ms: number | null;
  qt_ms: number | null; qtc_ms: number | null; qtc_hodges_ms?: number | null; qtc_fridericia_ms?: number | null;
  p_axis: number | null; qrs_axis: number | null; t_axis: number | null;
}

type Range = [number, number];
const RANGES: Record<string, Range> = {
  hr_bpm: [60, 100], pr_ms: [120, 200], qrs_ms: [60, 110], qtc_ms: [350, 460], qrs_axis: [-30, 90],
};

function flag(key: string, v: number | null | undefined): "" | "bajo" | "alto" {
  const r = RANGES[key];
  if (!r || v == null) return "";
  return v < r[0] ? "bajo" : v > r[1] ? "alto" : "";
}

function Row({ label, value, unit, k, hint }: { label: string; value: string; unit?: string; k?: string; hint?: string }) {
  return (
    <div className="measure-row">
      <span>{label}</span>
      <span>
        <b>{value}</b>{unit && value !== "—" ? <span className="muted"> {unit}</span> : null}
        {k && <span className="measure-flag">{k}</span>}
        {hint && <span className="muted small" style={{ display: "block", textAlign: "right" }}>{hint}</span>}
      </span>
    </div>
  );
}

const fmt = (v: number | null | undefined) => (v == null ? "—" : String(v));

export function Measurements({ m }: { m: M | null | undefined }) {
  if (!m) return null;
  const axes = [m.p_axis, m.qrs_axis, m.t_axis].map((a) => (a == null ? "—" : `${a}°`)).join(" / ");
  const words = (f: string) => (f === "alto" ? "por arriba del rango habitual" : f === "bajo" ? "por debajo del rango habitual" : "");
  const hr = flag("hr_bpm", m.hr_bpm), pr = flag("pr_ms", m.pr_ms), qrs = flag("qrs_ms", m.qrs_ms);
  const qtc = flag("qtc_ms", m.qtc_ms), ax = flag("qrs_axis", m.qrs_axis);
  return (
    <div className="card" style={{ marginBottom: 16 }}>
      <div className="label">Mediciones del trazo</div>
      <Row label="Frecuencia ventricular" value={fmt(m.hr_bpm)} unit="lpm" k={words(hr)} />
      <Row label="Intervalo PR" value={fmt(m.pr_ms)} unit="ms" k={words(pr)}
        hint={m.pr_ms == null && m.hr_bpm != null ? "sin onda P clara antes del QRS" : undefined} />
      <Row label="Duración QRS" value={fmt(m.qrs_ms)} unit="ms" k={words(qrs)} />
      <Row label="Intervalo QT / QTc" value={m.qt_ms == null ? "—" : `${m.qt_ms} / ${fmt(m.qtc_ms)}`} unit="ms" k={words(qtc)}
        hint={m.qtc_hodges_ms != null ? `QTc de Bazett. Hodges ${m.qtc_hodges_ms} · Fridericia ${fmt(m.qtc_fridericia_ms)}` : undefined} />
      <Row label="Ejes P / QRS / T" value={axes} k={words(ax) ? `eje QRS ${words(ax)}` : ""} />
      <p className="muted small" style={{ margin: "8px 0 0" }}>
        Medidas por la IA sobre la foto. Frente a lo que imprimió el electrocardiógrafo, la frecuencia sale a unos 3 lpm,
        el QRS a unos 10 ms y el QT de 10 a 50 ms más corto. Si la hoja trae sus mediciones impresas, esas son más exactas.
      </p>
    </div>
  );
}
