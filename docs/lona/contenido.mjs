// Contenido de la lona de CardioDetect. Las cifras vienen del Reporte de titulación (cap. 4,
// evaluación sin fuga del 27 de septiembre) y de ai/outputs/model/evaluacion/dedup.json.
// Marcado en los textos: **negrita**, *cursiva*, ^^acento rojo^^.

export const C = {
  navy: "#14233A", blue: "#2F6BED", blueSoft: "#EAF1FE", red: "#E5484D", redSoft: "#FDECEC",
  green: "#16A34A", greenDark: "#15803D", greenSoft: "#E7F7EE", amber: "#B45309", amberSoft: "#FFF3DC",
  navySoft: "#E9EDF4", text: "#22324A", text2: "#56657C", border: "#D3DDEA", bg: "#EEF3F9",
  white: "#FFFFFF", gray: "#6A7A93",
};

export const HEADER = {
  titulo: "^^CardioDetect:^^ plataforma de apoyo al diagnóstico cardiológico que clasifica " +
          "electrocardiogramas a partir de una fotografía, con validación médica",
  // Autores con apellidos primero y los asesores al final, como pide la plantilla del CETI.
  // El salto de línea separa a los autores de los asesores.
  autores: "Elizalde Ortiz Diego Alejandro, Cruz Melendrez Roman Armando, Baca Bravo Diego.\n" +
           "Asesores: Ruiz Arevalo Aldo Maciel, Baca Bravo Jorge Luis, Cruz Melendrez Dayri Alejandra, " +
           "Sandoval Alvarez Blanca Ruth",
  centro: "Centro de Enseñanza Técnica Industrial, Plantel Colomos. Nueva Escocia 1885, Guadalajara, Jal.",
};

