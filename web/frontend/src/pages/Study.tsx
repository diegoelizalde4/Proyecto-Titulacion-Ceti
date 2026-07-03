import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api";
import { ClassBadge } from "../components/ClassBadge";

const CLASSES = ["MI", "HB", "PMI", "Normal"];

export function Study() {
  const { id } = useParams();
  const [study, setStudy] = useState<any>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [correctTo, setCorrectTo] = useState("Normal");

  function load() { api.study(id!).then(setStudy).catch(() => setError("No se pudo cargar el estudio.")); }
  useEffect(load, [id]);

  async function validate(action: string, corrected_class?: string) {
    setBusy(true); setError("");
    try {
      await api.validate(id!, { action, corrected_class });
      load();
    } catch (e: any) { setError(e.message); } finally { setBusy(false); }
  }

  if (error) return <div className="alert alert-error">{error}</div>;
  if (!study) return <p className="muted">Cargando…</p>;

  const pred = study.prediction;
  const validated = study.status === "validado";

  return (
    <div>
      <h1>Estudio de ECG</h1>
      <div style={{ display: "grid", gridTemplateColumns: "1.3fr 1fr", gap: 16 }}>
        {/* Imagen del ECG */}
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Trazado</h3>
          <img src={study.image_url} alt="ECG"
            style={{ width: "100%", borderRadius: 8, background: "#f0f0f0" }}
            onError={(e) => ((e.target as HTMLImageElement).style.opacity = "0.3")} />
          {pred?.anomalies?.length > 0 && (
            <div style={{ marginTop: 12 }}>
              <div className="label">Anomalías localizadas</div>
              {pred.anomalies.map((a: any, i: number) => (
                <div key={i} style={{ fontSize: 13, padding: "4px 0" }}>
                  <b>{a.lead}</b> · {a.label} {a.z != null && <span className="muted">(z={a.z})</span>}
                </div>
              ))}
            </div>
          )}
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
                        <span>{c}</span><span className="muted">{v}%</span>
                      </div>
                      <div style={{ height: 8, background: "#EEF2F8", borderRadius: 6 }}>
                        <div style={{ width: `${v}%`, height: 8, borderRadius: 6,
                          background: c === pred.predicted_class ? "var(--blue)" : "#C7D2E5" }} />
                      </div>
                    </div>
                  );
                })}
                <div className="muted" style={{ fontSize: 12, marginTop: 8 }}>
                  Modelo v{pred.model_version}</div>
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
    </div>
  );
}
