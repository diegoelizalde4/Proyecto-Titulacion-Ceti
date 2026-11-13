// Tríptico 2: ficha técnica para ingenieros y profesores: inteligencia artificial y ciberseguridad.
// Cifras de la evaluación sin fuga; la seguridad sale de docs/estudio/04-seguridad.md (análisis del 24
// y del 27 de septiembre).
import { C, EXTERIOR, INTERIOR, creditos, decorPortada, hoja, portada } from "./comun.mjs";

const ac = C.blue;

function arquitectura() {
  const caja = (x, y, w, h, t1, t2, fill, stroke, col = C.navy) =>
    `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="1.4" fill="${fill}" stroke="${stroke}" stroke-width=".35"/>` +
    `<text x="${x + w / 2}" y="${y + h / 2 - .35}" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="2.55" fill="${col}">${t1}</text>` +
    `<text x="${x + w / 2}" y="${y + h / 2 + 2.75}" text-anchor="middle" font-family="Inter" font-size="2.05" fill="${col}">${t2}</text>`;
  const flecha = (pts) => {
    const [a, b] = pts.slice(-2), an = Math.atan2(b[1] - a[1], b[0] - a[0]), L = 1.9, W = 1;
    const bx = b[0] - L * Math.cos(an), by = b[1] - L * Math.sin(an);
    const cuerpo = [...pts.slice(0, -1), [bx, by]].map((p) => p.join(" ")).join("L");
    return `<path d="M${cuerpo}" fill="none" stroke="${C.gray}" stroke-width=".36" stroke-linejoin="round"/>` +
      `<polygon points="${b[0]},${b[1]} ${bx + W * Math.sin(an)},${by - W * Math.cos(an)} ${bx - W * Math.sin(an)},${by + W * Math.cos(an)}" fill="${C.gray}"/>`;
  };
  const nota = (x, y, t, a = "start") => `<text x="${x}" y="${y}" text-anchor="${a}" font-family="Inter" font-style="italic" font-size="1.95" fill="${C.muted}">${t}</text>`;
  const W = 75.7, H = 88;
  return `<svg viewBox="0 0 ${W} ${H}" style="width:100%;display:block">
    <rect x=".6" y="16" width="${W - 1.2}" height="52" rx="2" fill="${C.bg}" stroke="${C.line}" stroke-width=".3" stroke-dasharray="1.4 1"/>
    <text x="3" y="20" font-family="Inter" font-weight="600" font-size="2.15" fill="${C.muted}">Azure Container Apps · México Central</text>
    ${caja(4, 1, 30, 11, "App del paciente", "React Native + Expo", C.navy, C.navy, "#fff")}
    ${caja(42, 1, 30, 11, "Navegador", "médico y administrador", C.navy, C.navy, "#fff")}
    ${caja(42, 23, 30, 10.5, "Web", "React + nginx", "#fff", C.blue)}
    ${caja(8, 40, 60, 11, "Backend · API REST", "Node + Express + TypeScript · 83 rutas", "#fff", C.green)}
    ${caja(8, 56.5, 60, 10.5, "Servicio de IA", "FastAPI + XGBoost · sin entrada pública", C.blueSoft, C.blue)}
    ${caja(2, 76, 33, 11, "PostgreSQL 16", "19 tablas", "#fff", C.green)}
    ${caja(40.7, 76, 33, 11, "Blob Storage", "fotos y expedientes", "#fff", C.green)}
    ${flecha([[19, 12], [19, 40]])}${flecha([[57, 12], [57, 23]])}${flecha([[57, 33.5], [57, 40]])}${flecha([[38, 51], [38, 56.5]])}
    ${flecha([[8, 45.5], [4, 45.5], [4, 76]])}${flecha([[68, 45.5], [71.5, 45.5], [71.5, 76]])}
    ${nota(20.2, 15, "HTTPS + JWT")}${nota(58.2, 18, "HTTPS")}${nota(58.2, 37.7, "/api")}${nota(39.2, 54.6, "X-Service-Key · 20 s")}
    ${nota(5, 73, "TLS")}${nota(70.5, 73, "identidad administrada", "end")}
  </svg>`;
}

