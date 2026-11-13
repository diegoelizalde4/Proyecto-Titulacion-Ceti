// Tríptico 1: para todo público. Sin términos técnicos y con la advertencia clínica en la contraportada.
import { C, EXTERIOR, INTERIOR, MASCOTA, corazonSimple, creditos, decorPortada, hoja, latido, portada } from "./comun.mjs";

const ac = C.red;

function latidoAmpliado() {
  const W = 75, H = 39, base = 30.5, ky = 20, t0 = -0.46, t1 = 0.62, kx = W / (t1 - t0);
  const X = (t) => (t - t0) * kx;
  const pts = [];
  for (let t = t0; t <= t1; t += 0.002) pts.push(`${X(t).toFixed(2)} ${(base - ky * latido(t)).toFixed(2)}`);
  const zona = (a, b, col, txt) =>
    `<rect x="${X(a)}" y="0" width="${X(b) - X(a)}" height="${H}" fill="${col}" opacity=".14" rx="1"/>` +
    `<text x="${(X(a) + X(b)) / 2}" y="3.4" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="3" fill="${col}">${txt}</text>`;
  return `<svg viewBox="0 0 ${W} ${H}" style="width:100%;display:block">
    ${zona(-0.25, -0.09, C.blue, "P")}${zona(-0.065, 0.065, C.red, "QRS")}${zona(0.14, 0.42, C.green, "T")}
    <path d="M${pts.join("L")}" fill="none" stroke="${C.navy}" stroke-width=".55" stroke-linejoin="round"/></svg>`;
}

function puntos() {
  let c = "";
  for (let i = 0; i < 100; i++) {
    const x = 1.4 + (i % 10) * 3, y = 1.4 + Math.floor(i / 10) * 3, ok = i < 90;
    c += `<circle cx="${x}" cy="${y}" r="1.1" fill="${ok ? C.blue : "#fff"}" stroke="${ok ? C.blue : C.gray}" stroke-width=".25"/>`;
  }
  return `<svg viewBox="0 0 30 30" style="width:29mm;height:29mm;flex:none">${c}</svg>`;
}

function corazones() {
  let c = "";
  for (let i = 0; i < 10; i++) c += corazonSimple(i * 7.4, 0, 7, i < 6 ? C.red : "#fff", i < 6 ? C.red : C.gray);
  return `<svg viewBox="0 0 74 7" style="width:100%;display:block">${c}</svg>`;
}

const paso = (n, t, d, cls = "") => `<div class="st ${cls}"><div class="n">${n}</div><div><div class="h2">${t}</div><div>${d}</div></div></div>`;

