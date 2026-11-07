# -*- coding: utf-8 -*-
"""Metodologia administrativa y enfoque tecnico."""
from charter_lib import (bullets, caption, code, h1, h2, h3, note, numbers,
                         para, table)


def build(doc):
    _metodologia_admin(doc)
    _enfoque(doc)
    _normas_iso(doc)


# ==========================================================================
# 14. METODOLOGIA ADMINISTRATIVA
# ==========================================================================
def _metodologia_admin(doc):
    h1(doc, "14. Metodología Administrativa")
    para(doc,
         "El proyecto se gestionó con Scrum, adaptado a un equipo de tres personas y al "
         "calendario de titulación. Dentro de ese marco se usaron cuatro enfoques más, cada uno "
         "en un punto concreto del trabajo. La tabla 4 resume para qué se usó cada uno y dónde "
         "se puede verificar.")

    h2(doc, "14.1 Enfoques aplicados")
    table(doc,
          ["Enfoque", "Uso en CardioDetect", "Evidencia"],
          [
              ["**Scrum** (Schwaber y Sutherland, 2020)",
               "Marco de gestión: backlog priorizado por el Product Owner, entregas "
               "incrementales y revisión de cada incremento.",
               "Siete versiones del backend desplegadas en Azure entre el 12 y el 24 de "
               "septiembre, cada ronda documentada en el repositorio."],
              ["**Kanban** (Anderson, 2010)",
               "Flujo de tareas con límite de trabajo en curso. En el producto, la cola de "
               "validación del médico funciona como un tablero de flujo.",
               "El panel ordena los estudios sin validar por riesgo y, dentro de cada nivel, "
               "por tiempo de espera."],
              ["**OKR**, a partir de la administración por objetivos (Drucker, 1954)",
               "Objetivos con resultados clave medibles y meta numérica, revisados en cada "
               "versión de este documento.",
               "Tabla de la sección 14.3."],
              ["**Design Thinking** (Brown, 2008)",
               "Diseño de las interfaces a partir de lo que pidieron médicos y pacientes.",
               "Tres encuestas y dos entrevistas (secciones 20 a 23). De ellas salieron la "
               "confianza por clase en porcentaje (SC-03) y la cola por categoría de riesgo "
               "(SC-09)."],
              ["**Six Sigma, ciclo DMAIC** (Pande et al., 2000)",
               "Control de la calidad del modelo, con el falso negativo de infarto como defecto "
               "crítico.",
               "Dos fallas de medición halladas el 17 y el 27 de septiembre (sección 14.4)."],
          ],
          widths=[3.6, 6.3, 6.0], size=8.5)
    caption(doc, "Tabla 4. Enfoques administrativos aplicados en el proyecto.")

    h2(doc, "14.2 Scrum en el proyecto")
    table(doc,
          ["Elemento", "Instancia en CardioDetect"],
          [
              ["Product Owner", "Diego Alejandro Elizalde Ortiz: prioriza el backlog y acepta "
                                "cada incremento."],
              ["Equipo", "Los tres integrantes, por componente: inteligencia artificial; backend "
                         "y seguridad; web y móvil (sección 19.1)."],
              ["Iteración", "Sprint planeado de dos semanas. En septiembre, con el sistema ya "
                            "desplegado, la iteración se acortó a rondas de uno o dos días, cada "
                            "una cerrada con un despliegue."],
              ["Eventos", "Planificación, revisión con demostración para los asesores y "
                          "retrospectiva; el seguimiento diario es asíncrono."],
              ["Artefactos", "Backlog del producto, solicitudes de cambio (SC-01 a SC-20) y la "
                             "nota de cambios de cada ronda."],
              ["Definición de terminado", "Código en la rama principal con sus pruebas en "
                                          "verde, nota de cambios de la ronda y, si se "
                                          "desplegó, prueba de humo en Azure."],
          ],
          widths=[3.6, 12.3], size=9)
    caption(doc, "Tabla 5. Instanciación de Scrum en el proyecto.")

    h2(doc, "14.3 Objetivos y resultados clave")
    para(doc,
         "Los resultados corresponden al 5 de octubre de 2026. Las cifras del modelo son las de "
         "la evaluación del 27 de septiembre con electrocardiogramas distintos (sección 17.3). "
         "Las de versiones anteriores de este documento salían de una partición que tenía "
         "copias de las imágenes de prueba en el entrenamiento.")
    table(doc,
          ["Objetivo", "Resultado clave", "Meta", "Resultado"],
          [
              ["O1. Clasificador de ECG confiable",
               "Exactitud en validación cruzada con ECG distintos", "≥ 0.85",
               "**0.903 ± 0.019** · cumplido"],
              ["O1. Clasificador de ECG confiable",
               "Sensibilidad para Infarto de Miocardio", "≥ 0.95",
               "**0.60** (IC 95 %: 0.41 a 0.77) · **no cumplido**"],
              ["O2. Que el modelo aprenda señal clínica y no artefactos",
               "Exactitud del modelo sólo con morfología frente al completo",
               "Diferencia ≤ 0.02",
               "**0.906 frente a 0.903**; sólo con calibración, 0.333, cerca del azar · "
               "cumplido"],
              ["O3. Respuesta rápida en CPU",
               "Tiempo de la IA por fotografía (RNF-05)", "< 5 s",
               "**3.1 s** de media en el equipo de desarrollo · cumplido; falta medirlo en Azure"],
              ["O4. Trazabilidad del flujo clínico",
               "Carga, predicción, validación, receta y firma persistentes", "100 %",
               "En operación en Azure con PostgreSQL y bitácora · cumplido"],
              ["O5. Calidad del código",
               "Pruebas automatizadas en integración continua", "Suite en verde en cada cambio",
               "**512** pruebas el 5 de octubre (IA 150, API 222, web 69, móvil 71), más 3 "
               "escenarios BDD y 2 de punta a punta, en verde en local y en GitHub Actions · "
               "cumplido"],
              ["O6. Pertinencia clínica",
               "Trabajo de campo con médicos y usuarios", "≥ 2 encuestas y 1 entrevista",
               "**3 encuestas** (n = 26, 30 y 6) y **2 entrevistas** · cumplido. Validación con "
               "el aplicativo del 19 al 30 de octubre · pendiente"],
          ],
          widths=[3.9, 4.6, 2.4, 5.0], size=8.5)
    caption(doc, "Tabla 6. Objetivos y resultados clave del proyecto.")
    para(doc,
         "El objetivo O1 no se cumple en su segundo resultado clave. Las versiones anteriores "
         "reportaban una sensibilidad de 1.000 para infarto; con ECG distintos, cuatro de cada "
         "diez infartos no se clasifican como tales. El conjunto de datos sólo tiene 30 "
         "electrocardiogramas de infarto distintos, de ahí lo ancho del intervalo.")

    h2(doc, "14.4 Control de calidad del modelo con DMAIC")
    para(doc,
         "El defecto crítico se definió como el falso negativo de infarto, y la sensibilidad "
         "por clase fue la variable de control. El ciclo encontró dos fallas de medición que "
         "las cifras altas ocultaban. El 17 de septiembre, la fase de análisis mostró que el "
         "modelo de junio recibía en el servicio características calculadas con un código "
         "distinto al del entrenamiento; su exactitud real había bajado a 0.81, y se reentrenó "
         "como modelo 1.1.0. El 27 de septiembre, una evaluación extendida mostró que el "
         "conjunto de datos repite archivos: sus 927 imágenes son 490 electrocardiogramas "
         "distintos, y los 239 de infarto son 30 copiados hasta ocho veces.")
    para(doc,
         "Con la evaluación corregida, los controles de validez se sostienen. El modelo "
         "entrenado sólo con las variables de calibración queda cerca del azar y la prueba de "
         "permutación da p = 0.02, así que el clasificador aprende de la forma del trazo. Lo "
         "que no se sostiene es la sensibilidad para infarto. Las mejoras pendientes son "
         "reentrenar partiendo el conjunto por archivo, fijar el umbral de infarto con "
         "validación anidada y conseguir más infartos distintos. Mientras no se decida el "
         "reentrenamiento, el modelo desplegado sigue siendo el 1.2.0 (sección 17.4).")