// ---------------------------------------------------------------------------------------------
// Figura 1: proceso, de la foto al resultado validado. Geometría en px de la lona (1 px = 1 pt).
// Sin opciones es la de la versión 1; la versión 2 la pide más baja con o.compacta.
export function fig1(o = {}) {
  const k = o.compacta;
  const W = 980, H = k ? 530 : 704, loopY = k ? 30 : 34;
  const cx = [160, 490, 820], cy = k ? [114, 276, 438] : [130, 360, 590], nw = 280, nh = k ? 96 : 120, dw = 260, dh = k ? 136 : 160;
  const kinds = {
    app:   { fill: C.navy, stroke: C.navy, color: C.white },
    ia:    { fill: C.blueSoft, stroke: C.blue, color: C.navy },
    med:   { fill: C.red, stroke: C.red, color: C.white },
    api:   { fill: C.greenSoft, stroke: C.green, color: C.navy },
  };
  const nodes = [
    { c: 0, r: 0, k: "app", shape: "pill", t: "El paciente fotografía su ECG" },
    { c: 1, r: 0, k: "ia", shape: "rect", t: "Lector guiado por el papel milimétrico" },
    { c: 2, r: 0, k: "ia", shape: "diamond", t: "¿Es un ECG legible?" },
    { c: 2, r: 1, k: "ia", shape: "rect", t: "Señal en mV y s de las 12 derivaciones" },
    { c: 1, r: 1, k: "ia", shape: "rect", t: "Mediciones y 299 características" },
    { c: 0, r: 1, k: "ia", shape: "rect", t: "XGBoost: 4 clases con su probabilidad" },
    { c: 0, r: 2, k: "med", shape: "rect", t: "El médico autoriza, corrige o rechaza" },
    { c: 1, r: 2, k: "api", shape: "rect", t: "Expediente, receta y bitácora" },
    { c: 2, r: 2, k: "app", shape: "pill", t: "El paciente ve el resultado validado" },
  ];
  let svg = "";
  const labels = [];
  for (const n of nodes) {
    const x = cx[n.c], y = cy[n.r], s = kinds[n.k];
    if (n.shape === "diamond") {
      svg += `<polygon points="${x},${y - dh / 2} ${x + dw / 2},${y} ${x},${y + dh / 2} ${x - dw / 2},${y}" ` +
             `fill="${s.fill}" stroke="${s.stroke}" stroke-width="4" stroke-linejoin="round"/>`;
      labels.push({ x: x - 82, y: y - 40, w: 164, h: 80, t: n.t, size: 23, font: "interBold", color: s.color, align: "center" });
    } else {
      const rx = n.shape === "pill" ? nh / 2 : 16;
      svg += `<rect x="${x - nw / 2}" y="${y - nh / 2}" width="${nw}" height="${nh}" rx="${rx}" ` +
             `fill="${s.fill}" stroke="${s.stroke}" stroke-width="4"/>`;
      labels.push({ x: x - nw / 2 + 22, y: y - nh / 2 + 8, w: nw - 44, h: nh - 16, t: n.t, size: 24, font: "interBold", color: s.color, align: "center" });
    }
  }
  const ink = C.gray;
  const arrow = (pts) => {
    const d = "M" + pts.map((p) => p.join(" ")).join(" L");
    const [a, b] = pts.slice(-2);
    const ang = Math.atan2(b[1] - a[1], b[0] - a[0]);
    const L = 20, Wd = 11;
    const tip = b, back = [b[0] - L * Math.cos(ang), b[1] - L * Math.sin(ang)];
    const p1 = [back[0] + Wd * Math.sin(ang), back[1] - Wd * Math.cos(ang)];
    const p2 = [back[0] - Wd * Math.sin(ang), back[1] + Wd * Math.cos(ang)];
    // La línea termina en la base de la punta para que no asome por delante.
    const dd = "M" + pts.slice(0, -1).map((p) => p.join(" ")).join(" L") + ` L${back[0].toFixed(1)} ${back[1].toFixed(1)}`;
    return `<path d="${dd}" fill="none" stroke="${ink}" stroke-width="4" stroke-linejoin="round"/>` +
           `<polygon points="${tip.join(",")} ${p1.map((v) => v.toFixed(1)).join(",")} ${p2.map((v) => v.toFixed(1)).join(",")}" fill="${ink}"/>`;
  };
  const hx = nw / 2, hy = nh / 2;
  svg += arrow([[cx[0] + hx, cy[0]], [cx[1] - hx, cy[0]]]);
  svg += arrow([[cx[1] + hx, cy[0]], [cx[2] - dw / 2, cy[0]]]);
  // No: vuelve al paciente por arriba.
  svg += arrow([[cx[2] + dw / 2, cy[0]], [962, cy[0]], [962, loopY], [cx[0], loopY], [cx[0], cy[0] - hy]]);
  labels.push({ x: 300, y: 0, w: 380, h: loopY - 4, t: "No: se pide otra foto", size: k ? 21 : 22, font: "interItal", color: C.text2, align: "center" });
  // Sí: baja a la señal.
  svg += arrow([[cx[2], cy[0] + dh / 2], [cx[2], cy[1] - hy]]);
  labels.push({ x: cx[2] + 14, y: cy[0] + dh / 2 + 6, w: 60, h: 30, t: "Sí", size: 22, font: "interBold", color: C.text2, align: "left" });
  svg += arrow([[cx[2] - hx, cy[1]], [cx[1] + hx, cy[1]]]);
  svg += arrow([[cx[1] - hx, cy[1]], [cx[0] + hx, cy[1]]]);
  svg += arrow([[cx[0], cy[1] + hy], [cx[0], cy[2] - hy]]);
  svg += arrow([[cx[0] + hx, cy[2]], [cx[1] - hx, cy[2]]]);
  svg += arrow([[cx[1] + hx, cy[2]], [cx[2] - hx, cy[2]]]);
  // Leyenda por componente.
  const leg = [["app", "App del paciente"], ["ia", "Servicio de IA"], ["med", "Panel del médico"], ["api", "API y base de datos"]];
  let lx = 14;
  const widths = [250, 220, 240, 260];
  leg.forEach(([k, t], i) => {
    const s = kinds[k];
    svg += `<rect x="${lx}" y="${H - 30}" width="26" height="26" rx="6" fill="${s.fill}" stroke="${s.stroke}" stroke-width="3"/>`;
    labels.push({ x: lx + 36, y: H - 34, w: widths[i] - 40, h: 34, t, size: 21, font: "inter", color: C.text2, align: "left" });
    lx += widths[i];
  });
  return { w: W, h: H, svg, labels };
}

