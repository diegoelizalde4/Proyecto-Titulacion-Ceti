# -*- coding: utf-8 -*-
"""Diagramas del reporte con el sistema como quedó desplegado (6 de octubre de 2026).

Los diagramas de docs/proyecto-doc/assets (diag-*.svg) son del 6 de septiembre, de antes del
despliegue: muestran Laravel, Kotlin, Key Vault y Entra ID, que el proyecto no usó. Este script
escribe los del reporte en diagramas/*.svg y los convierte a PNG con el Chromium de Playwright
(web/frontend), para que el texto salga en Arial, como el resto del documento:

    ai/.venv/Scripts/python.exe docs/reporte-titulacion/diagramas.py

Los PNG quedan en docs/proyecto-doc/assets/png/rep-diag-*.png. Cada texto se mide con la fuente
Arial de Windows y el script avisa si no cabe en su caja."""
import os
import subprocess
from xml.sax.saxutils import escape

from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SVG_DIR = os.path.join(HERE, "diagramas")
PNG_DIR = os.path.join(HERE, "..", "proyecto-doc", "assets", "png")
FRONTEND = os.path.join(HERE, "..", "..", "web", "frontend")

TINTA, TINTA2, TINTA3 = "#14233A", "#3B4A5E", "#6A7A93"
AZUL, AZUL_F = "#2A78D6", "#EEF4FD"
TEAL, TEAL_F = "#0E7C86", "#E7F5F6"
ROJO, ROJO_F = "#D9433F", "#FDEEEE"
AMBAR, AMBAR_F = "#B7791F", "#FDF5E6"
VERDE, VERDE_F = "#1F8A3B", "#EAF6EC"
VIOLETA, VIOLETA_F = "#4A3AA7", "#F0EEFB"
GRIS, GRIS_F = "#6B7280", "#F4F5F7"

_FUENTES = {}
_avisos = []


def _ancho(texto, tam, negrita=False):
    clave = (tam, negrita)
    if clave not in _FUENTES:
        ruta = "C:/Windows/Fonts/arialbd.ttf" if negrita else "C:/Windows/Fonts/arial.ttf"
        _FUENTES[clave] = ImageFont.truetype(ruta, size=round(tam * 4))
    return _FUENTES[clave].getlength(texto) / 4


def _revisa(texto, tam, negrita, ancho_max, donde):
    a = _ancho(texto, tam, negrita)
    if a > ancho_max:
        _avisos.append("%s: «%s» mide %.0f px y caben %.0f" % (donde, texto, a, ancho_max))


class Svg:
    def __init__(self, nombre, ancho, alto):
        self.nombre, self.w, self.h = nombre, ancho, alto
        self.partes = []

    def add(self, s):
        self.partes.append(s)

    def texto(self, x, y, texto, tam=12.5, negrita=False, color=TINTA2, ancla="middle",
              ancho_max=None, cursiva=False, mono=False):
        if ancho_max:
            _revisa(texto, tam, negrita, ancho_max, self.nombre)
        fam = ' font-family="Consolas, monospace"' if mono else ""
        self.add('<text x="%.1f" y="%.1f" font-size="%s" text-anchor="%s" fill="%s"%s%s%s>%s</text>'
                 % (x, y, tam, ancla, color, ' font-weight="700"' if negrita else "",
                    ' font-style="italic"' if cursiva else "", fam, escape(texto)))

    def rect(self, x, y, w, h, borde, fondo, r=10, discontinuo=False, grosor=1.6):
        self.add('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" '
                 'stroke-width="%s"%s/>' % (x, y, w, h, r, fondo, borde, grosor,
                                            ' stroke-dasharray="6 4"' if discontinuo else ""))

    def caja(self, x, y, w, h, titulo, lineas=(), borde=AZUL, fondo=AZUL_F, etiqueta=None,
             discontinuo=False, tam=12.5, tam_titulo=15, alinear="middle", paso=19):
        self.rect(x, y, w, h, borde, fondo, discontinuo=discontinuo)
        cx = x + w / 2 if alinear == "middle" else x + 14
        yy = y + 27
        if titulo:
            self.texto(cx, yy, titulo, tam_titulo, True, TINTA, alinear, w - 20)
            yy += 20
        if etiqueta:
            self.texto(cx, yy, etiqueta, 11, False, borde, alinear, w - 20, mono=True)
            yy += 20
        else:
            yy += 3 if titulo else -6
        for ln in lineas:
            self.texto(cx, yy, ln, tam, False, TINTA2, alinear, w - 20)
            yy += paso
        if yy - paso + 8 > y + h:
            _avisos.append("%s: la caja «%s» se queda corta" % (self.nombre, titulo or lineas[0]))

    def flecha(self, puntos, color=TINTA2, doble=False, discontinua=False, grosor=1.8):
        d = "M " + " L ".join("%.1f %.1f" % p for p in puntos)
        self.add('<path d="%s" fill="none" stroke="%s" stroke-width="%s"%s marker-end="url(#punta)"%s/>'
                 % (d, color, grosor, ' stroke-dasharray="5 4"' if discontinua else "",
                    ' marker-start="url(#cola)"' if doble else ""))

    def linea(self, puntos, color=TINTA3, discontinua=False, grosor=1.6):
        d = "M " + " L ".join("%.1f %.1f" % p for p in puntos)
        self.add('<path d="%s" fill="none" stroke="%s" stroke-width="%s"%s/>'
                 % (d, color, grosor, ' stroke-dasharray="5 4"' if discontinua else ""))

    def guardar(self):
        os.makedirs(SVG_DIR, exist_ok=True)
        cuerpo = "\n  ".join(self.partes)
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
               'font-family="Arial, Helvetica, sans-serif">\n'
               '  <defs>\n'
               '    <marker id="punta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
               'markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" '
               'fill="%s"/></marker>\n'
               '    <marker id="cola" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="7" '
               'markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" '
               'fill="%s"/></marker>\n'
               '  </defs>\n'
               '  <rect width="100%%" height="100%%" fill="#FFFFFF"/>\n  %s\n</svg>\n'
               % (self.w, self.h, self.w, self.h, TINTA2, TINTA2, cuerpo))
        with open(os.path.join(SVG_DIR, self.nombre + ".svg"), "w", encoding="utf-8") as f:
            f.write(svg)


