// Ventana de las 12 derivaciones sobre la foto del ECG.
//
// Dos usos:
//   · «marcar»: el médico corrige a una categoría agregada por los médicos y
//     marca en qué derivaciones vio el hallazgo (clic en los recuadros).
//   · «ajustar»: si la IA ubicó mal la cuadrícula, el médico mueve las cuatro
//     esquinas y las líneas que separan filas y columnas, y pide que la IA vuelva
//     a analizar la misma foto con esa distribución. Es opcional: sólo corre si
//     el médico lo pide.
//
// Desde «marcar» se puede pasar a «ajustar» (la cuadrícula estaba mal) y, tras
// el nuevo análisis, se regresa a marcar con los recuadros ya corregidos.
import { useEffect, useMemo, useRef, useState, type KeyboardEvent, type PointerEvent } from "react";
import { api } from "../../api";
import { apply, gridMaps, type Pt } from "../../lib/homography";

export interface LeadLayout { quad: Pt[]; rows: number[]; cols: number[] }

/** Fila y columna de cada derivación en el formato 3×4 + tira de ritmo. */
export const LEAD_GRID: Array<[string, number, number]> = [
  ["I", 0, 0], ["aVR", 0, 1], ["V1", 0, 2], ["V4", 0, 3],
  ["II", 1, 0], ["aVL", 1, 1], ["V2", 1, 2], ["V5", 1, 3],
  ["III", 2, 0], ["aVF", 2, 1], ["V3", 2, 2], ["V6", 2, 3],
];
export const RHYTHM = "Ritmo";

/** Para estudios anteriores a que la IA devolviera su distribución: la del formato típico. */
export function defaultLayout(w: number, h: number): LeadLayout {
  return {
    quad: [[0.03 * w, 0.18 * h], [0.97 * w, 0.18 * h], [0.97 * w, 0.97 * h], [0.03 * w, 0.97 * h]],
    rows: [0.265, 0.513, 0.763], cols: [0.273, 0.507, 0.74],
  };
}

/** Polígono (en la foto) de una derivación. */
export function leadPolygon(layout: LeadLayout, lead: string): Pt[] {
  const { toPhoto } = gridMaps(layout.quad);
  const rb = [0, ...layout.rows, 1];
  const cb = [0, ...layout.cols, 1];
  const [u0, u1, v0, v1] = lead === RHYTHM
    ? [0, 1, rb[3], 1]
    : (() => { const [, r, c] = LEAD_GRID.find(([n]) => n === lead)!; return [cb[c], cb[c + 1], rb[r], rb[r + 1]]; })();
  return [[u0, v0], [u1, v0], [u1, v1], [u0, v1]].map((p) => apply(toPhoto, p as Pt));
}

const clamp = (x: number, a: number, b: number) => Math.min(b, Math.max(a, x));
const MIN_GAP = 0.06;

type Drag = { kind: "corner"; i: number } | { kind: "row"; i: number } | { kind: "col"; i: number };