// Figura 2: matriz de confusión sin fuga (predicción fuera de pliegue, 490 ECG distintos).
export function fig2() {
  const W = 470, H = 372;
  const cls = ["HB", "MI", "N", "PMI"];
  const M = [[220, 1, 3, 8], [8, 18, 2, 2], [2, 1, 135, 4], [13, 0, 3, 70]];
  const sens = ["0.95", "0.60", "0.95", "0.81"];
  const x0 = 78, y0 = 46, cs = 80;
  const mix = (p) => {
    const a = [0xF3, 0xF6, 0xFB], b = [0x2F, 0x6B, 0xED];
    return "#" + a.map((v, i) => Math.round(v + (b[i] - v) * p).toString(16).padStart(2, "0")).join("");
  };
  let svg = "";
  const labels = [];
  labels.push({ x: 0, y: 4, w: x0 - 6, h: 36, t: "real \\ pred.", size: 16, font: "interItal", color: C.text2, align: "center" });
  cls.forEach((c, j) => labels.push({ x: x0 + j * cs, y: 4, w: cs, h: 36, t: c, size: 22, font: "interBold", color: C.navy, align: "center" }));
  labels.push({ x: x0 + 4 * cs + 6, y: 4, w: W - (x0 + 4 * cs + 6), h: 36, t: "Sens.", size: 20, font: "interBold", color: C.navy, align: "center" });
  M.forEach((row, i) => {
    const tot = row.reduce((a, b) => a + b, 0);
    labels.push({ x: 0, y: y0 + i * cs, w: x0 - 12, h: cs, t: cls[i], size: 22, font: "interBold", color: C.navy, align: "right" });
    row.forEach((v, j) => {
      const p = v / tot;
      svg += `<rect x="${x0 + j * cs + 2}" y="${y0 + i * cs + 2}" width="${cs - 4}" height="${cs - 4}" rx="8" fill="${mix(p)}"/>`;
      labels.push({ x: x0 + j * cs, y: y0 + i * cs, w: cs, h: cs, t: String(v), size: 24, font: "interBold", color: p > 0.45 ? C.white : C.navy, align: "center" });
    });
    const mi = i === 1;
    labels.push({ x: x0 + 4 * cs + 6, y: y0 + i * cs, w: W - (x0 + 4 * cs + 6), h: cs, t: sens[i], size: 24, font: "interBold", color: mi ? C.red : C.navy, align: "center" });
  });
  // Marco de la fila del infarto agudo, el punto débil.
  svg += `<rect x="${x0 - 2}" y="${y0 + cs - 2}" width="${W - x0 + 1}" height="${cs + 4}" rx="10" fill="none" stroke="${C.red}" stroke-width="3" stroke-dasharray="10 6"/>`;
  return { w: W, h: H, svg, labels };
}

// Figura 3: imágenes del conjunto de datos frente a ECG distintos, por clase.
export function fig3() {
  const W = 470, H = 372;
  const rows = [["HB", 232, 232], ["MI", 239, 30], ["N", 284, 142], ["PMI", 172, 86]];
  const x0 = 70, scale = 300 / 284, bh = 28, gap = 6, step = 80, y0 = 10;
  let svg = "";
  const labels = [];
  rows.forEach(([c, img, uni], i) => {
    const y = y0 + i * step;
    labels.push({ x: 0, y, w: x0 - 14, h: 2 * bh + gap, t: c, size: 22, font: "interBold", color: c === "MI" ? C.red : C.navy, align: "right" });
    svg += `<rect x="${x0}" y="${y}" width="${(img * scale).toFixed(1)}" height="${bh}" rx="6" fill="#BFD0F2"/>`;
    svg += `<rect x="${x0}" y="${y + bh + gap}" width="${(uni * scale).toFixed(1)}" height="${bh}" rx="6" fill="${c === "MI" ? C.red : C.blue}"/>`;
    labels.push({ x: x0 + img * scale + 8, y: y - 2, w: 70, h: bh + 4, t: String(img), size: 20, font: "inter", color: C.text2, align: "left" });
    labels.push({ x: x0 + uni * scale + 8, y: y + bh + gap - 2, w: 70, h: bh + 4, t: String(uni), size: 20, font: "interBold", color: c === "MI" ? C.red : C.navy, align: "left" });
  });
  const ly = y0 + 4 * step + 4;
  svg += `<rect x="${x0}" y="${ly + 4}" width="24" height="24" rx="5" fill="#BFD0F2"/>`;
  labels.push({ x: x0 + 32, y: ly, w: 130, h: 32, t: "Imágenes", size: 20, font: "inter", color: C.text2, align: "left" });
  svg += `<rect x="${x0 + 170}" y="${ly + 4}" width="24" height="24" rx="5" fill="${C.blue}"/>`;
  labels.push({ x: x0 + 202, y: ly, w: 190, h: 32, t: "ECG distintos", size: 20, font: "inter", color: C.text2, align: "left" });
  return { w: W, h: H, svg, labels };
}