# ==========================================================================
# 15. ENFOQUE TECNICO
# ==========================================================================
def _enfoque(doc):
    h1(doc, "15. Enfoque Técnico: Prácticas de Ingeniería y Arquitectura")

    h2(doc, "15.1 Mejores prácticas de ingeniería")
    para(doc, "El equipo se compromete a sostener las siguientes prácticas durante todo el "
              "ciclo de desarrollo:")

    h3(doc, "15.1.1 Control de versiones")
    bullets(doc, [
        "**Una sola rama principal.** El 12 de septiembre se fusionó en ella una rama de "
        "documentación que había acumulado código, y el equipo decidió no volver a separar "
        "código y documentación en ramas distintas.",
        "**Integración continua** en cada envío a la rama principal y en cada solicitud de "
        "integración: un cambio se integra cuando sus pruebas pasan.",
        "**Mensajes de commit en español**, con el tipo de cambio al inicio (feat, fix, docs, "
        "chore) para leer el historial por tipo.",
    ])

    h3(doc, "15.1.2 Convenciones de código")
    table(doc,
          ["Tecnología", "Convención y herramientas"],
          [
              ["Python (IA)", "PEP 8, docstrings estilo Google, formateo automático y análisis "
                              "estático de linting."],
              ["TypeScript (backend y web)", "ESLint con configuración estándar y formateo "
                                             "automático con Prettier; tipado estricto."],
              ["React / React Native", "Componentes funcionales con hooks; separación entre "
                                       "capa de presentación y cliente de API."],
              ["SQL", "Esquema versionado y aplicado de forma idempotente al arranque, con "
                      "siembra inicial controlada."],
          ],
          widths=[4.4, 11.5])

    h3(doc, "15.1.3 Estrategia de pruebas")
    bullets(doc, [
        "**Módulo de IA (150 pruebas):** pruebas unitarias del lector de fotografías y de las "
        "mediciones, del contrato del servicio y de robustez con imágenes degradadas y con "
        "entradas que no son ECG.",
        "**Backend (222 pruebas):** pruebas de integración por endpoint, escenarios de "
        "comportamiento (BDD) del flujo clínico completo y una colección de Postman que se "
        "ejecuta contra la API.",
        "**Web (69 pruebas) y móvil (71):** pruebas de componentes de las pantallas "
        "críticas, más una prueba de punta a punta con Playwright del flujo de validación.",
        "**Integración continua:** ocho trabajos en GitHub Actions; además de las suites, "
        "construyen las imágenes de contenedor y prueban que el servicio de IA cargue el "
        "modelo. Después de cada despliegue se corre una prueba de humo contra Azure.",
    ])

    h3(doc, "15.1.4 Seguridad desde el diseño")
    bullets(doc, [
        "Nunca se versionan credenciales; los secretos se guardan como secretos de cada "
        "contenedor en Azure y en una carpeta local fuera del repositorio.",
        "Validación estricta de entradas en todos los endpoints.",
        "Cifrado en tránsito obligatorio y cifrado en reposo del almacenamiento.",
        "Autenticación mediante tokens con expiración corta, control de acceso basado en "
        "roles y verificación en dos pasos con códigos TOTP.",
        "El servicio de IA no tiene acceso público: sólo lo alcanza el backend, por la red "
        "interna del entorno de contenedores y con una clave de servicio.",
        "Verificación de configuración que impide arrancar en producción con valores de "
        "desarrollo, orígenes abiertos o credenciales de demostración.",
        "Las imágenes clínicas no se sirven como recursos públicos: requieren un enlace firmado "
        "de vigencia corta ligado al estudio.",
    ])

    h3(doc, "15.1.5 Documentación viva y trazabilidad de decisiones")
    bullets(doc, [
        "Archivo de contexto y README actualizados en cada componente del repositorio.",
        "Contrato de la API documentado en OpenAPI y versionado junto al código.",
        "**Registros de Decisiones de Arquitectura (ADR)** para toda decisión técnica "
        "significativa, incluidas las que revierten decisiones previas.",
        "Bitácora de desarrollo y notas de investigación con citas verificadas, que alimentan "
        "la memoria recepcional.",
    ])

    h2(doc, "15.2 Arquitectura del sistema")
    para(doc,
         "El proyecto adopta una arquitectura distribuida con separación clara de "
         "responsabilidades entre los clientes, el servidor de aplicación y el microservicio "
         "analítico:")
    code(doc,
         "   +---------------------+          +---------------------+\n"
         "   |   App movil         |          |   Web SPA           |\n"
         "   |   React Native/Expo |          |   React + Vite      |\n"
         "   |   (paciente)        |          |   (medico)          |\n"
         "   +----------+----------+          +----------+----------+\n"
         "              |  HTTPS                         |  HTTPS\n"
         "              +---------------+----------------+\n"
         "                              v\n"
         "                 +------------------------------+\n"
         "                 |  API REST                    |\n"
         "                 |  Node.js + Express + TS      |\n"
         "                 |  JWT · 2FA · RBAC · SSE      |\n"
         "                 +---+----------------------+---+\n"
         "                     |                      |\n"
         "        +------------+-----+        +-------+---------------+\n"
         "        v                  |        v                       |\n"
         "  +------------------+     |  +--------------------------+  |\n"
         "  |  PostgreSQL      |     |  |  Microservicio de IA     |  |\n"
         "  |  (expedientes,   |     |  |  Python + FastAPI        |  |\n"
         "  |   recetas, log)  |     |  |  lector + XGBoost        |  |\n"
         "  +------------------+     |  +--------------------------+  |\n"
         "                           v                                v\n"
         "                 +--------------------------------------------+\n"
         "                 |  Blob Storage: imagenes de ECG y archivos  |\n"
         "                 |  (enlace firmado de vigencia corta)        |\n"
         "                 +--------------------------------------------+\n")
    caption(doc, "Figura 1. Arquitectura distribuida de CardioDetect. Los tres servicios corren "
                 "en Azure Container Apps (México Central); el de IA sólo es accesible desde la "
                 "red interna.")

    h3(doc, "15.2.1 Principios arquitectónicos adoptados")
    bullets(doc, [
        "**Separación de responsabilidades.** Cada componente tiene una responsabilidad única: "
        "el microservicio de IA solo procesa imágenes y devuelve predicciones, el backend "
        "orquesta la lógica de negocio y los clientes manejan presentación e interacción.",
        "**Estado clínico fuera del proceso.** Expedientes, estudios, validaciones y recetas "
        "viven en PostgreSQL, y las imágenes en Blob Storage. El backend guarda en memoria "
        "sólo dos cosas: los intentos fallidos del segundo factor y las conexiones de las "
        "alertas en tiempo real. Por eso corre con una réplica; escalarlo exige mover ambas a "
        "un almacén compartido.",
        "**Microservicio independiente para la IA.** El módulo analítico está aislado en un "
        "contenedor separado, lo que permite actualizar el modelo sin afectar al resto del "
        "sistema y escalar la inferencia de forma independiente.",
        "**Contrato primero (ADR-004).** Los contratos OpenAPI —el de la API y el del servicio "
        "de IA— se congelan antes de la implementación y son la fuente de verdad: cualquier "
        "implementación que los respete puede sustituir a otra sin tocar los clientes. Así el "
        "cambio de Laravel a Node (ADR-006) no obligó a modificar la web ni la aplicación.",
        "**Abstracción de la persistencia y del almacenamiento.** Tanto el almacén de datos "
        "como el de imágenes se definen mediante interfaces con múltiples implementaciones "
        "(memoria para pruebas, base de datos y disco o almacenamiento de objetos para "
        "producción), de modo que migrar a la nube cambia únicamente la fábrica de objetos.",
        "**Nube gestionada.** Se aprovechan servicios administrados en lugar de "
        "infraestructura autogestionada, reduciendo el costo operativo y aumentando la "
        "confiabilidad.",
        "**Defensa en profundidad.** Múltiples capas de seguridad: transporte cifrado, "
        "autenticación con segundo factor, autorización por roles, restricción de orígenes, "
        "validación de entradas, cifrado en reposo y secretos fuera del repositorio.",
        "**Observabilidad.** Registro estructurado de eventos y bitácora de auditoría "
        "persistente, incluidos los intentos fallidos de firma.",
    ])

    h3(doc, "15.2.2 Decisiones de arquitectura registradas")
    para(doc,
         "Las decisiones técnicas significativas se documentan como ADR, incluidas aquellas "
         "que modifican decisiones previas. Las vigentes al cierre de esta versión son:")
    table(doc,
          ["ADR", "Decisión", "Estado"],
          [
              ["ADR-001", "XGBoost como clasificador base, con red convolucional 1D opcional "
                          "solo si la exactitud queda por debajo del umbral.", "Aceptada"],
              ["ADR-002", "Microsoft Azure como proveedor de nube.", "Aceptada"],
              ["ADR-003", "Laravel y PostgreSQL para el backend.",
               "**Superada por ADR-006**"],
              ["ADR-004", "Contratos primero: congelar esquema de datos, contrato de API y "
                          "contrato de IA antes de programar funcionalidades.", "Aceptada"],
              ["ADR-005", "Priorizar el recall (sensibilidad) del clasificador sobre la "
                          "precisión, por el costo clínico del falso negativo.", "Aceptada"],
              ["ADR-006", "Backend en Node.js/Express/TypeScript respetando el mismo contrato "
                          "OpenAPI.", "Aceptada · **definitiva**"],
              ["ADR-007", "Prototipo móvil en React Native/Expo en lugar de Kotlin nativo.",
               "Aceptada"],
              ["ADR-008", "Azure Container Apps para los tres servicios, con los secretos en la "
                          "configuración de cada contenedor en lugar de App Service y Key "
                          "Vault (12 de septiembre).", "Aceptada · registrada en la v2.9"],
              ["ADR-009", "Segundo factor con códigos TOTP (RFC 6238) para médico y paciente, "
                          "secreto cifrado con AES-256-GCM y dispositivos de confianza en la "
                          "aplicación (13 de septiembre).", "Aceptada · registrada en la v2.9"],
          ],
          widths=[2.0, 11.4, 2.5])
    caption(doc, "Tabla 10. Registro de decisiones de arquitectura vigentes.")