export function LeadsDialog({ study, mode: initialMode, initialLeads = [], onClose, onReanalyzed, onConfirmLeads }: {
  study: any;
  mode: "marcar" | "ajustar";
  initialLeads?: string[];
  onClose: () => void;
  /** El estudio con el análisis nuevo. */
  onReanalyzed: (study: any) => void;
  /** Sólo en «marcar». */
  onConfirmLeads?: (leads: string[]) => void;
}) {
  const [mode, setMode] = useState(initialMode);
  const [size, setSize] = useState<{ w: number; h: number } | null>(null);
  const [layout, setLayout] = useState<LeadLayout | null>(null);
  const [leads, setLeads] = useState<string[]>(initialLeads);
  const [drag, setDrag] = useState<Drag | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const svgRef = useRef<SVGSVGElement>(null);
  const cameFromMark = useRef(initialMode === "marcar");

  const detected: LeadLayout | null = study.prediction?.layout ?? null;
  const original = () => (detected ?? (size ? defaultLayout(size.w, size.h) : null));
  // La IA leyó la hoja pero no es 3x4 + ritmo (p. ej. 6x2): los recuadros de un 3x4
  // no coincidirían con la foto, así que las derivaciones se marcan con los botones.
  const otherFormat = !!study.prediction && !detected;

  useEffect(() => { if (size && !layout) setLayout(original()); /* eslint-disable-next-line react-hooks/exhaustive-deps */ }, [size]);

  useEffect(() => {
    const onKey = (e: globalThis.KeyboardEvent) => { if (e.key === "Escape" && !busy) onClose(); };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose, busy]);

  const maps = useMemo(() => {
    if (!layout) return null;
    try { return gridMaps(layout.quad); } catch { return null; }
  }, [layout]);

  function toImage(e: PointerEvent): Pt {
    const r = svgRef.current!.getBoundingClientRect();
    return [(e.clientX - r.left) * size!.w / r.width, (e.clientY - r.top) * size!.h / r.height];
  }

  function moveTo(d: Drag, p: Pt) {
    if (!layout || !maps) return;
    if (d.kind === "corner") {
      const quad = layout.quad.map((q, i) => (i === d.i ? [clamp(p[0], 0, size!.w), clamp(p[1], 0, size!.h)] : q)) as Pt[];
      setLayout({ ...layout, quad });
      return;
    }
    const [u, v] = apply(maps.toGrid, p);
    const key = d.kind === "row" ? "rows" : "cols";
    const list = [...layout[key]];
    const lo = (d.i === 0 ? 0 : list[d.i - 1]) + MIN_GAP;
    const hi = (d.i === 2 ? 1 : list[d.i + 1]) - MIN_GAP;
    list[d.i] = clamp(d.kind === "row" ? v : u, lo, hi);
    setLayout({ ...layout, [key]: list });
  }

  // Teclado: las flechas mueven la esquina o la línea enfocada.
  function nudge(d: Drag, e: KeyboardEvent) {
    const step = e.shiftKey ? 0.02 : 0.005;
    const dx = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
    const dy = e.key === "ArrowDown" ? 1 : e.key === "ArrowUp" ? -1 : 0;
    if (!dx && !dy || !layout || !size) return;
    e.preventDefault();
    if (d.kind === "corner") {
      const [x, y] = layout.quad[d.i];
      moveTo(d, [x + dx * step * size.w, y + dy * step * size.h]);
    } else {
      const key = d.kind === "row" ? "rows" : "cols";
      const delta = (d.kind === "row" ? dy : dx) * step;
      const list = [...layout[key]];
      const lo = (d.i === 0 ? 0 : list[d.i - 1]) + MIN_GAP;
      const hi = (d.i === 2 ? 1 : list[d.i + 1]) - MIN_GAP;
      list[d.i] = clamp(list[d.i] + delta, lo, hi);
      setLayout({ ...layout, [key]: list });
    }
  }

  function toggle(lead: string) {
    setLeads((l) => (l.includes(lead) ? l.filter((x) => x !== lead) : [...l, lead]));
  }

  async function reanalyze() {
    if (!layout) return;
    setBusy(true); setError("");
    try {
      const round = (x: number) => Math.round(x * 10) / 10;
      const updated = await api.reanalyzeStudy(study.id, {
        quad: layout.quad.map(([x, y]) => [round(x), round(y)]) as Pt[],
        rows: layout.rows.map((r) => Math.round(r * 10000) / 10000),
        cols: layout.cols.map((c) => Math.round(c * 10000) / 10000),
      });
      onReanalyzed(updated);
      if (cameFromMark.current) { setMode("marcar"); setLayout(updated.prediction?.layout ?? layout); }
      else onClose();
    } catch (e: any) {
      setError(e.message ?? "La IA no pudo analizar con esa distribución.");
    } finally { setBusy(false); }
  }

  const s = size ? Math.max(size.w, size.h) : 1000;
  const stroke = s / 450;
  const labelSize = s / 55;
  const lineFor = (a: Pt, b: Pt) => (maps ? [apply(maps.toPhoto, a), apply(maps.toPhoto, b)] : null);

  return (
    <div className="modal-backdrop" onClick={() => { if (!busy) onClose(); }}>
      <div className="card modal leads-dialog" role="dialog" aria-modal="true" aria-labelledby="leads-title"
        onClick={(e) => e.stopPropagation()}>
        <h3 id="leads-title" style={{ marginTop: 0 }}>
          {mode === "marcar" ? "¿En qué derivación viste el hallazgo?" : "Acomodar las 12 derivaciones"}
        </h3>
        <p className="muted small" style={{ marginTop: -4 }}>
          {mode === "marcar"
            ? "Toca los recuadros donde se ve. Queda registrado con el estudio y sirve de ejemplo para reentrenar el modelo."
            : "Arrastra las cuatro esquinas al borde de la cuadrícula y las líneas a donde termina cada fila y columna. Después la IA vuelve a analizar la misma foto con esta distribución."}
        </p>

        <div className="leads-stage">
          <img src={study.image_url} alt="Electrocardiograma" draggable={false}
            onLoad={(e) => setSize({ w: e.currentTarget.naturalWidth, h: e.currentTarget.naturalHeight })} />
          {size && layout && maps && !otherFormat && (
            <svg ref={svgRef} viewBox={`0 0 ${size.w} ${size.h}`} preserveAspectRatio="none"
              className={`leads-overlay${drag ? " dragging" : ""}`}
              onPointerMove={(e) => { if (drag) moveTo(drag, toImage(e)); }}
              onPointerUp={() => setDrag(null)} onPointerLeave={() => setDrag(null)}>
              {[...LEAD_GRID.map(([n]) => n), RHYTHM].map((lead) => {
                const poly = leadPolygon(layout, lead);
                const [cx, cy] = [poly.reduce((a, p) => a + p[0], 0) / 4, poly.reduce((a, p) => a + p[1], 0) / 4];
                const selected = leads.includes(lead);
                const clickable = mode === "marcar";
                return (
                  <g key={lead} className={`lead-cell${selected ? " selected" : ""}${clickable ? " clickable" : ""}`}
                    {...(clickable ? {
                      role: "button", tabIndex: 0, "aria-pressed": selected, "aria-label": `Derivación ${lead}`,
                      onClick: () => toggle(lead),
                      onKeyDown: (e: KeyboardEvent) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(lead); } },
                    } : {})}>
                    <polygon points={poly.map((p) => p.join(",")).join(" ")} strokeWidth={stroke} />
                    <text x={poly[0][0] + labelSize * 0.4} y={poly[0][1] + labelSize * 1.1} fontSize={labelSize}>{lead}</text>
                    {selected && <text x={cx} y={cy} fontSize={labelSize * 1.6} textAnchor="middle" dominantBaseline="middle">✓</text>}
                  </g>
                );
              })}

              {mode === "ajustar" && (
                <>
                  {layout.rows.map((v, i) => {
                    const seg = lineFor([0, v], [1, v])!;
                    const d: Drag = { kind: "row", i };
                    return (
                      <g key={`r${i}`} className="layout-line" role="slider" tabIndex={0}
                        aria-label={`Límite inferior de la fila ${i + 1}`} aria-valuenow={Math.round(v * 100)}
                        aria-valuemin={0} aria-valuemax={100} onKeyDown={(e) => nudge(d, e)}
                        onPointerDown={(e) => { (e.target as Element).setPointerCapture?.(e.pointerId); setDrag(d); }}>
                        <line x1={seg[0][0]} y1={seg[0][1]} x2={seg[1][0]} y2={seg[1][1]} className="hit" strokeWidth={stroke * 8} />
                        <line x1={seg[0][0]} y1={seg[0][1]} x2={seg[1][0]} y2={seg[1][1]} className="visible" strokeWidth={stroke * 1.6} />
                      </g>
                    );
                  })}
                  {layout.cols.map((u, i) => {
                    // Las columnas separan sólo las tres filas de 12 derivaciones, no la tira de ritmo.
                    const seg = lineFor([u, 0], [u, layout.rows[2]])!;
                    const d: Drag = { kind: "col", i };
                    return (
                      <g key={`c${i}`} className="layout-line" role="slider" tabIndex={0}
                        aria-label={`Límite derecho de la columna ${i + 1}`} aria-valuenow={Math.round(u * 100)}
                        aria-valuemin={0} aria-valuemax={100} onKeyDown={(e) => nudge(d, e)}
                        onPointerDown={(e) => { (e.target as Element).setPointerCapture?.(e.pointerId); setDrag(d); }}>
                        <line x1={seg[0][0]} y1={seg[0][1]} x2={seg[1][0]} y2={seg[1][1]} className="hit" strokeWidth={stroke * 8} />
                        <line x1={seg[0][0]} y1={seg[0][1]} x2={seg[1][0]} y2={seg[1][1]} className="visible" strokeWidth={stroke * 1.6} />
                      </g>
                    );
                  })}
                  {layout.quad.map(([x, y], i) => {
                    const d: Drag = { kind: "corner", i };
                    const names = ["superior izquierda", "superior derecha", "inferior derecha", "inferior izquierda"];
                    return (
                      <circle key={`q${i}`} cx={x} cy={y} r={s / 90} className="layout-corner" tabIndex={0}
                        role="slider" aria-label={`Esquina ${names[i]} de la cuadrícula`} aria-valuenow={Math.round(x)}
                        onKeyDown={(e) => nudge(d, e)}
                        onPointerDown={(e) => { (e.target as Element).setPointerCapture?.(e.pointerId); setDrag(d); }} />
                    );
                  })}
                </>
              )}
            </svg>
          )}
        </div>

        {mode === "marcar" && (
          <div className="lead-chips" aria-label="Derivaciones">
            {[...LEAD_GRID.map(([n]) => n), RHYTHM].map((lead) => (
              <button key={lead} type="button" className={`chip-toggle${leads.includes(lead) ? " on" : ""}`}
                aria-pressed={leads.includes(lead)} onClick={() => toggle(lead)}>{lead}</button>
            ))}
          </div>
        )}

        {error && <div className="alert alert-error" style={{ marginTop: 10 }}>{error}</div>}

        <div style={{ display: "flex", justifyContent: "space-between", gap: 8, marginTop: 16, flexWrap: "wrap" }}>
          {mode === "marcar" ? (
            otherFormat ? <span className="muted small">Esta hoja no es 3x4: marca las derivaciones con los botones.</span> : (
              <button type="button" className="link-btn" onClick={() => setMode("ajustar")}>
                ¿Los recuadros no coinciden con las derivaciones? Acomodarlos a mano
              </button>
            )
          ) : (
            <button type="button" className="btn btn-ghost" disabled={busy} onClick={() => setLayout(original())}>
              Restablecer lo que detectó la IA
            </button>
          )}
          <div style={{ display: "flex", gap: 8 }}>
            <button type="button" className="btn btn-ghost" disabled={busy}
              onClick={() => (mode === "ajustar" && cameFromMark.current ? setMode("marcar") : onClose())}>
              {mode === "ajustar" && cameFromMark.current ? "Volver" : "Cancelar"}
            </button>
            {mode === "marcar" ? (
              <button type="button" className="btn btn-amber" disabled={leads.length === 0}
                onClick={() => onConfirmLeads?.(leads)}>
                Corregir con {leads.length === 0 ? "…" : leads.join(", ")}
              </button>
            ) : (
              <button type="button" className="btn btn-primary" disabled={busy || !layout} onClick={reanalyze}>
                {busy ? "Analizando…" : "Volver a analizar con esta distribución"}
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
