// Tríptico 4: costos del proyecto. Ninguna cifra se escribe a mano: todas salen del modelo de costos
// (docs/proyecto-doc/costos/modelo.py) a través de exportar.py, igual que en el Charter y el reporte.
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { C, EXTERIOR, INTERIOR, creditos, decorPortada, hoja, portada } from "./comun.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const RAIZ = path.join(HERE, "../..");
const PY = [path.join(RAIZ, "ai/.venv/Scripts/python.exe"), path.join(RAIZ, "ai/.venv/bin/python")]
  .find((p) => fs.existsSync(p)) ?? "python";
const D = JSON.parse(execFileSync(PY, [path.join(RAIZ, "docs/proyecto-doc/costos/exportar.py")], { encoding: "utf8" }));

const ac = C.green;
const NB = " ";
const miles = (x, dec = 0) => {
  const [e, d] = Math.abs(x).toFixed(dec).split(".");
  return (x < 0 ? "−" : "") + e.replace(/\B(?=(\d{3})+(?!\d))/g, NB) + (d ? "." + d : "");
};
const mxn = (x, dec = 0) => "$" + miles(x, dec);
const rango = (a, b, f) => (Math.abs(a - b) < 0.005 ? f(a) : `${f(a)} a ${f(b)}`);
const MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"];
const fecha = (iso) => { const [, m, d] = iso.split("-").map(Number); return `${d} de ${MESES[m - 1]}`; };
const dia = (iso) => Number(iso.split("-")[2]);

// Cifras derivadas
const [tLo, tHi] = D.costo_total_mxn;
const R = Object.fromEntries(D.resumen.map((r) => [r.rubro, r]));
const pct = (x) => (100 * x / tLo);
const mes = Math.round(D.mensual_real_usd[0]);
const [lLo, lHi] = D.lista_total_usd;
const cr = D.credito;
const est = D.por_estudio_mxn;
const unMedico = [est["130"][0], est["108"][1]];
const A = D.ahorro_cardiologo;
const semanas = D.horas_persona / 40;

// ── Gráficas (unidades en mm) ───────────────────────────────────────────────────────────────────
function costoProyecto() {
  // Barra al 100 %: el trabajo frente a todo lo demás.
  const w = 76.5, h = 9, t = pct(D.personal_mxn) / 100 * w;
  return `<svg viewBox="0 0 ${w} ${h + 5}" style="width:100%;display:block">
    <rect x="0" y="0" width="${t}" height="${h}" rx="1" fill="${C.green}"/>
    <rect x="${t}" y="0" width="${w - t}" height="${h}" fill="${C.amber}"/>
    <text x="2" y="${h / 2 + 1.1}" font-family="Montserrat" font-weight="800" font-size="3.3" fill="#fff">Trabajo del equipo · ${pct(D.personal_mxn).toFixed(1)} %</text>
    <text x="${w}" y="${h + 4}" text-anchor="end" font-family="Inter" font-size="2.3" fill="${C.amber}">Todo lo demás · ${(100 - pct(D.personal_mxn)).toFixed(1)} %</text>
  </svg>`;
}

function porServicio() {
  const s = D.por_servicio_usd, tot = D.gasto_total_usd, w = 76.5;
  const partes = [["Container Apps", s["Azure Container Apps"], C.green], ["Registro", s["Container Registry"], C.blue],
                  ["Base de datos y archivos", s["Azure Database for PostgreSQL"] + s["Storage"], C.amber]];
  const anchos = partes.map(([, v]) => Math.max(v / tot * w, 0.8));
  anchos[0] -= anchos.reduce((a, b) => a + b, 0) - w;
  let x = 0, barras = "", textos = "";
  partes.forEach(([n, v, col], i) => {
    const ancho = anchos[i];
    barras += `<rect x="${x}" y="0" width="${ancho}" height="6" fill="${col}"/>`;
    textos += `<text x="${i === 2 ? w : i === 1 ? x + ancho : x}" y="${10.2 + (i === 2 ? 3.6 : 0)}" text-anchor="${i === 0 ? "start" : "end"}" font-family="Inter" font-size="2.35" fill="${C.ink}"><tspan font-weight="700">${n}</tspan> ${miles(v, 2)} USD</text>`;
    x += ancho;
  });
  return `<svg viewBox="0 0 ${w} 15" style="width:100%;display:block"><clipPath id="cs"><rect width="${w}" height="6" rx="1"/></clipPath><g clip-path="url(#cs)">${barras}</g>${textos}</svg>`;
}

