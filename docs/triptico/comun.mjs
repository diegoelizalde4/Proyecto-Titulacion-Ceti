// Piezas compartidas de los trípticos: medidas, colores, papel de ECG a escala real y armado de cada cara.
// Hoja carta horizontal con pliegue tipo carta. El panel que dobla hacia adentro es 1.7 mm más angosto
// para que cierre sin abombarse.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));

export const W = 279.4, H = 215.9, P = 93.7, F = 92.0;
export const EXTERIOR = [F, P, P];   // solapa · contraportada · portada
export const INTERIOR = [P, P, F];   // al voltear por el borde corto, la solapa queda atrás del panel derecho

export const C = {
  navy: "#14233A", ink: "#22324A", muted: "#56657C", line: "#D3DDEA", bg: "#F3F6FB", white: "#FFFFFF",
  red: "#E5484D", redText: "#C8323A", redSoft: "#FDECEC",
  blue: "#2F6BED", blueText: "#2257CC", blueSoft: "#EAF1FE",
  green: "#16A34A", greenText: "#15803D", greenSoft: "#E7F7EE",
  amber: "#B45309", amberSoft: "#FFF3DC", gray: "#6A7A93",
};

// Una sola fuente para los nombres: la misma grafía que la lona.
export const INTEGRANTES = ["Diego Alejandro Elizalde Ortiz", "Diego Baca Bravo", "Roman Armando Cruz Melendrez"];
export const ASESORES = ["Aldo Maciel Ruiz Arevalo", "Jorge Luis Baca Bravo", "Dayri Alejandra Cruz Melendrez",
                         "Blanca Ruth Sandoval Alvarez"];

export const LOGO_CETI = pathToFileURL(path.join(HERE, "../lona/ceti-logo.png")).href;
export const MASCOTA = fs.readFileSync(path.join(HERE, "../../web/frontend/public/brand/mascota-cardi.svg"), "utf8")
  .replace(/<title>.*?<\/title>/s, "");

const HEART = "M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z";
const HEART_LINE = "M86 242H176L204 188L240 322L282 132L314 242H426";

export const mix = (a, b, t) => "#" + [1, 3, 5].map((i) => {
  const x = parseInt(a.slice(i, i + 2), 16), y = parseInt(b.slice(i, i + 2), 16);
  return Math.round(x + (y - x) * t).toString(16).padStart(2, "0");
}).join("");

export const corazon = (mm, fill, linea) =>
  `<svg viewBox="0 0 512 512" style="width:${mm}mm;height:${mm}mm;display:block"><path fill="${fill}" d="${HEART}"/>` +
  `<path fill="none" stroke="${linea}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round" d="${HEART_LINE}"/></svg>`;

export const corazonSimple = (x, y, s, fill, stroke) =>
  `<path transform="translate(${x} ${y}) scale(${s / 512})" d="${HEART}" fill="${fill}" stroke="${stroke}" stroke-width="${0.35 * 512 / s}"/>`;

// ── Papel y trazo a escala real: 1 unidad = 1 mm, 25 mm/s y 10 mm/mV ─────────────────────────────
const g = (t, c, s, a) => a * Math.exp(-((t - c) ** 2) / (2 * s * s));
export const latido = (t) => g(t, -0.17, 0.026, 0.16) - g(t, -0.032, 0.009, 0.13) + g(t, 0, 0.0105, 1.25) -
  g(t, 0.03, 0.011, 0.32) + g(t, 0.27, 0.05, 0.34);

export function trazo(x0, x1, base, { rr = 0.8, gain = 10, paso = 0.08 } = {}) {
  const pts = [];
  for (let x = x0; x <= x1; x += paso) {
    const t = (x - x0) / 25;
    const u = ((t % rr) + rr) % rr - rr / 2;
    pts.push(`${x.toFixed(2)} ${(base - gain * latido(u)).toFixed(2)}`);
  }
  return "L" + pts.join("L");
}

export function papel(w, h, thin, thick) {
  let a = "", b = "";
  for (let x = 0; x <= w + 0.01; x++) (x % 5 ? (a += `M${x} 0V${h}`) : (b += `M${x} 0V${h}`));
  for (let y = 0; y <= h + 0.01; y++) (y % 5 ? (a += `M0 ${y}H${w}`) : (b += `M0 ${y}H${w}`));
  return `<path d="${a}" stroke="${thin}" stroke-width="0.09" fill="none"/><path d="${b}" stroke="${thick}" stroke-width="0.2" fill="none"/>`;
}

const svgMm = (w, h, cuerpo, extra = "") =>
  `<svg viewBox="0 0 ${w} ${h}" style="position:absolute;left:0;top:0;width:${w}mm;height:${h}mm;${extra}">${cuerpo}</svg>`;