# ==========================================================================
# 15.3 NORMAS ISO DE CALIDAD DE REFERENCIA
# ==========================================================================
NORMAS = [
    # norma, que toma el proyecto, donde se aplico, grado
    ["**ISO 9001:2015**, sistemas de gestión de la calidad",
     "Pensamiento basado en riesgos (cláusula 6.1), información documentada (7.5), diseño y "
     "desarrollo (8.3), control de cambios (8.5.6), seguimiento y medición (9.1) y acción "
     "correctiva (10.2)",
     "Matriz de riesgos (sección 18.3), solicitudes de cambio (19.3), OKR (14.3), notas de cada "
     "ronda en el repositorio y registro de defectos con su corrección",
     "Referencia"],
    ["**ISO/IEC 25010:2023**, modelo de calidad del producto de software",
     "Sus nueve características: adecuación funcional, eficiencia de desempeño, compatibilidad, "
     "capacidad de interacción, fiabilidad, seguridad, mantenibilidad, flexibilidad y protección",
     "Clasificación y verificación de los requerimientos no funcionales (tabla siguiente)",
     "Referencia"],
    ["**ISO/IEC/IEEE 29119-3:2021**, documentación de pruebas",
     "Campos de especificación de casos de prueba, plan y reporte de resultados",
     "Documento de Pruebas del 17 de septiembre: 283 casos con su matriz de trazabilidad",
     "Aplicada en la documentación"],
    ["**ISO/IEC 27001:2022**, gestión de la seguridad de la información",
     "Controles del anexo A: 5.15 control de acceso, 5.17 información de autenticación, 8.5 "
     "autenticación segura, 8.15 registro de eventos, 8.24 uso de criptografía, 8.25 ciclo de "
     "desarrollo seguro y 8.31 separación de entornos",
     "Roles, verificación en dos pasos, bitácora de auditoría, TLS y cifrado AES-256-GCM de los "
     "secretos del segundo factor, revisión de configuración al arrancar y entorno local "
     "separado del de Azure",
     "Referencia; 28 brechas abiertas"],
    ["**ISO 14971:2019**, gestión de riesgos de dispositivos médicos",
     "Identificar peligros clínicos, estimar el riesgo, controlarlo y evaluar el riesgo residual",
     "El falso negativo de infarto como defecto crítico, compuertas de validez, validación "
     "humana obligatoria, alerta de riesgo alto y riesgo R-13",
     "Referencia parcial; sin expediente formal de riesgos"],
    ["**IEC 62304:2006+AMD1:2015**, ciclo de vida del software de dispositivos médicos",
     "Clasificación del software por su riesgo (clases A, B y C), gestión de configuración y "
     "resolución de problemas",
     "No se aplicó. Sería obligatoria para registrar el sistema como dispositivo médico (SC-11)",
     "Trabajo posterior"],
    ["**ISO 13485:2016**, sistemas de gestión de la calidad para dispositivos médicos",
     "Requisitos del sistema de calidad que exige el registro sanitario",
     "No se aplicó; condición de la ruta de certificación (SC-11)",
     "Trabajo posterior"],
]