function creditoBarra() {
  // 100 USD: gastado al corte, lo que se gastará hasta la presentación y el saldo de ese día.
  const w = 76.5, k = w / D.credito_usd, g0 = D.gasto_total_usd;
  const gm = cr.media.gastado, ga = cr.alto.gastado;
  return `<svg viewBox="0 0 ${w} 17" style="width:100%;display:block">
    <rect x="0" y="4" width="${w}" height="6" rx="1" fill="${C.greenSoft}" stroke="${C.green}" stroke-width=".25"/>
    <rect x="0" y="4" width="${g0 * k}" height="6" fill="${C.green}"/>
    <rect x="${g0 * k}" y="4" width="${(gm - g0) * k}" height="6" fill="#7CCF9A"/>
    <rect x="${gm * k}" y="4" width="${(ga - gm) * k}" height="6" fill="#7CCF9A" opacity=".55"/>
    <path d="M${gm * k} 2.2V11.8M${ga * k} 2.2V11.8" stroke="${C.navy}" stroke-width=".3"/>
    <text x="0" y="2.6" font-family="Inter" font-size="2.2" fill="${C.muted}">0</text>
    <text x="${w}" y="2.6" text-anchor="end" font-family="Inter" font-size="2.2" fill="${C.muted}">100 USD</text>
    <text x="${g0 * k / 2}" y="7.9" text-anchor="middle" font-family="Inter" font-weight="700" font-size="2.3" fill="#fff">${miles(g0, 2)}</text>
    <text x="0" y="15" font-family="Inter" font-size="2.2" fill="${C.ink}">Al ${fecha(D.corte)}</text>
    <text x="${ga * k}" y="15" text-anchor="end" font-family="Inter" font-size="2.2" fill="${C.ink}">Al ${fecha(D.presentacion)}: ${miles(gm, 0)} a ${miles(ga, 0)}</text>
  </svg>`;
}

const corto = (iso) => { const [, m, d] = iso.split("-").map(Number); return `${d} ${MESES[m - 1].slice(0, 3)}`; };

function semanal() {
  const w = 76.5, h = 19, base = 13, k = 10 / 10;
  const sem = D.semanas, paso = w / sem.length, bw = paso * 0.5;
  let s = "";
  sem.forEach((x, i) => {
    const cx = i * paso + paso / 2, a = x.usd * k;
    s += `<rect x="${cx - bw / 2}" y="${base - a}" width="${bw}" height="${a}" rx=".6" fill="${x.dias < 7 ? "#A9DDBB" : C.green}"/>`;
    s += `<text x="${cx}" y="${base - a - 1}" text-anchor="middle" font-family="Inter" font-weight="700" font-size="2.3" fill="${C.ink}">${miles(x.usd, 2)}</text>`;
    s += `<text x="${cx}" y="${base + 3.2}" text-anchor="middle" font-family="Inter" font-size="2.1" fill="${C.muted}">${corto(x.de)}–${corto(x.a)}</text>`;
    if (x.dias < 7) s += `<text x="${cx}" y="${base + 5.9}" text-anchor="middle" font-family="Inter" font-size="2" fill="${C.muted}">${x.dias} días</text>`;
  });
  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;display:block"><path d="M0 ${base}H${w}" stroke="${C.line}" stroke-width=".25"/>${s}</svg>`;
}

