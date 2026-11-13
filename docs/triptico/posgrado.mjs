// Tríptico 3: ficha metodológica para sinodales con maestría o doctorado. Referencias del nivel 2 (verificadas).
import { C, EXTERIOR, INTERIOR, creditos, decorPortada, hoja, mix, portada } from "./comun.mjs";

const ac = C.navy;

function barras() {
  const filas = [["HB", 232, 232], ["MI", 239, 30], ["N", 284, 142], ["PMI", 172, 86]];
  const x0 = 10, k = 54 / 284, bh = 3.4, paso = 9.6;
  let s = "";
  filas.forEach(([c, a, b], i) => {
    const y = 1 + i * paso, mi = c === "MI";
    s += `<text x="${x0 - 1.8}" y="${y + bh + .9}" text-anchor="end" font-family="Inter" font-weight="700" font-size="2.5" fill="${mi ? C.redText : C.navy}">${c}</text>`;
    s += `<rect x="${x0}" y="${y}" width="${a * k}" height="${bh}" rx=".7" fill="#BFD0F2"/>`;
    s += `<rect x="${x0}" y="${y + bh + .6}" width="${b * k}" height="${bh}" rx=".7" fill="${mi ? C.red : C.blue}"/>`;
    s += `<text x="${x0 + a * k + 1.2}" y="${y + bh - .75}" font-family="Inter" font-size="2.25" fill="${C.muted}">${a}</text>`;
    s += `<text x="${x0 + b * k + 1.2}" y="${y + 2 * bh - .15}" font-family="Inter" font-weight="700" font-size="2.25" fill="${mi ? C.redText : C.navy}">${b}</text>`;
  });
  const ly = 40.4;
  s += `<rect x="${x0}" y="${ly - 2.3}" width="2.6" height="2.6" rx=".5" fill="#BFD0F2"/><text x="${x0 + 3.6}" y="${ly}" font-family="Inter" font-size="2.25" fill="${C.muted}">Imágenes (927)</text>`;
  s += `<rect x="${x0 + 28}" y="${ly - 2.3}" width="2.6" height="2.6" rx=".5" fill="${C.blue}"/><text x="${x0 + 31.6}" y="${ly}" font-family="Inter" font-size="2.25" fill="${C.muted}">ECG distintos (490)</text>`;
  return `<svg viewBox="0 0 76 42" style="width:100%;display:block">${s}</svg>`;
}

function matriz() {
  const cls = ["HB", "MI", "N", "PMI"], M = [[220, 1, 3, 8], [8, 18, 2, 2], [2, 1, 135, 4], [13, 0, 3, 70]], sens = ["0.95", "0.60", "0.95", "0.81"];
  const x0 = 10, y0 = 6, c = 12;
  let s = "";
  cls.forEach((t, j) => (s += `<text x="${x0 + c * j + c / 2}" y="4.2" text-anchor="middle" font-family="Inter" font-weight="700" font-size="2.5" fill="${C.navy}">${t}</text>`));
  s += `<text x="${x0 + 4 * c + 8}" y="4.2" text-anchor="middle" font-family="Inter" font-weight="700" font-size="2.3" fill="${C.navy}">Sens.</text>`;
  M.forEach((row, i) => {
    const tot = row.reduce((a, b) => a + b, 0), mi = i === 1;
    s += `<text x="${x0 - 1.6}" y="${y0 + c * i + c / 2 + .9}" text-anchor="end" font-family="Inter" font-weight="700" font-size="2.5" fill="${C.navy}">${cls[i]}</text>`;
    row.forEach((v, j) => {
      const p = v / tot;
      s += `<rect x="${x0 + c * j + .3}" y="${y0 + c * i + .3}" width="${c - .6}" height="${c - .6}" rx="1" fill="${mix("#F3F6FB", C.blue, p)}"/>`;
      s += `<text x="${x0 + c * j + c / 2}" y="${y0 + c * i + c / 2 + 1}" text-anchor="middle" font-family="Inter" font-weight="700" font-size="2.9" fill="${p > .45 ? "#fff" : C.navy}">${v}</text>`;
    });
    s += `<text x="${x0 + 4 * c + 8}" y="${y0 + c * i + c / 2 + 1}" text-anchor="middle" font-family="Inter" font-weight="700" font-size="2.9" fill="${mi ? C.redText : C.navy}">${sens[i]}</text>`;
  });
  s += `<rect x="${x0 - .3}" y="${y0 + c - .2}" width="${4 * c + 16}" height="${c + .4}" rx="1.2" fill="none" stroke="${C.red}" stroke-width=".35" stroke-dasharray="1.2 .7"/>`;
  return `<svg viewBox="0 0 76 55" style="width:100%;display:block">${s}</svg>`;
}

