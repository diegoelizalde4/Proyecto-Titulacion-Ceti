const SPEC = {
"W": 3402,
"H": 2551,
"HEADER_H": 500,
"TILE": {
"x": 64,
"y": 56,
"s": 330
},
"L": {
"border": 2,
"radius": 20,
"padX": 40,
"padT": 30,
"padB": 34,
"cardGap": 22,
"hdGap": 12,
"bodyGap": 20,
"liGap": 16,
"listGap": 14,
"rowGap": 16,
"tilePadX": 20,
"tilePadY": 16,
"tileGap": 6,
"chipGap": 12,
"chipPadX": 18,
"chipPadY": 8,
"figrowGap": 40,
"figcolGap": 14,
"refsGap": 10,
"figGap": 14,
"storyGap": 16,
"storyPad": 12,
"storyInner": 16,
"storyText": 4,
"objGap": 8,
"objPadX": 12,
"objPadY": 7,
"objRowGap": 6,
"logoSize": 50,
"logoGap": 8,
"logoRowGap": 12,
"picSize": 112
},
"TS": {
"body": {
"font": "inter",
"size": 28,
"lh": 1.4,
"color": "#22324A"
},
"h2": {
"font": "montXBold",
"size": 38,
"lh": 1.1,
"ls": 1.5,
"color": "#14233A"
},
"sub": {
"font": "montBold",
"size": 23,
"lh": 1.2,
"ls": 1.4,
"color": "#E5484D",
"upper": true
},
"li": {
"font": "inter",
"size": 27,
"lh": 1.36,
"color": "#22324A"
},
"badge": {
"font": "montXBold",
"size": 21,
"lh": 1,
"color": "#FFFFFF"
},
"tileV": {
"font": "montXBold",
"size": 50,
"lh": 1.05
},
"tileL": {
"font": "inter",
"size": 21,
"lh": 1.3,
"color": "#56657C"
},
"chipL": {
"font": "montBold",
"size": 22,
"lh": 1.2,
"color": "#14233A"
},
"chip": {
"font": "interBold",
"size": 22,
"lh": 1.2
},
"figTitle": {
"font": "montBold",
"size": 24,
"lh": 1.2,
"color": "#14233A"
},
"caption": {
"font": "inter",
"size": 21,
"lh": 1.32,
"color": "#56657C"
},
"refs": {
"font": "inter",
"size": 20,
"lh": 1.32,
"color": "#22324A"
},
"title": {
"font": "montXBold",
"size": 60,
"lh": 1.14,
"color": "#FFFFFF",
"accent": "#FF7377"
},
"authors": {
"font": "interSemi",
"size": 29,
"lh": 1.32,
"color": "#DCE5F2",
"pre": true
},
"tileVs": {
"font": "montXBold",
"size": 40,
"lh": 1.05
},
"storyV": {
"font": "montXBold",
"size": 40,
"lh": 1.05
},
"storyT": {
"font": "interBold",
"size": 23,
"lh": 1.22,
"color": "#14233A"
},
"storyN": {
"font": "inter",
"size": 19,
"lh": 1.28,
"color": "#56657C"
},
"refsS": {
"font": "inter",
"size": 17,
"lh": 1.28,
"color": "#22324A"
},
"thead": {
"font": "montBold",
"size": 18,
"lh": 1.2,
"ls": 1,
"color": "#56657C",
"upper": true
},
"tobj": {
"font": "interSemi",
"size": 22,
"lh": 1.28,
"color": "#14233A"
},
"tres": {
"font": "inter",
"size": 22,
"lh": 1.28,
"color": "#22324A"
},
"logoL": {
"font": "inter",
"size": 19,
"lh": 1.2,
"color": "#56657C"
},
"centro": {
"font": "inter",
"size": 26,
"lh": 1.3,
"color": "#A9B8CE"
},
"word": {
"font": "montXBold",
"size": 44,
"lh": 1.1,
"color": "#14233A",
"accent": "#E5484D"
}
},
"C": {
"navy": "#14233A",
"blue": "#2F6BED",
"blueSoft": "#EAF1FE",
"red": "#E5484D",
"redSoft": "#FDECEC",
"green": "#16A34A",
"greenDark": "#15803D",
"greenSoft": "#E7F7EE",
"amber": "#B45309",
"amberSoft": "#FFF3DC",
"navySoft": "#E9EDF4",
"text": "#22324A",
"text2": "#56657C",
"border": "#D3DDEA",
"bg": "#EEF3F9",
"white": "#FFFFFF",
"gray": "#6A7A93"
},
"SOFT": {
"blue": [
"#EAF1FE",
"#2F6BED"
],
"red": [
"#FDECEC",
"#E5484D"
],
"green": [
"#E7F7EE",
"#16A34A"
],
"navy": [
"#E9EDF4",
"#14233A"
],
"amber": [
"#FFF3DC",
"#B45309"
]
},
"CHIP": {
"green": [
"#E7F7EE",
"#15803D"
],
"amber": [
"#FFF3DC",
"#B45309"
],
"red": [
"#FDECEC",
"#E5484D"
]
},
"ESTADO": {
"ok": [
"green",
"Cumplido"
],
"parcial": [
"amber",
"Parcial"
],
"no": [
"red",
"No cumplido"
]
},
"header": {
"titulo": "^^CardioDetect:^^ plataforma de apoyo al diagnóstico cardiológico que clasifica electrocardiogramas a partir de una fotografía, con validación médica",
"autores": "Elizalde Ortiz Diego Alejandro, Cruz Melendrez Roman Armando, Baca Bravo Diego.\nAsesores: Ruiz Arevalo Aldo Maciel, Baca Bravo Jorge Luis, Cruz Melendrez Dayri Alejandra, Sandoval Alvarez Blanca Ruth",
"centro": "Centro de Enseñanza Técnica Industrial, Plantel Colomos. Nueva Escocia 1885, Guadalajara, Jal."
},
"BODY_Y": 540,
"BODY_H": 1947,
"GAP": 40,
"rootName": "Lona CardioDetect v2 · 120 × 90 cm",
"titleBox": {
"x": 458,
"w": 2486
},
"ECG": {
"base": 448,
"amp": 54,
"beat": 360,
"shift": 120,
"minor": "#202e44",
"major": "#2e3b50",
"glow": "#5d3041",
"line": "#FF5A5F"
},
"heartSvg": "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 512 512\" width=\"190\" height=\"190\"><path fill=\"#E5484D\" d=\"M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z\"/><path fill=\"none\" stroke=\"#FFFFFF\" stroke-width=\"30\" stroke-linecap=\"round\" stroke-linejoin=\"round\" d=\"M86 242H176L204 188L240 322L282 132L314 242H426\"/></svg>",
"cetiPng": "",
"cards": [
{
"col": 1,
"name": "Resultados",
"title": "RESULTADOS",
"blocks": [
{
"t": "stories",
"items": [
{
"pic": "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"150\" height=\"150\" viewBox=\"0 0 150 150\">"+
"<circle cx=\"10.2\" cy=\"10.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"24.6\" cy=\"10.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"39.0\" cy=\"10.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"53.4\" cy=\"10.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"67.8\" cy=\"10.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"82.2\" cy=\"10.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"96.6\" cy=\"10.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"111.0\" cy=\"10.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"125.4\" cy=\"10.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"139.8\" cy=\"10.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"10.2\" cy=\"24.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"24.6\" cy=\"24.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"39.0\" cy=\"24.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"53.4\" cy=\"24.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"67.8\" cy=\"24.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"82.2\" cy=\"24.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"96.6\" cy=\"24.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"111.0\" cy=\"24.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"125.4\" cy=\"24.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"139.8\" cy=\"24.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"10.2\" cy=\"39.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"24.6\" cy=\"39.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"39.0\" cy=\"39.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"53.4\" cy=\"39.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"67.8\" cy=\"39.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"82.2\" cy=\"39.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"96.6\" cy=\"39.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"111.0\" cy=\"39.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"125.4\" cy=\"39.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"139.8\" cy=\"39.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"10.2\" cy=\"53.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"24.6\" cy=\"53.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"39.0\" cy=\"53.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"53.4\" cy=\"53.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"67.8\" cy=\"53.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"82.2\" cy=\"53.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"96.6\" cy=\"53.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"111.0\" cy=\"53.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"125.4\" cy=\"53.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"139.8\" cy=\"53.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"10.2\" cy=\"67.8\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"24.6\" cy=\"67.8\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"39.0\" cy=\"67.8\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"53.4\" cy=\"67.8\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"67.8\" cy=\"67.8\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"82.2\" cy=\"67.8\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"96.6\" cy=\"67.8\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"111.0\" cy=\"67.8\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"125.4\" cy=\"67.8\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"139.8\" cy=\"67.8\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"10.2\" cy=\"82.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"24.6\" cy=\"82.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"39.0\" cy=\"82.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"53.4\" cy=\"82.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"67.8\" cy=\"82.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"82.2\" cy=\"82.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"96.6\" cy=\"82.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"111.0\" cy=\"82.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"125.4\" cy=\"82.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"139.8\" cy=\"82.2\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"10.2\" cy=\"96.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"24.6\" cy=\"96.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"39.0\" cy=\"96.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"53.4\" cy=\"96.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"67.8\" cy=\"96.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"82.2\" cy=\"96.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"96.6\" cy=\"96.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"111.0\" cy=\"96.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"125.4\" cy=\"96.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"139.8\" cy=\"96.6\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"10.2\" cy=\"111.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"24.6\" cy=\"111.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"39.0\" cy=\"111.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"53.4\" cy=\"111.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"67.8\" cy=\"111.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"82.2\" cy=\"111.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"96.6\" cy=\"111.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"111.0\" cy=\"111.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"125.4\" cy=\"111.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"139.8\" cy=\"111.0\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"10.2\" cy=\"125.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"24.6\" cy=\"125.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"39.0\" cy=\"125.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"53.4\" cy=\"125.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"67.8\" cy=\"125.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"82.2\" cy=\"125.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"96.6\" cy=\"125.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"111.0\" cy=\"125.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"125.4\" cy=\"125.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"139.8\" cy=\"125.4\" r=\"5.5\" fill=\"#2F6BED\"/>"+
"<circle cx=\"10.2\" cy=\"139.8\" r=\"5.5\" fill=\"#C9D6F0\"/>"+
"<circle cx=\"24.6\" cy=\"139.8\" r=\"5.5\" fill=\"#C9D6F0\"/>"+
"<circle cx=\"39.0\" cy=\"139.8\" r=\"5.5\" fill=\"#C9D6F0\"/>"+
"<circle cx=\"53.4\" cy=\"139.8\" r=\"5.5\" fill=\"#C9D6F0\"/>"+
"<circle cx=\"67.8\" cy=\"139.8\" r=\"5.5\" fill=\"#C9D6F0\"/>"+
"<circle cx=\"82.2\" cy=\"139.8\" r=\"5.5\" fill=\"#C9D6F0\"/>"+
"<circle cx=\"96.6\" cy=\"139.8\" r=\"5.5\" fill=\"#C9D6F0\"/>"+
"<circle cx=\"111.0\" cy=\"139.8\" r=\"5.5\" fill=\"#C9D6F0\"/>"+
"<circle cx=\"125.4\" cy=\"139.8\" r=\"5.5\" fill=\"#C9D6F0\"/>"+
"<circle cx=\"139.8\" cy=\"139.8\" r=\"5.5\" fill=\"#C9D6F0\"/>"+
"</svg>",
"c": "blue",
"v": "9 de cada 10",
"t": "estudios bien clasificados",
"n": "Probado con 490 electrocardiogramas distintos."
},
{
"pic": "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"150\" height=\"150\" viewBox=\"0 0 150 150\">"+
"<path transform=\"translate(-0.3 36.7) scale(0.0675)\" d=\"M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z\" fill=\"#E5484D\"/>"+
"<path transform=\"translate(28.7 36.7) scale(0.0675)\" d=\"M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z\" fill=\"#E5484D\"/>"+
"<path transform=\"translate(57.7 36.7) scale(0.0675)\" d=\"M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z\" fill=\"#E5484D\"/>"+
"<path transform=\"translate(86.7 36.7) scale(0.0675)\" d=\"M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z\" fill=\"#E5484D\"/>"+
"<path transform=\"translate(115.7 36.7) scale(0.0675)\" d=\"M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z\" fill=\"#E5484D\"/>"+
"<path transform=\"translate(-0.3 76.7) scale(0.0675)\" d=\"M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z\" fill=\"#E5484D\"/>"+
"<path transform=\"translate(28.7 76.7) scale(0.0675)\" d=\"M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z\" fill=\"#F4BFC1\"/>"+
"<path transform=\"translate(57.7 76.7) scale(0.0675)\" d=\"M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z\" fill=\"#F4BFC1\"/>"+
"<path transform=\"translate(86.7 76.7) scale(0.0675)\" d=\"M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z\" fill=\"#F4BFC1\"/>"+
"<path transform=\"translate(115.7 76.7) scale(0.0675)\" d=\"M256 452C256 452 56 334 56 188C56 116 112 62 180 62C214 62 240 78 256 104C272 78 298 62 332 62C400 62 456 116 456 188C456 334 256 452 256 452Z\" fill=\"#F4BFC1\"/>"+
"</svg>",
"c": "red",
"v": "6 de cada 10",
"t": "infartos agudos detectados",
"n": "Por eso el médico revisa cada resultado."
},
{
"pic": "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"150\" height=\"150\" viewBox=\"0 0 150 150\"><rect x=\"14\" y=\"26\" width=\"104\" height=\"80\" rx=\"10\" fill=\"#FFFFFF\" stroke=\"#14233A\" stroke-width=\"5\"/><path d=\"M24 74H44L50 62L58 92L66 44L74 74H108\" fill=\"none\" stroke=\"#E5484D\" stroke-width=\"5\" stroke-linejoin=\"round\" stroke-linecap=\"round\"/><circle cx=\"112\" cy=\"108\" r=\"26\" fill=\"#16A34A\"/><path d=\"M99 108L108 117L126 98\" fill=\"none\" stroke=\"#FFFFFF\" stroke-width=\"7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/></svg>",
"c": "green",
"v": "14 de 18",
"t": "fotos reales bien leídas",
"n": "Las otras 4 se rechazan en vez de leerse mal."
},
{
"pic": "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"150\" height=\"150\" viewBox=\"0 0 150 150\"><rect x=\"65\" y=\"14\" width=\"20\" height=\"14\" rx=\"4\" fill=\"#14233A\"/><circle cx=\"75\" cy=\"84\" r=\"56\" fill=\"#FFFFFF\" stroke=\"#14233A\" stroke-width=\"7\"/><path d=\"M75 84L75.0 34.0A50 50 0 0 1 122.6 68.5Z\" fill=\"#BFD0F2\"/><path d=\"M75 84L122.6 68.5\" stroke=\"#14233A\" stroke-width=\"6\" stroke-linecap=\"round\"/><circle cx=\"75\" cy=\"84\" r=\"7\" fill=\"#14233A\"/></svg>",
"c": "navy",
"v": "3 segundos",
"t": "para analizar una foto",
"n": "Mide el ritmo con unos 3 latidos de diferencia."
}
]
}
],
"x": 1169,
"y": 540,
"w": 1064,
"h": 471
},
{
"col": 1,
"name": "Objetivos cumplidos",
"title": "¿SE CUMPLIERON LOS OBJETIVOS?",
"blocks": [
{
"t": "objtable",
"head": [
"",
"Objetivo",
"Lo que se logró",
"Estado"
],
"widths": [
48,
340,
414,
130
],
"rows": [
[
"G",
"Sistema completo en la nube, con validación médica",
"En Azure; ninguna propuesta llega al paciente sin el médico",
"ok"
],
[
"1",
"Leer la foto y rechazar lo que no es ECG",
"14 de 18 hojas leídas; 2 de 2 imágenes que no eran ECG, rechazadas",
"ok"
],
[
"2",
"Exactitud ≥ 0.85 y sensibilidad de infarto ≥ 0.95",
"Exactitud 0.903, sí; sensibilidad de infarto 0.60, no",
"parcial"
],
[
"3",
"Medir FC, PR, QRS, QT y ejes contra lo impreso",
"FC ±3 lpm y QRS ≤ 11 ms, sí; QT más corto y PR poco disponible",
"parcial"
],
[
"4",
"Integrar API, panel y app, con respuesta < 5 s",
"2.1 a 4.6 s por foto; 512 pruebas automatizadas en verde",
"ok"
]
]
},
{
"t": "chips",
"label": "Hipótesis:",
"items": [
{
"t": "H1 parcial",
"c": "amber"
},
{
"t": "H2 confirmada",
"c": "green"
},
{
"t": "H3 confirmada",
"c": "green"
},
{
"t": "H4 parcial",
"c": "amber"
}
]
}
],
"x": 1169,
"y": 1051,
"w": 1064,
"h": 619
},
{
"col": 1,
"name": "Resultados del modelo",
"title": "RESULTADOS DEL MODELO",
"blocks": [
{
"t": "tiles",
"cols": 4,
"small": true,
"items": [
{
"v": "0.903",
"l": "exactitud ± 0.019, CV 5 × 5",
"c": "blue"
},
{
"v": "0.60",
"l": "sensibilidad MI, IC 0.41 a 0.77",
"c": "red"
},
{
"v": "0.987",
"l": "ROC-AUC uno contra el resto",
"c": "navy"
},
{
"v": "0.906",
"l": "sólo morfología (calibración: 0.33)",
"c": "green"
}
]
},
{
"t": "figrow",
"figs": [
{
"fig": {
"w": 470,
"h": 372,
"svg": "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"470\" height=\"372\" viewBox=\"0 0 470 372\">"+
"<rect x=\"80\" y=\"48\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#3972ee\"/>"+
"<rect x=\"160\" y=\"48\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#f2f5fb\"/>"+
"<rect x=\"240\" y=\"48\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#f0f4fb\"/>"+
"<rect x=\"320\" y=\"48\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#ecf1fb\"/>"+
"<rect x=\"80\" y=\"128\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#bfd1f7\"/>"+
"<rect x=\"160\" y=\"128\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#7da3f3\"/>"+
"<rect x=\"240\" y=\"128\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#e6edfa\"/>"+
"<rect x=\"320\" y=\"128\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#e6edfa\"/>"+
"<rect x=\"80\" y=\"208\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#f0f4fb\"/>"+
"<rect x=\"160\" y=\"208\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#f2f5fb\"/>"+
"<rect x=\"240\" y=\"208\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#3972ee\"/>"+
"<rect x=\"320\" y=\"208\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#edf2fb\"/>"+
"<rect x=\"80\" y=\"288\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#d5e1f9\"/>"+
"<rect x=\"160\" y=\"288\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#f3f6fb\"/>"+
"<rect x=\"240\" y=\"288\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#ecf1fb\"/>"+
"<rect x=\"320\" y=\"288\" width=\"76\" height=\"76\" rx=\"8\" fill=\"#5385f0\"/>"+
"<rect x=\"76\" y=\"124\" width=\"393\" height=\"84\" rx=\"10\" fill=\"none\" stroke=\"#E5484D\" stroke-width=\"3\" stroke-dasharray=\"10 6\"/>"+
"</svg>",
"labels": [
{
"x": 0,
"y": 4,
"w": 72,
"h": 36,
"t": "real \\ pred.",
"size": 16,
"font": "interItal",
"color": "#56657C",
"align": "center"
},
{
"x": 78,
"y": 4,
"w": 80,
"h": 36,
"t": "HB",
"size": 22,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 158,
"y": 4,
"w": 80,
"h": 36,
"t": "MI",
"size": 22,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 238,
"y": 4,
"w": 80,
"h": 36,
"t": "N",
"size": 22,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 318,
"y": 4,
"w": 80,
"h": 36,
"t": "PMI",
"size": 22,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 404,
"y": 4,
"w": 66,
"h": 36,
"t": "Sens.",
"size": 20,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 0,
"y": 46,
"w": 66,
"h": 80,
"t": "HB",
"size": 22,
"font": "interBold",
"color": "#14233A",
"align": "right"
},
{
"x": 78,
"y": 46,
"w": 80,
"h": 80,
"t": "220",
"size": 24,
"font": "interBold",
"color": "#FFFFFF",
"align": "center"
},
{
"x": 158,
"y": 46,
"w": 80,
"h": 80,
"t": "1",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 238,
"y": 46,
"w": 80,
"h": 80,
"t": "3",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 318,
"y": 46,
"w": 80,
"h": 80,
"t": "8",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 404,
"y": 46,
"w": 66,
"h": 80,
"t": "0.95",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 0,
"y": 126,
"w": 66,
"h": 80,
"t": "MI",
"size": 22,
"font": "interBold",
"color": "#14233A",
"align": "right"
},
{
"x": 78,
"y": 126,
"w": 80,
"h": 80,
"t": "8",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 158,
"y": 126,
"w": 80,
"h": 80,
"t": "18",
"size": 24,
"font": "interBold",
"color": "#FFFFFF",
"align": "center"
},
{
"x": 238,
"y": 126,
"w": 80,
"h": 80,
"t": "2",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 318,
"y": 126,
"w": 80,
"h": 80,
"t": "2",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 404,
"y": 126,
"w": 66,
"h": 80,
"t": "0.60",
"size": 24,
"font": "interBold",
"color": "#E5484D",
"align": "center"
},
{
"x": 0,
"y": 206,
"w": 66,
"h": 80,
"t": "N",
"size": 22,
"font": "interBold",
"color": "#14233A",
"align": "right"
},
{
"x": 78,
"y": 206,
"w": 80,
"h": 80,
"t": "2",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 158,
"y": 206,
"w": 80,
"h": 80,
"t": "1",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 238,
"y": 206,
"w": 80,
"h": 80,
"t": "135",
"size": 24,
"font": "interBold",
"color": "#FFFFFF",
"align": "center"
},
{
"x": 318,
"y": 206,
"w": 80,
"h": 80,
"t": "4",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 404,
"y": 206,
"w": 66,
"h": 80,
"t": "0.95",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 0,
"y": 286,
"w": 66,
"h": 80,
"t": "PMI",
"size": 22,
"font": "interBold",
"color": "#14233A",
"align": "right"
},
{
"x": 78,
"y": 286,
"w": 80,
"h": 80,
"t": "13",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 158,
"y": 286,
"w": 80,
"h": 80,
"t": "0",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 238,
"y": 286,
"w": 80,
"h": 80,
"t": "3",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
},
{
"x": 318,
"y": 286,
"w": 80,
"h": 80,
"t": "70",
"size": 24,
"font": "interBold",
"color": "#FFFFFF",
"align": "center"
},
{
"x": 404,
"y": 286,
"w": 66,
"h": 80,
"t": "0.81",
"size": 24,
"font": "interBold",
"color": "#14233A",
"align": "center"
}
]
},
"caption": "**Fig. 1. Matriz de confusión** sin fuga, 490 ECG distintos. HB latido anormal, MI infarto agudo, N normal, PMI historial de infarto."
},
{
"fig": {
"w": 470,
"h": 372,
"svg": "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"470\" height=\"372\" viewBox=\"0 0 470 372\"><rect x=\"70\" y=\"10\" width=\"245.1\" height=\"28\" rx=\"6\" fill=\"#BFD0F2\"/><rect x=\"70\" y=\"44\" width=\"245.1\" height=\"28\" rx=\"6\" fill=\"#2F6BED\"/><rect x=\"70\" y=\"90\" width=\"252.5\" height=\"28\" rx=\"6\" fill=\"#BFD0F2\"/><rect x=\"70\" y=\"124\" width=\"31.7\" height=\"28\" rx=\"6\" fill=\"#E5484D\"/><rect x=\"70\" y=\"170\" width=\"300.0\" height=\"28\" rx=\"6\" fill=\"#BFD0F2\"/><rect x=\"70\" y=\"204\" width=\"150.0\" height=\"28\" rx=\"6\" fill=\"#2F6BED\"/><rect x=\"70\" y=\"250\" width=\"181.7\" height=\"28\" rx=\"6\" fill=\"#BFD0F2\"/><rect x=\"70\" y=\"284\" width=\"90.8\" height=\"28\" rx=\"6\" fill=\"#2F6BED\"/><rect x=\"70\" y=\"338\" width=\"24\" height=\"24\" rx=\"5\" fill=\"#BFD0F2\"/><rect x=\"240\" y=\"338\" width=\"24\" height=\"24\" rx=\"5\" fill=\"#2F6BED\"/></svg>",
"labels": [
{
"x": 0,
"y": 10,
"w": 56,
"h": 62,
"t": "HB",
"size": 22,
"font": "interBold",
"color": "#14233A",
"align": "right"
},
{
"x": 323.07042253521126,
"y": 8,
"w": 70,
"h": 32,
"t": "232",
"size": 20,
"font": "inter",
"color": "#56657C",
"align": "left"
},
{
"x": 323.07042253521126,
"y": 42,
"w": 70,
"h": 32,
"t": "232",
"size": 20,
"font": "interBold",
"color": "#14233A",
"align": "left"
},
{
"x": 0,
"y": 90,
"w": 56,
"h": 62,
"t": "MI",
"size": 22,
"font": "interBold",
"color": "#E5484D",
"align": "right"
},
{
"x": 330.46478873239437,
"y": 88,
"w": 70,
"h": 32,
"t": "239",
"size": 20,
"font": "inter",
"color": "#56657C",
"align": "left"
},
{
"x": 109.69014084507042,
"y": 122,
"w": 70,
"h": 32,
"t": "30",
"size": 20,
"font": "interBold",
"color": "#E5484D",
"align": "left"
},
{
"x": 0,
"y": 170,
"w": 56,
"h": 62,
"t": "N",
"size": 22,
"font": "interBold",
"color": "#14233A",
"align": "right"
},
{
"x": 378,
"y": 168,
"w": 70,
"h": 32,
"t": "284",
"size": 20,
"font": "inter",
"color": "#56657C",
"align": "left"
},
{
"x": 228,
"y": 202,
"w": 70,
"h": 32,
"t": "142",
"size": 20,
"font": "interBold",
"color": "#14233A",
"align": "left"
},
{
"x": 0,
"y": 250,
"w": 56,
"h": 62,
"t": "PMI",
"size": 22,
"font": "interBold",
"color": "#14233A",
"align": "right"
},
{
"x": 259.6901408450704,
"y": 248,
"w": 70,
"h": 32,
"t": "172",
"size": 20,
"font": "inter",
"color": "#56657C",
"align": "left"
},
{
"x": 168.8450704225352,
"y": 282,
"w": 70,
"h": 32,
"t": "86",
"size": 20,
"font": "interBold",
"color": "#14233A",
"align": "left"
},
{
"x": 102,
"y": 334,
"w": 130,
"h": 32,
"t": "Imágenes",
"size": 20,
"font": "inter",
"color": "#56657C",
"align": "left"
},
{
"x": 272,
"y": 334,
"w": 190,
"h": 32,
"t": "ECG distintos",
"size": 20,
"font": "inter",
"color": "#56657C",
"align": "left"
}
]
},
"caption": "**Fig. 2. Datos de entrenamiento.** Las 927 imágenes del conjunto eran 490 ECG distintos; el infarto agudo sólo tiene 30."
}
]
}
],
"x": 1169,
"y": 1710,
"w": 1064,
"h": 777
}
]
};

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
function para(parent, str, st, opts) {
var t = text(str, st, opts);
t.resize(400, Math.max(1, t.height));
t.textAutoResize = "HEIGHT";
parent.appendChild(t);
t.layoutSizingHorizontal = "FILL";
return t;
}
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
f.resize(c.w, c.h);
f.counterAxisSizingMode = "FIXED";
f.primaryAxisSizingMode = "AUTO";
f.x = c.x; f.y = c.y;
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

const r = await main({ rootId: "__ROOT_ID__" });
await r.root.screenshot();
return { root: r.root.id, page: r.root.parent.id, notes: r.notes && r.notes.id, cards: r.cards.map(function (n) { return { id: n.id, name: n.name, h: Math.round(n.height) }; }), columnas: r.report, desbordes: r.overflow, logo: LOGO_OK, logoId: LOGO_ID, fuentes: F };
