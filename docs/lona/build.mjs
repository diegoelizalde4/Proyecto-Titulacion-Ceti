// Genera la lona de CardioDetect (120 × 90 cm) a partir de contenido.mjs:
//   lona.html                      página a escala (1 px = 1 pt, 72 ppi): 3402 × 2551 px
//   Lona-CardioDetect.png          imagen para imprimir, 6804 × 5102 px (144 ppi a 120 cm)
//   Lona-CardioDetect-vista.png    vista previa ligera
//   Lona-CardioDetect.pdf          PDF de 120 × 90 cm con texto vectorial
//   figma-plugin/                  código que arma la lona en Figma con capas editables
// Uso (desde la raíz del repo):  node docs/lona/build.mjs        versión 1 (contenido.mjs)
//                                node docs/lona/build.mjs v2     versión 2 (contenido-v2.mjs),
//                                con los mismos nombres terminados en -v2.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath, pathToFileURL } from "node:url";

const V2 = process.argv.includes("v2");
const SUF = V2 ? "-v2" : "";
const { C, HEADER, CARDS } = await import(V2 ? "./contenido-v2.mjs" : "./contenido.mjs");

const HERE = path.dirname(fileURLToPath(import.meta.url));
// Playwright ya está instalado para las pruebas e2e del frontend; se toma de ahí.
const { chromium } = createRequire(path.join(HERE, "../../web/frontend/package.json"))("playwright");

// Geometría. 120 cm = 3401.6 pt y 90 cm = 2551.2 pt.
const W = 3402, H = 2551, M = 64, GAP = 40, COLGAP = 41, HEADER_H = 500;
const COLW = (W - 2 * M - 2 * COLGAP) / 3;                 // 1064
const BODY_Y = HEADER_H + GAP, BODY_H = H - M - BODY_Y;    // 540, 1947
const TILE = { x: M, y: 56, s: 330 };

// Espaciados compartidos por el HTML y por Figma.
const L = {
  border: 2, radius: 20, padX: 40, padT: 30, padB: 34, cardGap: 22, hdGap: 12, bodyGap: 20,
  liGap: 16, listGap: 14, rowGap: 16, tilePadX: 20, tilePadY: 16, tileGap: 6, chipGap: 12,
  chipPadX: 18, chipPadY: 8, figrowGap: 40, figcolGap: 14, refsGap: 10, figGap: 14,
  // Versión 2: resultados en palabras de todos, tabla de objetivos y logos.
  storyGap: 16, storyPad: 12, storyInner: 16, storyText: 4, objGap: 8, objPadX: 12, objPadY: 7,
  objRowGap: 6, logoSize: 50, logoGap: 8, logoRowGap: 12, picSize: 112,
};

// Estilos de texto. font es una clave de FONTS.
const TS = {
  body:     { font: "inter", size: 28, lh: 1.4, color: C.text },
  h2:       { font: "montXBold", size: 38, lh: 1.1, ls: 1.5, color: C.navy },
  sub:      { font: "montBold", size: 23, lh: 1.2, ls: 1.4, color: C.red, upper: true },
  li:       { font: "inter", size: 27, lh: 1.36, color: C.text },
  badge:    { font: "montXBold", size: 21, lh: 1, color: C.white },
  tileV:    { font: "montXBold", size: 50, lh: 1.05 },
  tileL:    { font: "inter", size: 21, lh: 1.3, color: C.text2 },
  chipL:    { font: "montBold", size: 22, lh: 1.2, color: C.navy },
  chip:     { font: "interBold", size: 22, lh: 1.2 },
  figTitle: { font: "montBold", size: 24, lh: 1.2, color: C.navy },
  caption:  { font: "inter", size: 21, lh: 1.32, color: C.text2 },
  refs:     { font: "inter", size: 20, lh: 1.32, color: C.text },
  title:    { font: "montXBold", size: 60, lh: 1.14, color: C.white, accent: "#FF7377" },
  authors:  { font: "interSemi", size: 29, lh: 1.32, color: "#DCE5F2", pre: true },
  tileVs:   { font: "montXBold", size: 40, lh: 1.05 },
  storyV:   { font: "montXBold", size: 40, lh: 1.05 },
  storyT:   { font: "interBold", size: 23, lh: 1.22, color: C.navy },
  storyN:   { font: "inter", size: 19, lh: 1.28, color: C.text2 },
  refsS:    { font: "inter", size: 17, lh: 1.28, color: C.text },
  thead:    { font: "montBold", size: 18, lh: 1.2, ls: 1, color: C.text2, upper: true },
  tobj:     { font: "interSemi", size: 22, lh: 1.28, color: C.navy },
  tres:     { font: "inter", size: 22, lh: 1.28, color: C.text },
  logoL:    { font: "inter", size: 19, lh: 1.2, color: C.text2 },
  centro:   { font: "inter", size: 26, lh: 1.3, color: "#A9B8CE" },
  word:     { font: "montXBold", size: 44, lh: 1.1, color: C.navy, accent: C.red },
};
const FONTS = {
  inter: ["Inter", 400, "normal"], interItal: ["Inter", 400, "italic"],
  interSemi: ["Inter", 600, "normal"], interBold: ["Inter", 700, "normal"],
  interBoldItal: ["Inter", 700, "italic"], montBold: ["Montserrat", 700, "normal"],
  montXBold: ["Montserrat", 800, "normal"],
};
const SOFT = { blue: [C.blueSoft, C.blue], red: [C.redSoft, C.red], green: [C.greenSoft, C.green],
               navy: [C.navySoft, C.navy], amber: [C.amberSoft, C.amber] };