function semanasTrabajo() {
  // Las 36 semanas de trabajo que valúan el costo del equipo, del 12 de enero al 18 de noviembre.
  const w = 75.3, per = D.periodos, total = per.reduce((a, p) => a + p.semanas, 0) + 8;
  const k = w / total, cols = [C.green, C.line, C.green, C.green];
  let x = 0, s = "";
  per.forEach((p, i) => {
    const sem = p.semanas || 8, a = sem * k;     // la pausa de julio y agosto dura unas 8 semanas
    s += `<rect x="${x + .3}" y="0" width="${a - .6}" height="5" rx=".8" fill="${cols[i]}"/>`;
    s += `<text x="${x + a / 2}" y="3.6" text-anchor="middle" font-family="Inter" font-weight="700" font-size="2.3" fill="${p.semanas ? "#fff" : C.muted}">${p.semanas || "pausa"}</text>`;
    x += a;
  });
  s += `<text x="0" y="9" font-family="Inter" font-size="2.1" fill="${C.muted}">12 ene</text><text x="${w}" y="9" text-anchor="end" font-family="Inter" font-size="2.1" fill="${C.muted}">18 nov</text>`;
  return `<svg viewBox="0 0 ${w} 10" style="width:100%;display:block">${s}</svg>`;
}

function calendario() {
  const w = 76.5, h = 40, top = 3, base = 31, maxV = 1400, k = (base - top) / maxV;
  const cols = D.calendario, paso = (w - 8) / cols.length, bw = paso * 0.62;
  let s = "";
  for (const v of [0, 500, 1000]) {
    const y = base - v * k;
    s += `<path d="M7 ${y}H${w}" stroke="${C.line}" stroke-width=".2"/><text x="6" y="${y + .8}" text-anchor="end" font-family="Inter" font-size="2.1" fill="${C.muted}">${miles(v)}</text>`;
  }
  cols.forEach((c, i) => {
    const x = 8 + i * paso + (paso - bw) / 2, d = c.desembolso * k, n = c.nube * k;
    s += `<rect x="${x}" y="${base - d}" width="${bw}" height="${d}" fill="${C.green}"/>`;
    if (n) s += `<rect x="${x}" y="${base - d - n}" width="${bw}" height="${n}" fill="#A9DDBB"/>`;
    s += `<text x="${x + bw / 2}" y="${base + 3.4}" text-anchor="middle" font-family="Inter" font-size="2.2" fill="${C.muted}">${c.mes.slice(0, 3)}</text>`;
  });
  s += `<rect x="8" y="${h - 3.3}" width="2.6" height="2.6" fill="${C.green}"/><text x="11.6" y="${h - 1.2}" font-family="Inter" font-size="2.2" fill="${C.ink}">Lo pagó el equipo</text>`;
  s += `<rect x="40" y="${h - 3.3}" width="2.6" height="2.6" fill="#A9DDBB"/><text x="43.6" y="${h - 1.2}" font-family="Inter" font-size="2.2" fill="${C.ink}">Nube (crédito de Azure)</text>`;
  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;display:block">${s}</svg>`;
}

function porEstudio() {
  const filas = [["Un médico", "108 a 130 al mes", unMedico], ["500 al mes", "", est["500"]],
                 ["1 000 al mes", "", est["1000"]], ["2 000 al mes", "", est["2000"]]];
  const w = 75.3, x0 = 20, x1 = 56, max = 28, k = (x1 - x0) / max, alto = 12.5, cobro = D.cobro_ecg_mxn;
  let s = "";
  for (const v of [0, 10, 20]) s += `<path d="M${x0 + v * k} 1V${filas.length * alto + 1}" stroke="${C.line}" stroke-width=".2"/><text x="${x0 + v * k}" y="${filas.length * alto + 4}" text-anchor="middle" font-family="Inter" font-size="2.1" fill="${C.muted}">$${v}</text>`;
  filas.forEach(([t, sub, [lo, hi]], i) => {
    const y = 1 + i * alto + alto / 2;
    s += `<text x="0" y="${y + (sub ? -.3 : .9)}" font-family="Inter" font-weight="700" font-size="2.5" fill="${C.navy}">${t}</text>`;
    if (sub) s += `<text x="0" y="${y + 2.6}" font-family="Inter" font-size="2.1" fill="${C.muted}">${sub}</text>`;
    s += `<rect x="${x0 + lo * k}" y="${y - 1.6}" width="${Math.max((hi - lo) * k, .8)}" height="3.2" rx="1.6" fill="${i ? C.green : C.amber}"/>`;
    s += `<text x="${w}" y="${y - .2}" text-anchor="end" font-family="Inter" font-weight="700" font-size="2.6" fill="${C.ink}">${mxn(lo, 1)}–${mxn(hi, 1)}</text>`;
    s += `<text x="${w}" y="${y + 2.9}" text-anchor="end" font-family="Inter" font-size="2.15" fill="${C.muted}">${(100 * lo / cobro).toFixed(1)} a ${(100 * hi / cobro).toFixed(1)} % de ${mxn(cobro)}</text>`;
  });
  return `<svg viewBox="0 0 ${w} ${filas.length * alto + 5}" style="width:100%;display:block">${s}</svg>`;
}

