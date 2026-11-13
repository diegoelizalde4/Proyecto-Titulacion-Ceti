// Arma la lona en Figma a partir de SPEC (lo escribe build.mjs arriba de este código).
// Todo queda editable: tarjetas con auto layout, textos reales y figuras vectoriales.
// Escala: 1 px de Figma = 1 pt de la lona, así que el marco de 3402 × 2551 px mide 120 × 90 cm
// y el tamaño de letra que muestra Figma es el tamaño real impreso en puntos.

var FONT_CANDIDATES = {
  inter: [{ family: "Inter", style: "Regular" }],
  interItal: [{ family: "Inter", style: "Italic" }, { family: "Inter", style: "Regular" }],
  interSemi: [{ family: "Inter", style: "Semi Bold" }, { family: "Inter", style: "SemiBold" }, { family: "Inter", style: "Medium" }],
  interBold: [{ family: "Inter", style: "Bold" }],
  interBoldItal: [{ family: "Inter", style: "Bold Italic" }, { family: "Inter", style: "BoldItalic" }, { family: "Inter", style: "Bold" }],
  montBold: [{ family: "Montserrat", style: "Bold" }, { family: "Inter", style: "Bold" }],
  montXBold: [{ family: "Montserrat", style: "ExtraBold" }, { family: "Montserrat", style: "Extra Bold" },
              { family: "Montserrat", style: "Bold" }, { family: "Inter", style: "Extra Bold" }, { family: "Inter", style: "Bold" }],
};
var F = {};

async function loadFonts() {
  var keys = Object.keys(FONT_CANDIDATES);
  for (var k = 0; k < keys.length; k++) {
    var list = FONT_CANDIDATES[keys[k]];
    for (var i = 0; i < list.length; i++) {
      try { await figma.loadFontAsync(list[i]); F[keys[k]] = list[i]; break; } catch (e) { /* siguiente opción */ }
    }
    if (!F[keys[k]]) F[keys[k]] = F.inter;
  }
}

function rgb(hex) {
  var n = parseInt(hex.slice(1), 16);
  return { r: ((n >> 16) & 255) / 255, g: ((n >> 8) & 255) / 255, b: (n & 255) / 255 };
}
function solid(hex) { return { type: "SOLID", color: rgb(hex) }; }