const paso = (n, t, d) => `<div class="pp"><div class="n">${n}</div><div><b>${t}.</b> ${d}</div></div><div class="grow"></div>`;
const barra = (t, v, col = C.blue) => `<div class="sb"><span>${t}</span><div class="tr"><i style="width:${v * 100}%;background:${col}"></i></div><b style="color:${col === C.red ? C.redText : C.navy}">${v.toFixed(2)}</b></div>`;
const dec = (t, d) => `<div class="dec"><b>${t}</b><div>${d}</div></div><div class="grow"></div>`;
const amenaza = (a, c) => `<tr><td>${a}</td><td>${c}</td></tr>`;
// Las 28 brechas del análisis por nivel de riesgo (docs/estudio/04-seguridad.md, sección 14).
const BRECHAS = [["Alto", 5, C.red], ["Medio", 7, C.amber], ["Bajo", 14, C.blue], ["Muy bajo", 1, C.gray], ["Corregida", 1, C.green]];
const brechas = () => `<div class="apil">${BRECHAS.map(([n, v, col]) => `<div style="width:${(100 * v / 28).toFixed(1)}%;background:${col}">${v}</div>`).join("")}</div>` +
  `<div class="ley">${BRECHAS.map(([n, , col]) => `<span><i style="background:${col}"></i>${n}</span>`).join("")}</div>`;

export const estilos = `
  body { font-size: 9.2pt; line-height: 1.38; }
  .h1 { font-size: 14.2pt; margin: 1mm 0 2.2mm; }
  .h2 { font-size: 9.9pt; margin: 2.6mm 0 .8mm; }
  .compacto { font-size: 8.5pt; line-height: 1.34; }
  .pp { display: grid; grid-template-columns: 5mm 1fr; gap: 2mm; }
  .pp .n { width: 5mm; height: 5mm; border-radius: 50%; background: var(--ac); color: #fff; font: 800 7.2pt/5mm Montserrat; text-align: center; }
  .dec { padding-top: 1.5mm; border-top: .2mm solid ${C.line}; font-size: 8.8pt; line-height: 1.33; }
  .caja { background: ${C.bg}; border-radius: 1.8mm; padding: 2.4mm 2.8mm; font-size: 8.8pt; line-height: 1.34; }
  .t { width: 100%; border-collapse: collapse; font-size: 8.5pt; line-height: 1.28; }
  .t td { padding: .95mm 0; border-top: .2mm solid ${C.line}; vertical-align: top; }
  .t td:first-child { font-weight: 700; color: ${C.navy}; padding-right: 2mm; white-space: nowrap; }
  .ks { display: grid; grid-template-columns: 1fr 1fr; gap: 1.6mm; }
  .k { background: ${C.blueSoft}; border-radius: 1.6mm; padding: 2mm 2.3mm; font-size: 8pt; line-height: 1.25; }
  .k b { display: block; font: 800 14.5pt/1.08 Montserrat; color: ${C.blueText}; margin-bottom: .5mm; }
  .k.r { background: ${C.redSoft}; } .k.r b { color: ${C.redText}; }
  .sb { display: grid; grid-template-columns: 31mm 1fr 8mm; gap: 1.4mm; align-items: center; font-size: 8.5pt; margin-top: 1mm; }
  .sb .tr { background: #EEF2F8; border-radius: .7mm; } .sb i { display: block; height: 2.7mm; border-radius: .7mm; }
  .sb b { text-align: right; }
  .apil { display: flex; height: 5.2mm; border-radius: .9mm; overflow: hidden; color: #fff; font: 700 7pt/5.2mm Inter; text-align: center; margin-top: 1mm; }
  ul.l { list-style: none; } ul.l li { padding-left: 3mm; position: relative; margin-top: .9mm; }
  ul.l li::before { content: ""; position: absolute; left: 0; top: 1.25mm; width: 1.3mm; height: 1.3mm; border-radius: 50%; background: var(--ac); }
  .cv-specs { font-size: 8.8pt; line-height: 1.32; margin-bottom: 7mm; }
  .cv-specs div { display: grid; grid-template-columns: 17mm 1fr; padding: .9mm 0; border-top: .2mm solid rgba(255,255,255,.45); }
  .cv-specs b { font-family: Montserrat; font-size: 7.6pt; }
  .am { width: 100%; border-collapse: collapse; font-size: 8pt; line-height: 1.26; }
  .am th { font: 700 6.6pt/1.2 Montserrat; letter-spacing: .5pt; text-transform: uppercase; color: var(--at); text-align: left; padding-bottom: .8mm; }
  .am td { padding: .85mm 0; border-top: .2mm solid ${C.line}; vertical-align: top; }
  .am td:first-child { font-weight: 700; color: ${C.navy}; padding-right: 2mm; width: 40%; }
  .par { display: flex; flex-wrap: wrap; gap: 1mm; }
  .par span { background: ${C.blueSoft}; color: ${C.blueText}; border-radius: 1mm; padding: .5mm 1.4mm; font-size: 7.4pt; font-weight: 600; }
  .ley { display: flex; flex-wrap: wrap; gap: .6mm 2.4mm; font-size: 7.4pt; margin-top: 1mm; }
  .ley i { display: inline-block; width: 2.2mm; height: 2.2mm; border-radius: .5mm; margin-right: .8mm; vertical-align: -.2mm; }
`;

