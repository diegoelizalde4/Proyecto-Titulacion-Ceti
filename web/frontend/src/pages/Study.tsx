import { useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { ClassBadge } from "../components/ClassBadge";
import { SignalChart } from "../components/SignalChart";
import { ImageViewer } from "../components/ImageViewer";

const CLASSES = ["MI", "HB", "PMI", "Normal"];
const LEAD_COLORS = ["#E5484D", "#F59E0B", "#2F6BED", "#7C3AED", "#0EA5E9"];

export function Study() {
  const { id } = useParams();
  const [study, setStudy] = useState<any>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [correctTo, setCorrectTo] = useState("Normal");
  const [imgSize, setImgSize] = useState<{ w: number; h: number } | null>(null);
  const [activeAnomaly, setActiveAnomaly] = useState(0);
  const [imageMissing, setImageMissing] = useState(false);
  const imgRef = useRef<HTMLImageElement>(null);

  function load() { api.study(id!).then(setStudy).catch(() => setError("No se pudo cargar el estudio.")); }
  useEffect(load, [id]);

  async function validate(action: string, corrected_class?: string) {
    setBusy(true); setError("");
    try { await api.validate(id!, { action, corrected_class }); load(); }
    catch (e: any) { setError(e.message); } finally { setBusy(false); }
  }

  if (error) return <div className="alert alert-error">{error}</div>;
  if (!study) return <p className="muted">Cargando…</p>;

  const pred = study.prediction;
  const validated = study.status === "validado";
  const anomalies: any[] = pred?.anomalies ?? [];
  const hasFindings = anomalies.length > 0;

  return (
    <div>
      <Link to={`/pacientes/${study.patient_id}`} className="muted">← Expediente del paciente</Link>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 16 }}>
        <h1>Estudio de ECG</h1>
        <Link className="btn btn-primary" to={`/pacientes/${study.patient_id}?tab=recetas&study=${study.id}`}>
          Crear receta
        </Link>
      </div>
      <div style={{ display: "grid", gridTemplateColumns: "1.3fr 1fr", gap: 16 }}>
        {/* Imagen del ECG con overlay de anomalías */}
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Trazado</h3>
          <div style={{ position: "relative", lineHeight: 0 }}>
            <img ref={imgRef} src={study.image_url} alt="ECG"
              style={{ width: "100%", borderRadius: 8, background: "#f0f0f0" }}
              onLoad={(e) => { const t = e.currentTarget; setImgSize({ w: t.naturalWidth, h: t.naturalHeight }); }}
              onError={(e) => { (e.target as HTMLImageElement).style.opacity = "0.3"; setImageMissing(true); }} />
            {/* Cuadros que marcan DÓNDE está la anomalía */}
            {imgSize && anomalies.map((a, i) => a.bbox && (
              <div key={i}
                onMouseEnter={() => setActiveAnomaly(i)}
                title={`${a.lead} · ${a.label}`}
                style={{
                  position: "absolute",
                  left: `${(a.bbox[0] / imgSize.w) * 100}%`,
                  top: `${(a.bbox[1] / imgSize.h) * 100}%`,
                  width: `${(a.bbox[2] / imgSize.w) * 100}%`,
                  height: `${(a.bbox[3] / imgSize.h) * 100}%`,
                  border: `2px solid ${i === activeAnomaly ? "var(--red)" : "rgba(229,72,77,0.6)"}`,
                  borderRadius: 6, boxShadow: i === activeAnomaly ? "0 0 0 3px rgba(229,72,77,0.15)" : "none",
                  cursor: "pointer",
                }}>
                <span style={{ position: "absolute", top: -18, left: -1, background: "var(--red)",
                  color: "#fff", fontSize: 10, fontWeight: 700, padding: "1px 6px", borderRadius: 4,
                  whiteSpace: "nowrap", lineHeight: 1.4 }}>{a.lead} · {a.label}</span>
              </div>
            ))}
          </div>
          {imageMissing && <p className="muted" style={{ fontSize: 12, marginTop: 8 }}>
            La foto ya no está disponible: las imágenes de ECG se conservan 90 días. El resultado sigue en el expediente.</p>}
          {hasFindings && <p className="muted" style={{ fontSize: 12, marginTop: 8 }}>
            Los recuadros señalan la derivación y la región donde la señal se aleja de lo normal.</p>}
        </div>

        {/* Prediagnóstico + HITL */}
        <div>
          <div className="card" style={{ marginBottom: 16 }}>
            <div className="label">Prediagnóstico de la IA</div>
            {pred ? (
              <>
                <div style={{ margin: "6px 0 14px" }}><ClassBadge cls={pred.predicted_class} /></div>
                {CLASSES.map((c) => {
                  const v = Math.round((pred.confidence[c] ?? 0) * 100);
                  return (
                    <div key={c} style={{ marginBottom: 8 }}>
                      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13 }}>
                        <span>{c}</span><span className="muted">{v}%</span></div>
                      <div style={{ height: 8, background: "#EEF2F8", borderRadius: 6 }}>
                        <div style={{ width: `${v}%`, height: 8, borderRadius: 6,
                          background: c === pred.predicted_class ? "var(--blue)" : "#C7D2E5" }} /></div>
                    </div>
                  );
                })}
                <div className="muted" style={{ fontSize: 12, marginTop: 8 }}>Modelo v{pred.model_version}</div>
              </>
            ) : <p className="muted">Sin predicción (estudio no procesado).</p>}
          </div>

          <div className="card">
            <div className="label">Decisión clínica (HITL)</div>
            {validated ? (
              <div className="alert" style={{ background: "var(--green-soft)", color: "var(--green)" }}>
                Estudio validado — decisión: <b>{study.validation.action}</b> ·
                clase final <ClassBadge cls={study.validation.final_class} />
              </div>
            ) : !pred ? <p className="muted">No hay prediagnóstico que validar.</p> : (
              <>
                <div style={{ display: "flex", gap: 8, marginBottom: 12 }}>
                  <button className="btn btn-green" disabled={busy} onClick={() => validate("authorize")}>Autorizar</button>
                  <button className="btn btn-red" disabled={busy} onClick={() => validate("deny")}>Denegar</button>
                </div>
                <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                  <select className="input" style={{ maxWidth: 140 }} value={correctTo}
                    onChange={(e) => setCorrectTo(e.target.value)}>
                    {CLASSES.map((c) => <option key={c} value={c}>{c}</option>)}
                  </select>
                  <button className="btn btn-amber" disabled={busy}
                    onClick={() => validate("correct", correctTo)}>Corregir a esta clase</button>
                </div>
              </>
            )}
          </div>
        </div>
      </div>

      {/* ===== Panel de análisis debajo de la imagen ===== */}
      {pred && (
        <AnalysisPanel pred={pred} anomalies={anomalies} active={activeAnomaly} setActive={setActiveAnomaly} />
      )}

      <SignalPipeline />
    </div>
  );
}

