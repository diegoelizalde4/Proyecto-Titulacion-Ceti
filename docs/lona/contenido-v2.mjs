// Contenido de la lona de CardioDetect, versión 2 (12 de noviembre de 2026).
// Misma medida y encabezado que la versión 1. Cambia el cuerpo:
//   - Centro: sólo resultados. Primero en palabras de todos, después si se cumplieron los
//     objetivos y al final lo técnico del modelo (lo mismo que ya tenía la versión 1).
//   - Derecha: la metodología con su diagrama, los logos de las tecnologías debajo, las
//     conclusiones y las referencias.
//   - Izquierda: igual que la versión 1.
// Las cifras son las del Reporte de titulación (capítulo 4, evaluación sin fuga del 27 de
// septiembre; tabla «Cumplimiento de los objetivos específicos» de la sección 4.1.4).
import { C, HEADER, CARDS as V1, fig1, fig2, fig3 } from "./contenido.mjs";

export { C, HEADER };

// ---------------------------------------------------------------------------------------------
// Pictogramas de 150 × 150 para los resultados en palabras de todos.
const S = 150;
const HEART = "M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62" +
              "C400 62 456 116 456 188C456 334 256 452 256 452Z";

// 90 de cada 100: diez filas de diez puntos.
function picPuntos() {
  const pitch = 14.4, r = 5.5, x0 = (S - pitch * 9) / 2;
  let s = "";
  for (let i = 0; i < 100; i++) {
    const x = x0 + (i % 10) * pitch, y = x0 + Math.floor(i / 10) * pitch;
    s += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" fill="${i < 90 ? C.blue : "#C9D6F0"}"/>`;
  }
  return s;
}

// 6 de cada 10: dos filas de cinco corazones.
function picCorazones() {
  const k = 27 / 400, pitch = 29;
  let s = "";
  for (let i = 0; i < 10; i++) {
    const cx = (S - pitch * 4) / 2 + (i % 5) * pitch, cy = 54 + Math.floor(i / 5) * 40;
    const tx = (cx - 256 * k).toFixed(1), ty = (cy - 257 * k).toFixed(1);
    s += `<path transform="translate(${tx} ${ty}) scale(${k})" d="${HEART}" fill="${i < 6 ? C.red : "#F4BFC1"}"/>`;
  }
  return s;
}

// 14 de 18: una hoja fotografiada con su trazo y una palomita.
function picFoto() {
  return `<rect x="14" y="26" width="104" height="80" rx="10" fill="#FFFFFF" stroke="${C.navy}" stroke-width="5"/>` +
    `<path d="M24 74H44L50 62L58 92L66 44L74 74H108" fill="none" stroke="${C.red}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>` +
    `<circle cx="112" cy="108" r="26" fill="${C.green}"/>` +
    `<path d="M99 108L108 117L126 98" fill="none" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>`;
}

// 3 segundos: cronómetro con el sector de los primeros segundos.
function picReloj() {
  const cx = 75, cy = 84, r = 50;
  const a = (deg) => [cx + r * Math.sin((deg * Math.PI) / 180), cy - r * Math.cos((deg * Math.PI) / 180)];
  const [x1, y1] = a(0), [x2, y2] = a(72);
  return `<rect x="65" y="14" width="20" height="14" rx="4" fill="${C.navy}"/>` +
    `<circle cx="${cx}" cy="${cy}" r="${r + 6}" fill="#FFFFFF" stroke="${C.navy}" stroke-width="7"/>` +
    `<path d="M${cx} ${cy}L${x1.toFixed(1)} ${y1.toFixed(1)}A${r} ${r} 0 0 1 ${x2.toFixed(1)} ${y2.toFixed(1)}Z" fill="#BFD0F2"/>` +
    `<path d="M${cx} ${cy}L${x2.toFixed(1)} ${y2.toFixed(1)}" stroke="${C.navy}" stroke-width="6" stroke-linecap="round"/>` +
    `<circle cx="${cx}" cy="${cy}" r="7" fill="${C.navy}"/>`;
}

// ---------------------------------------------------------------------------------------------
const izquierda = V1.filter((c) => c.col === 0);
const referencias = V1.find((c) => c.name === "Referencias");

