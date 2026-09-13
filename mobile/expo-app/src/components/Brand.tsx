// Logo y mascota de CardioDetect. Fuente: shared/brand/.
import Svg, { Path, SvgXml } from "react-native-svg";

const HEART = "M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z";
const LINE = "M86 242H176L204 188L240 322L282 132L314 242H426";

export function LogoMark({ size = 40 }: { size?: number }) {
  return (
    <Svg viewBox="0 0 512 512" width={size} height={size} accessibilityLabel="CardioDetect">
      <Path fill="#E5484D" d={HEART} />
      <Path fill="none" stroke="#FFFFFF" strokeWidth={30} strokeLinecap="round" strokeLinejoin="round" d={LINE} />
    </Svg>
  );
}

const MASCOT = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 440">
<ellipse cx="200" cy="418" rx="110" ry="14" fill="#14233A" opacity="0.12"/>
<path d="M168 360V398" stroke="#B82F35" stroke-width="18" stroke-linecap="round"/>
<path d="M232 360V398" stroke="#B82F35" stroke-width="18" stroke-linecap="round"/>
<ellipse cx="160" cy="402" rx="22" ry="11" fill="#14233A"/><ellipse cx="240" cy="402" rx="22" ry="11" fill="#14233A"/>
<path d="M86 214C58 226 44 250 46 276" stroke="#D93A40" stroke-width="18" stroke-linecap="round" fill="none"/>
<circle cx="46" cy="282" r="14" fill="#F2656A"/>
<path d="M318 196C346 176 356 146 350 118" stroke="#D93A40" stroke-width="18" stroke-linecap="round" fill="none"/>
<circle cx="350" cy="110" r="14" fill="#F2656A"/>
<path fill="#E5484D" d="M200 384C200 384 64 302 64 196C64 144 104 104 154 104C178 104 196 116 200 134C204 116 222 104 246 104C296 104 336 144 336 196C336 302 200 384 200 384Z"/>
<path d="M110 170C112 146 128 128 150 124" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" fill="none" opacity="0.45"/>
<path d="M132 146C130 196 150 232 200 236C250 232 270 196 268 146" stroke="#14233A" stroke-width="7" fill="none" stroke-linecap="round"/>
<circle cx="132" cy="142" r="7" fill="#14233A"/><circle cx="268" cy="142" r="7" fill="#14233A"/>
<path d="M200 236V262" stroke="#14233A" stroke-width="7" stroke-linecap="round"/>
<circle cx="200" cy="276" r="16" fill="#9AA8BC" stroke="#14233A" stroke-width="6"/><circle cx="200" cy="276" r="6" fill="#E4EAF2"/>
<ellipse cx="164" cy="186" rx="17" ry="21" fill="#FFFFFF"/><ellipse cx="236" cy="186" rx="17" ry="21" fill="#FFFFFF"/>
<circle cx="168" cy="190" r="10" fill="#14233A"/><circle cx="240" cy="190" r="10" fill="#14233A"/>
<circle cx="172" cy="185" r="3.5" fill="#FFFFFF"/><circle cx="244" cy="185" r="3.5" fill="#FFFFFF"/>
<ellipse cx="136" cy="220" rx="13" ry="8" fill="#FFB3B6" opacity="0.8"/><ellipse cx="264" cy="220" rx="13" ry="8" fill="#FFB3B6" opacity="0.8"/>
<path d="M180 214C188 226 212 226 220 214" stroke="#14233A" stroke-width="6" stroke-linecap="round" fill="none"/>
<rect x="140" y="300" width="120" height="40" rx="12" fill="#FFFFFF"/>
<path d="M150 322H176L184 308L194 336L206 302L214 322H250" stroke="#2F6BED" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
</svg>`;

/** Cardi, la mascota. */
export function Mascot({ size = 120 }: { size?: number }) {
  return <SvgXml xml={MASCOT} width={size} height={size * 1.1} accessibilityLabel="Cardi, la mascota de CardioDetect" />;
}