const CHIP = { green: [C.greenSoft, C.greenDark], amber: [C.amberSoft, C.amber], red: [C.redSoft, C.red] };
// Estado de cada objetivo en la tabla de la versión 2: color del chip y texto.
const ESTADO = { ok: ["green", "Cumplido"], parcial: ["amber", "Parcial"], no: ["red", "No cumplido"] };
const svgDoc = (w, h, body) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${body}</svg>`;

// ---------------------------------------------------------------------------------------------
// Encabezado: papel milimétrico y trazo de ECG.
const mixHex = (a, b, t) => "#" + [1, 3, 5].map((i) => {
  const x = parseInt(a.slice(i, i + 2), 16), y = parseInt(b.slice(i, i + 2), 16);
  return Math.round(x + (y - x) * t).toString(16).padStart(2, "0");
}).join("");

function gridSvg() {
  let minor = "", major = "";
  for (let x = 0; x <= W; x += 16) (x % 80 ? (minor += `M${x} 0V${HEADER_H}`) : (major += `M${x} 0V${HEADER_H}`));
  for (let y = 0; y <= HEADER_H; y += 16) (y % 80 ? (minor += `M0 ${y}H${W}`) : (major += `M0 ${y}H${W}`));
  return `<path d="${minor}" stroke="${mixHex(C.navy, "#FFFFFF", 0.05)}" stroke-width="1.5" fill="none"/>` +
         `<path d="${major}" stroke="${mixHex(C.navy, "#FFFFFF", 0.11)}" stroke-width="2.5" fill="none"/>`;
}

const ECG = { base: 448, amp: 54, beat: 360, shift: 120 };
function ecgSvg() {
  const { base, amp, beat } = ECG;
  const g = (t, c, w, a) => a * Math.exp(-((t - c) ** 2) / (2 * w * w));
  const wave = (t) => g(t, 0.18, 0.025, 0.12) - g(t, 0.285, 0.008, 0.14) + g(t, 0.31, 0.009, 1.0) -
                      g(t, 0.335, 0.009, 0.3) + g(t, 0.56, 0.045, 0.26);
  const pts = [];
  for (let x = 0; x <= W; x += 3) pts.push(`${x} ${(base - amp * wave(((x + 120) % beat) / beat)).toFixed(1)}`);
  const d = "M" + pts.join(" L");
  return `<path d="${d}" stroke="${mixHex(C.navy, C.red, 0.35)}" stroke-width="16" fill="none" stroke-linejoin="round" stroke-linecap="round"/>` +
         `<path d="${d}" stroke="#FF5A5F" stroke-width="5" fill="none" stroke-linejoin="round" stroke-linecap="round"/>`;
}

