interface Signal { t: number[]; v: number[]; }

// Mini-gráfica SVG de una señal 1D (mV vs s). Dibuja línea base en 0 y, opcional,
// una banda que resalta la ventana anómala.
export function SignalChart({ signal, color = "#2F6BED", label, highlight }:
  { signal: Signal; color?: string; label?: string; highlight?: [number, number] }) {
  const W = 320, H = 90, pad = 6;
  const { t, v } = signal;
  if (!t?.length) return null;

  const tMin = t[0], tMax = t[t.length - 1];
  const vMin = Math.min(...v), vMax = Math.max(...v);
  const vRange = vMax - vMin || 1;
  const x = (ti: number) => pad + ((ti - tMin) / (tMax - tMin || 1)) * (W - 2 * pad);
  const y = (vi: number) => pad + (1 - (vi - vMin) / vRange) * (H - 2 * pad);
  const path = t.map((ti, i) => `${i === 0 ? "M" : "L"}${x(ti).toFixed(1)},${y(v[i]).toFixed(1)}`).join(" ");
  const yZero = y(Math.max(vMin, Math.min(vMax, 0)));

  return (
    <div>
      {label && <div style={{ fontSize: 12, fontWeight: 700, color: "var(--navy)", marginBottom: 2 }}>{label}</div>}
      <svg viewBox={`0 0 ${W} ${H}`} width="100%" height="90"
        style={{ background: "#FBFCFE", borderRadius: 8, border: "1px solid #EAEFF7" }}>
        {highlight && (
          <rect x={x(highlight[0])} y={pad} width={Math.max(2, x(highlight[1]) - x(highlight[0]))}
            height={H - 2 * pad} fill="#FDECEC" />
        )}
        <line x1={pad} x2={W - pad} y1={yZero} y2={yZero} stroke="#D7DFEC" strokeWidth={1} strokeDasharray="3 3" />
        <path d={path} fill="none" stroke={color} strokeWidth={1.4} strokeLinejoin="round" />
      </svg>
    </div>
  );
}