const hip = (k, t, cr, ver, col) => `<div class="grow"></div><div class="hp"><div class="hh"><span class="kk">${k}</span><span class="vv" style="background:${col[0]};color:${col[1]}">${ver}</span></div><div>${t}</div><div class="cr">${cr}</div></div>`;
const OK = [C.greenSoft, C.greenText], PAR = [C.amberSoft, C.amber];
const frac = (a, b) => `<span class="fr"><span>${a}</span><span>${b}</span></span>`;

export const estilos = `
  body { font-size: 8.9pt; line-height: 1.37; }
  .h1 { font-size: 13.6pt; margin: 1mm 0 2mm; }
  .h2 { font-size: 9.6pt; margin: 0 0 .8mm; }
  .hp { padding-top: 1.7mm; border-top: .2mm solid ${C.line}; font-size: 8.7pt; line-height: 1.33; }
  .hh { display: flex; justify-content: space-between; align-items: center; margin-bottom: .55mm; }
  .kk { font: 800 8.6pt/1 Montserrat; color: ${C.navy}; }
  .vv { font: 700 6.6pt/1 Inter; padding: .75mm 1.5mm; border-radius: 3mm; }
  .cr { color: ${C.muted}; font-size: 8.05pt; margin-top: .35mm; }
  .caja { background: ${C.bg}; border-radius: 1.8mm; padding: 2.3mm 2.7mm; font-size: 8.6pt; line-height: 1.35; }
  .eq { text-align: center; font-size: 9.2pt; margin: 1.5mm 0; color: ${C.navy}; }
  .eq i { font-family: "Times New Roman", serif; font-size: 10.4pt; }
  .fr { display: inline-flex; flex-direction: column; vertical-align: middle; text-align: center; line-height: 1.1; margin: 0 .5mm; }
  .fr span:first-child { border-bottom: .2mm solid ${C.navy}; padding: 0 .8mm .2mm; }
  .fr span:last-child { padding-top: .2mm; }
  .t { width: 100%; border-collapse: collapse; font-size: 8.25pt; line-height: 1.26; }
  .t th { text-align: left; font-weight: 700; color: ${C.navy}; padding: .6mm 1mm .6mm 0; border-bottom: .3mm solid ${C.navy}; font-size: 7.7pt; }
  .t td { padding: .72mm 1mm .72mm 0; border-bottom: .15mm solid ${C.line}; vertical-align: top; }
  .t .nu { text-align: right; padding-right: 0; font-variant-numeric: tabular-nums; white-space: nowrap; }
  .t .fu td { color: ${C.navy}; font-weight: 700; }
  .fuente { font-size: 7pt; } .fuente p { margin-top: .75mm; padding-left: 2.5mm; text-indent: -2.5mm; }
  .cv-pregunta { font-size: 9.5pt; line-height: 1.38; margin-bottom: 7mm; padding-top: 2mm; border-top: .2mm solid rgba(255,255,255,.45); }
  .cv-pregunta b { display: block; font: 700 7.4pt/1.4 Montserrat; letter-spacing: .4pt; }
`;

