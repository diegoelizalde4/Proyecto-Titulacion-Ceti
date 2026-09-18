import { useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { ClassBadge } from "../components/ClassBadge";
import { SignalChart } from "../components/SignalChart";
import { ImageViewer } from "../components/ImageViewer";
import { AnomalyZoom } from "../components/AnomalyZoom";
import { Icon } from "../components/Icon";

const MODEL_CLASSES = ["MI", "HB", "PMI", "Normal"];
const LEAD_COLORS = ["#E5484D", "#F59E0B", "#2F6BED", "#7C3AED", "#0EA5E9"];

type View = "hallazgos" | "original" | "senal" | "derivaciones";

export function Study() {
  const { id } = useParams();
  const [study, setStudy] = useState<any>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [imgSize, setImgSize] = useState<{ w: number; h: number } | null>(null);
  const [activeAnomaly, setActiveAnomaly] = useState(0);
  const [zoomed, setZoomed] = useState<number | null>(null);
  const [imageMissing, setImageMissing] = useState(false);
  const [view, setView] = useState<View>("hallazgos");
  const imgRef = useRef<HTMLImageElement>(null);

  function load() { api.study(id!).then(setStudy).catch(() => setError("No se pudo cargar el estudio.")); }
  useEffect(load, [id]);

  async function validate(action: string, corrected_class?: string) {
    setBusy(true); setError("");
    try { await api.validate(id!, { action, corrected_class }); load(); }
    catch (e: any) { setError(e.message); } finally { setBusy(false); }
  }

  if (error && !study) return <div className="alert alert-error">{error}</div>;
  if (!study) return <p className="muted">Cargando…</p>;

  const pred = study.prediction;
  const visuals: Record<string, string> = pred?.visuals ?? {};
  const validated = study.status === "validado";
  const anomalies: any[] = pred?.anomalies ?? [];
  const hasFindings = anomalies.length > 0;

  const gallery: Array<{ key: View; title: string; src?: string; hint: string }> = [
    { key: "hallazgos", title: "Hallazgos marcados", src: study.image_url,
      hint: "Recuadros en las derivaciones con señal fuera de lo normal." },
    { key: "original", title: "Foto original", src: study.image_url, hint: "La imagen tal como se subió." },
    { key: "senal", title: "Señal extraída", src: visuals.waveforms, hint: "Cada derivación convertida a mV contra segundos." },
    { key: "derivaciones", title: "Derivaciones detectadas", src: visuals.overlay,
      hint: "Cómo dividió la IA la hoja en las 12 derivaciones y la tira de ritmo." },
  ];
  const current = gallery.find((g) => g.key === view)!;

  return (
    <div>
      <Link to={`/pacientes/${study.patient_id}`} className="muted">← Expediente del paciente</Link>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 16 }}>
        <h1>Estudio de ECG</h1>
        <div style={{ display: "flex", gap: 8 }}>
          <Link className="btn btn-ghost" to={`/pacientes/${study.patient_id}?tab=mensajes&study=${study.id}`}>
            Explicar al paciente
          </Link>
          <Link className="btn btn-primary" to={`/pacientes/${study.patient_id}?tab=recetas&study=${study.id}`}>
            Crear receta
          </Link>
        </div>
      </div>
      {error && <div className="alert alert-error" style={{ marginBottom: 12 }}>{error}</div>}
      <div style={{ display: "grid", gridTemplateColumns: "1.3fr 1fr", gap: 16 }}>
        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", gap: 8 }}>
            <h3 style={{ margin: 0 }}>{current.title}</h3>
            <span className="muted small">{current.hint}</span>
          </div>

          <div style={{ marginTop: 10 }}>
            {view === "hallazgos" || view === "original" ? (
              <div style={{ position: "relative", lineHeight: 0 }}>
                <img ref={imgRef} src={study.image_url} alt="ECG"
                  style={{ width: "100%", borderRadius: 8, background: "#f0f0f0" }}
                  onLoad={(e) => { const t = e.currentTarget; setImgSize({ w: t.naturalWidth, h: t.naturalHeight }); }}
                  onError={(e) => { (e.target as HTMLImageElement).style.opacity = "0.3"; setImageMissing(true); }} />
                {view === "hallazgos" && imgSize && anomalies.map((a, i) => a.bbox && (
                  <button key={i} type="button" className="anomaly-box"
                    onMouseEnter={() => setActiveAnomaly(i)} onFocus={() => setActiveAnomaly(i)}
                    onClick={() => { setActiveAnomaly(i); setZoomed(i); }}
                    aria-label={`Ampliar ${a.lead}: ${a.label}`}
                    data-active={i === activeAnomaly}
                    style={{
                      left: `${(a.bbox[0] / imgSize.w) * 100}%`,
                      top: `${(a.bbox[1] / imgSize.h) * 100}%`,
                      width: `${(a.bbox[2] / imgSize.w) * 100}%`,
                      height: `${(a.bbox[3] / imgSize.h) * 100}%`,
                    }}>
                    <span className="anomaly-tag">{a.lead} · {a.label}</span>
                  </button>
                ))}
              </div>
            ) : current.src ? (
              <img src={current.src} alt={current.title} style={{ width: "100%", borderRadius: 8, background: "#F7F9FC" }} />
            ) : (
              <p className="muted" style={{ padding: 24, textAlign: "center", background: "#F7F9FC", borderRadius: 8 }}>
                Este estudio se procesó antes de que la IA guardara sus imágenes. Vuelve a subir el ECG para verlas.
              </p>
            )}
          </div>

          <div className="gallery" role="tablist" aria-label="Vistas del estudio">
            {gallery.map((g) => (
              <button key={g.key} type="button" role="tab" aria-selected={view === g.key}
                className={`gallery-item${view === g.key ? " active" : ""}`} onClick={() => setView(g.key)}
                disabled={!g.src}>
                {g.src ? <img src={g.src} alt="" /> : <span className="gallery-empty"><Icon name="image" /></span>}
                <span>{g.title}</span>
              </button>
            ))}
          </div>

          {imageMissing && <p className="muted" style={{ fontSize: 12, marginTop: 8 }}>
            La foto ya no está disponible: las imágenes de ECG se conservan 90 días. El resultado sigue en el expediente.</p>}
          {view === "hallazgos" && hasFindings && <p className="muted" style={{ fontSize: 12, marginTop: 8 }}>
            Pulsa un recuadro para ampliar esa zona.</p>}
        </div>

        <div>
          <div className="card" style={{ marginBottom: 16 }}>
            <div className="label">Prediagnóstico de la IA</div>
            {pred ? (
              <>
                <div style={{ margin: "6px 0 14px" }}><ClassBadge cls={pred.predicted_class} /></div>
                {MODEL_CLASSES.map((c) => {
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
                <CorrectClass busy={busy} onCorrect={(cls) => validate("correct", cls)} />
              </>
            )}
          </div>
        </div>
      </div>

      {pred && (
        <AnalysisPanel pred={pred} anomalies={anomalies} active={activeAnomaly} setActive={setActiveAnomaly}
          onZoom={(i) => { setView("hallazgos"); setZoomed(i); }} />
      )}

      <SignalPipeline study={study} />

      {zoomed !== null && imgSize && anomalies[zoomed]?.bbox && (
        <AnomalyZoom src={study.image_url} imageSize={imgSize} anomaly={anomalies[zoomed]}
          index={zoomed} total={anomalies.length}
          onNavigate={(i) => { setActiveAnomaly(i); setZoomed(i); }} onClose={() => setZoomed(null)} />
      )}
    </div>
  );
}

/** Corregir a una clase del modelo o a una categoría del catálogo, que se puede ampliar. */
function CorrectClass({ busy, onCorrect }: { busy: boolean; onCorrect: (cls: string) => void }) {
  const [categories, setCategories] = useState<any[]>([]);
  const [value, setValue] = useState("Normal");
  const [adding, setAdding] = useState(false);
  const [label, setLabel] = useState("");
  const [error, setError] = useState("");

  useEffect(() => { api.categories().then(setCategories).catch(() => {}); }, []);

  async function add() {
    setError("");
    try {
      const created = await api.createCategory(label.trim());
      setCategories((prev) => [...prev, created]);
      setValue(created.key);
      setAdding(false); setLabel("");
    } catch (e: any) {
      if (e.status === 409) {
        const existing = categories.find((c) => c.label.toLowerCase() === label.trim().toLowerCase());
        if (existing) { setValue(existing.key); setAdding(false); setLabel(""); return; }
      }
      setError(e.errors?.label?.[0] ?? e.message);
    }
  }

  const builtin = categories.filter((c) => c.builtin);
  const custom = categories.filter((c) => !c.builtin);

  return (
    <div>
      <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
        <select className="input" style={{ maxWidth: 230 }} value={value} aria-label="Clase corregida"
          onChange={(e) => { if (e.target.value === "__nueva") setAdding(true); else setValue(e.target.value); }}>
          {builtin.length === 0 && MODEL_CLASSES.map((c) => <option key={c} value={c}>{c}</option>)}
          {builtin.length > 0 && <optgroup label="Clases del modelo">
            {builtin.map((c) => <option key={c.key} value={c.key}>{c.label}</option>)}</optgroup>}
          {custom.length > 0 && <optgroup label="Agregadas por médicos">
            {custom.map((c) => <option key={c.key} value={c.key}>{c.label}</option>)}</optgroup>}
          <option value="__nueva">+ Nueva categoría…</option>
        </select>
        <button className="btn btn-amber" disabled={busy} onClick={() => onCorrect(value)}>Corregir a esta clase</button>
      </div>
      {adding && (
        <div style={{ marginTop: 10 }}>
          <label className="label" htmlFor="nueva-categoria">Nombre de la nueva categoría</label>
          <div style={{ display: "flex", gap: 8 }}>
            <input id="nueva-categoria" className="input" autoFocus maxLength={60} value={label}
              placeholder="Ej. Fibrilación auricular" onChange={(e) => setLabel(e.target.value)}
              onKeyDown={(e) => { if (e.key === "Enter") { e.preventDefault(); if (label.trim().length >= 3) add(); } }} />
            <button className="btn btn-primary" disabled={label.trim().length < 3} onClick={add}>Agregar</button>
            <button className="btn btn-ghost" onClick={() => { setAdding(false); setLabel(""); setError(""); }}>Cancelar</button>
          </div>
          {error && <div className="field-error">{error}</div>}
          <p className="muted small" style={{ margin: "6px 0 0" }}>
            Queda disponible para todos los médicos. El modelo sigue prediciendo sus 4 clases; la categoría sirve como
            diagnóstico final y como dato para reentrenarlo.
          </p>
        </div>
      )}
    </div>
  );
}

// Referencia para estudios procesados antes de que la IA guardara sus propias imágenes.
const REFERENCE_STEPS = ["/pipeline/input.jpg", "/pipeline/mi-overlay.jpg", "/pipeline/calibracion.jpg"];

function SignalPipeline({ study }: { study: any }) {
  const [open, setOpen] = useState<number | null>(null);
  const v: Record<string, string> = study.prediction?.visuals ?? {};
  const own = Boolean(v.overlay || v.waveforms);

  const steps = [
    { img: study.image_url, title: "1. Foto de este estudio",
      text: "La imagen que se subió: electrocardiograma de 12 derivaciones en papel (25 mm/s, 10 mm/mV)." },
    { img: own ? v.overlay : REFERENCE_STEPS[1], title: "2. Hoja y derivaciones",
      text: "Se detectan el cuadriculado, las filas de trazo y las divisiones entre columnas. Cada recuadro de color es una derivación recortada por separado." },
    { img: own ? v.calibration : REFERENCE_STEPS[2], title: "3. Calibración física",
      text: "El pulso patrón mide 1 mV × 200 ms. Con él se calcula cuántos píxeles equivalen a un milivoltio y a un milisegundo." },
    { img: own ? v.waveforms : undefined, title: "4. Señal digital",
      text: "Cada derivación queda como 500 muestras de voltaje contra tiempo. Sobre esa señal se miden los rasgos clínicos (frecuencia, QRS, desnivel ST…) que usa el modelo." },
  ];
  const opened = open === null ? null : steps[open];

  return (
    <div className="card" style={{ marginTop: 16 }}>
      <h3 style={{ marginTop: 0 }}>¿Cómo se obtuvo la señal de este estudio?</h3>
      <p className="muted small" style={{ marginTop: -6 }}>
        La IA no «mira» la foto como una imagen: primero la convierte en señales eléctricas medidas en milivoltios y
        segundos, igual que las registró el electrocardiógrafo.
        {!own && <b> Este estudio se procesó antes de que la IA guardara sus imágenes: los pasos 2 y 3 muestran un ejemplo de referencia.</b>}
      </p>
      <div className="pipeline">
        {steps.map((s, i) => (
          <figure key={s.title}>
            {s.img ? (
              <button type="button" className="pipeline-thumb" onClick={() => setOpen(i)} title="Ampliar imagen">
                <img src={s.img} alt={s.title} loading="lazy" />
              </button>
            ) : (
              <div style={{ height: 180, display: "flex", alignItems: "center", justifyContent: "center",
                background: "#F7F9FC", color: "var(--blue)", fontSize: 44, fontWeight: 800 }}>mV · s</div>
            )}
            <figcaption><b>{s.title}</b><br />{s.text}</figcaption>
          </figure>
        ))}
      </div>
      {opened?.img && (
        <ImageViewer src={opened.img} title={opened.title} caption={opened.text} onClose={() => setOpen(null)} />
      )}
    </div>
  );
}

function AnalysisPanel({ pred, anomalies, active, setActive, onZoom }:
  { pred: any; anomalies: any[]; active: number; setActive: (i: number) => void; onZoom: (i: number) => void }) {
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
      <div className="card">
        <h3 style={{ marginTop: 0 }}>¿Dónde y qué es anómalo?</h3>
        {anomalies.map((a, i) => (
          <div key={i} onMouseEnter={() => setActive(i)}
            style={{ padding: 10, borderRadius: 10, marginBottom: 8,
              background: i === active ? "var(--red-soft)" : "#F7F9FC",
              border: `1px solid ${i === active ? "var(--red)" : "#EAEFF7"}` }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
              <b>{a.label} · derivación {a.lead}</b>
              <span style={{ display: "flex", gap: 6, alignItems: "center" }}>
                <span className="badge badge-MI">|z| = {Math.abs(a.z).toFixed(1)}</span>
                {a.bbox && <button className="btn btn-ghost" style={{ padding: "4px 8px" }} aria-label={`Ampliar ${a.lead}`}
                  onClick={() => onZoom(i)}><Icon name="zoom" size={15} /></button>}
              </span>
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