CARACTERISTICAS = [
    ["Adecuación funcional", "RF-M01 a RF-B05", "Pruebas por endpoint, de componentes y de punta "
                                                "a punta"],
    ["Eficiencia de desempeño", "RNF-05", "3.1 s por fotografía, por debajo de 5 s"],
    ["Compatibilidad", "RNF-01", "Contrato OpenAPI compartido por la web, la app y el backend"],
    ["Capacidad de interacción", "Sección 20.5.5", "Flujo de validación aprendible en menos de "
                                                   "30 minutos; validación con usuarios pendiente"],
    ["Fiabilidad", "RF-B03, RF-B05", "Compuertas de validez, persistencia en PostgreSQL y prueba "
                                     "de humo en cada despliegue"],
    ["Seguridad", "RNF-02, RNF-03, RNF-06", "Roles, segundo factor, secretos fuera del "
                                            "repositorio y bitácora"],
    ["Mantenibilidad", "RNF-07", "512 pruebas automatizadas e integración continua"],
    ["Flexibilidad", "RNF-04", "Contenedores y contratos que permitieron cambiar Laravel por "
                               "Node sin tocar los clientes"],
    ["Protección (safety)", "RF-W04", "Validación humana obligatoria; el paciente no ve el "
                                      "prediagnóstico sin revisión médica"],
]