function parseRuns(s) {
  var out = [], re = /\*\*(.+?)\*\*|\*(.+?)\*|\^\^(.+?)\^\^/g, last = 0, m;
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

var FLAGS = { inter: {}, interItal: { i: true }, interSemi: {}, interBold: { b: true }, interBoldItal: { b: true, i: true } };
function fontFor(base, r) {
  if (!FLAGS[base]) return base;               // Montserrat: sin variantes dentro del texto
  var b = FLAGS[base].b || r.b, i = FLAGS[base].i || r.i;
  if (b && i) return "interBoldItal";
  if (b) return "interBold";
  if (i) return "interItal";
  return base;
}

function text(str, st, opts) {
  opts = opts || {};
  var t = figma.createText();
  t.fontName = F[st.font];
  var rs = parseRuns(str);
  t.characters = rs.map(function (r) { return r.text; }).join("");
  t.fontSize = st.size;
  t.lineHeight = { value: Math.round(st.size * (st.lh || 1.2) * 100) / 100, unit: "PIXELS" };
  if (st.ls) t.letterSpacing = { value: st.ls, unit: "PIXELS" };
  if (st.upper) t.textCase = "UPPER";
  t.fills = [solid(opts.color || st.color || "#000000")];
  if (opts.align) t.textAlignHorizontal = opts.align;
  var i = 0;
  rs.forEach(function (r) {
    var j = i + r.text.length;
    if (j > i) {
      var fk = fontFor(st.font, r);
      if (fk !== st.font) t.setRangeFontName(i, j, F[fk]);
      if (r.red) t.setRangeFills(i, j, [solid(st.accent || SPEC.C.red)]);
    }
    i = j;
  });
  t.name = opts.name || t.characters.slice(0, 40);
  return t;
}

function autoFrame(name, dir, o) {
  o = o || {};
  var f = figma.createFrame();
  f.name = name;
  f.layoutMode = dir;
  f.fills = o.fill ? [solid(o.fill)] : [];
  f.itemSpacing = o.gap || 0;
  f.paddingLeft = f.paddingRight = o.px || 0;
  f.paddingTop = f.paddingBottom = o.py || 0;
  if (o.radius) f.cornerRadius = o.radius;
  f.primaryAxisSizingMode = "AUTO";
  f.counterAxisSizingMode = "AUTO";
  f.clipsContent = false;
  return f;
}

// Texto que ocupa todo el ancho de su contenedor y crece hacia abajo.
function para(parent, str, st, opts) {
  var t = text(str, st, opts);
  t.resize(400, Math.max(1, t.height));
  t.textAutoResize = "HEIGHT";
  parent.appendChild(t);
  t.layoutSizingHorizontal = "FILL";
  return t;
}

// Papel milimétrico y trazo de ECG del encabezado (misma fórmula que build.mjs).
function gridSvg() {
  var W = SPEC.W, H = SPEC.HEADER_H, minor = "", major = "", x, y;
  for (x = 0; x <= W; x += 16) { if (x % 80) minor += "M" + x + " 0V" + H; else major += "M" + x + " 0V" + H; }
  for (y = 0; y <= H; y += 16) { if (y % 80) minor += "M0 " + y + "H" + W; else major += "M0 " + y + "H" + W; }
  return '<svg xmlns="http://www.w3.org/2000/svg" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + " " + H + '">' +
    '<path d="' + minor + '" stroke="' + SPEC.ECG.minor + '" stroke-width="1.5" fill="none"/>' +
    '<path d="' + major + '" stroke="' + SPEC.ECG.major + '" stroke-width="2.5" fill="none"/></svg>';
}
function ecgSvg() {
  var E = SPEC.ECG, W = SPEC.W, H = SPEC.HEADER_H, pts = [], x;
  function g(t, c, w, a) { return a * Math.exp(-((t - c) * (t - c)) / (2 * w * w)); }
  function wave(t) {
    return g(t, 0.18, 0.025, 0.12) - g(t, 0.285, 0.008, 0.14) + g(t, 0.31, 0.009, 1.0) -
           g(t, 0.335, 0.009, 0.3) + g(t, 0.56, 0.045, 0.26);
  }
  for (x = 0; x <= W; x += 3) pts.push(x + " " + (E.base - E.amp * wave(((x + E.shift) % E.beat) / E.beat)).toFixed(1));
  var d = "M" + pts.join(" L");
  return '<svg xmlns="http://www.w3.org/2000/svg" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + " " + H + '">' +
    '<path d="' + d + '" stroke="' + E.glow + '" stroke-width="16" fill="none" stroke-linejoin="round" stroke-linecap="round"/>' +
    '<path d="' + d + '" stroke="' + E.line + '" stroke-width="5" fill="none" stroke-linejoin="round" stroke-linecap="round"/></svg>';
}

function figure(parent, f, name) {
  var fr = figma.createFrame();
  fr.name = name;
  fr.fills = [];
  fr.clipsContent = false;
  parent.appendChild(fr);
  fr.resize(f.w, f.h);
  var v = figma.createNodeFromSvg(f.svg);
  v.name = "Formas";
  v.fills = [];
  fr.appendChild(v);
  v.x = 0; v.y = 0;
  f.labels.forEach(function (l) {
    var t = text(l.t, { font: l.font, size: l.size, lh: 1.15, color: l.color },
                 { align: l.align.toUpperCase(), name: l.t.slice(0, 30) });
    fr.appendChild(t);
    t.textAutoResize = "NONE";
    t.resize(l.w, l.h);
    t.textAlignVertical = "CENTER";
    t.x = l.x; t.y = l.y;
  });
  return fr;
}

function block(parent, b) {
  var TS = SPEC.TS, L = SPEC.L, C = SPEC.C;
  if (b.t === "p") return para(parent, b.text, TS.body, { name: "Párrafo" });
  if (b.t === "sub") return para(parent, b.text, TS.sub, { name: "Subtítulo" });

  if (b.t === "list" || b.t === "hyp") {
    var list = autoFrame(b.t === "list" ? "Objetivos específicos" : "Hipótesis", "VERTICAL", { gap: L.listGap });
    parent.appendChild(list);
    list.layoutSizingHorizontal = "FILL";
    var items = b.t === "list" ? b.items.map(function (t, i) { return [String(i + 1), t]; }) : b.items;
    items.forEach(function (it) {
      var row = autoFrame("Elemento " + it[0], "HORIZONTAL", { gap: L.liGap });
      list.appendChild(row);
      row.layoutSizingHorizontal = "FILL";
      row.counterAxisAlignItems = "MIN";
      var badge = autoFrame("Viñeta " + it[0], "HORIZONTAL", { fill: b.t === "list" ? C.navy : C.red, radius: 19 });
      row.appendChild(badge);
      badge.primaryAxisSizingMode = "FIXED";
      badge.counterAxisSizingMode = "FIXED";
      badge.resize(b.t === "list" ? 38 : 54, 38);
      badge.primaryAxisAlignItems = "CENTER";
      badge.counterAxisAlignItems = "CENTER";
      var bt = text(it[0], TS.badge);
      badge.appendChild(bt);
      bt.textAutoResize = "WIDTH_AND_HEIGHT";
      para(row, it[1], TS.li, { name: "Texto " + it[0] });
    });
    return list;
  }

  if (b.t === "tiles") {
    var wrap = autoFrame("Indicadores", "VERTICAL", { gap: L.rowGap });
    parent.appendChild(wrap);
    wrap.layoutSizingHorizontal = "FILL";
    for (var i = 0; i < b.items.length; i += b.cols) {
      var row = autoFrame("Fila", "HORIZONTAL", { gap: L.rowGap });
      wrap.appendChild(row);
      row.layoutSizingHorizontal = "FILL";
      b.items.slice(i, i + b.cols).forEach(function (it) {
        var col = SPEC.SOFT[it.c];
        var tile = autoFrame("Indicador " + it.v, "VERTICAL",
                             { gap: L.tileGap, px: L.tilePadX, py: L.tilePadY, fill: col[0], radius: 14 });
        row.appendChild(tile);
        tile.layoutSizingHorizontal = "FILL";
        tile.layoutAlign = "STRETCH";
        para(tile, it.v, b.small ? TS.tileVs : TS.tileV, { color: col[1], name: "Valor" });
        para(tile, it.l, TS.tileL, { name: "Descripción" });
      });
    }
    return wrap;
  }

  if (b.t === "chips") {
    var crow = autoFrame("Contraste de hipótesis", "HORIZONTAL", { gap: L.chipGap });
    parent.appendChild(crow);
    crow.counterAxisAlignItems = "CENTER";
    crow.appendChild(text(b.label, TS.chipL));
    b.items.forEach(function (c) {
      var col = SPEC.CHIP[c.c];
      var chip = autoFrame(c.t, "HORIZONTAL", { px: L.chipPadX, py: L.chipPadY, fill: col[0], radius: 999 });
      crow.appendChild(chip);
      chip.appendChild(text(c.t, TS.chip, { color: col[1] }));
    });
    return crow;
  }

  if (b.t === "figure") {
    var fw = autoFrame("Figura 1", "VERTICAL", { gap: L.figGap });
    parent.appendChild(fw);
    fw.layoutSizingHorizontal = "FILL";
    fw.counterAxisAlignItems = "CENTER";
    figure(fw, b.fig, "Diagrama del proceso");
    para(fw, b.caption, TS.caption, { align: "CENTER", name: "Pie de figura" });
    return fw;
  }

  if (b.t === "figrow") {
    var fr = autoFrame("Figuras 2 y 3", "HORIZONTAL", { gap: L.figrowGap });
    parent.appendChild(fr);
    fr.layoutSizingHorizontal = "FILL";
    fr.primaryAxisAlignItems = "CENTER";
    fr.counterAxisAlignItems = "MIN";
    b.figs.forEach(function (f, k) {
      var col = autoFrame("Figura " + (k + 2), "VERTICAL", { gap: L.figcolGap });
      fr.appendChild(col);
      col.resize(f.fig.w, 10);              // resize() fija ambos ejes: el alto vuelve a ajustarse al contenido
      col.counterAxisSizingMode = "FIXED";
      col.primaryAxisSizingMode = "AUTO";
      if (f.title) para(col, f.title, SPEC.TS.figTitle, { align: "CENTER", name: "Título de figura" });
      figure(col, f.fig, k === 0 ? "Matriz de confusión" : "Datos por clase");
      para(col, f.caption, TS.caption, { name: "Pie de figura" });
    });
    return fr;
  }

  // Versión 2: cuatro resultados en palabras de todos, cada uno con su pictograma.
  if (b.t === "stories") {
    var sw = autoFrame("Resultados en palabras de todos", "VERTICAL", { gap: L.storyGap });
    parent.appendChild(sw);
    sw.layoutSizingHorizontal = "FILL";
    for (var s = 0; s < b.items.length; s += 2) {
      var srow = autoFrame("Fila", "HORIZONTAL", { gap: L.storyGap });
      sw.appendChild(srow);
      srow.layoutSizingHorizontal = "FILL";
      b.items.slice(s, s + 2).forEach(function (it) {
        var col = SPEC.SOFT[it.c];
        var st = autoFrame("Resultado " + it.v, "HORIZONTAL",
                           { gap: L.storyInner, px: L.storyPad, py: L.storyPad, fill: col[0], radius: 16 });
        srow.appendChild(st);
        st.layoutSizingHorizontal = "FILL";
        st.layoutAlign = "STRETCH";
        st.counterAxisAlignItems = "CENTER";
        var pic = figma.createNodeFromSvg(it.pic);
        pic.rescale(L.picSize / pic.width);
        pic.name = "Pictograma";
        pic.fills = [];
        st.appendChild(pic);
        var tx = autoFrame("Texto", "VERTICAL", { gap: L.storyText });
        st.appendChild(tx);
        tx.layoutSizingHorizontal = "FILL";
        para(tx, it.v, TS.storyV, { color: col[1], name: "Cifra" });
        para(tx, it.t, TS.storyT, { name: "Qué significa" });
        para(tx, it.n, TS.storyN, { name: "Nota" });
      });
    }
    return sw;
  }

  // Versión 2: tabla de objetivos con su estado.
  if (b.t === "objtable") {
    var tb = autoFrame("Tabla de objetivos", "VERTICAL", { gap: L.objRowGap });
    parent.appendChild(tb);
    tb.layoutSizingHorizontal = "FILL";
    var orow = function (name, fill, py) {
      var r = autoFrame(name, "HORIZONTAL", { gap: L.objGap, px: L.objPadX, py: py, fill: fill, radius: 12 });
      tb.appendChild(r);
      r.layoutSizingHorizontal = "FILL";
      r.counterAxisAlignItems = "CENTER";
      return r;
    };
    var ocell = function (r, w, name) {
      var c = autoFrame(name, "HORIZONTAL", {});
      r.appendChild(c);
      c.resize(w, 10);                      // resize() fija ambos ejes: el alto vuelve a ajustarse
      c.primaryAxisSizingMode = "FIXED";
      c.counterAxisSizingMode = "AUTO";
      c.counterAxisAlignItems = "CENTER";
      return c;
    };
    var hr = orow("Encabezado de tabla", null, 0);
    b.head.forEach(function (h, k) { para(ocell(hr, b.widths[k], "Columna " + (k + 1)), h || " ", TS.thead, { name: h || "Clave" }); });
    b.rows.forEach(function (r, i) {
      var row = orow("Objetivo " + r[0], i % 2 ? null : C.navySoft, L.objPadY);
      var kc = ocell(row, b.widths[0], "Clave");
      var badge = autoFrame("Viñeta " + r[0], "HORIZONTAL", { fill: C.navy, radius: 19 });
      kc.appendChild(badge);
      badge.resize(38, 38);
      badge.primaryAxisSizingMode = "FIXED";
      badge.counterAxisSizingMode = "FIXED";
      badge.primaryAxisAlignItems = "CENTER";
      badge.counterAxisAlignItems = "CENTER";
      var bt = text(r[0], TS.badge);
      badge.appendChild(bt);
      bt.textAutoResize = "WIDTH_AND_HEIGHT";
      para(ocell(row, b.widths[1], "Objetivo"), r[1], TS.tobj, { name: "Objetivo" });
      para(ocell(row, b.widths[2], "Lo logrado"), r[2], TS.tres, { name: "Lo logrado" });
      var sc = ocell(row, b.widths[3], "Estado");
      sc.primaryAxisAlignItems = "CENTER";
      var est = SPEC.ESTADO[r[3]], col = SPEC.CHIP[est[0]];
      var chip = autoFrame(est[1], "HORIZONTAL", { px: L.chipPadX, py: L.chipPadY, fill: col[0], radius: 999 });
      sc.appendChild(chip);
      chip.appendChild(text(est[1], TS.chip, { color: col[1] }));
    });
    return tb;
  }

  // Versión 2: logos de las tecnologías. Cada uno va en un hueco «Logo <nombre>» de 58 × 58; si el
  // SVG no viene en SPEC (conector), se sube aparte y se acomoda con placeLogo().
  if (b.t === "logos") {
    var lw = autoFrame("Logos de tecnologías", "VERTICAL", { gap: L.logoRowGap });
    parent.appendChild(lw);
    lw.layoutSizingHorizontal = "FILL";
    for (var g = 0; g < b.items.length; g += b.cols) {
      var lrow = autoFrame("Fila", "HORIZONTAL", { gap: 0 });
      lw.appendChild(lrow);
      lrow.layoutSizingHorizontal = "FILL";
      b.items.slice(g, g + b.cols).forEach(function (it) {
        var cell = autoFrame(it.l, "VERTICAL", { gap: L.logoGap });
        lrow.appendChild(cell);
        cell.layoutSizingHorizontal = "FILL";
        cell.counterAxisAlignItems = "CENTER";
        var ph = figma.createFrame();
        ph.name = "Logo " + it.l;
        ph.fills = [];
        ph.clipsContent = false;
        ph.resize(L.logoSize, L.logoSize);
        cell.appendChild(ph);
        if (it.svg) placeLogo(ph, figma.createNodeFromSvg(it.svg));
        para(cell, it.l, TS.logoL, { align: "CENTER", name: "Nombre" });
      });
    }
    return lw;
  }

  if (b.t === "refs") {
    var rw = autoFrame("Lista de referencias", "VERTICAL", { gap: L.refsGap });
    parent.appendChild(rw);
    rw.layoutSizingHorizontal = "FILL";
    b.items.forEach(function (r) { para(rw, r, b.small ? TS.refsS : TS.refs, { name: r.slice(0, 30) }); });
    return rw;
  }
  throw new Error("Bloque desconocido: " + b.t);
}

// Escala un logo para que quepa en su hueco y lo centra.
function placeLogo(ph, n) {
  n.name = "Logo";
  n.rescale(Math.min(ph.width / n.width, ph.height / n.height));
  ph.appendChild(n);
  n.x = Math.round((ph.width - n.width) / 2);
  n.y = Math.round((ph.height - n.height) / 2);
}

function card(root, c) {
  var L = SPEC.L;
  var f = figma.createFrame();
  root.appendChild(f);
  f.name = c.name;
  f.layoutMode = "VERTICAL";
  // Primero el alto se ajusta al contenido para medirlo con las fuentes de Figma; después
  // fitColumns() fija la altura de cada tarjeta y reparte el espacio sobrante de la columna.
  f.resize(c.w, c.h);
  f.counterAxisSizingMode = "FIXED";
  f.primaryAxisSizingMode = "AUTO";
  f.x = c.x; f.y = c.y;
  // El borde va por dentro y no ocupa espacio en Figma; se suma al relleno para igualar el HTML.
  f.paddingLeft = f.paddingRight = L.padX + L.border;
  f.paddingTop = L.padT + L.border;
  f.paddingBottom = L.padB + L.border;
  f.itemSpacing = L.cardGap;
  f.cornerRadius = L.radius;
  f.fills = [solid("#FFFFFF")];
  f.strokes = [solid(SPEC.C.border)];
  f.strokeWeight = L.border;
  f.strokeAlign = "INSIDE";
  f.clipsContent = false;
  if (c.title) {
    var hd = autoFrame("Encabezado", "VERTICAL", { gap: L.hdGap });
    f.appendChild(hd);
    hd.layoutSizingHorizontal = "FILL";
    hd.counterAxisAlignItems = "CENTER";
    var t = text(c.title, SPEC.TS.h2, { name: "Título de sección" });
    hd.appendChild(t);
    t.textAutoResize = "WIDTH_AND_HEIGHT";
    var bar = figma.createRectangle();
    bar.name = "Subrayado";
    bar.resize(90, 7);
    bar.cornerRadius = 4;
    bar.fills = [solid(SPEC.C.red)];
    hd.appendChild(bar);
  }
  var body = autoFrame("Contenido", "VERTICAL", { gap: L.bodyGap });
  f.appendChild(body);
  body.layoutSizingHorizontal = "FILL";
  body.primaryAxisAlignItems = "CENTER";
  c.blocks.forEach(function (b) { block(body, b); });
  return f;
}

// Reparte la altura de cada columna como build.mjs. Si una columna no cabe con las métricas de
// Figma, baja 1 pt el texto corrido de esa columna (hasta 3 veces) y vuelve a medir.
function fitColumns(nodes) {
  var report = [];
  for (var col = 0; col < 3; col++) {
    var idx = [];
    SPEC.cards.forEach(function (c, i) { if (c.col === col) idx.push(i); });
    if (!idx.length) continue;              // columna que arma otra llamada del conector
    var avail = SPEC.BODY_H - SPEC.GAP * (idx.length - 1), shrink = 0, nat, left;
    for (;;) {
      nat = idx.map(function (i) { return Math.ceil(nodes[i].height); });
      left = avail - nat.reduce(function (a, b) { return a + b; }, 0);
      if (left >= 0 || shrink >= 3) break;
      shrink++;
      idx.forEach(function (i) {
        nodes[i].findAll(function (n) { return n.type === "TEXT"; }).forEach(function (t) {
          if (t.fontSize >= 19 && t.fontSize <= 30 && t.textAutoResize === "HEIGHT") {
            var ratio = t.lineHeight.value / t.fontSize;
            t.fontSize = t.fontSize - 1;
            t.lineHeight = { value: Math.round(t.fontSize * ratio * 100) / 100, unit: "PIXELS" };
          }
        });
      });
    }
    var extra = Math.floor(left / idx.length), y = SPEC.BODY_Y;
    idx.forEach(function (i, k) {
      var h = k === idx.length - 1 ? SPEC.BODY_Y + SPEC.BODY_H - y : nat[k] + extra;
      var n = nodes[i];
      n.resize(SPEC.cards[i].w, h);
      n.primaryAxisSizingMode = "FIXED";
      n.counterAxisSizingMode = "FIXED";
      n.y = y;
      n.children[n.children.length - 1].layoutSizingVertical = "FILL";
      y += h + SPEC.GAP;
    });
    report.push({ columna: col + 1, sobrante: left, letraReducida: shrink });
  }
  return report;
}

function header(root) {
  var S = SPEC, C = S.C;
  var h = figma.createFrame();
  h.name = "Encabezado";
  root.appendChild(h);
  h.resize(S.W, S.HEADER_H);
  h.x = 0; h.y = 0;
  h.fills = [solid(C.navy)];
  h.clipsContent = true;

  var grid = figma.createNodeFromSvg(gridSvg());
  grid.name = "Papel milimétrico";
  grid.fills = [];
  h.appendChild(grid);
  grid.x = 0; grid.y = 0;
  var ecg = figma.createNodeFromSvg(ecgSvg());
  ecg.name = "Trazo de ECG";
  ecg.fills = [];
  h.appendChild(ecg);
  ecg.x = 0; ecg.y = 0;

  function tile(name, x, gap) {
    var t = autoFrame(name, "VERTICAL", { fill: "#FFFFFF", radius: 26, gap: gap || 0 });
    h.appendChild(t);
    t.primaryAxisSizingMode = "FIXED";
    t.counterAxisSizingMode = "FIXED";
    t.resize(S.TILE.s, S.TILE.s);
    t.x = x; t.y = S.TILE.y;
    t.primaryAxisAlignItems = "CENTER";
    t.counterAxisAlignItems = "CENTER";
    return t;
  }
  var t1 = tile("Logo CETI", S.TILE.x);
  var r = figma.createRectangle();
  r.name = "CETI";
  r.resize(282, Math.round(282 * 255 / 330));
  t1.appendChild(r);
  try {
    if (!S.cetiPng) throw new Error("sin logo");   // en el conector el logo se sube aparte
    var img = figma.createImage(figma.base64Decode(S.cetiPng));
    r.fills = [{ type: "IMAGE", imageHash: img.hash, scaleMode: "FIT" }];
    LOGO_OK = true;
  } catch (e) {
    r.fills = [solid("#E9EDF4")];          // hueco para pegar el logo a mano
    LOGO_OK = false;
  }
  LOGO_ID = r.id;

  var t2 = tile("Logo CardioDetect", S.W - S.TILE.x - S.TILE.s, 6);
  var heart = figma.createNodeFromSvg(S.heartSvg);
  heart.name = "Corazón";
  heart.fills = [];
  t2.appendChild(heart);
  var word = text("Cardio^^Detect^^", S.TS.word, { name: "CardioDetect" });
  t2.appendChild(word);
  word.textAutoResize = "WIDTH_AND_HEIGHT";

  var tb = autoFrame("Título y autores", "VERTICAL", { gap: 16 });
  h.appendChild(tb);
  tb.resize(S.titleBox.w, 100);
  tb.counterAxisSizingMode = "FIXED";
  tb.primaryAxisSizingMode = "AUTO";
  tb.x = S.titleBox.x;
  para(tb, S.header.titulo, S.TS.title, { align: "CENTER", name: "Título del proyecto" });
  para(tb, S.header.autores, S.TS.authors, { align: "CENTER", name: "Autores y asesores" });
  para(tb, S.header.centro, S.TS.centro, { align: "CENTER", name: "Institución" });
  tb.y = Math.round(S.TILE.y + (S.TILE.s - tb.height) / 2);
}

function notes(page, root) {
  var t = text("**" + (SPEC.rootName || "Lona CardioDetect").split(" · ")[0] + "**\n" +
    "Tamaño final: 120 × 90 cm (plantilla del CETI: 1.0 a 1.20 m de ancho, 80 a 90 cm de alto).\n" +
    "Escala del marco: 1 px = 1 pt (72 ppi). El tamaño de letra que ves es el tamaño impreso en puntos.\n" +
    "Para imprimir: selecciona el marco y exporta como PDF (sale de 120 × 90 cm con texto vectorial) " +
    "o como PNG a 2x (6804 × 5102 px, 144 ppi).\n" +
    "Las tarjetas usan auto layout: si agregas texto y no cabe, ajusta la altura de la tarjeta.",
    { font: "inter", size: 28, lh: 1.45, color: SPEC.C.navy }, { name: "Notas de impresión" });
  page.appendChild(t);
  t.resize(1100, Math.max(1, t.height));
  t.textAutoResize = "HEIGHT";
  t.x = root.x + root.width + 160;
  t.y = root.y;
  return t;
}

// opts.pageName: crea una página nueva para la lona. opts.rootId: agrega las tarjetas de SPEC a
// una lona ya creada (el conector la arma en dos llamadas por el límite de tamaño del código).
async function main(opts) {
  opts = opts || {};
  await loadFonts();
  var page = figma.currentPage, root, noteNode = null;
  if (opts.rootId) {
    root = await figma.getNodeByIdAsync(opts.rootId);
    page = root.parent;
    await figma.setCurrentPageAsync(page);
    var parts = SPEC.cards.map(function (c) { return card(root, c); });
    return { root: root, notes: null, cards: parts, report: fitColumns(parts), overflow: overflowOf(parts) };
  }
  if (opts.pageName) {
    page = figma.createPage();
    page.name = opts.pageName;
    await figma.setCurrentPageAsync(page);
  }
  root = figma.createFrame();
  root.name = SPEC.rootName || "Lona CardioDetect · 120 × 90 cm";
  page.appendChild(root);
  root.resize(SPEC.W, SPEC.H);
  root.fills = [solid(SPEC.C.bg)];
  root.clipsContent = true;
  var maxX = 0;
  page.children.forEach(function (n) { if (n !== root) maxX = Math.max(maxX, n.x + n.width); });
  root.x = maxX ? maxX + 400 : 0;
  root.y = 0;
  header(root);
  var nodes = SPEC.cards.map(function (c) { return card(root, c); });
  var report = fitColumns(nodes);
  noteNode = notes(page, root);
  page.selection = [root];
  figma.viewport.scrollAndZoomIntoView([root]);
  return { root: root, notes: noteNode, cards: nodes, report: report, overflow: overflowOf(nodes) };
}

function overflowOf(nodes) {
  var overflow = [];
  nodes.forEach(function (n) {
    var body = n.children[n.children.length - 1], need = 0;
    body.children.forEach(function (k) { need += k.height; });
    need += body.itemSpacing * (body.children.length - 1);
    if (need > body.height + 1) overflow.push(n.name + " (" + Math.ceil(need - body.height) + " px)");
  });
  return overflow;
}
var LOGO_OK = false, LOGO_ID = null;