# ---------------------------------------------------------------------------
def arquitectura():
    s = Svg("rep-diag-arquitectura", 1000, 707)
    c1, c2, c3, w = 25, 370, 715, 250
    # Usuarios
    s.caja(c1, 30, w, 95, "Médico y administrador", ["Navegador web", "Contraseña + Google Authenticator"])
    s.caja(c2, 30, w, 95, "Paciente", ["App Android 1.4.0 (APK)", "React Native 0.86 · Expo SDK 57"])
    s.caja(c3, 30, w, 95, None, ["Todo el tráfico externo va por HTTPS", "con el certificado de Azure; la IA",
                                  "no tiene dirección pública"], GRIS, "#FFFFFF", discontinuo=True)
    # Nube
    s.rect(12, 160, 976, 435, AZUL, "#FAFCFF", r=16, discontinuo=True)
    s.texto(30, 583, "Microsoft Azure · región México Central · entorno de Container Apps «cae-cardio»",
            13.5, True, AZUL, "start", 900)
    s.caja(c1, 205, w, 140, "Panel web", ["nginx 1.27 con React 18 y Vite", "reenvía /api al backend",
                                          "0 a 2 réplicas (se apaga sin uso)"], AZUL, AZUL_F,
           etiqueta="ca-cardio-front")
    s.caja(c2, 205, w, 140, "API REST", ["Node.js 20 · Express · TypeScript",
                                         "Zod · JWT · TOTP · roles · bitácora",
                                         "1 réplica · 0.5 vCPU · 1 GiB"], TEAL, TEAL_F,
           etiqueta="ca-cardio-back")
    s.caja(c3, 205, w, 140, "Servicio de IA", ["Python 3.12 · FastAPI",
                                               "lector de fotos + XGBoost 1.2.0",
                                               "ingreso interno · 1 vCPU · 2 GiB"], ROJO, ROJO_F,
           etiqueta="ca-cardio-ia")
    # Datos
    s.caja(c2, 425, 120, 135, "PostgreSQL 16", ["Flexible Server", "B1ms", "19 tablas"], GRIS, GRIS_F,
           tam_titulo=13.5)
    s.caja(c2 + 130, 425, 120, 135, "Blob Storage", ["fotos de ECG", "(se borran a", "los 90 días) y",
                                                    "expedientes"], GRIS, GRIS_F, tam_titulo=13.5, paso=18)
    s.rect(c1, 425, w, 135, GRIS, GRIS_F)
    s.texto(c1 + w / 2, 452, "Container Registry", 14, True, TINTA, ancho_max=w - 20)
    s.texto(c1 + w / 2, 474, "imágenes de Docker de las tres apps", 12.5, ancho_max=w - 20)
    s.texto(c1 + w / 2, 508, "Log Analytics", 14, True, TINTA, ancho_max=w - 20)
    s.texto(c1 + w / 2, 530, "registros de los contenedores", 12.5, ancho_max=w - 20)
    s.caja(c3, 425, w, 135, "Secretos e identidades", ["secretos en cada Container App",
                                                       "identidad administrada para",
                                                       "Blob Storage y el Registry",
                                                       "(Key Vault queda pendiente)"], GRIS, GRIS_F,
           tam_titulo=14, paso=18)
    # Conexiones
    s.flecha([(c1 + w / 2, 125), (c1 + w / 2, 203)])
    s.texto(c1 + w / 2 + 8, 150, "HTTPS", 11.5, ancla="start", color=TINTA3)
    s.flecha([(c2 + w / 2, 125), (c2 + w / 2, 203)])
    s.texto(c2 + w / 2 + 8, 150, "HTTPS · REST/JSON", 11.5, ancla="start", color=TINTA3)
    s.flecha([(c1 + w, 258), (c2 - 2, 258)])
    s.texto((c1 + w + c2) / 2, 250, "/api", 11.5, color=TINTA3)
    s.flecha([(c2, 300), (c1 + w + 2, 300)])
    s.texto((c1 + w + c2) / 2, 318, "alertas (SSE)", 11.5, color=TINTA3, ancho_max=95)
    s.flecha([(c2 + w, 275), (c3 - 2, 275)])
    s.texto((c2 + w + c3) / 2, 266, "HTTP interno", 11.5, color=TINTA3, ancho_max=95)
    s.texto((c2 + w + c3) / 2, 293, "clave de servicio", 11.5, color=TINTA3, ancho_max=95)
    s.flecha([(c2 + 60, 345), (c2 + 60, 423)])
    s.texto(c2 + 68, 389, "TLS", 11.5, ancla="start", color=TINTA3)
    s.flecha([(c2 + 190, 345), (c2 + 190, 423)])
    s.texto(c2 + 198, 382, "enlaces", 11.5, ancla="start", color=TINTA3)
    s.texto(c2 + 198, 396, "firmados", 11.5, ancla="start", color=TINTA3)
    # Código y despliegue
    s.rect(c1, 612, 940, 80, TINTA3, "#FFFFFF")
    s.texto(c1 + 470, 636,"GitHub: código, contratos OpenAPI y GitHub Actions (8 trabajos de CI en cada cambio)",
            13.5, True, TINTA, ancho_max=920)
    s.texto(c1 + 470, 658, "Despliegue con scripts de PowerShell: construyen las imágenes, las suben al Container "
            "Registry,", 12.5, ancho_max=920)
    s.texto(c1 + 470, 677, "actualizan cada Container App y verifican cada componente sin iniciar sesión",
            12.5, ancho_max=920)
    s.guardar()