export const CARDS = [
  ...izquierda,

  // ---- Centro: resultados -------------------------------------------------------------------
  { col: 1, name: "Resultados", title: "RESULTADOS", blocks: [
    { t: "stories", items: [
      { pic: picPuntos(), c: "blue", v: "9 de cada 10",
        t: "estudios bien clasificados",
        n: "Probado con 490 electrocardiogramas distintos." },
      { pic: picCorazones(), c: "red", v: "6 de cada 10",
        t: "infartos agudos detectados",
        n: "Por eso el médico revisa cada resultado." },
      { pic: picFoto(), c: "green", v: "14 de 18",
        t: "fotos reales bien leídas",
        n: "Las otras 4 se rechazan en vez de leerse mal." },
      { pic: picReloj(), c: "navy", v: "3 segundos",
        t: "para analizar una foto",
        n: "Mide el ritmo con unos 3 latidos de diferencia." },
    ]},
  ]},
  { col: 1, name: "Objetivos cumplidos", title: "¿SE CUMPLIERON LOS OBJETIVOS?", blocks: [
    { t: "objtable", head: ["", "Objetivo", "Lo que se logró", "Estado"], widths: [48, 340, 414, 130], rows: [
      ["G", "Sistema completo en la nube, con validación médica",
       "En Azure; ninguna propuesta llega al paciente sin el médico", "ok"],
      ["1", "Leer la foto y rechazar lo que no es ECG",
       "14 de 18 hojas leídas; 2 de 2 imágenes que no eran ECG, rechazadas", "ok"],
      ["2", "Exactitud ≥ 0.85 y sensibilidad de infarto ≥ 0.95",
       "Exactitud 0.903, sí; sensibilidad de infarto 0.60, no", "parcial"],
      ["3", "Medir FC, PR, QRS, QT y ejes contra lo impreso",
       "FC ±3 lpm y QRS ≤ 11 ms, sí; QT más corto y PR poco disponible", "parcial"],
      ["4", "Integrar API, panel y app, con respuesta < 5 s",
       "2.1 a 4.6 s por foto; 512 pruebas automatizadas en verde", "ok"],
    ]},
    { t: "chips", label: "Hipótesis:", items: [
      { t: "H1 parcial", c: "amber" }, { t: "H2 confirmada", c: "green" },
      { t: "H3 confirmada", c: "green" }, { t: "H4 parcial", c: "amber" },
    ]},
  ]},
  { col: 1, name: "Resultados del modelo", title: "RESULTADOS DEL MODELO", blocks: [
    { t: "tiles", cols: 4, small: true, items: [
      { v: "0.903", l: "exactitud ± 0.019, CV 5 × 5", c: "blue" },
      { v: "0.60", l: "sensibilidad MI, IC 0.41 a 0.77", c: "red" },
      { v: "0.987", l: "ROC-AUC uno contra el resto", c: "navy" },
      { v: "0.906", l: "sólo morfología (calibración: 0.33)", c: "green" },
    ]},
    { t: "figrow", figs: [
      { fig: fig2(),
        caption: "**Fig. 1. Matriz de confusión** sin fuga, 490 ECG distintos. HB latido anormal, MI infarto agudo, N normal, PMI historial de infarto." },
      { fig: fig3(),
        caption: "**Fig. 2. Datos de entrenamiento.** Las 927 imágenes del conjunto eran 490 ECG distintos; el infarto agudo sólo tiene 30." },
    ]},
  ]},

  // ---- Derecha: metodología, tecnologías, conclusiones y referencias -----------------------
  { col: 2, name: "Metodología", title: "METODOLOGÍA", blocks: [
    { t: "p", text: "Scrum, con los contratos entre componentes fijados antes de programar; tres " +
      "encuestas a 62 personas y dos entrevistas a médicos." },
    { t: "figure", fig: fig1({ compacta: true }), caption: "**Fig. 3. Proceso de CardioDetect.** Rasgos con " +
      "NeuroKit2 (Makowski et al., 2021); XGBoost (Chen y Guestrin, 2016) con datos de Khan y Hussain (2021) " +
      "y validación cruzada 5 × 5." },
    { t: "sub", text: "Tecnologías" },
    { t: "logos", cols: 7, items: [
      { f: "python", l: "Python" }, { f: "fastapi", l: "FastAPI" }, { f: "opencv", l: "OpenCV" },
      { f: "scikitlearn", l: "scikit-learn" }, { f: "xgboost", l: "XGBoost" }, { f: "nodejs", l: "Node.js" },
      { f: "express", l: "Express" },
      { f: "typescript", l: "TypeScript" }, { f: "postgresql", l: "PostgreSQL" }, { f: "react", l: "React" },
      { f: "expo", l: "Expo" }, { f: "docker", l: "Docker" }, { f: "azure", l: "Azure" },
      { f: "githubactions", l: "GitHub Actions" },
    ]},
  ]},
  { col: 2, name: "Conclusiones", title: "CONCLUSIONES", blocks: [
    { t: "p", text: "El prototipo cumplió su objetivo general, pero detecta sólo seis de cada diez " +
      "infartos agudos; por eso decide el médico. Lección: probar pronto con fotos reales y preferir " +
      "el rechazo a una mala lectura. Faltan más clases, datos de otros hospitales y un piloto clínico." },
  ]},
  // Referencias con letra más chica para que quepa la columna.
  { ...referencias, blocks: referencias.blocks.map((b) => ({ ...b, small: true })) },
];