function franja({ h, base, b }) {
  // La franja cruza los tres paneles; x = 0 es el borde de corte (o el rebase, en imprenta).
  const w = W + 2 * b, y0 = base + b, inicio = b + 12;
  const d = `M0 ${y0}H${inicio}v-10h5v10h2${trazo(inicio + 7, w, y0)}`;
  return svgMm(w, h + b,
    `<rect width="${w}" height="${h + b}" fill="#FFFBFB"/>` + papel(w, h + b, "#F7D3D5", "#EEA6A9") +
    `<path d="${d}" fill="none" stroke="${C.navy}" stroke-width="0.34" stroke-linejoin="round"/>` +
    `<text x="${inicio - 5.5}" y="${y0 - 11.2}" font-family="Inter" font-weight="700" font-size="2.3" fill="${C.navy}">II</text>` +
    `<text x="${inicio + 6.4}" y="${y0 - 8.6}" font-family="Inter" font-weight="600" font-size="1.9" fill="${C.navy}">1 mV</text>` +
    `<text x="${w - b - 10}" y="${h + b - 1.1}" text-anchor="end" font-family="Inter" font-weight="600" font-size="2" fill="${C.navy}">25 mm/s · 10 mm/mV · escala real</text>`,
    `left:${-b}mm;top:${-b}mm`);
}

// ── Una cara de la hoja ──────────────────────────────────────────────────────────────────────────
export function hoja({ anchos, paneles, modo, tira, marcas, rotulo }) {
  const b = modo === "imprenta" ? 3 : 0, s = modo === "imprenta" ? 9 : 0, m = b + s;
  let x = 0, fondos = "", cols = "";
  paneles.forEach((p, i) => {
    const w = anchos[i], izq = x - (i === 0 ? b : 0), ancho = w + (i === 0 ? b : 0) + (i === 2 ? b : 0), alto = H + 2 * b;
    const dec = p.decor ? p.decor({ w: ancho, h: alto, b }) : "";
    fondos += `<div class="bg" style="left:${izq}mm;top:${-b}mm;width:${ancho}mm;height:${alto}mm;background:${p.bg ?? C.white}">${dec}</div>`;
    const arriba = p.top ?? (tira ? tira.h + 6 : 11);
    cols += `<div class="panel ${p.cls ?? ""}" style="left:${x}mm;width:${w}mm"><div class="safe" data-p="${rotulo} ${i + 1}" style="top:${arriba}mm">${p.html}</div></div>`;
    x += w;
  });
  const f1 = anchos[0], f2 = anchos[0] + anchos[1];
  // Marcas de doblez dentro de la hoja sólo en la versión de oficina y en la cara interior.
  const dobleces = modo !== "imprenta" && marcas
    ? svgMm(W, H, [f1, f2].map((v) => `<path d="M${v} ${H - 7.5}V${H - 4.5}" stroke="#9AA8BC" stroke-width="0.22"/>`).join(""))
    : "";
  let corte = "";
  if (modo === "imprenta") {
    const pw = W + 2 * m, ph = H + 2 * m, l = 5, o = 3.6;
    const seg = (x1, y1, x2, y2, extra = "") => `<path d="M${x1} ${y1}L${x2} ${y2}" stroke="#000" stroke-width="0.12" ${extra}/>`;
    const [xa, xb, ya, yb] = [m, m + W, m, m + H];
    let c = "";
    for (const xx of [xa, xb]) c += seg(xx, ya - o, xx, ya - o - l) + seg(xx, yb + o, xx, yb + o + l);
    for (const yy of [ya, yb]) c += seg(xa - o, yy, xa - o - l, yy) + seg(xb + o, yy, xb + o + l, yy);
    for (const v of [f1, f2]) {
      const d = 'stroke-dasharray="0.8 0.8"';
      c += seg(m + v, ya - o, m + v, ya - o - l, d) + seg(m + v, yb + o, m + v, yb + o + l, d);
    }
    c += `<text x="${m + 8}" y="${ph - 2.6}" font-family="Inter" font-size="2.1" fill="#000">${rotulo} · corte 279.4 × 215.9 mm · rebase 3 mm · doblez punteado</text>`;
    corte = `<svg viewBox="0 0 ${pw} ${ph}" style="position:absolute;left:0;top:0;width:${pw}mm;height:${ph}mm">${c}</svg>`;
  }
  return `<section class="page" style="width:${W + 2 * m}mm;height:${H + 2 * m}mm">` +
    `<div class="trim" style="left:${m}mm;top:${m}mm;width:${W}mm;height:${H}mm">${fondos}` +
    `${tira ? franja({ h: tira.h, base: tira.base, b }) : ""}${cols}${dobleces}</div>${corte}</section>`;
}

// ── Portada común ────────────────────────────────────────────────────────────────────────────────
export const decorPortada = (ac) => ({ w, h, b }) => {
  const y = h - 62;
  return `<svg viewBox="0 0 ${w} ${h}" style="position:absolute;left:0;top:0;width:${w}mm;height:${h}mm">` +
    papel(w, h, mix(ac, "#FFFFFF", 0.1), mix(ac, "#FFFFFF", 0.2)) +
    `<path d="M0 ${y}${trazo(0, w, y)}" fill="none" stroke="#FFFFFF" stroke-width="0.55" stroke-linejoin="round"/></svg>`;
};