def pila():
    s = Svg("rep-diag-stack", 1000, 600)
    filas = [
        ("Panel del médico", AZUL, ["React 18 · Vite 5 · TypeScript · React Router 6",
                                    "servido por nginx 1.27 en un contenedor"]),
        ("App del paciente", AZUL, ["React Native 0.86 · Expo SDK 57 · ML Kit Document Scanner",
                                    "expo-notifications · expo-background-task · expo-secure-store"]),
        ("API REST", TEAL, ["Node.js 20 · Express 4 · TypeScript · Zod · jsonwebtoken · multer · pg",
                            "@azure/storage-blob · qrcode · Server-Sent Events para las alertas"]),
        ("Inteligencia artificial", ROJO, ["Python 3.12 · FastAPI · OpenCV · NumPy · SciPy · NeuroKit2",
                                           "XGBoost · scikit-learn · modelo 1.2.0 con 299 características"]),
        ("Datos", GRIS, ["PostgreSQL 16 (Azure Database for PostgreSQL, B1ms)",
                         "Azure Blob Storage para fotos y archivos del expediente"]),
        ("Nube y despliegue", VIOLETA, ["Docker · Azure Container Apps · Azure Container Registry · Log Analytics",
                                        "scripts de PowerShell que despliegan y verifican cada componente"]),
        ("Calidad", VERDE, ["pytest · Vitest + Supertest · Cucumber · Testing Library · Jest · Playwright",
                            "Newman (Postman) · GitHub Actions con 8 trabajos"]),
        ("Seguridad", AMBAR, ["scrypt · TOTP (RFC 6238) · AES-256-GCM · JWT de 15 minutos",
                              "HTTPS de Azure · identidad administrada · enlaces firmados"]),
    ]
    y = 15
    for nombre, color, lineas in filas:
        s.rect(20, y, 960, 62, color, "#FFFFFF", r=8)
        s.add('<rect x="20" y="%d" width="215" height="62" rx="8" fill="%s"/>' % (y, color))
        s.add('<rect x="225" y="%d" width="10" height="62" fill="%s"/>' % (y, color))
        s.texto(127, y + 36, nombre, 14, True, "#FFFFFF", ancho_max=200)
        s.texto(255, y + 26, lineas[0], 13, False, TINTA, "start", 715)
        s.texto(255, y + 46, lineas[1], 13, False, TINTA3, "start", 715)
        y += 72
    s.guardar()


