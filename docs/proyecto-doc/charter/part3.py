# -*- coding: utf-8 -*-
"""Metodologia administrativa y enfoque tecnico."""
from charter_lib import (bullets, caption, code, h1, h2, h3, note, numbers,
                         para, table)


def build(doc):
    _metodologia_admin(doc)
    _enfoque(doc)


# ==========================================================================
# 14. METODOLOGIA ADMINISTRATIVA
# ==========================================================================
def _metodologia_admin(doc):
    h1(doc, "14. Metodología Administrativa")
    para(doc,
         "La gestión de CardioDetect no se apoya en una sola metodología administrativa, sino "
         "en una **combinación deliberada de enfoques**, cada uno aplicado al momento y al "
         "módulo donde aporta más valor. Esta sección documenta las metodologías evaluadas, "
         "la selección justificada y la forma concreta en que se aplicaron durante la "
         "ejecución del proyecto.")

    h2(doc, "14.1 Matriz de evaluación de enfoques administrativos")
    para(doc,
         "Se evaluaron seis enfoques o teorías administrativas ampliamente documentadas, "
         "considerando su descripción, una organización representativa que la aplica y su "
         "pertinencia para un proyecto de software médico desarrollado por un equipo pequeño "
         "en contexto académico.")

    table(doc,
          ["Metodología / teoría (autor)", "Descripción del enfoque",
           "Organización que la aplica"],
          [
              ["**Scrum** — marco ágil (Schwaber y Sutherland, 1995)",
               "Marco iterativo-incremental que organiza el trabajo en Sprints de 2 a 4 "
               "semanas, con roles (Product Owner, Scrum Master, Equipo de Desarrollo), "
               "eventos (planificación, daily, review, retrospectiva) y artefactos (Product "
               "Backlog, Sprint Backlog e Incremento).",
               "**Spotify**, que adaptó Scrum a su modelo de Squads y Tribes para liberar "
               "software de forma continua con equipos autónomos y alineados."],
              ["**Kanban / Lean** (Ohno, Sistema de Producción Toyota, 1950s; formalizado "
               "para software por Anderson, 2010)",
               "Método visual de flujo continuo que limita el trabajo en progreso (WIP), usa "
               "un tablero (Por hacer / En curso / Hecho) y elimina desperdicio para "
               "maximizar el flujo.",
               "**Toyota** en su origen, y equipos de ingeniería de **Microsoft**, que "
               "visualizan cuellos de botella y equilibran la carga de trabajo."],
              ["**Lean Startup** (Ries, 2011)",
               "Enfoque para desarrollar productos en condiciones de incertidumbre mediante "
               "el ciclo Construir–Medir–Aprender, el Producto Mínimo Viable (MVP) y la "
               "validación con métricas.",
               "**Dropbox**, que validó la demanda con un MVP en video antes de construir el "
               "producto completo, reduciendo riesgo e inversión."],
              ["**Administración por Objetivos → OKR** (Drucker, 1954; evolucionada a OKR "
               "por Grove en Intel)",
               "La dirección y el equipo definen objetivos medibles y se evalúan por "
               "resultados, alineando las metas individuales con las del proyecto.",
               "**Intel** y **Google**, que utilizan OKR para alinear a toda la organización "
               "hacia metas claras y medibles."],
              ["**Design Thinking** (raíces en Simon, 1969; popularizado por Brown e IDEO y "
               "la d.school de Stanford)",
               "Enfoque centrado en el usuario con cinco fases: Empatizar, Definir, Idear, "
               "Prototipar y Evaluar.",
               "**IBM**, que implementa IBM Design Thinking para diseñar productos usables "
               "centrados en necesidades reales del usuario."],
              ["**Six Sigma** (Smith, Motorola, 1986; impulsada por Welch en General "
               "Electric)",
               "Metodología de mejora de la calidad basada en datos que reduce la "
               "variabilidad y los defectos mediante el ciclo DMAIC: Definir, Medir, "
               "Analizar, Mejorar y Controlar.",
               "**Motorola** y **General Electric**, que la usan para minimizar defectos y "
               "garantizar calidad consistente en procesos críticos."],
          ],
          widths=[4.3, 6.4, 5.2], size=8.5)
    caption(doc, "Tabla 4. Matriz de evaluación de enfoques administrativos (descripción y "
                 "referente de aplicación).")

    table(doc,
          ["Metodología", "Ventajas y beneficios para CardioDetect",
           "Módulo o momento de aplicación"],
          [
              ["**Scrum**",
               "Permite construir los cuatro componentes por incrementos, incorporar la "
               "retroalimentación del cardiólogo (HITL) en cada revisión y re-priorizar el "
               "backlog según los hallazgos técnicos.",
               "**Gestión global del desarrollo:** cada Sprint entrega una capacidad "
               "completa (extracción de señal, clasificación, panel HITL, recetas)."],
              ["**Kanban / Lean**",
               "Visibiliza el pipeline de datos y validaciones, limita las tareas "
               "simultáneas en un equipo reducido y ordena la cola de estudios pendientes de "
               "revisión médica.",
               "**Operación diaria:** gestión del backlog técnico y del flujo de validación "
               "de ECG que espera confirmación del cardiólogo."],
              ["**Lean Startup**",
               "Permite validar el MVP —clasificación básica más validación humana— con "
               "médicos reales antes de invertir en todos los módulos, y pivotar según el "
               "aprendizaje.",
               "**Fase inicial de validación:** el prototipo integrado (IA, web y móvil) "
               "funciona como MVP para probar la propuesta de valor."],
              ["**OKR (APO)**",
               "Fija objetivos cuantificables —sensibilidad del modelo, tiempo de validación "
               "por estudio, latencia de inferencia— y alinea a un equipo pequeño hacia los "
               "indicadores del proyecto de titulación.",
               "**Planeación estratégica:** definición de métricas de éxito al inicio de "
               "cada etapa o entrega."],
              ["**Design Thinking**",
               "Asegura que el panel de anomalías y la experiencia del cardiólogo y del "
               "paciente sean claros, confiables y usables.",
               "**Diseño de UX/UI** de la web y la aplicación móvil, antes de implementar "
               "las interfaces."],
              ["**Six Sigma / DMAIC**",
               "En un sistema médico, reducir falsos negativos y positivos es crítico; DMAIC "
               "permite medir y controlar la calidad del modelo y la brecha de dominio.",
               "**Aseguramiento de calidad:** evaluación y control de las métricas del "
               "modelo y del pipeline de procesamiento."],
          ],
          widths=[2.6, 7.0, 6.3], size=8.5)
    caption(doc, "Tabla 5. Matriz de evaluación (beneficio esperado y momento de aplicación).")

    h2(doc, "14.2 Selección justificada")
    para(doc,
         "Ninguna de las metodologías evaluadas cubre por sí sola las necesidades del "
         "proyecto: el desarrollo requiere iteración, la operación requiere control de flujo, "
         "la dirección requiere metas medibles, las interfaces requieren diseño centrado en el "
         "usuario y el modelo de inteligencia artificial requiere control estadístico de "
         "calidad. Se adopta por tanto una **combinación estructurada**, con Scrum como marco "
         "central y los demás enfoques operando dentro de él:")
    numbers(doc, [
        "**Scrum** como marco central de gestión del desarrollo, con entregas incrementales de "
        "los cuatro componentes.",
        "**Kanban/Lean** para la operación diaria y el flujo de validación de ECG.",
        "**OKR (Administración por Objetivos)** para fijar y medir los objetivos del proyecto.",
        "**Design Thinking** en el diseño de las interfaces del flujo Human-in-the-Loop.",
        "**Six Sigma / DMAIC** como marco de calidad para el módulo de inteligencia "
        "artificial, dado el contexto médico donde el error tiene alto impacto.",
    ], num_id=2)
    para(doc,
         "**Lean Startup** se conserva como marco conceptual del enfoque de MVP —construir lo "
         "mínimo que permita aprender antes de invertir en el resto— pero no se adopta como "
         "metodología de gestión formal, porque el proyecto no persigue la validación de un "
         "modelo de negocio comercial sino la construcción de un sistema verificable con fines "
         "académicos.")

    h2(doc, "14.3 Aplicación de Scrum en el proyecto")
    para(doc,
         "Scrum se instancia en el equipo de la siguiente forma, adaptando roles y eventos al "
         "tamaño del equipo y al contexto académico:")
    table(doc,
          ["Elemento de Scrum", "Instancia en CardioDetect"],
          [
              ["Product Owner", "Diego Alejandro Elizalde Ortiz, responsable del backlog y de "
                                "la priorización."],
              ["Scrum Master", "Rol rotativo entre los integrantes; facilita las ceremonias y "
                               "remueve impedimentos."],
              ["Equipo de Desarrollo", "Los tres integrantes, organizados por flujo de trabajo "
                                       "(IA, backend y seguridad, frontend web y móvil)."],
              ["Sprint", "Iteración de dos semanas, con entregables verificables definidos al "
                         "inicio."],
              ["Eventos", "Planificación de Sprint, daily asíncrono, Sprint Review con demo "
                          "grabada para los asesores y retrospectiva."],
              ["Artefactos", "Product Backlog, Sprint Backlog e Incremento, gestionados en un "
                             "tablero de GitHub Projects."],
              ["Definition of Done", "Código en el repositorio, pruebas automatizadas, "
                                     "documentación, revisión por otro integrante e "
                                     "integración exitosa en la rama principal."],
          ],
          widths=[4.4, 11.5])
    caption(doc, "Tabla 6. Instanciación de Scrum en el proyecto.")
    para(doc,
         "El roadmap se ejecuta sobre el principio de **contratos primero**: antes de programar "
         "funcionalidades se congelan el esquema de base de datos, el contrato de la API REST "
         "(OpenAPI) y el contrato del microservicio de inteligencia artificial. Con los "
         "contratos estables, cada integrante avanza en paralelo contra simulaciones "
         "(*mocks*), lo que evita el bloqueo mutuo y la integración tardía.")

    h2(doc, "14.4 Aplicación de Kanban/Lean en la operación")
    bullets(doc, [
        "**Tablero visual** con columnas Backlog → Por hacer → En curso → Revisión → Hecho, "
        "que refleja el estado real de cada tarea técnica.",
        "**Límite de trabajo en progreso** por integrante, para evitar que un equipo pequeño "
        "abra más frentes de los que puede cerrar.",
        "**Cola de validación clínica**: en la propia plataforma, los estudios pendientes de "
        "confirmación del cardiólogo se ordenan y priorizan como un flujo Kanban, con los "
        "casos de mayor riesgo al frente.",
        "**Eliminación de desperdicio**: se descartó el trabajo que no aportaba valor "
        "verificable, como la exportación del modelo a un formato alternativo de inferencia "
        "cuyo beneficio real era marginal frente al costo de la visión por computadora.",
    ])

    h2(doc, "14.5 Objetivos y resultados clave (OKR)")
    para(doc,
         "Los OKR traducen los objetivos del proyecto en resultados medibles. La columna de "
         "estado refleja la medición más reciente disponible.")
    table(doc,
          ["Objetivo", "Resultado clave (métrica)", "Meta", "Estado"],
          [
              ["O1. Construir un clasificador de ECG confiable",
               "Exactitud en validación cruzada de 5 particiones", "≥ 0.85",
               "**0.949 ± 0.023** · cumplido"],
              ["O1. Construir un clasificador de ECG confiable",
               "Sensibilidad (recall) de la clase Infarto de Miocardio", "≥ 0.95",
               "**1.000** · cumplido"],
              ["O2. Garantizar que el modelo aprenda señal clínica, no artefactos",
               "Exactitud del modelo entrenado solo con morfología frente al modelo completo",
               "Diferencia ≤ 0.02", "**0.974 vs 0.975** · cumplido"],
              ["O3. Mantener el costo de inferencia bajo",
               "Latencia de predicción por estudio en CPU", "< 5 s",
               "**0.3–0.9 s** · cumplido"],
              ["O4. Asegurar la trazabilidad del flujo clínico",
               "Flujo completo (carga, predicción, validación, receta, firma) persistente tras "
               "reinicio", "100 %", "Verificado contra PostgreSQL · cumplido"],
              ["O5. Sostener la calidad del código",
               "Pruebas automatizadas en ejecución continua", "Suite verde en cada cambio",
               "**84** pruebas en IA, **30** en backend · en curso"],
              ["O6. Validar la pertinencia clínica",
               "Encuestas aplicadas a médicos y usuarios, y entrevista a especialista",
               "≥ 1 entrevista y 2 encuestas",
               "**3 encuestas** (n = 26, n = 30 y n = 6) y **2 entrevistas** aplicadas · cumplido. "
               "Pendientes de contraste: cardiólogo en ejercicio y responsable institucional "
               "(secciones 21.5 y 22.5)"],
          ],
          widths=[4.6, 5.4, 2.4, 3.5], size=8.5)
    caption(doc, "Tabla 7. Objetivos y resultados clave del proyecto.")

    h2(doc, "14.6 Design Thinking en el diseño de las interfaces")
    para(doc,
         "El diseño de las interfaces siguió las cinco fases del enfoque, con especial peso en "
         "la empatía con el cardiólogo, cuyo tiempo es el recurso más escaso del sistema:")
    table(doc,
          ["Fase", "Aplicación concreta en CardioDetect"],
          [
              ["Empatizar", "Análisis del flujo de trabajo real del especialista y del "
                            "paciente; identificación del cuello de botella de la revisión "
                            "manual y de la pérdida de indicaciones en papel."],
              ["Definir", "Formulación del problema como un problema de priorización y "
                          "confianza, no de sustitución del diagnóstico."],
              ["Idear", "Exploración de alternativas para presentar el prediagnóstico: "
                        "resaltado de anomalías sobre la imagen original frente a reportes "
                        "textuales."],
              ["Prototipar", "Maquetas de las pantallas críticas —panel del médico, detalle "
                             "del estudio, receta y modal de firma— antes de escribir el "
                             "código de la interfaz."],
              ["Evaluar", "Validación de las maquetas y del prototipo funcional con "
                          "especialistas y usuarios mediante encuestas y entrevista "
                          "(secciones 20 a 24)."],
          ],
          widths=[2.8, 13.1])
    caption(doc, "Tabla 8. Fases de Design Thinking aplicadas al proyecto.")

    h2(doc, "14.7 Six Sigma (DMAIC) en el aseguramiento de la calidad del modelo")
    para(doc,
         "El módulo de inteligencia artificial es el componente donde un defecto tiene mayor "
         "consecuencia, por lo que su calidad se gestionó con el ciclo DMAIC:")
    table(doc,
          ["Fase DMAIC", "Aplicación en el módulo de IA"],
          [
              ["**Definir**", "El defecto crítico se define como el **falso negativo**: "
                              "clasificar como Normal un estudio con infarto. La variable "
                              "objetivo de control es la sensibilidad por clase."],
              ["**Medir**", "Validación cruzada repetida de 5×5 particiones con intervalos de "
                            "confianza al 95 % para el recall de cada clase; medición de "
                            "latencia, tamaño del modelo y calidad de imagen de entrada."],
              ["**Analizar**", "Experimentos de control para descartar atajos de adquisición: "
                               "un modelo entrenado únicamente con variables de calibración "
                               "obtiene 0.315 (equivalente al azar), mientras que uno "
                               "entrenado solo con morfología alcanza 0.974, prácticamente "
                               "igual al modelo completo (0.975). Se concluye que existe señal "
                               "diagnóstica genuina."],
              ["**Mejorar**", "Adopción de la configuración de morfología como modelo de "
                              "producción por ser igual de exacta y más robusta; "
                              "entrenamiento con pesos balanceados por clase y ajuste de "
                              "umbral para maximizar la sensibilidad de la clase crítica."],
              ["**Controlar**", "Compuerta de validez de señal que rechaza entradas que no son "
                                "ECG; umbral mínimo de exactitud como condición de "
                                "entrenamiento; suite de pruebas automatizadas ejecutada en "
                                "integración continua, incluida una prueba de humo del "
                                "contenedor de IA."],
          ],
          widths=[2.8, 13.1])
    caption(doc, "Tabla 9. Ciclo DMAIC aplicado al aseguramiento de la calidad del modelo.")
    note(doc,
         "Nota metodológica: el hallazgo de la fase Analizar es el resultado administrativo más "
         "relevante del proyecto. Una exactitud alta en un conjunto de datos limpio no "
         "constituye por sí misma evidencia de validez; fue el control estadístico el que "
         "permitió afirmar que el modelo aprende morfología clínica y no artefactos del "
         "proceso de digitalización.")