def _normas_iso(doc):
    h2(doc, "15.3 Normas ISO de calidad de referencia")
    para(doc,
         "La calidad del proyecto se organizó tomando como referencia normas internacionales "
         "(International Organization for Standardization [ISO], 2015, 2016, 2019, 2021, 2022, "
         "2023; International Electrotechnical Commission, 2015). Ninguna se certificó ni se "
         "auditó: se usaron como marco para decidir qué controlar y cómo documentarlo. La tabla "
         "separa las que guiaron el trabajo de las que harían falta para usar el sistema en la "
         "práctica clínica.")
    table(doc, ["Norma", "Qué toma el proyecto", "Dónde se aplicó", "Grado"], NORMAS,
          widths=[3.4, 5.0, 5.1, 2.4], size=8)
    caption(doc, "Tabla 101. Normas ISO e IEC de calidad que el proyecto tomó como referencia.")
    para(doc,
         "El modelo de ISO/IEC 25010 sirvió para comprobar que cada atributo de calidad tuviera "
         "un requerimiento y una evidencia:")
    table(doc, ["Característica (ISO/IEC 25010:2023)", "Requerimiento", "Evidencia"],
          CARACTERISTICAS, widths=[4.2, 3.4, 8.3], size=8.5)
    caption(doc, "Tabla 102. Características de calidad del producto y su evidencia.")
    para(doc,
         "Las dos últimas filas de la primera tabla son la brecha principal hacia un producto "
         "clínico. IEC 62304 e ISO 13485 exigen un sistema de calidad y un expediente técnico que "
         "un prototipo académico no tiene, y son la base de la ruta de certificación que registra "
         "la solicitud SC-11.")