def erd():
    s = Svg("rep-diag-erd", 1000, 770)
    X = [15, 265, 515, 765]
    Y = [15, 165, 315, 465, 615]
    W, H = 220, 128
    tablas = {
        (1, 0): ("users", AZUL, ["id · role: patient, doctor, admin", "email · password_hash (scrypt)",
                                 "totp_secret (cifrado) · active", "perfil y firma del médico"]),
        (1, 1): ("patients", AZUL, ["doctor_id → users · user_id → users", "record_number · curp · birth_date",
                                    "antecedentes y alergias (JSONB)", "last_result · last_study_at"]),
        (1, 2): ("studies", AZUL, ["patient_id → patients", "image_key (Blob) · status",
                                   "ia_error (JSONB) · created_at"]),
        (2, 2): ("predictions", AZUL, ["study_id → studies (única)", "model_version · predicted_class",
                                       "confidence · anomalies", "measurements · layout · visuals"]),
        (2, 3): ("validations", AZUL, ["study_id → studies (única)", "doctor_id → users · action",
                                       "final_class · leads · note", "validated_at"]),
        (1, 3): ("prescriptions", AMBAR, ["patient_id · doctor_id · study_id", "indicaciones y dieta",
                                          "status: draft, signed", "signed_at"]),
        (1, 4): ("prescription_items", AMBAR, ["prescription_id → prescriptions", "medication_key → catálogo",
                                               "dose · frequency · route", "duration · medication_name"]),
        (2, 4): ("medications_catalog", AMBAR, ["key (Cuadro Básico)", "name · presentation"]),
        (2, 1): ("patient_doctors", TEAL, ["patient_id → patients", "doctor_id → users",
                                           "acceso compartido y transferencias"]),
        (3, 3): ("diagnosis_categories", TEAL, ["key · label", "created_by → users",
                                                "categorías nuevas al validar"]),
        (0, 3): ("clinical_notes", TEAL, ["patient_id → patients", "doctor_id → users", "body · created_at"]),
        (0, 4): ("patient_files", TEAL, ["patient_id → patients", "uploaded_by → users",
                                         "file_name · content_type", "storage_key (Blob)"]),
        (0, 1): ("doctor_schedule", VERDE, ["doctor_id → users", "slot_minutes · blocks (JSONB)"]),
        (0, 2): ("appointments", VERDE, ["doctor_id → users", "patient_id → patients",
                                         "starts_at · ends_at · status", "índice único: sin doble cita"]),
        (3, 2): ("messages", VIOLETA, ["patient_id → patients", "sender_id → users",
                                       "body · study_id · prescription_id", "read_at"]),
        (3, 1): ("notifications", VIOLETA, ["user_id → users · type", "title · body · link", "read_at"]),
        (3, 0): ("announcements", VIOLETA, ["kind · audience · title", "summary · body · imágenes",
                                            "starts_at · ends_at"]),
        (2, 0): ("trusted_devices", GRIS, ["user_id → users", "token_hash (SHA-256)", "last_used_at"]),
        (0, 0): ("audit_log", GRIS, ["actor · action · entity", "created_at",
                                     "sólo se agregan filas"]),
    }
    for (c, r), (nombre, color, cols) in tablas.items():
        x, y = X[c], Y[r]
        s.rect(x, y, W, H, color, "#FFFFFF", r=8)
        s.add('<path d="M %d %d h %d a 8 8 0 0 1 8 8 v 20 h -%d v -20 a 8 8 0 0 1 8 -8 z" fill="%s"/>'
              % (x + 8, y, W - 16, W, color))
        s.texto(x + W / 2, y + 19, nombre, 13, True, "#FFFFFF", ancho_max=W - 12, mono=True)
        for i, col in enumerate(cols):
            s.texto(x + 10, y + 49 + i * 19, col, 11.5, False, TINTA2, "start", W - 16)
    cx = [x + W / 2 for x in X]

    def rel(puntos, etq, pos, ancla="start", disc=False):
        s.linea(puntos, TINTA3, disc)
        s.texto(pos[0], pos[1], etq, 10.5, False, TINTA3, ancla)

    rel([(cx[1], Y[0] + H), (cx[1], Y[1])], "1–N y 1–1", (cx[1] + 6, Y[1] - 7))
    rel([(cx[1], Y[1] + H), (cx[1], Y[2])], "1–N", (cx[1] + 6, Y[2] - 7))
    rel([(cx[1], Y[2] + H), (cx[1], Y[3])], "0..1–N", (cx[1] + 6, Y[3] - 7))
    rel([(cx[1], Y[3] + H), (cx[1], Y[4])], "1–N", (cx[1] + 6, Y[4] - 7))
    rel([(X[1] + W, Y[2] + 64), (X[2], Y[2] + 64)], "1–1", (X[1] + W + 15, Y[2] + 58), "middle")
    s.linea([(X[1] + W, Y[2] + 100), (X[1] + W + 15, Y[2] + 100), (X[1] + W + 15, Y[3] + 64),
             (X[2], Y[3] + 64)])
    s.add('<rect x="%d" y="%d" width="24" height="16" fill="#FFFFFF"/>' % (X[1] + W + 3, Y[3] - 2))
    s.texto(X[1] + W + 15, Y[3] + 10, "1–1", 10.5, False, TINTA3)
    rel([(X[1] + W, Y[4] + 64), (X[2], Y[4] + 64)], "N–1", (X[1] + W + 15, Y[4] + 58), "middle")
    rel([(X[1] + W, Y[1] + 64), (X[2], Y[1] + 64)], "N–M", (X[1] + W + 15, Y[1] + 58), "middle")
    rel([(X[1] + W, Y[0] + 64), (X[2], Y[0] + 64)], "1–N", (X[1] + W + 15, Y[0] + 58), "middle")
    rel([(X[2] + W, Y[3] + 64), (X[3], Y[3] + 64)], "clave", (X[2] + W + 15, Y[3] + 58), "middle", True)
    # Leyenda
    x, y = X[3], Y[4]
    s.rect(x, y, W, H, TINTA3, "#FFFFFF", r=8, discontinuo=True)
    dominios = [(AZUL, "núcleo clínico"), (AMBAR, "recetas"), (TEAL, "expediente y acceso"),
                (VERDE, "agenda"), (VIOLETA, "comunicación"), (GRIS, "seguridad y bitácora")]
    for i, (color, etq) in enumerate(dominios):
        yy = y + 18 + i * 18
        s.add('<rect x="%d" y="%d" width="12" height="12" rx="2" fill="%s"/>' % (x + 12, yy - 10, color))
        s.texto(x + 32, yy, etq, 11.5, False, TINTA2, "start", W - 40)
    s.guardar()