// ── Estilos y paneles ────────────────────────────────────────────────────────────────────────────
export const estilos = `
  body { font-size: 9pt; line-height: 1.38; }
  .h1 { font-size: 14.2pt; margin: 1mm 0 2mm; }
  .h2 { font-size: 9.9pt; margin: 2.8mm 0 .9mm; }
  .compacto { font-size: 8.4pt; line-height: 1.34; }
  .caja { background: ${C.bg}; border-radius: 1.8mm; padding: 2.3mm 2.8mm; font-size: 8.5pt; line-height: 1.34; }
  .caja.v { background: ${C.greenSoft}; }
  .quien { display: grid; grid-template-columns: 1fr 1fr; gap: 1.4mm; }
  .quien div { background: ${C.bg}; border-radius: 1.4mm; padding: 1.6mm 2mm; font-size: 7.8pt; line-height: 1.25; }
  .quien b { display: block; font: 800 12pt/1.1 Montserrat; color: ${C.greenText}; }
  .grande { font: 800 21pt/1.05 Montserrat; color: ${C.greenText}; letter-spacing: -.3pt; }
  .t { width: 100%; border-collapse: collapse; font-size: 8.2pt; line-height: 1.26; }
  .t td { padding: .8mm 0; border-top: .2mm solid ${C.line}; vertical-align: top; }
  .t td:first-child { font-weight: 700; color: ${C.navy}; padding-right: 1.5mm; }
  .t td.n { text-align: right; white-space: nowrap; font-weight: 700; color: ${C.navy}; padding-left: 1.5mm; }
  .t td.q { color: ${C.muted}; font-size: 7.4pt; }
  .t tr.tot td { border-top: .35mm solid ${C.navy}; font-weight: 800; color: ${C.navy}; }
  .crit { display: grid; grid-template-columns: 15mm 1fr; gap: 1.6mm; padding: 1.1mm 0; border-top: .2mm solid ${C.line}; font-size: 8.2pt; line-height: 1.32; }
  .crit b { font: 700 7.6pt/1.3 Montserrat; color: ${C.greenText}; }
  ul.l { list-style: none; } ul.l li { padding-left: 3mm; position: relative; margin-top: .7mm; }
  ul.l li::before { content: ""; position: absolute; left: 0; top: 1.25mm; width: 1.3mm; height: 1.3mm; border-radius: 50%; background: var(--ac); }
  .cv-specs { font-size: 8.8pt; line-height: 1.32; margin-bottom: 7mm; }
  .cv-specs div { display: grid; grid-template-columns: 19mm 1fr; padding: .9mm 0; border-top: .2mm solid rgba(255,255,255,.5); }
  .cv-specs b { font-family: Montserrat; font-size: 7.6pt; }
`;

