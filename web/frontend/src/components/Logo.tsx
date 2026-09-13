// Logo de CardioDetect: corazón con el trazo de un ECG. Fuente: shared/brand/.
const HEART = "M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z";
const LINE = "M86 242H176L204 188L240 322L282 132L314 242H426";

export function LogoMark({ size = 32 }: { size?: number }) {
  return (
    <svg viewBox="0 0 512 512" width={size} height={size} role="img" aria-label="CardioDetect">
      <path fill="#E5484D" d={HEART} />
      <path fill="none" stroke="#FFFFFF" strokeWidth={30} strokeLinecap="round" strokeLinejoin="round" d={LINE} />
    </svg>
  );
}

export function Logo({ size = 28, light = false }: { size?: number; light?: boolean }) {
  return (
    <span style={{ display: "inline-flex", alignItems: "center", gap: 10 }}>
      <LogoMark size={size} />
      <span style={{ fontWeight: 800, fontSize: size * 0.68, color: light ? "#fff" : "var(--navy)" }}>
        Cardio<span style={{ color: "var(--red)" }}>Detect</span>
      </span>
    </span>
  );
}

/** Cardi, la mascota. */
export function Mascot({ size = 180 }: { size?: number }) {
  return <img src="/brand/mascota-cardi.svg" width={size} height={size * 1.1}
    alt="Cardi, la mascota de CardioDetect" />;
}