def flujo():
    s = Svg("rep-diag-flujo-hitl", 1000, 545)
    X = [20, 265, 510, 755]
    W, H = 225, 125
    Y = [25, 250, 420]
    s.caja(X[0], Y[0], W, H, "1. Captura", ["La paciente escanea la hoja", "con la app (ML Kit) o el",
                                            "médico sube la foto"], AZUL, AZUL_F)
    s.caja(X[1], Y[0], W, H, "2. API REST", ["Guarda la imagen en Blob", "Storage y la manda al",
                                             "servicio de IA con su clave"], TEAL, TEAL_F)
    s.caja(X[2], Y[0], W, H, "3. Lector de fotos", ["Ubica papel, filas, formato", "y pulso; reconstruye las",
                                                    "12 derivaciones en mV y s"], ROJO, ROJO_F)
    s.caja(X[3], Y[0], W, H, "4. Clasificación", ["XGBoost 1.2.0: clase y", "probabilidades, hallazgos",
                                                  "por z-score y mediciones"], ROJO, ROJO_F)
    s.caja(X[3], Y[1], W, H, "5. Cola de riesgo", ["Si es de riesgo alto: alerta", "en tiempo real al médico",
                                                   "y precauciones a la", "paciente en la app"],
           ROJO, "#FFFFFF", paso=18)
    s.caja(X[2], Y[1], W, H, "6. Revisión médica", ["Foto con derivaciones", "marcadas y mediciones;",
                                                    "puede reacomodarlas", "y pedir otro análisis"],
           AZUL, "#FFFFFF", paso=18)
    s.caja(X[1], Y[1], W, H, "7. Decisión", ["Autoriza, rechaza o corrige;", "elige la categoría y la",
                                             "derivación donde la vio"], AZUL, AZUL_F)
    s.caja(X[0], Y[1], W, H, "8. Registro", ["Validación con su nombre", "y hora, y bitácora. La",
                                             "paciente ve su diagnóstico"], TEAL, TEAL_F)
    s.caja(X[0], Y[2], 470, 110, "9. Receta", ["Medicamentos del Cuadro Básico, indicaciones y firma",
                                               "simple con segunda contraseña; la paciente la ve en la app"],
           AMBAR, AMBAR_F)
    s.caja(X[2], Y[2], 470, 110, None, ["Hasta que el médico valida, la paciente sólo ve «En revisión»",
                                        "o «Requiere atención», nunca la clase que propuso la IA.",
                                        "Riesgo alto: infarto con 60 % o más, FC de 130 lpm o más",
                                        "o de 40 o menos, o QTc de 500 ms o más."],
           TINTA3, "#FFFFFF", discontinuo=True, paso=19)
    for i in range(3):
        s.flecha([(X[i] + W, Y[0] + H / 2), (X[i + 1] - 2, Y[0] + H / 2)])
    s.flecha([(X[3] + W / 2, Y[0] + H), (X[3] + W / 2, Y[1] - 2)])
    for i in (3, 2, 1):
        s.flecha([(X[i], Y[1] + H / 2), (X[i - 1] + W + 2, Y[1] + H / 2)])
    s.flecha([(X[0] + W / 2, Y[1] + H), (X[0] + W / 2, Y[2] - 2)])
    # Rechazo
    s.flecha([(X[2] + W / 2, Y[0] + H), (X[2] + W / 2, 172)], ROJO)
    s.rect(X[2] - 5, 174, W + 10, 52, ROJO, "#FFFFFF", r=26)
    s.texto(X[2] + W / 2, 196, "Si no puede leerla: respuesta 422", 12, True, ROJO, ancho_max=W)
    s.texto(X[2] + W / 2, 214, "con el motivo; se pide otra foto", 12, False, ROJO, ancho_max=W)
    s.guardar()