// Pasos reales del pipeline, con capturas del propio procesamiento (ai/).
const PIPELINE_STEPS = [
  { img: "/pipeline/input.jpg", title: "1. Foto del ECG impreso",
    text: "Se parte de la fotografía o el escaneo del electrocardiograma de 12 derivaciones en papel (25 mm/s, 10 mm/mV)." },
  { img: "/pipeline/capas.jpg", title: "2. Estructura de la hoja",
    text: "Se detectan el cuadriculado, la línea base de cada fila y las divisiones entre filas y columnas para ubicar cada derivación." },
  { img: "/pipeline/mi-overlay.jpg", title: "3. Derivaciones y pulso patrón",
    text: "Cada una de las 13 derivaciones (12 más la tira de ritmo) queda recortada por separado y se localiza su pulso de calibración." },
  { img: "/pipeline/calibracion.jpg", title: "4. Calibración física",
    text: "El pulso patrón mide 1 mV × 200 ms. Con él se calcula cuántos píxeles equivalen a un milivoltio y a un milisegundo." },
];

function SignalPipeline() {
  const [open, setOpen] = useState<number | null>(null);
  const opened = open === null ? null : PIPELINE_STEPS[open];

  return (
    <div className="card" style={{ marginTop: 16 }}>
      <h3 style={{ marginTop: 0 }}>¿Cómo se obtiene la señal?</h3>
      <p className="muted small" style={{ marginTop: -6 }}>
        La IA no «mira» la foto como una imagen: primero la convierte en señales eléctricas medidas en milivoltios y
        segundos, igual que las registró el electrocardiógrafo. Las gráficas de <b>Señales obtenidas</b> de este estudio
        son el resultado del paso 5.
      </p>
      <div className="pipeline">
        {PIPELINE_STEPS.map((s, i) => (
          <figure key={s.img}>
            <button type="button" className="pipeline-thumb" onClick={() => setOpen(i)} title="Ampliar imagen">
              <img src={s.img} alt={s.title} loading="lazy" />
            </button>
            <figcaption><b>{s.title}</b><br />{s.text}</figcaption>
          </figure>
        ))}
        <figure>
          <div style={{ height: 180, display: "flex", alignItems: "center", justifyContent: "center",
            background: "#F7F9FC", color: "var(--blue)", fontSize: 44, fontWeight: 800 }}>mV · s</div>
          <figcaption><b>5. Señal digital</b><br />
            Cada derivación se convierte en 500 muestras de voltaje contra tiempo. Sobre esa señal se miden los rasgos
            clínicos (frecuencia, QRS, desnivel ST…) que usa el modelo.</figcaption>
        </figure>
      </div>
      {opened && (
        <ImageViewer src={opened.img} title={opened.title} caption={opened.text} onClose={() => setOpen(null)} />
      )}
    </div>
  );
}