export function hojas(modo) {
  const solapa = `
    <div class="ey">Método</div>
    <div class="h1">Cada cifra con su fuente</div>
    <div class="crit"><b>Nube</b><div>Gasto real de Azure por día, recurso y medidor: ${D.filas_uso} registros del ${fecha(D.despliegue)} al ${fecha(D.corte)} de 2026.</div></div>
    <div class="crit"><b>Precios</b><div>Lista pública de Azure para México Central, consultada el 5 de octubre de 2026.</div></div>
    <div class="crit"><b>Dólar</b><div>${D.tipo_cambio} pesos por dólar, fijo; IVA de ${Math.round(D.iva * 100)} %.</div></div>
    <div class="crit"><b>Trabajo</b><div>${D.horas_semana} horas por semana y ${miles(D.horas_integrante)} en total por integrante, a ${mxn(D.tarifa_hora)} la hora: un sueldo de ${mxn(D.sueldo_ref)} al mes (IMCO, 2025). Es lo que valdría su tiempo, no un pago.</div></div>
    <div class="crit"><b>Equipo</b><div>Desgaste por horas de uso, ${Math.round(D.tasa_computo * 100)} % al año (LISR, art. 34), sobre una laptop de referencia de ${mxn(D.laptop_ref_mxn)}.</div></div>
    <div class="crit"><b>Luz</b><div>CFE tarifa 1, ${mxn(D.kwh_mxn, 3)} el kWh más IVA, de 45 a 100 W por equipo.</div></div>
    <div class="crit"><b>Internet</b><div>${mxn(D.internet_mes_mxn)} al mes, la parte de ${D.horas_semana} de 168 horas a la semana.</div></div>
    <div class="h2">${D.periodos.reduce((a, p) => a + p.semanas, 0)} semanas de trabajo</div>
    ${semanasTrabajo()}
    <div class="h2">Lo que el cálculo no incluye</div>
    <ul class="l compacto">
      <li>Soporte, mantenimiento y desarrollo continuo.</li>
      <li>Alta disponibilidad: hoy la IA y el backend corren con una réplica.</li>
      <li>Certificación sanitaria y firma electrónica avanzada.</li>
      <li>Impuestos, margen de ganancia y cambios del dólar.</li>
      <li>El tiempo que ahorra al médico, que no se ha medido.</li>
    </ul>
    <div class="grow"></div>
    <div class="caja compacto"><b>Una sola fuente.</b> Todo sale del modelo de costos del proyecto, el mismo del Project Charter (secciones 24 y 26) y del reporte de titulación (sección 1.4).</div>`;

  const c = D.calendario, claudeMes = c.find((x) => x.mes === "Junio").claude;
  const contra = `
    <div class="ey">Calendario</div>
    <div class="h1">Lo que se gastó cada mes</div>
    ${calendario()}
    <div class="compacto" style="margin-top:1.2mm">En pesos. Claude Pro, el asistente de programación, desde junio: ${mxn(claudeMes)} al mes. La nube empezó el ${fecha(D.despliegue)}.</div>
    <div class="h2">Después del ${fecha(D.presentacion)}</div>
    <div class="compacto">El crédito de ${D.credito_usd} USD se agota entre el ${dia(cr.alto.agotado)} y el ${fecha(cr.media.agotado)}. Para seguir en línea, la suscripción pasaría a pago por uso: unos ${mes} USD al mes. La reserva de ${mxn(D.reserva_mxn)} cubre un mes; la decisión se toma con los asesores.</div>
    <div class="h2">Lo que no se pagó</div>
    <ul class="l compacto">
      <li>Google Play (25 USD) y cuenta de Apple (99 USD al año): el APK se instala directo.</li>
      <li>Dominio propio: Azure da el dominio y el certificado HTTPS.</li>
      <li>GitHub Actions: ${D.actions_min} de ${miles(D.actions_gratis)} minutos gratuitos en septiembre.</li>
    </ul>
    <div class="grow"></div>
    ${creditos()}
    <div class="fuente" style="margin-top:1.6mm">Prototipo académico. Gasto real de Azure al ${fecha(D.corte)} de 2026; lo posterior es proyección con el gasto diario medido.</div>`;

  const cubierta = portada({
    ac, titulo: "¿Cuánto cuesta CardioDetect?",
    sub: "Lo que costó construirlo, lo que cuesta tenerlo en la nube y cuánto sale cada estudio.",
    etiqueta: "Costos",
    extra: `<div class="cv-specs">
      <div><b>Bolsillo</b><span>${mxn(D.desembolso_mxn)} pagó el equipo en efectivo</span></div>
      <div><b>Nube</b><span>Unos ${mes} USD al mes</span></div>
      <div><b>Por estudio</b><span>${mxn(est["1000"][0])} a ${mxn(est["1000"][1])} con ${miles(1000)} al mes</span></div>
      <div><b>Corte</b><span>Gasto real al ${fecha(D.corte)}</span></div></div>`,
  });

  const fila = (r, n, q) => `<tr><td>${r}</td><td class="n">${n}</td></tr><tr><td colspan="2" class="q" style="border-top:0;padding-top:0">${q}</td></tr>`;
  const nube = R["Nube Azure (consumo)"];
  const proyecto = `
    <div class="ey">Costo del proyecto</div>
    <div class="h1">Lo que costó hacerlo</div>
    <div class="grande">Unos ${mxn(Math.round(tLo / 1000) * 1000)}</div>
    <div class="compacto" style="margin:1mm 0 2.4mm">Del 12 de enero al ${fecha(D.presentacion)} de 2026, contando el trabajo del equipo como si se pagara.</div>
    ${costoProyecto()}
    <table class="t" style="margin-top:1.6mm">
      ${fila("Trabajo del equipo", mxn(D.personal_mxn), `${miles(D.horas_persona)} horas entre los tres: su tiempo`)}
      ${fila("Desgaste del equipo", mxn(D.equipo_mxn), "Computadoras y teléfono de pruebas: en especie")}
      ${fila("Claude Pro", mxn(D.claude.total_mxn), `${D.claude.usd_mes} USD más IVA, ${D.claude.meses} meses: en efectivo`)}
      ${fila("Nube Azure", rango(nube.min, nube.max, mxn), "Hasta la presentación: crédito de Microsoft")}
      ${fila("Internet", mxn(D.internet_mxn), "La parte de las horas de trabajo: en efectivo")}
      ${fila("Luz", mxn(D.luz_mxn), "Tres equipos encendidos: en efectivo")}
      ${fila("Software y campo", "$0", "Planes gratuitos y encuestas en línea")}
      <tr class="tot"><td>Total</td><td class="n">${rango(tLo, tHi, mxn)}</td></tr>
    </table>
    <div class="h2">Quién lo cubrió</div>
    <div class="quien">
      <div><b>${pct(D.personal_mxn).toFixed(1)} %</b>El equipo, con su tiempo</div>
      <div><b>${pct(D.desembolso_mxn).toFixed(1)} %</b>El equipo, en efectivo</div>
      <div><b>${pct(D.equipo_mxn).toFixed(1)} %</b>El equipo, con sus computadoras</div>
      <div><b>${pct(nube.min).toFixed(1)} %</b>Microsoft, con el crédito</div>
    </div>
    <div class="grow"></div>
    <div class="caja v"><b>Lo que salió del bolsillo: ${mxn(D.desembolso_mxn)}</b>, el ${(100 * D.desembolso_mxn / tLo).toFixed(1)} % del costo: Claude Pro, internet y luz. Casi todo lo demás es tiempo: ${miles(D.horas_persona)} horas, como unas ${Math.round(semanas)} semanas de un empleo de tiempo completo.</div>`;

  const lista = D.lista, L = (n) => lista.find((x) => x.componente === n);
  const lf = (t, x) => `<tr><td>${t}</td><td class="n">${rango(x.min, x.max, (v) => miles(v, 2))}</td></tr>`;
  const azure = `
    <div class="ey">Microsoft Azure</div>
    <div class="h1">Unos ${mes} dólares al mes</div>
    <div class="compacto">Gasto real del ${fecha(D.despliegue)} al ${fecha(D.corte)}: <b>${miles(D.gasto_total_usd, 2)}${NB}USD</b>, de ${miles(D.diario.min, 2)} a ${miles(D.diario.max, 2)} al día con el sistema estable.</div>
    <div style="margin-top:2mm">${porServicio()}</div>
    <div class="h2">Semana a semana, en USD</div>
    ${semanal()}
    <div class="h2">El crédito de estudiante</div>
    ${creditoBarra()}
    <div class="compacto" style="margin-top:.6mm">Azure for Students da ${D.credito_usd} USD. El día de la presentación quedarán de ${miles(cr.alto.saldo, 0)} a ${miles(cr.media.saldo, 0)}.</div>
    <div class="h2">Sin los beneficios de estudiante</div>
    <table class="t">
      ${lf("Servicio de IA", L("Servicio de IA"))}${lf("Backend", L("Backend"))}${lf("Web", L("Frontend"))}
      ${lf("Base de datos", L("Base de datos"))}${lf("Registro de imágenes", L("Registro de imágenes"))}
      ${lf("Archivos, registros y red", L("Almacenamiento, registros y red"))}${lf("Concesión gratuita", L("Concesión gratuita de Container Apps"))}
      <tr class="tot"><td>USD al mes, precio de lista</td><td class="n">${miles(lLo, 0)} a ${miles(lHi, 0)}</td></tr>
    </table>
    <div class="compacto" style="margin-top:1mm">La base de datos y los archivos entran gratis con la cuenta de estudiante. El rango va de contenedores en reposo a contenedores trabajando todo el mes.</div>
    <div class="grow"></div>
    <div class="caja"><b>Lo que cuesta es tenerlo encendido.</b> Analizar una foto ocupa unos 3 segundos de procesador: menos de una diezmilésima de dólar.</div>`;

  const sem = D.semanal_mxn;
  const estudio = `
    <div class="ey">Costo por estudio</div>
    <div class="h1">¿Cuánto cuesta cada estudio?</div>
    <div class="compacto">El precio de lista del mes (${miles(lLo, 0)} a ${miles(lHi, 0)} USD) repartido entre los estudios del mes, en pesos.</div>
    <div style="margin-top:2.4mm">${porEstudio()}</div>
    <div class="h2">Si lo paga un médico</div>
    <div class="compacto">Con 25 a 30 estudios por semana pagaría de ${mxn(sem[0])} a ${mxn(sem[1])} por semana, de ${mxn(unMedico[0])} a ${mxn(unMedico[1])} por estudio. Para valer la pena, a un cardiólogo tendría que ahorrarle de ${Math.round(A.minutos_un_medico[0])} a ${Math.round(A.minutos_un_medico[1])} minutos por trazado, y uno con práctica lee un estudio de rutina más rápido: así no se paga.</div>
    <div class="h2">Si lo paga un hospital</div>
    <div class="compacto">Con ${miles(1000)} estudios al mes cuesta de ${mxn(est["1000"][0])} a ${mxn(est["1000"][1])} por estudio: menos del 1 % de los ${mxn(D.cobro_ecg_mxn)} que se cobran por un electrocardiograma (Doctoralia, s.f.). Al cardiólogo le basta ahorrar de ${Math.round(A.segundos_1000[0])} a ${Math.round(A.segundos_1000[1])} segundos por trazado.</div>
    <div class="fuente" style="margin-top:1.4mm">Tiempo del cardiólogo de hospital privado valuado con ${mxn(A.sueldo_mes[0])} a ${mxn(A.sueldo_mes[1])} al mes y ${A.horas_semana} horas por semana (Dónde Estudiar, 2026); es una cifra orientativa.</div>
    <div class="grow"></div>
    <div class="caja v"><b>Conclusión.</b> La herramienta tiene que venderse por hospital y por volumen, no por médico. Una sola instalación puede atender a varios hospitales y bajar aún más el costo.</div>`;

  return [
    hoja({ anchos: EXTERIOR, modo, rotulo: "Costos · exterior", paneles: [
      { html: solapa }, { html: contra },
      { html: cubierta, bg: ac, cls: "cv", decor: decorPortada(ac) },
    ] }),
    hoja({ anchos: INTERIOR, modo, rotulo: "Costos · interior", marcas: true, tira: { h: 20, base: 14.5 }, paneles: [
      { html: proyecto }, { html: azure }, { html: estudio },
    ] }),
  ];
}