# ==========================================================================
# 15. ENFOQUE TECNICO
# ==========================================================================
def _enfoque(doc):
    h1(doc, "15. Enfoque Técnico: Prácticas de Ingeniería y Arquitectura")

    h2(doc, "15.1 Mejores prácticas de ingeniería")
    para(doc, "El equipo se compromete a sostener las siguientes prácticas durante todo el "
              "ciclo de desarrollo:")

    h3(doc, "15.1.1 Control de versiones y revisión de código")
    bullets(doc, [
        "**Ramificación disciplinada** con una rama principal de producción, una rama de "
        "integración y ramas por funcionalidad o corrección urgente.",
        "**Pull Requests obligatorios** para toda fusión hacia integración o producción, con "
        "al menos una aprobación de otro integrante.",
        "**Revisión en menos de 24 horas hábiles**, para que la revisión no se convierta en un "
        "cuello de botella.",
        "**Mensajes de commit descriptivos en español**, ligados a la tarea del backlog.",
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
        "**Módulo de IA:** pruebas unitarias por capa del pipeline, pruebas del contrato del "
        "servicio y casos de robustez con imágenes degradadas y con entradas que no son ECG.",
        "**Backend:** pruebas de integración por endpoint más escenarios de comportamiento "
        "(BDD) que ejercitan el flujo clínico completo.",
        "**Frontend:** pruebas de componentes sobre las pantallas críticas.",
        "**Integración continua:** cada Pull Request ejecuta análisis estático y la suite "
        "completa; adicionalmente se construyen las imágenes de contenedor y se realiza una "
        "prueba de humo del servicio de IA exigiendo que el modelo cargue correctamente.",
    ])

    h3(doc, "15.1.4 Seguridad desde el diseño")
    bullets(doc, [
        "Nunca se versionan credenciales; los secretos se gestionan por variables de entorno y "
        "almacén de secretos en la nube.",
        "Validación estricta de entradas en todos los endpoints.",
        "Cifrado en tránsito obligatorio y cifrado en reposo del almacenamiento.",
        "Autenticación mediante tokens con expiración corta y control de acceso basado en "
        "roles.",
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
         "                 |  JWT · RBAC · auditoria      |\n"
         "                 +---+----------------------+---+\n"
         "                     |                      |\n"
         "        +------------+-----+        +-------+---------------+\n"
         "        v                  |        v                       |\n"
         "  +------------------+     |  +--------------------------+  |\n"
         "  |  PostgreSQL      |     |  |  Microservicio de IA     |  |\n"
         "  |  (expedientes,   |     |  |  Python + FastAPI        |  |\n"
         "  |   recetas, log)  |     |  |  pipeline + XGBoost      |  |\n"
         "  +------------------+     |  +--------------------------+  |\n"
         "                           v                                v\n"
         "                 +--------------------------------------------+\n"
         "                 |  Almacenamiento de imagenes de ECG         |\n"
         "                 |  (enlace firmado de vigencia corta)        |\n"
         "                 +--------------------------------------------+\n")
    caption(doc, "Figura 1. Arquitectura distribuida de CardioDetect.")

    h3(doc, "15.2.1 Principios arquitectónicos adoptados")
    bullets(doc, [
        "**Separación de responsabilidades.** Cada componente tiene una responsabilidad única: "
        "el microservicio de IA solo procesa imágenes y devuelve predicciones, el backend "
        "orquesta la lógica de negocio y los clientes manejan presentación e interacción.",
        "**API sin estado.** Todos los endpoints son stateless y el estado reside en la base de "
        "datos, lo que permite el escalado horizontal del backend y del microservicio.",
        "**Microservicio independiente para la IA.** El módulo analítico está aislado en un "
        "contenedor separado, lo que permite actualizar el modelo sin afectar al resto del "
        "sistema y escalar la inferencia de forma independiente.",
        "**Contrato primero.** Los contratos OpenAPI —el de la API y el del servicio de IA— se "
        "congelan antes de la implementación y son la fuente de verdad: cualquier "
        "implementación que los respete puede sustituir a otra sin tocar los clientes.",
        "**Abstracción de la persistencia y del almacenamiento.** Tanto el almacén de datos "
        "como el de imágenes se definen mediante interfaces con múltiples implementaciones "
        "(memoria para pruebas, base de datos y disco o almacenamiento de objetos para "
        "producción), de modo que migrar a la nube cambia únicamente la fábrica de objetos.",
        "**Nube gestionada.** Se aprovechan servicios administrados en lugar de "
        "infraestructura autogestionada, reduciendo el costo operativo y aumentando la "
        "confiabilidad.",
        "**Defensa en profundidad.** Múltiples capas de seguridad: transporte cifrado, "
        "autenticación, autorización por roles, restricción de orígenes, validación de "
        "entradas, cifrado en reposo y gestión de secretos.",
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
          ],
          widths=[2.0, 11.4, 2.5])
    caption(doc, "Tabla 10. Registro de decisiones de arquitectura vigentes.")