export function hojas(modo) {
  const solapa = `
    <div class="ey">Diseño del estudio</div>
    <div class="h1">Aplicado, experimental y de campo</div>
    <div>En lo técnico, el tratamiento fue la versión del sistema (lector y modelo), con partición, hiperparámetros y fotos de prueba controlados. En lo de campo, 3 encuestas (n = 26, 30 y 6) y 2 entrevistas, descriptivas y sin muestreo probabilístico: sirvieron para priorizar cambios, no para estimar proporciones.</div>
    <div class="grow"></div><div class="h2">Hipótesis y contraste</div>
    ${hip("H1", "La señal reconstruida conserva información para clasificar en 4 clases.", "Exactitud ≥ 0.85 y Se(MI) ≥ 0.95. Resultado: 0.903 y 0.60.", "Parcial", PAR)}
    ${hip("H2", "El modelo aprende morfología y no rasgos de adquisición.", "Sólo calibración ≈ azar: 0.333. Sólo morfología a ≤&nbsp;0.02 del completo: 0.906 y 0.903.", "Confirmada", OK)}
    ${hip("H3", "Guiarse por el papel rechaza lo ajeno sin rechazar lo legítimo.", "2 de 2 ajenas rechazadas; 14 de 18 hojas leídas.", "Confirmada", OK)}
    ${hip("H4", "Las mediciones sobre la foto se acercan a las impresas.", "FC ±3 lpm en 6 de 7 fotos; QRS hasta 11 ms; QT de 10 a 69 ms corto.", "Parcial", PAR)}
    <div class="grow"></div>
    <div class="caja"><b>Unidad de análisis:</b> archivo distinto. El conjunto no trae identificador de paciente; la correlación máxima entre archivos distintos fue 0.78.</div>`;

  const contra = `
    <div class="ey">Agenda</div>
    <div class="h1">Lo que falta por demostrar</div>
    <table class="t">
      <tr><th>Pregunta</th><th>Diseño</th></tr>
      <tr><td>Se(MI) con umbral sin sesgo</td><td>Validación anidada con costo declarado</td></tr>
      <tr><td>Generalización</td><td>Fotos externas con diagnóstico por consenso, n(MI) ≥ 62</td></tr>
      <tr><td>Efecto en el médico</td><td>Lectura aleatorizada con y sin prediagnóstico; tasa de aceptación de errores</td></tr>
      <tr><td>Más clases</td><td>Reentrenar con PTB-XL, leído con el mismo lector</td></tr>
      <tr><td>Derivaciones cruzadas</td><td>Residuos de Einthoven y Goldberger como prueba de consistencia</td></tr>
      <tr><td>Rechazo por clase</td><td>Tasa de rechazo del lector en cada clase diagnóstica</td></tr>
    </table>
    <div class="grow"></div>
    <div class="ey" style="margin-bottom:.4mm">Referencias</div>
    <div class="fuente">
      <p>Chen, T., y Guestrin, C. (2016). XGBoost: A scalable tree boosting system. <i>Proceedings of the 22nd ACM SIGKDD</i>, 785–794.</p>
      <p>Cook, D. A., Oh, S.-Y., y Pusic, M. V. (2020). Accuracy of physicians' electrocardiogram interpretations. <i>JAMA Internal Medicine, 180</i>(11), 1461–1470.</p>
      <p>Khan, A. H., y Hussain, M. (2021). <i>ECG images dataset of cardiac patients</i> (V2). Mendeley Data.</p>
      <p>Makowski, D., et al. (2021). NeuroKit2. <i>Behavior Research Methods, 53</i>(4), 1689–1696.</p>
      <p>Nadeau, C., y Bengio, Y. (2003). Inference for the generalization error. <i>Machine Learning, 52</i>(3), 239–281.</p>
    </div>
    ${creditos()}
    <div class="fuente" style="margin-top:2mm">Prototipo académico; no es un dispositivo médico certificado.</div>`;

  const cubierta = portada({
    ac, titulo: "Ficha metodológica",
    sub: "Digitalización desde fotografía y clasificación de ECG, evaluadas sin fuga de datos.",
    etiqueta: "Posgrado",
    extra: `<div class="cv-pregunta"><b>Pregunta de investigación</b>¿La señal reconstruida desde una foto conserva información diagnóstica suficiente para clasificar en cuatro clases, y puede el sistema rechazar lo que no logra leer?</div>`,
  });

  const fuga = `
    <div class="ey">Hallazgo central</div>
    <div class="h1">927 imágenes, 490 ECG</div>
    <div>Dos imágenes de prueba con probabilidades idénticas llevaron a comparar los archivos por MD5. La partición por imagen dejó 119 de las 186 imágenes de prueba con su copia en entrenamiento.</div>
    <div class="grow"></div><div>${barras()}</div>
    <div class="grow"></div><div class="h2">La fuga, cuantificada</div>
    <div class="eq">0.968 = ${frac("119", "186")}(1.00) + ${frac("67", "186")}<i>â</i> &nbsp;⟹&nbsp; <i>â</i> ≈ 0.911</div>
    <div>Medido en las 67 imágenes sin copia: 0.910. La fuga infló la cifra en la proporción de prueba contaminada.</div>
    <div class="grow"></div><div class="h2">Reevaluación sin copias</div>
    <table class="t">
      <tr><th>Protocolo</th><th class="nu">Exactitud</th></tr>
      <tr><td>CV repetida 5 × 5, ECG únicos</td><td class="nu">0.903 ± 0.019</td></tr>
      <tr><td>Fuera de pliegue (Wilson 95 %)</td><td class="nu">0.904 [0.875, 0.927]</td></tr>
      <tr><td>80/20 por archivo, 98 ECG</td><td class="nu">0.888 [0.810, 0.936]</td></tr>
      <tr><td>927 imágenes, grupos por MD5</td><td class="nu">0.911</td></tr>
    </table>
    <div class="grow"></div>
    <div class="caja"><b>Se(MI):</b> de 1.00 con copias a 0.60 sin ellas. Cada infarto aparecía hasta ocho veces y ninguno de prueba era inédito.</div>`;

  const desempeno = `
    <div class="ey">Desempeño fuera de pliegue</div>
    <div class="h1">Matriz de confusión, n = 490</div>
    ${matriz()}
    <table class="t" style="margin-top:.8mm">
      <tr><td>Se(MI), Clopper-Pearson</td><td class="nu">0.60 [0.41, 0.77]</td></tr>
      <tr><td>F1 macro · MCC</td><td class="nu">0.85 · 0.853</td></tr>
      <tr><td>ROC-AUC macro</td><td class="nu">0.987</td></tr>
      <tr><td>ECE · Brier</td><td class="nu">0.031 · 0.136</td></tr>
    </table>
    <div class="grow"></div><div class="h2">Orden contra punto de corte</div>
    <div>El AUC de MI es 0.99 y la sensibilidad 0.60: ordena bien y el punto de operación no refleja el costo clínico.</div>
    <div class="eq"><i>τ</i>* = ${frac("<i>c</i><sub>FP</sub>", "<i>c</i><sub>FP</sub> + <i>c</i><sub>FN</sub>")} ≈ 0.09 &nbsp;si&nbsp; <i>c</i><sub>FN</sub> = 10 <i>c</i><sub>FP</sub></div>
    <div>Con <i>τ</i> = 0.2, Se(MI) = 0.83 y 6 falsos positivos; la cifra es optimista mientras <i>τ</i> no se elija con validación anidada.</div>
    <div class="grow"></div>
    <div class="caja"><b>Tamaño de muestra.</b> Para estimar Se ≈ 0.8 con ±0.10 al 95 % hacen falta unos 62 infartos distintos; con ±0.05, unos 246. Hoy hay 30.</div>`;

  const validez = `
    <div class="ey">Validez</div>
    <div class="h1">Qué aprende y qué tanto creerle</div>
    <div class="h2">Comparación en las mismas 25 particiones</div>
    <table class="t">
      <tr><th>Modelo</th><th class="nu">Exact.</th><th class="nu">Se(MI)</th><th class="nu">p</th></tr>
      <tr class="fu"><td>XGBoost</td><td class="nu">0.903</td><td class="nu">0.547</td><td class="nu">—</td></tr>
      <tr><td>Reg. logística</td><td class="nu">0.890</td><td class="nu">0.687</td><td class="nu">0.481</td></tr>
      <tr><td>MLP</td><td class="nu">0.890</td><td class="nu">0.627</td><td class="nu">0.402</td></tr>
      <tr><td>SVM RBF</td><td class="nu">0.890</td><td class="nu">0.500</td><td class="nu">0.330</td></tr>
      <tr><td>Random Forest</td><td class="nu">0.879</td><td class="nu">0.280</td><td class="nu">0.033</td></tr>
      <tr><td>k-NN (k = 5)</td><td class="nu">0.787</td><td class="nu">0.247</td><td class="nu">&lt; 0.001</td></tr>
    </table>
    <div class="fuente" style="margin-top:.8mm">t de remuestreo corregida (Nadeau y Bengio, 2003), sin ajuste por comparaciones múltiples. Se(MI) es la media entre particiones.</div>
    <div class="grow"></div><div class="h2">Controles</div>
    <table class="t">
      <tr><td>Sólo calibración (pipeline previo)</td><td class="nu">0.333</td></tr>
      <tr><td>Sólo morfología contra completo</td><td class="nu">0.906 · 0.903</td></tr>
      <tr><td>Etiquetas barajadas (50 veces)</td><td class="nu">0.404; p = 1/51</td></tr>
      <tr><td>Curva de aprendizaje, 39 a 392 ECG</td><td class="nu">0.76 a 0.89</td></tr>
    </table>
    <div class="grow"></div><div class="h2">Amenazas</div>
    <table class="t">
      <tr><td><b>Interna</b></td><td>Umbral de MI no anidado; lector ajustado tras leer el conjunto</td></tr>
      <tr><td><b>Constructo</b></td><td>Rótulos sin concordancia conocida; 4 clases juzgadas insuficientes</td></tr>
      <tr><td><b>Externa</b></td><td>Un hospital, escaneos; clasificación en fotos sin medir</td></tr>
      <tr><td><b>Conclusión</b></td><td>30 infartos; 20 fotos reales</td></tr>
    </table>
    <div class="grow"></div>
    <div class="caja"><b>Por qué XGBoost.</b> Por faltantes, costo y explicabilidad; no por superioridad estadística. La regresión logística detecta más infartos, y con 30 casos no alcanza para concluir.</div>`;

  return [
    hoja({ anchos: EXTERIOR, modo, rotulo: "Posgrado · exterior", paneles: [
      { html: solapa }, { html: contra },
      { html: cubierta, bg: ac, cls: "cv", decor: decorPortada(ac) },
    ] }),
    hoja({ anchos: INTERIOR, modo, rotulo: "Posgrado · interior", marcas: true, tira: { h: 20, base: 14.5 }, paneles: [
      { html: fuga }, { html: desempeno }, { html: validez },
    ] }),
  ];
}