// ---------------------------------------------------------------------------------------------
// Tarjetas. col: columna (0, 1, 2) en el orden de la plantilla del CETI.
export const CARDS = [
  { col: 0, name: "Resumen del proyecto", title: "RESUMEN DEL PROYECTO", blocks: [
    { t: "p", text: "CardioDetect toma la foto de un electrocardiograma impreso, reconstruye las doce " +
      "derivaciones en milivoltios y segundos, mide frecuencia, intervalos y ejes, y propone uno de " +
      "cuatro diagnósticos: infarto agudo, latido anormal, historial de infarto o normal. El médico " +
      "autoriza, corrige o rechaza cada propuesta antes de que llegue al paciente " +
      "(*Human-in-the-Loop*). Corre en Microsoft Azure: IA en Python, API en Node.js, panel web en " +
      "React y app Android." },
  ]},
  { col: 0, name: "Problemática", title: "PROBLEMÁTICA", blocks: [
    { t: "p", text: "Las enfermedades del corazón son la primera causa de muerte en México: " +
      "**189 210 defunciones en 2023** (INEGI, 2024). El electrocardiograma las detecta primero, " +
      "pero en muchas clínicas sale impreso y su lectura depende de un médico con experiencia. La " +
      "precisión mediana de los médicos al interpretarlo es de **54 %**, y la de los cardiólogos, de " +
      "**74.9 %** (Cook et al., 2020)." },
  ]},
  { col: 0, name: "Objetivos", title: "OBJETIVOS", blocks: [
    { t: "sub", text: "Objetivo general" },
    { t: "p", text: "Implantar en la nube un sistema que lea la foto de un ECG impreso, mida sus " +
      "intervalos y ejes y proponga una de cuatro clases que el médico valida antes de que llegue al " +
      "paciente." },
    { t: "sub", text: "Objetivos específicos" },
    { t: "list", items: [
      "Leer la foto guiándose por el papel y rechazar lo que no es ECG.",
      "Clasificar con exactitud ≥ 0.85 y sensibilidad de infarto ≥ 0.95.",
      "Medir FC, PR, QRS, QT y ejes y compararlos con lo impreso.",
      "Integrar API, panel del médico y app, con respuesta < 5 s.",
    ]},
  ]},
  { col: 0, name: "Hipótesis", title: "HIPÓTESIS", blocks: [
    { t: "hyp", items: [
      ["H1", "La señal de una foto basta para clasificar en cuatro clases."],
      ["H2", "El modelo aprende la forma del trazado y no rasgos de la imagen."],
      ["H3", "Guiarse por el papel permite rechazar lo que no es un ECG sin rechazar estudios legítimos."],
      ["H4", "Lo medido en la foto se acerca a lo impreso: FC ±5 lpm, QRS ±20 ms."],
    ]},
  ]},

  { col: 1, name: "Metodología", title: "METODOLOGÍA", blocks: [
    { t: "p", text: "El equipo trabajó con Scrum y fijó los contratos entre componentes antes de " +
      "programar. Contrastó el problema con tres encuestas a 62 personas y dos entrevistas a " +
      "médicos. Las características se extrajeron con NeuroKit2 (Makowski et al., 2021) y el " +
      "clasificador es XGBoost (Chen y Guestrin, 2016), entrenado con el conjunto de Khan y " +
      "Hussain (2021) y evaluado con validación cruzada 5 × 5, contando cada ECG una sola vez." },
    { t: "figure", fig: fig1(), caption: "**Fig. 1.** Proceso de CardioDetect, de la fotografía al resultado validado por el médico." },
  ]},
  { col: 1, name: "Resultados", title: "RESULTADOS", blocks: [
    { t: "tiles", cols: 3, items: [
      { v: "0.903", l: "exactitud con 490 ECG distintos", c: "blue" },
      { v: "0.60", l: "sensibilidad para infarto agudo (18 de 30)", c: "red" },
      { v: "14 de 18", l: "hojas reales leídas en su formato", c: "green" },
      { v: "2 de 2", l: "imágenes que no eran ECG, rechazadas", c: "green" },
      { v: "±3 lpm", l: "frecuencia frente a lo impreso (6 de 7 fotos)", c: "navy" },
      { v: "512", l: "pruebas automatizadas en verde", c: "navy" },
    ]},
    { t: "p", text: "Sólo con rasgos de calibración el modelo quedó cerca del azar (0.33) y sólo con " +
      "morfología igualó al completo (0.906 frente a 0.903). El QRS medido en la foto difirió a lo " +
      "más 11 ms del impreso; el QT salió de 10 a 69 ms más corto. Cada foto tarda de 2.1 a 4.6 s." },
    { t: "chips", label: "Hipótesis:", items: [
      { t: "H1 parcial", c: "amber" }, { t: "H2 confirmada", c: "green" },
      { t: "H3 confirmada", c: "green" }, { t: "H4 parcial", c: "amber" },
    ]},
  ]},

  { col: 2, name: "Figuras", title: null, blocks: [
    { t: "figrow", figs: [
      { title: "Resultados del modelo", fig: fig2(),
        caption: "**Fig. 2.** Matriz de confusión sin fuga, 490 ECG distintos. HB latido anormal, MI infarto agudo, N normal, PMI historial de infarto." },
      { title: "Datos de entrenamiento", fig: fig3(),
        caption: "**Fig. 3.** Las 927 imágenes del conjunto resultaron ser 490 ECG distintos; el infarto agudo sólo tiene 30." },
    ]},
  ]},
  { col: 2, name: "Conclusiones", title: "CONCLUSIONES", blocks: [
    { t: "p", text: "El prototipo cumplió su objetivo general: lee la foto de un ECG impreso, " +
      "reconstruye las doce derivaciones, mide frecuencia, intervalos y ejes, y propone una de " +
      "cuatro clases que el médico valida, en un sistema desplegado en la nube." },
    { t: "p", text: "El modelo aprende la forma del trazado, pero reconoce sólo seis de cada diez " +
      "infartos agudos porque el conjunto tiene 30 distintos; por eso la validación médica es " +
      "obligatoria. La lección fue de método: probar pronto con fotos reales y preferir el rechazo a " +
      "una lectura equivocada. Faltan más clases diagnósticas, datos de otros hospitales y un piloto " +
      "clínico." },
  ]},
  { col: 2, name: "Referencias", title: "REFERENCIAS", blocks: [
    { t: "refs", items: [
      "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. En *Proceedings of " +
      "the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining* " +
      "(pp. 785–794). https://doi.org/10.1145/2939672.2939785",
      "Cook, D. A., Oh, S.-Y., & Pusic, M. V. (2020). Accuracy of physicians' electrocardiogram " +
      "interpretations: A systematic review and meta-analysis. *JAMA Internal Medicine, 180*(11), " +
      "1461–1470. https://doi.org/10.1001/jamainternmed.2020.3989",
      "Instituto Nacional de Estadística y Geografía [INEGI]. (2024). *Estadísticas de defunciones " +
      "registradas (EDR) 2023* [Comunicado de prensa]. https://www.inegi.org.mx/",
      "Khan, A. H., & Hussain, M. (2021). *ECG images dataset of cardiac patients* (V2) [Conjunto de " +
      "datos]. Mendeley Data. https://doi.org/10.17632/gwbz3fsgp8.2",
      "Makowski, D., Pham, T., Lau, Z. J., Brammer, J. C., Lespinasse, F., Pham, H., Schölzel, C., & " +
      "Chen, S. H. A. (2021). NeuroKit2: A Python toolbox for neurophysiological signal processing. " +
      "*Behavior Research Methods, 53*(4), 1689–1696. https://doi.org/10.3758/s13428-020-01516-y",
    ]},
  ]},
];