const HEART_SVG = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="190" height="190">` +
  `<path fill="${C.red}" d="M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z"/>` +
  `<path fill="none" stroke="#FFFFFF" stroke-width="30" stroke-linecap="round" stroke-linejoin="round" d="M86 242H176L204 188L240 322L282 132L314 242H426"/></svg>`;

// ---------------------------------------------------------------------------------------------
// HTML
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
function runs(s) {
  const out = [], re = /\*\*(.+?)\*\*|\*(.+?)\*|\^\^(.+?)\^\^/g;
  let last = 0, m;
  while ((m = re.exec(s))) {
    if (m.index > last) out.push({ text: s.slice(last, m.index) });
    if (m[1] !== undefined) out.push({ text: m[1], b: true });
    else if (m[2] !== undefined) out.push({ text: m[2], i: true });
    else out.push({ text: m[3], red: true });
    last = re.lastIndex;
  }
  if (last < s.length) out.push({ text: s.slice(last) });
  return out;
}
const rich = (s) => runs(s).map((r) => r.b ? `<b>${esc(r.text)}</b>` : r.i ? `<i>${esc(r.text)}</i>` :
  r.red ? `<span class="acc">${esc(r.text)}</span>` : esc(r.text)).join("");
function css(st, extra = "") {
  const [fam, w, sty] = FONTS[st.font];
  return `font-family:'${fam}';font-weight:${w};font-style:${sty};font-size:${st.size}px;` +
    `line-height:${st.lh};${st.color ? `color:${st.color};` : ""}${st.ls ? `letter-spacing:${st.ls}px;` : ""}` +
    `${st.upper ? "text-transform:uppercase;" : ""}${st.pre ? "white-space:pre-line;" : ""}${extra}`;
}

function figHtml(f) {
  const labs = f.labels.map((l) => {
    const st = { font: l.font, size: l.size, lh: 1.15, color: l.color };
    const jc = { left: "flex-start", center: "center", right: "flex-end" }[l.align];
    return `<div class="lab" style="left:${l.x}px;top:${l.y}px;width:${l.w}px;height:${l.h}px;justify-content:${jc};text-align:${l.align};${css(st)}">${esc(l.t)}</div>`;
  }).join("");
  return `<div class="fig" style="width:${f.w}px;height:${f.h}px"><svg width="${f.w}" height="${f.h}" viewBox="0 0 ${f.w} ${f.h}">${f.svg}</svg>${labs}</div>`;
}

function blockHtml(b) {
  switch (b.t) {
    case "p": return `<div style="${css(TS.body)}">${rich(b.text)}</div>`;
    case "sub": return `<div style="${css(TS.sub)}">${esc(b.text)}</div>`;
    case "list": case "hyp": {
      const items = b.t === "list" ? b.items.map((t, i) => [String(i + 1), t]) : b.items;
      return `<div class="list">` + items.map(([k, t]) =>
        `<div class="li"><span class="badge ${b.t}" style="${css(TS.badge)}">${k}</span>` +
        `<div style="${css(TS.li)}">${rich(t)}</div></div>`).join("") + `</div>`;
    }
    case "tiles": {
      let h = `<div class="tiles">`;
      for (let i = 0; i < b.items.length; i += b.cols) {
        h += `<div class="row">` + b.items.slice(i, i + b.cols).map((it) => {
          const [bg, fg] = SOFT[it.c];
          return `<div class="tile" style="background:${bg}"><div style="${css(b.small ? TS.tileVs : TS.tileV, `color:${fg}`)}">${esc(it.v)}</div>` +
                 `<div style="${css(TS.tileL)}">${esc(it.l)}</div></div>`;
        }).join("") + `</div>`;
      }
      return h + `</div>`;
    }
    case "chips": return `<div class="chips"><span style="${css(TS.chipL)}">${esc(b.label)}</span>` +
      b.items.map((c) => `<span class="chip" style="background:${CHIP[c.c][0]};${css(TS.chip, `color:${CHIP[c.c][1]}`)}">${esc(c.t)}</span>`).join("") + `</div>`;
    case "figure": return `<div class="figure">${figHtml(b.fig)}<div style="${css(TS.caption, "text-align:center")}">${rich(b.caption)}</div></div>`;
    case "figrow": return `<div class="figrow">` + b.figs.map((f) =>
      `<div class="figcol" style="width:${f.fig.w}px">${f.title ? `<div style="${css(TS.figTitle, "text-align:center")}">${esc(f.title)}</div>` : ""}${figHtml(f.fig)}` +
      `<div style="${css(TS.caption)}">${rich(f.caption)}</div></div>`).join("") + `</div>`;
    case "refs": return `<div class="refs">` + b.items.map((r) => `<div style="${css(b.small ? TS.refsS : TS.refs)}">${rich(r)}</div>`).join("") + `</div>`;
    case "stories": {
      let h = `<div class="tiles">`;
      for (let i = 0; i < b.items.length; i += 2) {
        h += `<div class="row">` + b.items.slice(i, i + 2).map((it) => {
          const [bg, fg] = SOFT[it.c];
          return `<div class="story" style="background:${bg}"><svg width="${L.picSize}" height="${L.picSize}" viewBox="0 0 150 150">${it.pic}</svg>` +
            `<div class="st"><div style="${css(TS.storyV, `color:${fg}`)}">${esc(it.v)}</div>` +
            `<div style="${css(TS.storyT)}">${esc(it.t)}</div><div style="${css(TS.storyN)}">${esc(it.n)}</div></div></div>`;
        }).join("") + `</div>`;
      }
      return h + `</div>`;
    }
    case "objtable": {
      const cols = `grid-template-columns:${b.widths.map((w) => w + "px").join(" ")}`;
      let h = `<div class="otab"><div class="orow" style="${cols};padding-top:0;padding-bottom:0">` +
        b.head.map((x) => `<div style="${css(TS.thead)}">${esc(x)}</div>`).join("") + `</div>`;
      b.rows.forEach((r, i) => {
        const [cc, label] = ESTADO[r[3]];
        h += `<div class="orow" style="${cols};${i % 2 ? "" : `background:${C.navySoft};`}">` +
          `<div><span class="badge list" style="${css(TS.badge)}">${esc(r[0])}</span></div>` +
          `<div style="${css(TS.tobj)}">${rich(r[1])}</div><div style="${css(TS.tres)}">${rich(r[2])}</div>` +
          `<div class="ost"><span class="chip" style="background:${CHIP[cc][0]};${css(TS.chip, `color:${CHIP[cc][1]}`)}">${label}</span></div></div>`;
      });
      return h + `</div>`;
    }
    case "logos": {
      let h = `<div class="logos">`;
      for (let i = 0; i < b.items.length; i += b.cols) {
        h += `<div class="row">` + b.items.slice(i, i + b.cols).map((it) =>
          `<div class="lcell"><img src="logos/${it.f}.svg" alt="" style="width:${L.logoSize}px;height:${L.logoSize}px">` +
          `<div style="${css(TS.logoL, "text-align:center")}">${esc(it.l)}</div></div>`).join("") + `</div>`;
      }
      return h + `</div>`;
    }
  }
  throw new Error("bloque desconocido " + b.t);
}

function html(cards, final) {
  const cardHtml = cards.map((c) => {
    const hd = c.title ? `<div class="hd"><div style="${css(TS.h2)}">${esc(c.title)}</div><i></i></div>` : "";
    const hh = final ? `height:${c.h}px;` : "";
    return `<section class="card" data-name="${esc(c.name)}" style="left:${c.x}px;top:${c.y}px;width:${c.w}px;${hh}">${hd}` +
           `<div class="body">${c.blocks.map(blockHtml).join("")}</div></section>`;
  }).join("\n");
  const titleBlock = `<div class="tb" style="left:${TILE.x + TILE.s + 64}px;top:${TILE.y}px;width:${W - 2 * (TILE.x + TILE.s + 64)}px;height:${TILE.s}px">` +
    `<div style="${css(TS.title)}">${rich(HEADER.titulo)}</div>` +
    `<div style="${css(TS.authors)}">${esc(HEADER.autores)}</div>` +
    `<div style="${css(TS.centro)}">${esc(HEADER.centro)}</div></div>`;
  return `<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Lona CardioDetect</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,600;0,700;1,400;1,700&family=Montserrat:wght@700;800&display=block" rel="stylesheet">
