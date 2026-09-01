#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera el documento tecnico del proyecto CardioDetect en ODF plano (.fodt) y lo
convierte a .docx con LibreOffice. Sin dependencias externas.
Secciones: Enmaquetado, Ingenieria, Arquitectura, Tecnologias, Base de datos, API, Backend.
Incrusta diagramas propios (SVG->PNG) y pantallas reales de los disenos Figma.
"""
import os, base64, struct
from xml.sax.saxutils import escape

ASSETS = os.path.join(os.path.dirname(__file__), "assets")
CONTENT_W = 16.6  # cm utiles aprox.

TEAL="#0B4F6C"; BLUE="#2F6BED"; INK="#14233A"; MUT="#6A7A93"

def esc(s): return escape(str(s))

def png_ratio(path):
    with open(path, "rb") as f: d = f.read(24)
    w, h = struct.unpack(">II", d[16:24])
    return h / w

def b64(path):
    with open(path, "rb") as f: return base64.b64encode(f.read()).decode("ascii")

# ---------- bloques ----------
_out = []
def emit(x): _out.append(x)

def h1(n, t):
    emit(f'<text:h text:style-name="H1" text:outline-level="1">{esc(n)}. {esc(t)}</text:h>')

def h2(t):
    emit(f'<text:h text:style-name="H2" text:outline-level="2">{esc(t)}</text:h>')

def para(t):
    emit(f'<text:p text:style-name="Body">{t}</text:p>')  # t puede traer <text:span>

def bullets(items):
    for it in items:
        emit(f'<text:p text:style-name="Bullet">•  {it}</text:p>')

def b(t):  # negrita inline
    return f'<text:span text:style-name="Strong">{esc(t)}</text:span>'

def code(text):
    lines = text.split("\n")
    for ln in lines:
        n = len(ln) - len(ln.lstrip(" "))
        spaces = f'<text:s text:c="{n}"/>' if n else ""
        emit(f'<text:p text:style-name="Code">{spaces}{esc(ln.lstrip(" "))}</text:p>')

_imgn = 0
def image(fname, width_cm, caption):
    global _imgn; _imgn += 1
    path = os.path.join(ASSETS, fname)
    h = round(width_cm * png_ratio(path), 2)
    data = b64(path)
    emit(f'<text:p text:style-name="Figure">'
         f'<draw:frame draw:style-name="frImg" draw:name="img{_imgn}" text:anchor-type="as-char" '
         f'svg:width="{width_cm}cm" svg:height="{h}cm" draw:z-index="0">'
         f'<draw:image><office:binary-data>{data}</office:binary-data></draw:image>'
         f'</draw:frame></text:p>')
    emit(f'<text:p text:style-name="Caption">Figura {_imgn}. {esc(caption)}</text:p>')

def table(headers, rows, widths):
    global _tbln
    _tbln += 1
    name = f"Tbl{_tbln}"
    total = sum(widths)
    emit(f'<table:table table:name="{name}" table:style-name="TblStyle">')
    for i, w in enumerate(widths):
        cw = round(CONTENT_W * w / total, 3)
        emit(f'<table:table-column table:style-name="{name}.c{i}"/>')
        colstyles.append((f"{name}.c{i}", cw))
    # header
    emit('<table:table-row>')
    for hcell in headers:
        emit(f'<table:table-cell table:style-name="CellHead" office:value-type="string">'
             f'<text:p text:style-name="CellHeadP">{esc(hcell)}</text:p></table:table-cell>')
    emit('</table:table-row>')
    for r in rows:
        emit('<table:table-row>')
        for cell in r:
            emit(f'<table:table-cell table:style-name="Cell" office:value-type="string">'
                 f'<text:p text:style-name="CellP">{cell}</text:p></table:table-cell>')
        emit('</table:table-row>')
    emit('</table:table>')

_tbln = 0
colstyles = []  # (name, width_cm)

# =====================================================================
# PORTADA
# =====================================================================
emit('<text:p text:style-name="CoverKicker">CardioDetect · Proyecto de Titulación</text:p>')
emit('<text:p text:style-name="CoverTitle">Documento Técnico del Proyecto</text:p>')
emit('<text:p text:style-name="CoverSub">Enmaquetado, Ingeniería, Arquitectura, Tecnologías, Base de Datos, API y Backend</text:p>')
emit('<text:p text:style-name="CoverRule"/>')
emit('<text:p text:style-name="CoverMeta">Plataforma de soporte clínico cardiológico — clasificación de ECG bajo Human-in-the-Loop</text:p>')
emit('<text:p text:style-name="CoverMeta">Diego A. Elizalde Ortiz · Diego Baca Bravo · Román A. Cruz Meléndrez</text:p>')
emit('<text:p text:style-name="CoverMeta">CETI — Ingeniería en Desarrollo de Software · Guadalajara, México · Septiembre 2026</text:p>')
emit('<text:p text:style-name="PageBreak"/>')

# Indice manual
h2("Contenido")
bullets([
    "1. Desarrollo del enmaquetado",
    "2. Ingeniería",
    "3. Arquitectura del sistema",
    "4. Tecnologías",
    "5. Base de datos",
    "6. API",
    "7. Backend",
])
emit('<text:p text:style-name="PageBreak"/>')

# =====================================================================
# 1. ENMAQUETADO
# =====================================================================
h1(1, "Desarrollo del enmaquetado")
para('El enmaquetado (maquetado de interfaz) fue la primera línea de trabajo del proyecto y sigue un '
     'enfoque de ' + b("diseño primero") + ': antes de programar, se diseñaron todas las pantallas del '
     'producto en formato vectorial (SVG/Figma), sirviendo como contrato visual para el equipo de frontend.')
bullets([
    f'{b("Plataforma web (médico):")} 22 pantallas.',
    f'{b("App móvil (paciente):")} 25 pantallas.',
    f'Cada pantalla se diseñó en sus {b("4 estados")}: normal, error, cargando y vacío, para no improvisar '
    'la experiencia ante fallas o datos ausentes.',
    'El flujo crítico Human-in-the-Loop (HITL) es el centro del diseño web: el médico revisa el '
    'prediagnóstico de la IA y decide.',
])

h2("1.1 Sistema de diseño (design tokens)")
para('Para garantizar consistencia entre web y móvil, la paleta, tipografía, radios y espaciados se '
     'centralizaron en un archivo único de ' + b("design tokens") + ' (shared/design-tokens/tokens.json), '
     'del que se deriva el tema de la web (theme.css) y del móvil.')
table(
    ["Token", "Valor", "Uso"],
    [
        [b("brand.primary"), "#2F6BED", "Acciones, navegación activa, enlaces"],
        [b("cardioRed"), "#E5484D", "Infarto, urgente, anomalías, denegar"],
        [b("semantic.success"), "#16A34A", "Normal, autorizar, validado"],
        [b("semantic.warning"), "#F59E0B", "Latidos anormales / historial"],
        [b("surface.background"), "#F3F6FB", "Fondo del área de contenido"],
        [b("typography.web"), "Inter", "Tipografía base de la web (Roboto en móvil)"],
    ],
    widths=[3, 2, 6],
)

h2("1.2 Mapa de navegación")
image("diag-navegacion.png", 16.6, "Flujo de navegación del enmaquetado (web y móvil).")

h2("1.3 Pantallas representativas")
para('Ejemplos de pantallas reales del enmaquetado (exportadas de los diseños SVG del repositorio):')
image("screen-web-dashboard.png", 15.5, "Web — Dashboard/triaje del médico (02-dashboard).")
image("screen-web-estudio.png", 15.5, "Web — Estudio con IA y validación HITL: imagen del ECG, confianza por clase y anomalías (05-estudio-ia).")
image("screen-mobile-subirecg.png", 6.6, "Móvil — Captura y subida de ECG por el paciente (04-subir-ecg).")

h2("1.4 Del enmaquetado al código")
bullets([
    'El frontend web (React) implementa las pantallas diseñadas: Login, Dashboard, Pacientes, '
    'Expediente y Estudio (HITL).',
    'El tema visual (theme.css) se extrajo directamente de los tokens, manteniendo fidelidad con el diseño.',
    'Los estados de error, carga y vacío ya estaban diseñados, por lo que el código los cubre sin ambigüedad.',
    'En la pantalla de estudio, el enmaquetado se enriqueció con explicabilidad: recuadros de anomalías '
    'sobre la imagen (bbox), barras de z-score y mini-gráficas de las derivaciones.',
])

# =====================================================================
# 2. INGENIERIA
# =====================================================================
h1(2, "Ingeniería")
h2("2.1 Metodología")
para('El proyecto se organiza con ' + b("Scrum") + ' (sprints de 2 semanas) y un principio rector: '
     'los contratos de integración se congelan antes de programar, para habilitar el trabajo en paralelo '
     'de los tres integrantes contra ' + b("mocks") + '.')
bullets([
    f'{b("Contratos primero:")} se congelan el esquema de BD, el contrato de la API (OpenAPI) y el '
    'contrato del microservicio de IA (/predict).',
    f'{b("Vertical slices sobre capas:")} priorizar un flujo completo de punta a punta (subir ECG → '
    'inferir → validar → recetar) antes que “terminar” cada capa por separado.',
    f'{b("HITL es el corazón:")} la validación médica y su trazabilidad (auditoría) son requisito, no extra.',
    f'{b("Cumplimiento desde el día 1:")} NOM-024, RBAC, cifrado ≥128 bits y HTTPS se diseñan al inicio.',
    f'{b("Cada PR prueba lo suyo:")} nada se integra a master sin pruebas ni CI en verde.',
])

h2("2.2 Equipo y líneas de trabajo")
table(
    ["Integrante", "Workstream primario", "Componente"],
    [
        ["Diego Elizalde (PM)", "Módulo de IA + coordinación y documentación", "ai/"],
        ["Diego Baca", "Backend, API y BD + Seguridad", "backend/"],
        ["Román Cruz", "Frontend web (React) + móvil (Kotlin)", "web/ , mobile/"],
    ],
    widths=[3, 6, 2.5],
)

h2("2.3 Requerimientos no funcionales clave")
table(
    ["ID", "Requerimiento"],
    [
        ["RNF-02", "Cifrado ≥128 bits de datos sensibles y de recetas (además de TLS en tránsito)."],
        ["RNF-03", "Control de acceso por rol (RBAC): paciente y médico, con aislamiento de datos."],
        ["RNF-05", "Latencia de inferencia &lt; 5 s por imagen en CPU."],
        ["NOM-024", "Receta estructurada con catálogo oficial + firma electrónica simple."],
    ],
    widths=[1.5, 9],
)

h2("2.4 Flujo de trabajo y calidad")
bullets([
    f'{b("Git flow:")} rama por tarea desde master (feat/, fix/, docs/); nunca push directo; todo entra por Pull Request.',
    f'{b("Regla de PR:")} CI en verde + 1 revisión de otro integrante.',
    f'{b("Definition of Done:")} cumple criterios, pruebas en verde, respeta contratos y diseños, sin '
    'secretos, documentación actualizada.',
    f'{b("CI/CD (GitHub Actions):")} lint + pruebas por componente, con TDD (Vitest/pytest) y BDD '
    '(Cucumber/Gherkin), build de Docker y despliegue a Azure condicionado (gated).',
])

# =====================================================================
# 3. ARQUITECTURA
# =====================================================================
h1(3, "Arquitectura del sistema")
para('CardioDetect es un sistema distribuido de cuatro componentes que se comunican por contratos '
     'explícitos. Los clientes (móvil y web) solo hablan con la API REST; la API orquesta la base de '
     'datos, el almacenamiento de imágenes y el microservicio de IA.')
image("diag-arquitectura.png", 16.6, "Vista general de la arquitectura y su despliegue en Azure.")

h2("3.1 Componentes")
bullets([
    f'{b("App móvil (paciente):")} Kotlin/Jetpack Compose. Captura y sube la foto del ECG y consulta '
    'estudios y recetas.',
    f'{b("Plataforma web (médico):")} React + Vite + TypeScript. Aloja el flujo HITL y la emisión de recetas.',
    f'{b("Backend / API REST:")} orquestador central (Laravel objetivo). Auth, estudios, validación, '
    'recetas, auditoría y cifrado.',
    f'{b("Microservicio de IA:")} Python/FastAPI con clasificador XGBoost. Stateless: recibe imagen y '
    'devuelve prediagnóstico.',
    f'{b("Datos e infraestructura:")} PostgreSQL (expedientes), Blob Storage (imágenes) y Key Vault '
    '(secretos), sobre Microsoft Azure.',
])

h2("3.2 Flujo extremo a extremo (HITL)")
image("diag-flujo-hitl.png", 16.6, "Recorrido de un estudio: de la captura al registro de la validación médica.")
para('El paciente o el médico sube la imagen; el backend la guarda en Blob y llama al microservicio de '
     'IA, que ejecuta el pipeline por capas y devuelve clase, confianza por clase y anomalías (o un 422 si '
     'la imagen no es un ECG válido). El backend persiste la predicción; el médico la revisa y decide '
     '(autorizar / denegar / corregir). Toda decisión queda en la bitácora de auditoría y puede derivar en '
     'una receta estructurada.')

h2("3.3 Despliegue en Azure")
bullets([
    "App Service — backend Laravel.",
    "Container Apps (scale-to-zero) — microservicio de IA.",
    "PostgreSQL Flexible Server — base de datos.",
    "Blob Storage — imágenes de ECG.",
    "Key Vault — secretos y claves de cifrado.",
])

# =====================================================================
# 4. TECNOLOGIAS
# =====================================================================
h1(4, "Tecnologías")
table(
    ["Componente", "Lenguaje / Framework", "Pruebas", "Infraestructura"],
    [
        ["IA", "Python · FastAPI · XGBoost · neurokit2 · ONNX (futuro)", "pytest", "Docker → Container Apps"],
        ["Backend", "Laravel (PHP) · objetivo; demo en Node/Express/TS", "PHPUnit / Vitest · Cucumber", "App Service"],
        ["Web", "React · Vite · TypeScript", "Vitest · Playwright", "Nginx · Docker"],
        ["Móvil", "Kotlin · Jetpack Compose", "JUnit · Espresso", "Android"],
        ["Datos", "PostgreSQL · Blob · Key Vault", "—", "Azure"],
        ["DevOps", "GitHub Actions (CI/CD) · Docker", "TDD + BDD", "Azure (deploy gated)"],
    ],
    widths=[2, 5.5, 3, 3.5],
)
h2("4.1 Decisiones clave")
bullets([
    f'{b("Contrato único de API (ADR-006):")} el plan define backend Laravel, pero el entorno de desarrollo '
    'no tenía PHP/Composer; se construyó un backend demo en Node/Express/TypeScript que implementa el '
    'MISMO contrato OpenAPI. Así puede sustituirse por Laravel detrás del mismo contrato sin tocar el frontend.',
    f'{b("IA stateless + scale-to-zero:")} el microservicio no persiste nada y escala a cero para ahorrar costo.',
    f'{b("ONNX a futuro:")} exportar el modelo para inferencia portable y rápida.',
    f'{b("Design tokens compartidos:")} una sola fuente de estilo para web y móvil.',
])

# =====================================================================
# 5. BASE DE DATOS
# =====================================================================
h1(5, "Base de datos")
para('Modelo relacional en PostgreSQL, congelado en Sprint 0. Las migraciones del backend implementan '
     'este esquema; usa UUID como clave primaria en las entidades de negocio para evitar enumeración.')
image("diag-erd.png", 16.6, "Diagrama entidad-relación de CardioDetect.")

h2("5.1 Entidades principales")
table(
    ["Entidad", "Propósito", "Claves / notas"],
    [
        ["users", "Cuenta de acceso (paciente o médico)", "PK id; email UK; signature_password_hash"],
        ["doctors / patients", "Perfil por rol (1–1 con users)", "patients.doctor_id vincula RBAC"],
        ["studies", "Estudio de ECG subido", "image_blob_url; status"],
        ["predictions", "Resultado de la IA (1–1 con study)", "predicted_class; confidence, anomalies (jsonb)"],
        ["validations", "Decisión HITL del médico", "action; final_class; validated_at"],
        ["prescriptions / items", "Receta estructurada NOM-024", "items referencian el catálogo oficial"],
        ["medications_catalog", "Cuadro Básico de Medicamentos", "key PK (clave oficial)"],
        ["audit_log", "Bitácora inmutable", "append-only (sin UPDATE/DELETE)"],
    ],
    widths=[2.5, 5, 5],
)

h2("5.2 Reglas de diseño")
bullets([
    f'{b("RBAC (RNF-03):")} un paciente solo ve lo suyo; un médico solo accede a sus pacientes (vía doctor_id).',
    f'{b("Firma electrónica (NOM-024):")} signature_password_hash es una segunda credencial, distinta de la '
    'de acceso, exigida para firmar recetas.',
    f'{b("Recetas estructuradas:")} los fármacos siempre referencian medications_catalog.key (sin texto libre).',
    f'{b("Auditoría append-only:")} registra login, validaciones HITL, creación/firma de recetas y accesos.',
    f'{b("Cifrado (RNF-02):")} campos sensibles cifrados a nivel de aplicación con clave ≥128 bits (Key Vault).',
])

# =====================================================================
# 6. API
# =====================================================================
h1(6, "API")
para('API REST central especificada en OpenAPI 3.0.3 (v0.1.0), congelada en Sprint 0. Autenticación con '
     'JWT (bearer) y autorización por rol (RBAC). Orquesta clientes, base de datos y microservicio de IA.')

h2("6.1 Endpoints principales")
table(
    ["Método y ruta", "Descripción", "Notas"],
    [
        [b("POST /auth/login"), "Inicia sesión (paciente o médico)", "Devuelve access + refresh token"],
        [b("GET /me"), "Perfil del usuario autenticado", "JWT"],
        [b("GET /patients"), "Lista de pacientes del médico", "Solo rol doctor (RBAC)"],
        [b("GET /patients/{id}"), "Expediente clínico", "RBAC por doctor_id"],
        [b("POST /studies"), "Sube ECG y crea estudio", "Dispara inferencia con IA"],
        [b("GET /studies/{id}"), "Detalle con predicción y anomalías", "—"],
        [b("POST /studies/{id}/validate"), "Validación HITL", "authorize / deny / correct"],
        [b("GET /medications"), "Catálogo oficial (solo lectura)", "Cuadro Básico"],
        [b("POST /prescriptions"), "Crea receta (borrador)", "Solo claves del catálogo"],
        [b("POST /prescriptions/{id}/sign"), "Firma y emite la receta", "Segunda contraseña (NOM-024)"],
    ],
    widths=[4.5, 5, 4],
)

h2("6.2 Contrato con el microservicio de IA")
para('El backend consume el microservicio por red interna con una clave de servicio (X-Service-Key). '
     'Endpoint principal: ' + b("POST /predict") + ' (multipart con la imagen). Respuesta 200 (ejemplo abreviado):')
code('''{
  "model_version": "1.0.0",
  "predicted_class": "MI",
  "confidence": { "MI": 0.594, "HB": 0.313, "Normal": 0.082, "PMI": 0.011 },
  "anomalies": [
    { "lead": "aVR", "label": "Desnivel ST", "z": -7.73, "bbox": [400, 0, 400, 276] }
  ],
  "quality": { "is_ecg": true, "n_valid_leads": 13 },
  "processing_ms": 322.6
}''')
bullets([
    'predicted_class ∈ {MI, HB, PMI, Normal} y es el argmax de confidence (las 4 clases suman ≈ 1.0).',
    f'{b("Compuerta de validez:")} si la señal no es un ECG plausible, el servicio responde 422 en vez de '
    'emitir un prediagnóstico basura (seguridad clínica HITL).',
    'anomalies[].bbox = [x, y, w, h] en píxeles sobre la imagen recibida (el front la escala).',
    'model_version viaja en cada respuesta y se persiste en la tabla predictions para trazabilidad.',
])

h2("6.3 Manejo de errores")
para('Cuerpo uniforme {error, message, detail?}. Códigos: 400 missing_image, 401 unauthorized, '
     '413 payload_too_large (&gt;15 MB), 415 unsupported_media_type, 422 signal_not_detected, '
     '503 model_not_loaded.')

# =====================================================================
# 7. BACKEND
# =====================================================================
h1(7, "Backend")
para('El backend es el orquestador central del sistema: autentica, aplica RBAC, almacena imágenes, '
     'coordina la inferencia de IA, persiste resultados, gestiona el flujo HITL y las recetas, y registra '
     'la auditoría. Es el único componente que hablan los clientes.')

h2("7.1 Estructura de módulos")
table(
    ["Módulo", "Responsabilidad"],
    [
        [b("routes/"), "Endpoints por dominio: auth, patients, studies, medications, prescriptions"],
        [b("services/iaClient"), "Orquesta la IA: reenvía la imagen a POST {IA_URL}/predict"],
        [b("store/"), "Persistencia (demo en memoria; PostgreSQL en producción)"],
        [b("auth/"), "JWT (emisión/validación) y hashing de contraseñas"],
        [b("middleware/"), "Autenticación y control de acceso por rol (RBAC)"],
    ],
    widths=[3, 8],
)

h2("7.2 Integración con la IA")
para('Al recibir POST /studies, el backend guarda la imagen en Blob, llama al microservicio de IA '
     '(iaClient), recibe clase + confianza + anomalías y las persiste en la tabla predictions. La respuesta '
     '422 del servicio se mapea a la pantalla de error de estudio (imagen no válida como ECG).')

h2("7.3 Seguridad")
bullets([
    "Autenticación JWT (access corto + refresh) y RBAC paciente/médico.",
    "Cifrado ≥128 bits de datos sensibles y HTTPS en tránsito.",
    "Rate limiting, validación OWASP Top 10 y secretos en Key Vault.",
    "Bitácora de auditoría inmutable para acciones críticas (login, HITL, firma de recetas).",
])

h2("7.4 Estado de implementación")
para('Objetivo: Laravel (PHP) + PostgreSQL. Como referencia funcional se construyó un backend demo en '
     'Node/Express/TypeScript que implementa el mismo contrato OpenAPI y se verificó de punta a punta con '
     'la IA real (subir ECG → backend → IA → prediagnóstico persistido → validación HITL). Cuenta con '
     'pruebas TDD (Vitest/supertest) y BDD (Cucumber/Gherkin). Laravel podrá sustituirlo detrás del mismo '
     'contrato sin afectar al frontend.')

# Referencias
h1(8, "Referencias (contratos del proyecto)")
bullets([
    "docs/api/openapi.yaml — contrato de la API REST.",
    "docs/api/ia-service.md — contrato del microservicio de IA.",
    "docs/db/ERD.md · docs/db/schema.sql — modelo de datos.",
    "shared/design-tokens/tokens.json — sistema de diseño.",
    "docs/PLAN_DESARROLLO.md — plan ejecutable y workstreams.",
])

# =====================================================================
# ENSAMBLADO DEL DOCUMENTO
# =====================================================================
BODY = "".join(_out)
COLSTYLE_XML = "".join(
    f'<style:style style:name="{n}" style:family="table-column">'
    f'<style:table-column-properties style:column-width="{w}cm"/></style:style>'
    for n, w in colstyles
)

STYLES = f'''
 <office:styles>
  <style:style style:name="Standard" style:family="paragraph"/>
 </office:styles>
 <office:automatic-styles>
  <style:page-layout style:name="PL">
   <style:page-layout-properties fo:page-width="21.59cm" fo:page-height="27.94cm"
     fo:margin-top="2.2cm" fo:margin-bottom="2cm" fo:margin-left="2.2cm" fo:margin-right="2.2cm"/>
  </style:page-layout>

  <style:style style:name="Body" style:family="paragraph">
   <style:paragraph-properties fo:margin-bottom="0.18cm" fo:text-align="justify" fo:line-height="130%"/>
   <style:text-properties fo:font-size="11pt" fo:color="{INK}" style:font-name="Liberation Sans"/>
  </style:style>
  <style:style style:name="Bullet" style:family="paragraph">
   <style:paragraph-properties fo:margin-left="0.5cm" fo:margin-bottom="0.1cm" fo:text-indent="-0.5cm" fo:line-height="128%"/>
   <style:text-properties fo:font-size="11pt" fo:color="{INK}" style:font-name="Liberation Sans"/>
  </style:style>
  <style:style style:name="Strong" style:family="text">
   <style:text-properties fo:font-weight="bold"/>
  </style:style>
  <style:style style:name="H1" style:family="paragraph">
   <style:paragraph-properties fo:margin-top="0.5cm" fo:margin-bottom="0.25cm" fo:border-bottom="2pt solid {BLUE}" fo:padding-bottom="0.1cm" fo:keep-with-next="always"/>
   <style:text-properties fo:font-size="18pt" fo:font-weight="bold" fo:color="{TEAL}" style:font-name="Liberation Sans"/>
  </style:style>
  <style:style style:name="H2" style:family="paragraph">
   <style:paragraph-properties fo:margin-top="0.35cm" fo:margin-bottom="0.15cm" fo:keep-with-next="always"/>
   <style:text-properties fo:font-size="13pt" fo:font-weight="bold" fo:color="{BLUE}" style:font-name="Liberation Sans"/>
  </style:style>
  <style:style style:name="Figure" style:family="paragraph">
   <style:paragraph-properties fo:text-align="center" fo:margin-top="0.2cm" fo:margin-bottom="0.05cm"/>
  </style:style>
  <style:style style:name="Caption" style:family="paragraph">
   <style:paragraph-properties fo:text-align="center" fo:margin-bottom="0.3cm"/>
   <style:text-properties fo:font-size="9pt" fo:font-style="italic" fo:color="{MUT}"/>
  </style:style>
  <style:style style:name="Code" style:family="paragraph">
   <style:paragraph-properties fo:background-color="#F3F6FB" fo:margin-left="0.3cm" fo:padding="0.05cm"/>
   <style:text-properties fo:font-size="9.5pt" style:font-name="Liberation Mono" fo:color="#14233A"/>
  </style:style>
  <style:style style:name="PageBreak" style:family="paragraph">
   <style:paragraph-properties fo:break-after="page"/>
  </style:style>

  <style:style style:name="CoverKicker" style:family="paragraph">
   <style:paragraph-properties fo:margin-top="3.5cm" fo:text-align="center"/>
   <style:text-properties fo:font-size="13pt" fo:font-weight="bold" fo:color="{BLUE}" fo:letter-spacing="0.05cm"/>
  </style:style>
  <style:style style:name="CoverTitle" style:family="paragraph">
   <style:paragraph-properties fo:text-align="center" fo:margin-top="0.5cm"/>
   <style:text-properties fo:font-size="30pt" fo:font-weight="bold" fo:color="{TEAL}"/>
  </style:style>
  <style:style style:name="CoverSub" style:family="paragraph">
   <style:paragraph-properties fo:text-align="center" fo:margin-top="0.3cm"/>
   <style:text-properties fo:font-size="13pt" fo:font-style="italic" fo:color="{MUT}"/>
  </style:style>
  <style:style style:name="CoverRule" style:family="paragraph">
   <style:paragraph-properties fo:text-align="center" fo:margin-top="0.5cm" fo:margin-bottom="0.5cm"
     fo:border-bottom="2pt solid {BLUE}" style:width="4cm"/>
  </style:style>
  <style:style style:name="CoverMeta" style:family="paragraph">
   <style:paragraph-properties fo:text-align="center" fo:margin-top="0.1cm"/>
   <style:text-properties fo:font-size="11pt" fo:color="{INK}"/>
  </style:style>

  <style:style style:name="frImg" style:family="graphic">
   <style:graphic-properties style:vertical-pos="middle" style:vertical-rel="baseline"
     fo:border="0.5pt solid #E4EAF2"/>
  </style:style>

  <style:style style:name="TblStyle" style:family="table">
   <style:table-properties style:width="{CONTENT_W}cm" table:align="center" fo:margin-top="0.15cm" fo:margin-bottom="0.35cm"/>
  </style:style>
  {COLSTYLE_XML}
  <style:style style:name="CellHead" style:family="table-cell">
   <style:table-cell-properties fo:background-color="{TEAL}" fo:border="0.5pt solid #B9C4D2" fo:padding="0.12cm"/>
  </style:style>
  <style:style style:name="Cell" style:family="table-cell">
   <style:table-cell-properties fo:border="0.5pt solid #D8E0EA" fo:padding="0.1cm"/>
  </style:style>
  <style:style style:name="CellHeadP" style:family="paragraph">
   <style:text-properties fo:font-size="10pt" fo:font-weight="bold" fo:color="#FFFFFF"/>
  </style:style>
  <style:style style:name="CellP" style:family="paragraph">
   <style:text-properties fo:font-size="10pt" fo:color="{INK}"/>
  </style:style>
 </office:automatic-styles>
 <office:master-styles>
  <style:master-page style:name="Standard" style:page-layout-name="PL"/>
 </office:master-styles>
'''

DOC = (
 '<?xml version="1.0" encoding="UTF-8"?>\n'
 '<office:document '
 'xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
 'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
 'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
 'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
 'xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" '
 'xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" '
 'xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0" '
 'office:version="1.2" '
 'office:mimetype="application/vnd.oasis.opendocument.text">'
 + STYLES +
 '<office:body><office:text>' + BODY + '</office:text></office:body></office:document>'
)

with open("cardiodetect_documento.fodt", "w", encoding="utf-8") as f:
    f.write(DOC)
print("FODT escrito.", len(BODY), "bytes de cuerpo,", _imgn, "figuras,", _tbln, "tablas")