def seguridad():
    s = Svg("rep-diag-seguridad", 1000, 520)
    capas = [
        ("Red", AZUL, ["Web y API sólo por HTTPS, con el certificado de Azure; CORS limitado al panel",
                       "La IA sólo tiene ingreso interno y exige una clave de servicio en cada llamada"]),
        ("Identidad", TEAL, ["Contraseña con scrypt + código de Google Authenticator (TOTP, RFC 6238)",
                             "Secreto TOTP cifrado con AES-256-GCM; un código no sirve dos veces; 5 errores "
                             "bloquean 15 min",
                             "Paciente: código de activación de 7 días; un teléfono de confianza pide el "
                             "código una vez"]),
        ("Sesión y permisos", VIOLETA, ["Token de acceso de 15 minutos y token de renovación",
                                        "Roles paciente, médico y administrador; el médico sólo abre sus "
                                        "pacientes y los compartidos",
                                        "El servidor no entrega al paciente el prediagnóstico de la IA"]),
        ("Datos", GRIS, ["Fotos y archivos en Blob Storage, con enlaces firmados de 10 min; ECG borrados "
                         "a los 90 días",
                         "Archivos validados por su contenido; consultas parametrizadas en PostgreSQL"]),
        ("Trazabilidad", AMBAR, ["Bitácora de cada acción clínica, de cada firma y de cada alerta vista",
                                 "Receta con firma simple (segunda contraseña); el backend no arranca con "
                                 "secretos de prueba"]),
    ]
    y = 15
    for nombre, color, lineas in capas:
        h = 22 + 20 * len(lineas)
        s.rect(20, y, 960, h, color, "#FFFFFF", r=8)
        s.add('<rect x="20" y="%d" width="190" height="%d" rx="8" fill="%s"/>' % (y, h, color))
        s.add('<rect x="200" y="%d" width="10" height="%d" fill="%s"/>' % (y, h, color))
        s.texto(115, y + h / 2 + 5, nombre, 14, True, "#FFFFFF", ancho_max=175)
        for i, ln in enumerate(lineas):
            s.texto(228, y + 26 + 20 * i, ln, 12.5, False, TINTA, "start", 740)
        y += h + 10
    h = 62
    s.rect(20, y, 960, h, GRIS, "#FFFFFF", r=8, discontinuo=True)
    s.texto(115, y + h / 2 + 5, "Pendiente", 14, True, GRIS, ancho_max=175)
    s.texto(228, y + 26, "Key Vault · límite de intentos en la contraseña · encabezados de seguridad (helmet, "
            "CSP)", 12.5, False, TINTA3, "start", 740)
    s.texto(228, y + 46, "Firma electrónica avanzada (NOM-024) · verificación de la cédula profesional",
            12.5, False, TINTA3, "start", 740)
    s.h = y + h + 15
    s.guardar()