<style>
@page { size: 120cm 90cm; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: ${W}px; height: ${H}px; }
body { background: ${C.bg}; position: relative; overflow: hidden; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
b { font-weight: 700; } i { font-style: italic; }
header { position: absolute; left: 0; top: 0; width: ${W}px; height: ${HEADER_H}px; background: ${C.navy}; overflow: hidden; }
header > svg { position: absolute; left: 0; top: 0; }
.logo { position: absolute; top: ${TILE.y}px; width: ${TILE.s}px; height: ${TILE.s}px; background: #fff; border-radius: 26px;
        display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; }
.tb { position: absolute; display: flex; flex-direction: column; justify-content: center; gap: 16px; text-align: center; }
.tb .acc { color: ${TS.title.accent}; } .logo .acc { color: ${TS.word.accent}; }
.card { position: absolute; background: #fff; border: ${L.border}px solid ${C.border}; border-radius: ${L.radius}px;
        padding: ${L.padT}px ${L.padX}px ${L.padB}px; display: flex; flex-direction: column; gap: ${L.cardGap}px; }
.hd { display: flex; flex-direction: column; align-items: center; gap: ${L.hdGap}px; }
.hd i { display: block; width: 90px; height: 7px; border-radius: 4px; background: ${C.red}; }
.body { display: flex; flex-direction: column; gap: ${L.bodyGap}px; }
.final .body { flex: 1; justify-content: center; }
.list { display: flex; flex-direction: column; gap: ${L.listGap}px; }
.li { display: flex; gap: ${L.liGap}px; align-items: flex-start; }
.badge { flex: none; height: 38px; min-width: 38px; border-radius: 19px; display: flex; align-items: center; justify-content: center; }
.badge.list { background: ${C.navy}; } .badge.hyp { background: ${C.red}; width: 54px; }
.tiles { display: flex; flex-direction: column; gap: ${L.rowGap}px; }
.row { display: flex; gap: ${L.rowGap}px; }
.tile { flex: 1 1 0; border-radius: 14px; padding: ${L.tilePadY}px ${L.tilePadX}px; display: flex; flex-direction: column; gap: ${L.tileGap}px; }
.chips { display: flex; gap: ${L.chipGap}px; align-items: center; }
.chip { border-radius: 999px; padding: ${L.chipPadY}px ${L.chipPadX}px; }
.figure { display: flex; flex-direction: column; align-items: center; gap: ${L.figGap}px; }
.fig { position: relative; flex: none; }
.fig svg { position: absolute; left: 0; top: 0; }
.lab { position: absolute; display: flex; align-items: center; }
.figrow { display: flex; gap: ${L.figrowGap}px; justify-content: center; }
.figcol { display: flex; flex-direction: column; gap: ${L.figcolGap}px; }
.refs { display: flex; flex-direction: column; gap: ${L.refsGap}px; }
.story { flex: 1 1 0; border-radius: 16px; padding: ${L.storyPad}px; display: flex; gap: ${L.storyInner}px; align-items: center; }
.story svg { flex: none; }
.st { display: flex; flex-direction: column; gap: ${L.storyText}px; min-width: 0; }
.otab { display: flex; flex-direction: column; gap: ${L.objRowGap}px; }
.orow { display: grid; column-gap: ${L.objGap}px; align-items: center; padding: ${L.objPadY}px ${L.objPadX}px; border-radius: 12px; }
.ost { display: flex; justify-content: center; }
.logos { display: flex; flex-direction: column; gap: ${L.logoRowGap}px; }
.logos .row { gap: 0; }
.lcell { flex: 1 1 0; display: flex; flex-direction: column; align-items: center; gap: ${L.logoGap}px; }
.lcell img { object-fit: contain; }
</style></head>
<body class="${final ? "final" : "measure"}">
<header>
<svg width="${W}" height="${HEADER_H}" viewBox="0 0 ${W} ${HEADER_H}">${gridSvg()}${ecgSvg()}</svg>
<div class="logo" style="left:${TILE.x}px"><img src="ceti-logo.png" alt="CETI" style="width:282px"></div>
<div class="logo" style="left:${W - TILE.x - TILE.s}px">${HEART_SVG}<div style="${css(TS.word)}">Cardio<span class="acc">Detect</span></div></div>
${titleBlock}
</header>
${cardHtml}
</body></html>`;
}

// ---------------------------------------------------------------------------------------------
function place(cards, heights) {
  const out = [];
  for (let col = 0; col < 3; col++) {
    const list = cards.map((c, i) => ({ c, i })).filter((o) => o.c.col === col);
    const nat = list.map((o) => heights ? heights[o.i] : 0);
    const avail = BODY_H - GAP * (list.length - 1);
    const left = avail - nat.reduce((a, b) => a + b, 0);
    if (heights && left < 0) console.warn(`  ! columna ${col + 1}: faltan ${-left} px; hay que recortar texto`);
    const extra = heights ? Math.floor(left / list.length) : 0;
    let y = BODY_Y;
    list.forEach((o, k) => {
      let h = nat[k] + extra;
      if (k === list.length - 1) h = BODY_Y + BODY_H - y;
      out[o.i] = { ...o.c, x: Math.round(M + col * (COLW + COLGAP)), y, w: Math.round(COLW), h };
      y += h + GAP;
    });
  }
  return out;
}

async function main() {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  const load = async (file) => {
    await page.goto(pathToFileURL(file).href, { waitUntil: "networkidle" });
    await page.evaluate(() => document.fonts.ready);
  };

  // 1. Medir la altura natural de cada tarjeta.
  const tmp = path.join(HERE, "_medir.html");
  fs.writeFileSync(tmp, html(place(CARDS, null), false));
  await load(tmp);
  const fontsOk = await page.evaluate(() => ["800 38px Montserrat", "700 24px Montserrat", "400 28px Inter",
    "700 28px Inter", "italic 400 28px Inter", "600 28px Inter"].map((f) => [f, document.fonts.check(f)]));
  console.log("Fuentes:", fontsOk.map(([f, ok]) => `${f}=${ok ? "ok" : "FALTA"}`).join(", "));
  const nat = await page.evaluate(() => [...document.querySelectorAll(".card")].map((e) => Math.ceil(e.getBoundingClientRect().height)));
  fs.unlinkSync(tmp);
  const cards = place(CARDS, nat);
  cards.forEach((c, i) => console.log(`  ${c.name.padEnd(22)} natural ${nat[i]}  final ${c.h}  (+${c.h - nat[i]})`));

  // 2. Página final, revisión de desbordes y salidas.
  const out = path.join(HERE, `lona${SUF}.html`);
  fs.writeFileSync(out, html(cards, true));
  await load(out);
  const issues = await page.evaluate(() => {
    const r = [];
    document.querySelectorAll(".card").forEach((c) => { if (c.scrollHeight > c.clientHeight + 1) r.push(c.dataset.name); });
    const tb = document.querySelector(".tb");
    if (tb.scrollHeight > tb.clientHeight + 1) r.push("encabezado");
    return r;
  });
  console.log(issues.length ? "Desbordes: " + issues.join(", ") : "Sin desbordes.");
  await page.screenshot({ path: path.join(HERE, "_check.png") });

  const hi = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
  await hi.goto(pathToFileURL(out).href, { waitUntil: "networkidle" });
  await hi.evaluate(() => document.fonts.ready);
  await hi.screenshot({ path: path.join(HERE, `Lona-CardioDetect${SUF}.png`) });
  const lo = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 0.5 });
  await lo.goto(pathToFileURL(out).href, { waitUntil: "networkidle" });
  await lo.evaluate(() => document.fonts.ready);
  await lo.screenshot({ path: path.join(HERE, `Lona-CardioDetect${SUF}-vista.png`) });
  await page.pdf({ path: path.join(HERE, `Lona-CardioDetect${SUF}.pdf`), width: "120cm", height: "90cm",
                   printBackground: true, scale: 96 / 72, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await browser.close();
  fs.unlinkSync(path.join(HERE, "_check.png"));

  // 3. Código para Figma con la misma geometría.
  const spec = {
    W, H, HEADER_H, TILE, L, TS, C, SOFT, CHIP, ESTADO, header: HEADER, BODY_Y, BODY_H, GAP,
    rootName: "Lona CardioDetect" + (V2 ? " v2" : "") + " · 120 × 90 cm",
    titleBox: { x: TILE.x + TILE.s + 64, w: W - 2 * (TILE.x + TILE.s + 64) },
    ECG: { ...ECG, minor: mixHex(C.navy, "#FFFFFF", 0.05), major: mixHex(C.navy, "#FFFFFF", 0.11),
           glow: mixHex(C.navy, C.red, 0.35), line: "#FF5A5F" },
    heartSvg: HEART_SVG,
    // Logo reducido a 48 colores (se ve igual) para que el código quepa en una llamada al conector.
    cetiPng: fs.readFileSync(path.join(HERE, "ceti-logo-figma.png")).toString("base64"),
    cards: cards.map((c) => ({ ...c, blocks: c.blocks.map((b) => {
      const wrapFig = (f) => ({ ...f, svg: `<svg xmlns="http://www.w3.org/2000/svg" width="${f.w}" height="${f.h}" viewBox="0 0 ${f.w} ${f.h}">${f.svg}</svg>` });
      if (b.t === "figure") return { ...b, fig: wrapFig(b.fig) };
      if (b.t === "figrow") return { ...b, figs: b.figs.map((f) => ({ ...f, fig: wrapFig(f.fig) })) };
      if (b.t === "stories") return { ...b, items: b.items.map((it) => ({ ...it, pic: svgDoc(150, 150, it.pic) })) };
      if (b.t === "logos") return { ...b, items: b.items.map((it) => ({ ...it, svg: fs.readFileSync(path.join(HERE, "logos", it.f + ".svg"), "utf8") })) };
      return b;
    }) })),
  };
  const builder = fs.readFileSync(path.join(HERE, "figma-builder.js"), "utf8");
  const head = "// Generado por docs/lona/build.mjs. No editar a mano.\nconst SPEC = " + JSON.stringify(spec) + ";\n\n";
  // Plugin local (Figma de escritorio) y versión para el conector use_figma (top-level await y return).
  const PLUGIN = path.join(HERE, `figma-plugin${SUF}`);
  fs.mkdirSync(PLUGIN, { recursive: true });
  fs.writeFileSync(path.join(PLUGIN, "code.js"), head + builder +
    '\nmain().then(function (r) { figma.closePlugin("Lona creada: 120 × 90 cm." + (r.overflow.length ? " Revisa: " + r.overflow.join(", ") : "")); })' +
    '\n  .catch(function (e) { figma.closePlugin("Error: " + (e && e.message ? e.message : e)); });\n');
  // En el conector el logo se sube con upload_assets al rectángulo que devuelve el script, y el
  // JSON va con saltos de línea para poder revisarlo.
  const splitLong = (s) => s.split("\n").map((ln) => (ln.length > 1200 ? ln.replace(/></g, '>"+\n"<') : ln)).join("\n");
  // Los logos de las tecnologías tampoco van en el código: se suben como SVG con upload_assets y
  // otra llamada los acomoda en los huecos «Logo …».
  const sinLogos = { ...spec, cetiPng: "", cards: spec.cards.map((c) => ({ ...c, blocks: c.blocks.map((b) =>
    b.t === "logos" ? { ...b, items: b.items.map(({ svg, ...it }) => it) } : b) })) };
  const minBuilder = builder.replace(/^\s*\/\/.*$/gm, "").replace(/^[ \t]+/gm, "").replace(/\n{2,}/g, "\n");
  const mcpCode = (head, call) => head + minBuilder + `\nconst r = await ${call};\nawait r.root.screenshot();\n` +
    "return { root: r.root.id, page: r.root.parent.id, notes: r.notes && r.notes.id, cards: r.cards.map(function (n) { return { id: n.id, name: n.name, h: Math.round(n.height) }; })," +
    " columnas: r.report, desbordes: r.overflow, logo: LOGO_OK, logoId: LOGO_ID, fuentes: F };\n";
  // La versión 2 no cabe en una llamada: primero el encabezado y los lados, después el centro sobre
  // la misma lona (hay que poner en __ROOT_ID__ el id que devuelve la primera).
  const partes = V2
    ? [["a", (c) => c.col !== 1, 'main({ pageName: "Lona v2 · resultados al centro" })'],
       ["b", (c) => c.col === 1, 'main({ rootId: "__ROOT_ID__" })']]
    : [["", () => true, "main()"]];
  for (const [k, keep, call] of partes) {
    const parte = { ...sinLogos, cards: sinLogos.cards.filter(keep) };
    const head = "const SPEC = " + splitLong(JSON.stringify(parte, null, 1).replace(/\n\s+/g, "\n")) + ";\n";
    const code = mcpCode(head, call);
    const f = `figma-mcp${SUF}${k ? "-" + k : ""}.js`;
    fs.writeFileSync(path.join(HERE, f), code);
    console.log(`${f}: ${code.length} caracteres (límite 50 000)`);
  }
  fs.writeFileSync(path.join(PLUGIN, "manifest.json"), JSON.stringify({
    name: "Lona CardioDetect" + (V2 ? " v2" : ""), id: "lona-cardiodetect-ceti" + SUF, api: "1.0.0", main: "code.js",
    editorType: ["figma"], documentAccess: "dynamic-page", networkAccess: { allowedDomains: ["none"] },
  }, null, 2));
  console.log(`Listo: lona${SUF}.html, PNG, PDF y figma-plugin${SUF}/`);
}

main().catch((e) => { console.error(e); process.exit(1); });