function AnalysisPanel({ pred, anomalies, active, setActive }:
  { pred: any; anomalies: any[]; active: number; setActive: (i: number) => void }) {
  const signals: Record<string, { t: number[]; v: number[] }> = pred.signals ?? {};
  const q = pred.quality ?? {};
  const anomalyLeads = Array.from(new Set(anomalies.map((a) => a.lead)));

  if (anomalies.length === 0) {
    return (
      <div className="card" style={{ marginTop: 16, background: "var(--green-soft)" }}>
        <b style={{ color: "var(--green)" }}>Sin hallazgos anómalos.</b>{" "}
        <span className="muted">La señal se mantiene dentro del rango normal en todas las derivaciones.</span>
      </div>
    );
  }

  return (
    <div style={{ marginTop: 16, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
      {/* 1) Dónde y qué es anómalo */}
      <div className="card">
        <h3 style={{ marginTop: 0 }}>¿Dónde y qué es anómalo?</h3>
        {anomalies.map((a, i) => (
          <div key={i} onMouseEnter={() => setActive(i)}
            style={{ padding: 10, borderRadius: 10, marginBottom: 8, cursor: "pointer",
              background: i === active ? "var(--red-soft)" : "#F7F9FC",
              border: `1px solid ${i === active ? "var(--red)" : "#EAEFF7"}` }}>
            <div style={{ display: "flex", justifyContent: "space-between" }}>
              <b>{a.label} · derivación {a.lead}</b>
              <span className="badge badge-MI">|z| = {Math.abs(a.z).toFixed(1)}</span>
            </div>
            {a.value != null && (
              <div className="muted" style={{ fontSize: 13, marginTop: 4 }}>
                Valor medido <b>{a.value} mV</b> (señal <b>{a.direction}</b>) vs. rango normal{" "}
                {a.normal_mean} ± {a.normal_std} mV.
              </div>
            )}
          </div>
        ))}
      </div>

      {/* 4) Qué tan lejos de lo normal (estadísticas) */}
      <div className="card">
        <h3 style={{ marginTop: 0 }}>¿Qué tan lejos de lo normal?</h3>
        <p className="muted" style={{ fontSize: 13, marginTop: -6 }}>
          El <b>z-score</b> mide, en desviaciones estándar, cuánto se aleja cada rasgo de la población
          <b> Normal</b>. |z| ≥ 3 se considera anómalo.</p>
        {anomalies.map((a, i) => {
          const z = Math.min(Math.abs(a.z), 8);
          return (
            <div key={i} style={{ marginBottom: 10 }}>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13 }}>
                <span>{a.lead} · {a.feature ?? a.label}</span><span className="muted">|z| {Math.abs(a.z).toFixed(1)}</span>
              </div>
              <div style={{ position: "relative", height: 10, background: "#EEF2F8", borderRadius: 6 }}>
                <div style={{ position: "absolute", left: `${(3 / 8) * 100}%`, top: -2, bottom: -2,
                  width: 2, background: "var(--amber)" }} title="umbral |z|=3" />
                <div style={{ width: `${(z / 8) * 100}%`, height: 10, borderRadius: 6, background: "var(--red)" }} />
              </div>
            </div>
          );
        })}
        <div style={{ borderTop: "1px solid #EEF2F8", marginTop: 12, paddingTop: 10, fontSize: 13 }}>
          <div className="muted">Calidad de la señal</div>
          <div>Derivaciones válidas: <b>{q.n_valid_leads ?? "—"}{q.n_leads ? ` / ${q.n_leads}` : ""}</b></div>
          {q.median_ptp_mV != null && <div>Amplitud pico-a-pico mediana: <b>{q.median_ptp_mV} mV</b></div>}
          <div>Calibración por pulso patrón: <b>{q.calibration_ok ?? pred.calibration?.ok ? "sí" : "estimada"}</b></div>
        </div>
      </div>

      {/* 2) Señales obtenidas */}
      <div className="card">
        <h3 style={{ marginTop: 0 }}>Señales obtenidas</h3>
        <p className="muted" style={{ fontSize: 13, marginTop: -6 }}>
          Señal digitalizada (mV vs s) de las derivaciones anómalas, con <b>II</b> como referencia.</p>
        {anomalyLeads.map((lead, i) => signals[lead] && (
          <div key={lead} style={{ marginBottom: 10 }}>
            <SignalChart signal={signals[lead]} label={`Derivación ${lead} (anómala)`}
              color={LEAD_COLORS[i % LEAD_COLORS.length]} />
          </div>
        ))}
        {signals["II"] && <SignalChart signal={signals["II"]} label="Derivación II (referencia)" color="#16A34A" />}
      </div>

      {/* 3) Cómo se reconoce el patrón */}
      <div className="card">
        <h3 style={{ marginTop: 0 }}>¿Cómo se reconoce el patrón?</h3>
        <ol style={{ paddingLeft: 18, fontSize: 13, lineHeight: 1.7 }}>
          <li><b>Digitalización:</b> se detecta el cuadriculado y las 12 derivaciones, y con el pulso
            de calibración se convierten los píxeles a <b>milivoltios y segundos reales</b>.</li>
          <li><b>Extracción de rasgos:</b> por cada derivación se miden ~299 rasgos clínicos (amplitud R/S/T,
            <b> desnivel ST</b>, frecuencia, variabilidad…).</li>
          <li><b>Comparación con lo normal:</b> cada rasgo se compara con la población <b>Normal</b>
            mediante su <b>z-score</b>; los que superan el umbral se marcan como anomalías (recuadros).</li>
          <li><b>Clasificación:</b> el modelo <b>XGBoost</b> combina todos los rasgos y estima la
            probabilidad de cada clase (MI, HB, PMI, Normal).</li>
          <li><b>Decisión humana (HITL):</b> el médico revisa estos hallazgos y autoriza, corrige o deniega.</li>
        </ol>
      </div>
    </div>
  );
}