def pruebas_ci():
    s = Svg("rep-diag-pruebas-ci", 1000, 520)
    s.texto(20, 30, "Pirámide de pruebas", 15, True, TINTA, "start")
    niveles = [  # (ancho arriba, ancho abajo, color, título, detalle)
        (0, 60, ROJO, "Punta a punta (Playwright)", "2 flujos en el navegador"),
        (60, 125, AMBAR, "BDD (Cucumber)", "3 escenarios contra\nPostgreSQL 16 y Azurite"),
        (125, 190, VIOLETA, "Contrato de la API (Newman)", "colección de Postman"),
        (190, 270, VERDE, "Unitarias y de integración: 512", "IA 150 · API 222\nweb 69 · móvil 71"),
    ]
    cx, y, alto = 150, 60, 92
    for arriba, abajo, color, titulo, detalle in niveles:
        pts = [(cx - arriba / 2, y), (cx + arriba / 2, y), (cx + abajo / 2, y + alto - 8),
               (cx - abajo / 2, y + alto - 8)]
        s.add('<polygon points="%s" fill="%s"/>' % (" ".join("%.1f,%.1f" % p for p in pts), color))
        s.texto(cx + 150, y + alto / 2 - 10, titulo, 13.5, True, TINTA, "start", 230)
        for i, ln in enumerate(detalle.split("\n")):
            s.texto(cx + 150, y + alto / 2 + 9 + 17 * i, ln, 12.5, False, TINTA2, "start", 230)
        y += alto
    s.texto(20, y + 20, "Todas corren en cada cambio; el 5 de octubre, los ocho trabajos en verde.",
            12, False, TINTA3, "start", 460, cursiva=True)

    x0, w = 540, 440
    s.texto(x0, 30, "Integración continua (GitHub Actions)", 15, True, TINTA, "start")
    s.rect(x0, 48, w, 44, TINTA3, "#FFFFFF")
    s.texto(x0 + w / 2, 75, "push o pull request a master", 13, False, TINTA, ancho_max=w - 20)
    s.flecha([(x0 + w / 2, 92), (x0 + w / 2, 110)])
    s.caja(x0, 112, w, 118, "En paralelo", ["IA · pytest y cobertura",
                                            "Backend · Vitest, Cucumber, PostgreSQL y Azurite",
                                            "Frontend · pruebas, cobertura y build",
                                            "Móvil · typecheck, Jest y cobertura"],
           VERDE, VERDE_F, alinear="start", paso=19, tam=12.5)
    s.flecha([(x0 + w / 2, 230), (x0 + w / 2, 248)])
    s.caja(x0, 250, w, 100, "Después", ["API · colección de Postman con Newman",
                                        "Web · Playwright de punta a punta",
                                        "Imágenes de Docker y prueba de humo de la IA"],
           VIOLETA, VIOLETA_F, alinear="start", paso=19, tam=12.5)
    s.flecha([(x0 + w / 2, 350), (x0 + w / 2, 368)])
    s.caja(x0, 370, w, 100, "Despliegue a Azure", ["El trabajo está listo y se omite sin credenciales.",
                                                   "Se despliega con scripts de PowerShell que",
                                                   "verifican cada componente sin iniciar sesión."],
           GRIS, "#FFFFFF", discontinuo=True, alinear="start", paso=19, tam=12.5)
    s.guardar()


ABLACION = os.path.join(HERE, "..", "..", "ai", "outputs", "model", "evaluacion", "ablation.json")