export const estilos = `
  body { font-size: 11pt; line-height: 1.42; }
  .h1 { font-size: 17pt; margin: 1.4mm 0 3mm; }
  .h2 { font-size: 11.8pt; }
  .ey { font-size: 7.6pt; }
  .cred { font-size: 8.8pt; }
  .bar { display: grid; grid-template-columns: 20mm 1fr 12mm; align-items: center; gap: 1.5mm; font-size: 9.6pt; margin-top: 1.4mm; }
  .bar i { display: block; height: 4mm; border-radius: 1mm; background: var(--ac); }
  .bar .tr { background: #F1F4F9; border-radius: 1mm; }
  .bar b { text-align: right; }
  .gran { font: 800 40pt/1 Montserrat; color: var(--at); letter-spacing: -.8pt; }
  .sep { border-top: .25mm solid ${C.line}; margin: 3.4mm 0; }
  .ley { display: grid; grid-template-columns: 9.5mm 1fr; gap: 1.8mm; font-size: 10.2pt; line-height: 1.3; margin-top: 1.8mm; }
  .ley span { font: 800 7.6pt/1.5 Montserrat; color: #fff; text-align: center; border-radius: 1mm; height: 4.4mm; }
  .caja { background: ${C.bg}; border-radius: 2mm; padding: 3mm 3.4mm; font-size: 10.1pt; line-height: 1.36; }
  .caja .h2 { font-size: 11pt; }
  .st { display: grid; grid-template-columns: 8mm 1fr; gap: 2.6mm; position: relative; padding-bottom: 4mm; font-size: 10.6pt; line-height: 1.37; }
  .st:not(.fin)::before { content: ""; position: absolute; left: 3.87mm; top: 8mm; bottom: 0; border-left: .35mm solid ${C.line}; }
  .st .n { width: 8mm; height: 8mm; border-radius: 50%; background: ${C.navy}; color: #fff; font: 800 11pt/8mm Montserrat; text-align: center; }
  .st.med .n { background: var(--ac); }
  .lema { display: flex; align-items: center; gap: 2.5mm; }
  .lema svg { width: 25mm; height: auto; flex: none; }
  .lema div { font: 800 13pt/1.2 Montserrat; color: ${C.navy}; }
  .lema em { font-style: normal; color: var(--at); }
  .fila { display: flex; gap: 3mm; align-items: center; }
  .fila .g2 { font: 800 11.6pt/1 Montserrat; color: ${C.blueText}; margin-bottom: 1.4mm; white-space: nowrap; }
  .fila .g2 span { font-size: 31pt; letter-spacing: -.6pt; }
  .g2r { font: 800 11.6pt/1 Montserrat; color: var(--at); margin: 2mm 0 1.2mm; }
  .g2r span { font-size: 31pt; letter-spacing: -.6pt; }
  .alerta { background: var(--ac); color: #fff; border-radius: 2.4mm; padding: 4.4mm 4.6mm; font-size: 11.4pt; line-height: 1.38; }
  .alerta b { color: #fff; }
  .alerta .t911 { font: 800 46pt/1 Montserrat; letter-spacing: -.4pt; margin: 1.2mm 0; }
`;