export function hojas(modo) {
  const solapa = `
    <div class="ey">Ciberseguridad</div>
    <div class="h1">Qué se protege y de quién</div>
    <div class="p">Electrocardiogramas, diagnósticos, recetas e identidad de pacientes: datos personales sensibles. Se fijó un grado «reforzado» con la <span style="white-space:nowrap">NOM-024-SSA3-2012</span> como referencia.</div>
    <table class="am" style="margin-top:2.2mm">
      <tr><th>Amenaza</th><th>Control</th></tr>
      ${amenaza("Robo de la contraseña", "Segundo factor TOTP; 5 códigos erróneos bloquean 15 minutos")}
      ${amenaza("Base de datos filtrada", "Contraseñas con scrypt; secretos TOTP con AES-256-GCM")}
      ${amenaza("Token robado", "Vida de 15 minutos")}
      ${amenaza("Activar la cuenta de otro", "Código de activación de un solo uso, 7 días")}
      ${amenaza("Ver datos ajenos", "Autorización por recurso en cada consulta")}
      ${amenaza("Imagen expuesta por URL", "Enlace firmado de 10 minutos ligado al estudio")}
      ${amenaza("Llamar directo a la IA", "Sin entrada pública y clave de servicio")}
      ${amenaza("Prediagnóstico sin revisar", "El servidor no se lo envía al paciente")}
      ${amenaza("Credenciales de demostración", "El backend no arranca en producción")}
      ${amenaza("Acción sin responsable", "Bitácora con autor, fecha y acción")}
    </table>
    <div class="h2" style="margin-top:3mm">Ocho paradigmas</div>
    <div class="par"><span>Seguridad desde el diseño</span><span>Defensa en profundidad</span><span>El backend, única frontera</span><span>Mínimo privilegio</span><span>Fallar cerrado</span><span>Privacidad desde el diseño</span><span>Trazabilidad</span><span>Humano en el ciclo</span></div>
    <div class="grow"></div>
    <div class="caja"><b>Marcos.</b> NOM-024-SSA3-2012, LFPDPPP, OWASP Top 10 (2021), RFC 6238 para el código TOTP, RFC 7519 para el JWT y NIST SP 800-63B para los intentos.</div>`;

  const contra = `
    <div class="ey">Ciberseguridad</div>
    <div class="h1">Lo que se revisó y lo que falta</div>
    <div class="compacto">El 24 y el 27 de septiembre se revisaron el código de los cuatro componentes, nginx, los Dockerfile, el CI y todo el historial de git, con <i>npm audit</i> y peticiones de sólo lectura al sistema publicado. Vara: OWASP Top 10 y NIST SP 800-63B.</div>
    <table class="t" style="margin-top:1.8mm">
      <tr><td>IA desde internet</td><td>404: no es alcanzable</td></tr>
      <tr><td>HTTP al backend</td><td>301 a HTTPS</td></tr>
      <tr><td>CORS ajeno</td><td>El navegador bloquea la llamada</td></tr>
      <tr><td>Datos ajenos</td><td>Toda ruta de paciente pasa por el control de acceso</td></tr>
      <tr><td>SQL y secretos</td><td>Consultas parametrizadas; ningún secreto en git</td></tr>
    </table>
    <div class="h2" style="margin-top:2.8mm">28 brechas, ninguna crítica</div>
    ${brechas()}
    <div class="compacto" style="margin-top:1.4mm"><b>Antes de un piloto:</b> sesiones que no se pueden revocar, sin límite de intentos en la contraseña, sin encabezados de seguridad y PostgreSQL abierto a cualquier servicio de Azure. La firma de recetas es simple; la NOM-024 pide avanzada.</div>
    <div class="compacto" style="margin-top:1.4mm"><b>Pruebas:</b> cada control tiene una prueba automática que falla si desaparece, y una prueba de humo revisa cada despliegue. No se hizo prueba de penetración.</div>
    <div class="grow"></div>
    ${creditos()}
    <div class="fuente" style="margin-top:1.6mm">Prototipo académico; no es un dispositivo médico certificado. Datos: Khan y Hussain (2021). Modelo: Chen y Guestrin (2016). Características: Makowski et al. (2021).</div>`;

  const cubierta = portada({
    ac, titulo: "Ficha técnica",
    sub: "Inteligencia artificial y ciberseguridad: de la foto de un ECG a un prediagnóstico que el médico valida, con los datos del paciente protegidos.",
    etiqueta: "Ingeniería",
    extra: `<div class="cv-specs">
      <div><b>Entrada</b><span>Foto de una hoja impresa</span></div>
      <div><b>Salida</b><span>4 clases, mediciones y evidencia</span></div>
      <div><b>Decide</b><span>El médico (HITL)</span></div>
      <div><b>Acceso</b><span>Contraseña y código TOTP</span></div>
      <div><b>Corre en</b><span>Azure, 3.1 s por foto en CPU</span></div></div>`,
  });

  const lector = `
    <div class="ey">Servicio de IA</div>
    <div class="h1">Del píxel al milivoltio</div>
    ${paso(1, "Cuadrícula", "Autocorrelación 2D en bloques de 128 px: da periodo, ángulo y prueba de identidad.")}
    ${paso(2, "Enderezado y escala", "Giro y px/mm medidos en la retícula.")}
    ${paso(3, "Tinta", "Contraste relativo contra el papel estimado con un cierre morfológico; resiste sombras.")}
    ${paso(4, "Trazo", "Programación dinámica tipo Viterbi, O(W·S²), con W ≈ 2&nbsp;000 columnas.")}
    ${paso(5, "Formato", "3×4 con 0 a 3 tiras de ritmo y 6×2 con 0 a 2, por filas y marcas impresas.")}
    ${paso(6, "Ganancia", "Pulso de calibración a 10, 5, 20 y 2.5 mm/mV, con dos filas testigo.")}
    ${paso(7, "Señal", "12 derivaciones y ritmo en mV contra s.")}
    ${paso(8, "Mediciones", "FC, PR, QRS, QT, QTc (Bazett, Hodges, Fridericia) y ejes.")}
    ${paso(9, "Clasificación", "299 características (23 × 13 señales, NeuroKit2) y XGBoost: 1&nbsp;600 árboles, profundidad 4, η = 0.05, pesos por clase; 1.5&nbsp;MB y 13&nbsp;ms.")}
    <div class="grow"></div>
    <div class="caja"><b>Falla cerrado.</b> Sin papel, sin filas, filas cortadas o formato dudoso: responde 422 con el motivo y sin predicción.<br><b>Banco sintético.</b> 120 hojas: 69 leídas, 65 en su formato y 4 mal nombradas; error mediano de FC de 1.1 lpm.</div>`;

  const sistema = `
    <div class="ey">Sistema</div>
    <div class="h1">Arquitectura y fronteras</div>
    ${arquitectura()}
    <div class="compacto" style="margin-top:1.6mm">La frontera de confianza es el backend: sólo él tiene credenciales para la base, los archivos y la IA.</div>
    <table class="t" style="margin-top:1.4mm">
      <tr><td>Sesión</td><td>JWT HS256 de 15 min; renovación de 7 días</td></tr>
      <tr><td>Segundo factor</td><td>TOTP de 6 dígitos y 30 s, programado sobre <i>node:crypto</i></td></tr>
      <tr><td>Contraseñas</td><td>scrypt con sal de 16 B; 8 caracteres o más</td></tr>
      <tr><td>Secretos</td><td>AES-256-GCM; claves fuera del repositorio</td></tr>
      <tr><td>Entrada</td><td>Esquemas zod y SQL parametrizado</td></tr>
      <tr><td>Archivos</td><td>Identidad administrada; fotos borradas a los 90 días</td></tr>
    </table>
    <div class="grow"></div>
    <div class="caja"><b>Mínimo privilegio.</b> El médico ve sólo a sus pacientes, el administrador no abre expedientes y la IA no recibe tráfico de internet.</div>`;

  const res = `
    <div class="ey">Resultados sin fuga</div>
    <div class="h1">Lo medido</div>
    <div class="ks">
      <div class="k"><b>0.903</b>exactitud ± 0.019, CV 5×5, 490 ECG</div>
      <div class="k"><b>0.987</b>ROC-AUC macro</div>
      <div class="k r"><b>0.60</b>sensibilidad MI: 18 de 30</div>
      <div class="k"><b>14 / 18</b>hojas reales leídas; 2 de 2 no ECG rechazadas</div>
    </div>
    <div class="h2">Sensibilidad por clase</div>
    ${barra("Latido anormal", 0.95)}${barra("Normal", 0.95)}${barra("Historial de infarto", 0.81)}${barra("Infarto agudo", 0.60, C.red)}
    <div class="h2">Contra lo impreso por el equipo</div>
    <table class="t">
      <tr><td>FC</td><td>±3 lpm en 6 de 7 fotos</td></tr>
      <tr><td>QRS</td><td>hasta 11 ms de diferencia</td></tr>
      <tr><td>QT</td><td>de 10 a 69 ms más corto</td></tr>
      <tr><td>Eje QRS</td><td>dentro de 16° en 5 de 6 casos</td></tr>
      <tr><td>Tiempo</td><td>3.1 s de media por foto (2.1 a 4.6)</td></tr>
    </table>
    <div class="h2">512 pruebas automatizadas</div>
    <div class="apil"><div style="width:29.3%;background:${C.blue}">IA 150</div><div style="width:43.4%;background:${C.green}">API 222</div><div style="width:13.5%;background:${C.navy}">Web 69</div><div style="width:13.8%;background:${C.gray}">App 71</div></div>
    <div style="margin-top:1mm;font-size:8.5pt">GitHub Actions: 8 trabajos, en verde desde el 5 de octubre.</div>
    <div class="grow"></div>
    <div class="caja"><b>La lección.</b> 927 imágenes eran 490 ECG. Partir por imagen dio 0.97; partir por archivo, 0.90.</div>`;

  return [
    hoja({ anchos: EXTERIOR, modo, rotulo: "Ingeniería · exterior", paneles: [
      { html: solapa }, { html: contra },
      { html: cubierta, bg: ac, cls: "cv", decor: decorPortada(ac) },
    ] }),
    hoja({ anchos: INTERIOR, modo, rotulo: "Ingeniería · interior", marcas: true, tira: { h: 20, base: 14.5 }, paneles: [
      { html: lector }, { html: sistema }, { html: res },
    ] }),
  ];
}