def ablacion():
    """Exactitud por grupo de características sin fuga (ai/evaluate_model.py, 27 de septiembre).
    El JSON está fuera de git; si no existe, se conserva el PNG que ya hay."""
    if not os.path.exists(ABLACION):
        print("  (sin %s: se conserva rep-ablacion-sinfuga.png)" % ABLACION)
        return
    import json
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    grupos = json.load(open(ABLACION, encoding="utf-8"))["grupos"]
    nombres = {
        "sin_tira_de_ritmo_276": "Sin la tira de ritmo (276)",
        "morfologia_247": "Morfología, sin nivel absoluto (247)",
        "todas_299": "Todas: modelo desplegado (299)",
        "clinicas_117": "Sólo los 9 descriptores clínicos (117)",
        "precordiales_138": "Sólo precordiales V1 a V6 (138)",
        "estadisticas_182": "Sólo los 14 descriptores estadísticos (182)",
        "miembros_138": "Sólo derivaciones de los miembros (138)",
        "nivel_absoluto_52": "Sólo nivel absoluto de voltaje (52)",
        "solo_ritmo_y_frecuencia": "Sólo frecuencia y R-R (52)",
        "solo_tira_de_ritmo_23": "Sólo la tira de ritmo (23)",
        "solo_st_level_13": "Sólo el desnivel del ST (13)",
    }
    filas = sorted(((nombres[k], v["acc"]["mean"], v["acc"]["sd"], k == "todas_299")
                    for k, v in grupos.items() if k in nombres), key=lambda f: f[1])
    plt.rcParams.update({"font.family": "Arial", "font.size": 9})
    fig, ax = plt.subplots(figsize=(6.3, 3.9), dpi=220)
    y = range(len(filas))
    colores = ["#1c5aa3" if f[3] else "#2a78d6" for f in filas]
    ax.barh(y, [f[1] for f in filas], height=0.62, color=colores, zorder=2)
    ax.errorbar([f[1] for f in filas], y, xerr=[f[2] for f in filas], fmt="none", ecolor="#3b4a5e",
                elinewidth=0.9, capsize=2.5, zorder=3)
    for i, f in enumerate(filas):
        ax.text(f[1] + f[2] + 0.012, i, "%.3f" % f[1], va="center", fontsize=8.5, color="#14233a",
                fontweight="bold" if f[3] else "normal")
    ax.set_yticks(list(y))
    ax.set_yticklabels([f[0] for f in filas], fontsize=8.5)
    for lbl, f in zip(ax.get_yticklabels(), filas):
        if f[3]:
            lbl.set_fontweight("bold")
    for x, etq in ((0.25, "azar (0.25)"), (0.47, "clase más frecuente (0.47)")):
        ax.axvline(x, color="#6a7a93", lw=0.9, ls=(0, (4, 3)), zorder=1)
        ax.text(x + 0.008, len(filas) - 0.35, etq, fontsize=7.5, color="#52514e", va="bottom")
    ax.set_xlim(0, 1.0)
    ax.set_ylim(-0.6, len(filas) + 0.35)
    ax.set_xlabel("Exactitud en validación cruzada 5 × 5 sobre 490 ECG distintos (media ± DE)",
                  fontsize=8.5, color="#3b4a5e")
    ax.grid(axis="x", color="#e4e8ee", lw=0.6, zorder=0)
    for lado in ("top", "right", "left"):
        ax.spines[lado].set_visible(False)
    ax.spines["bottom"].set_color("#9aa5b4")
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", colors="#3b4a5e", labelsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(PNG_DIR, "rep-ablacion-sinfuga.png"), facecolor="white")
    plt.close(fig)
    print("  rep-ablacion-sinfuga.png")


RENDER = r"""
import { createRequire } from "node:module";
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
const [frontend, svgDir, pngDir] = process.argv.slice(2);
const require = createRequire(join(frontend, "package.json"));
const { chromium } = require("@playwright/test");
const browser = await chromium.launch();
// Se dibuja al doble de tamaño con factor 1: con deviceScaleFactor 2, Chromium separa la «m»
// de Arial («M icrosoft»).
const page = await browser.newPage({ deviceScaleFactor: 1 });
for (const f of readdirSync(svgDir).filter((n) => n.endsWith(".svg"))) {
  let svg = readFileSync(join(svgDir, f), "utf8");
  const [, w, h] = svg.match(/width="(\d+)" height="(\d+)"/);
  svg = svg.replace(`width="${w}" height="${h}"`, `width="${2 * w}" height="${2 * h}"`);
  await page.setViewportSize({ width: 2 * w, height: 2 * h });
  await page.setContent(`<html><body style="margin:0">${svg}</body></html>`);
  await page.locator("svg").screenshot({ path: join(pngDir, f.replace(".svg", ".png")) });
  console.log("  " + f.replace(".svg", ".png"));
}
await browser.close();
"""


def main():
    for f in (arquitectura, pila, erd, flujo, seguridad, pruebas_ci):
        f()
    for a in _avisos:
        print("AVISO", a)
    script = os.path.join(SVG_DIR, "_render.mjs")
    with open(script, "w", encoding="utf-8") as fh:
        fh.write(RENDER)
    try:
        subprocess.run(["node", script, os.path.abspath(FRONTEND), SVG_DIR, os.path.abspath(PNG_DIR)],
                       check=True, shell=os.name == "nt")
    finally:
        os.remove(script)
    ablacion()


if __name__ == "__main__":
    main()