export function hojas(modo) {
  const solapa = `
    <div class="ey">Por qué lo hicimos</div>
    <div class="h1">Las enfermedades del corazón son la primera causa de muerte en México</div>
    <div class="gran">189&nbsp;210</div>
    <div class="p" style="margin-top:1.4mm">personas murieron por esa causa en 2023 (INEGI, 2024).</div>
    <div class="grow"></div><div class="sep"></div><div class="grow"></div>
    <div class="h2">Leer un electrocardiograma es difícil</div>
    <div class="p">En un análisis de muchos estudios, esta fue la precisión mediana al interpretarlo (Cook et al., 2020):</div>
    <div class="bar" style="margin-top:2mm"><span>Médicos</span><div class="tr"><i style="width:54%"></i></div><b>54&nbsp;%</b></div>
    <div class="bar"><span>Cardiólogos</span><div class="tr"><i style="width:74.9%"></i></div><b>74.9&nbsp;%</b></div>
    <div class="grow"></div><div class="sep"></div><div class="grow"></div>
    <div class="h2">Y muchos aparatos sólo imprimen</div>
    <div class="p">En muchas clínicas el electrocardiograma sale en papel y espera a que alguien con experiencia lo lea.</div>
    <div class="grow"></div>
    <div class="caja"><b>26 médicos encuestados:</b> la mitad dijo que leer un electrocardiograma de rutina le quita tiempo con el paciente.</div>`;

  const contra = `
    <div class="ey">Importante</div>
    <div class="h1">Es un prototipo académico</div>
    <div class="p">CardioDetect no es un dispositivo médico certificado y todavía no se usa para atender pacientes. No sirve para diagnosticarse sin un médico.</div>
    <div class="alerta" style="margin-top:4mm">
      Si siente <b>dolor u opresión en el pecho, falta de aire o sudor frío</b>, o si alguien se desmaya, no espere ni tome fotos. Llame al
      <div class="t911">911</div>
      o vaya a urgencias.
    </div>
    <div class="grow"></div>
    ${creditos()}
    <div class="fuente" style="margin-top:2.6mm">Fuentes: INEGI (2024), <i>Estadísticas de defunciones registradas 2023</i>. Cook et al. (2020), <i>JAMA Internal Medicine, 180</i>(11). Khan y Hussain (2021), <i>ECG images dataset of cardiac patients</i>.</div>`;

  const cubierta = portada({
    ac, titulo: "¿Y si una foto ayudara a leer el corazón?",
    sub: "CardioDetect convierte la foto de un electrocardiograma impreso en una propuesta que revisa un médico.",
    etiqueta: "Para todo público",
  });

  const que = `
    <div class="ey">Lo básico</div>
    <div class="h1">¿Qué es un electrocardiograma?</div>
    <div class="p">Es el registro de la electricidad que hace latir al corazón. Cada latido deja en el papel la misma figura, como cada nota deja su marca en una partitura.</div>
    <div class="grow"></div><div>${latidoAmpliado()}</div>
    <div class="ley"><span style="background:${C.blue}">P</span><div>Se activan las cavidades de arriba.</div></div>
    <div class="ley"><span style="background:${C.red}">QRS</span><div>Se contraen las de abajo: el golpe que bombea la sangre.</div></div>
    <div class="ley"><span style="background:${C.green}">T</span><div>El corazón se recarga para el siguiente latido.</div></div>
    <div class="grow"></div>
    <div class="caja"><div class="h2">Mídalo usted</div>La franja de arriba está a escala real. Busque dos picos altos seguidos y cuente los cuadros grandes entre ellos: son 4. Divida 300 entre ese número: <b style="white-space:nowrap">300 ÷ 4 = 75 latidos por minuto.</b></div>`;

  const como = `
    <div class="ey">Cómo funciona</div>
    <div class="h1">De la foto a su médico</div>
    ${paso(1, "Se toma la foto", "En la app, el teléfono detecta la hoja y la recorta sola.")}
    ${paso(2, "La computadora lee la hoja", "Usa los cuadritos del papel como regla y convierte la línea impresa en señal, como pasar una partitura a música. Si la foto no sirve, pide otra y dice por qué.")}
    ${paso(3, "La inteligencia artificial propone", "Mide el ritmo y propone uno de cuatro resultados: infarto agudo, latido anormal, infarto antiguo o normal. Tarda unos 3 segundos.")}
    ${paso(4, "El médico decide", "Autoriza, corrige o rechaza la propuesta. El paciente sólo ve el resultado que su médico ya revisó.", "med fin")}
    <div class="grow"></div>
    <div class="lema">${MASCOTA}<div>La inteligencia artificial propone. <em style="display:block">El médico decide.</em></div></div>`;

  const bien = `
    <div class="ey">Resultados</div>
    <div class="h1">¿Qué tan bien funciona?</div>
    <div class="fila">${puntos()}<div><div class="g2"><span>90</span> de cada 100</div><div style="font-size:10.2pt;line-height:1.32">aciertos con 490 electrocardiogramas distintos.</div></div></div>
    <div class="grow"></div><div class="sep"></div><div class="grow"></div>
    ${corazones()}
    <div class="g2r"><span>6</span> de cada 10</div>
    <div style="font-size:10.6pt;line-height:1.37">infartos agudos reconocidos. Es su punto débil: los datos públicos con que aprendió sólo traían 30 infartos distintos. Por eso un médico revisa cada estudio.</div>
    <div class="grow"></div><div class="sep"></div><div class="grow"></div>
    <div style="font-size:10.6pt;line-height:1.37"><b>Con fotos reales</b> leyó 14 de 18 hojas y rechazó las 2 imágenes que no eran electrocardiogramas.</div>
    <div class="grow"></div>
    <div class="caja"><div class="h2">Lo que aprendimos</div>Al principio parecía acertar 97 de cada 100. Muchas imágenes de los datos estaban repetidas: era como estudiar con las mismas preguntas del examen. Las cifras de esta página son las reales, sin repetidos.</div>`;

  return [
    hoja({ anchos: EXTERIOR, modo, rotulo: "Público · exterior", paneles: [
      { html: solapa }, { html: contra, bg: "#FFFFFF" },
      { html: cubierta, bg: ac, cls: "cv", decor: decorPortada(ac) },
    ] }),
    hoja({ anchos: INTERIOR, modo, rotulo: "Público · interior", marcas: true, tira: { h: 26, base: 18 }, paneles: [
      { html: que }, { html: como }, { html: bien },
    ] }),
  ];
}