export const portada = ({ ac, titulo, sub, etiqueta, extra = "" }) => `
  <div class="cv-top"><div class="chip"><img src="${LOGO_CETI}" alt="CETI"></div>
    <div class="cv-inst">Centro de Enseñanza<br>Técnica Industrial<br><b>Plantel Colomos</b></div></div>
  <div class="cv-marca">${corazon(13, "#FFFFFF", ac)}<span>CardioDetect</span></div>
  <div class="cv-titulo">${titulo}</div>
  <div class="cv-sub">${sub}</div>
  <div class="grow"></div>
  ${extra}
  <div class="cv-tag"><span>${etiqueta}</span><span>Noviembre de 2026</span></div>`;

export const creditos = () => `
  <div class="cred">
    <div class="cred-g"><div class="ey">Equipo</div>${INTEGRANTES.map((n) => `<div>${n}</div>`).join("")}</div>
    <div class="cred-g"><div class="ey">Asesores</div>${ASESORES.map((n) => `<div>${n}</div>`).join("")}</div>
    <div class="cred-inst"><img src="${LOGO_CETI}" alt="CETI"><div>Ingeniería en Desarrollo de Software<br>Centro de Enseñanza Técnica Industrial, Plantel Colomos. Nueva Escocia 1885, Guadalajara, Jal.</div></div>
  </div>`;

export const css = (modo, ac, acTexto) => {
  const m = modo === "imprenta" ? 12 : 0;
  return `
  @page { size: ${W + 2 * m}mm ${H + 2 * m}mm; margin: 0; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { background: #fff; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  :root { --ac: ${ac}; --at: ${acTexto}; }
  body { font-family: Inter, "Segoe UI", Arial, sans-serif; color: ${C.ink}; font-size: 10pt; line-height: 1.42; }
  b, strong { font-weight: 700; color: ${C.navy}; }
  .page { position: relative; overflow: hidden; break-after: page; }
  .page:last-child { break-after: auto; }
  .trim { position: absolute; }
  .bg { position: absolute; overflow: hidden; }
  .panel { position: absolute; top: 0; height: ${H}mm; }
  .safe { position: absolute; left: 8.6mm; right: 8.6mm; bottom: 10mm; display: flex; flex-direction: column; }
  .grow { flex: 1 1 0; min-height: 0; }
  .ey { font: 700 7pt/1.2 Montserrat; letter-spacing: .75pt; text-transform: uppercase; color: var(--at); }
  .h1 { font: 800 15.5pt/1.14 Montserrat; color: ${C.navy}; margin: 1.3mm 0 2.6mm; letter-spacing: -.15pt; }
  .h2 { font: 700 10.8pt/1.2 Montserrat; color: ${C.navy}; margin: 0 0 1mm; }
  .p + .p { margin-top: 1.6mm; }
  .fuente { font-size: 6.6pt; line-height: 1.3; color: ${C.muted}; }
  .cv { color: #fff; }
  .cv b { color: #fff; }
  .cv-top { display: flex; align-items: center; gap: 3mm; }
  .chip { width: 21mm; height: 17mm; background: #fff; border-radius: 2mm; display: flex; align-items: center; justify-content: center; flex: none; }
  .chip img { width: 19.5mm; display: block; }
  .cv-inst { font-size: 7.6pt; line-height: 1.3; }
  .cv-marca { display: flex; align-items: center; gap: 2mm; margin-top: 21mm; font: 800 19pt/1 Montserrat; letter-spacing: -.3pt; }
  .cv-titulo { font: 800 23pt/1.1 Montserrat; margin-top: 5mm; letter-spacing: -.3pt; }
  .cv-sub { font-size: 10pt; line-height: 1.38; margin-top: 4mm; }
  .cv-tag { display: flex; justify-content: space-between; font: 700 7.4pt/1.2 Montserrat; letter-spacing: .3pt; padding-top: 2mm; border-top: .3mm solid rgba(255,255,255,.65); }
  .cred { font-size: 8.2pt; line-height: 1.36; }
  .cred .ey { margin-bottom: .7mm; }
  .cred-g { margin-top: 2mm; }
  .cred-inst { display: flex; gap: 2.5mm; align-items: center; margin-top: 2.6mm; padding-top: 2.2mm; border-top: .25mm solid ${C.line}; font-size: 7pt; line-height: 1.32; color: ${C.muted}; }
  .cred-inst img { width: 15mm; flex: none; }
  `;
};

export const documento = (titulo, estilos, hojas) =>
  `<!doctype html><html lang="es"><head><meta charset="utf-8"><title>${titulo}</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,600;0,700;1,400&family=Montserrat:wght@700;800&display=block" rel="stylesheet">
  <style>${estilos}</style></head><body>${hojas.join("")}</body></html>`;
