# -*- coding: utf-8 -*-
"""Seccion 22 — Entrevista abierta a una medica jubilada con trayectoria en sector publico
y privado (contraste de la seccion 21)."""
from charter_lib import bullets, caption, h1, h2, h3, note, para, table


def build(doc):
    h1(doc, "22. Entrevista a Médica con Trayectoria en los Sectores Público y Privado")
    _objetivo(doc)
    _ficha(doc)
    _desarrollo(doc)
    _respuestas(doc)
    _alcance(doc)
    _hallazgos(doc)
    _contraste(doc)
    _propuesta(doc)
    _solicitudes(doc)
    _etica(doc)


# --------------------------------------------------------------------------
def _objetivo(doc):
    h2(doc, "22.1 Objetivo de la entrevista")
    para(doc,
         "La entrevista de la sección 21 dejó hallazgos con un límite claro: procedían de un "
         "médico en formación, sin participación en decisiones económicas y con menos de cinco "
         "años de ejercicio. El equipo buscó una segunda opinión desde el extremo opuesto de la "
         "carrera clínica. La informante es una médica jubilada, de edad avanzada, que ejerció "
         "durante muchos años en hospitales públicos y privados.")
    para(doc,
         "El propósito fue doble. Primero, conocer su valoración del sistema después de verlo "
         "funcionar, en particular si le encontraba lugar en su práctica y en qué condiciones lo "
         "adoptaría. Segundo, recoger su postura sobre el uso de la inteligencia artificial en el "
         "diagnóstico médico, contada desde la experiencia de quien ejerció antes de que esta "
         "tecnología existiera.")


# --------------------------------------------------------------------------
def _ficha(doc):
    h2(doc, "22.2 Ficha técnica de la entrevista")
    table(doc,
          ["Dato", "Registro"],
          [["Nombre de la informante",
            "Reservado por el entrevistador (véase 22.10)"],
           ["Perfil",
            "Médica con amplia trayectoria clínica y formación de posgrado; actualmente "
            "**jubilada**"],
           ["Especialidad", "No registrada"],
           ["Ámbito de ejercicio", "Hospitales públicos y privados, incluido el servicio de "
                                   "urgencias"],
           ["Años de experiencia", "Muchos años de ejercicio; cifra exacta no registrada"],
           ["Fecha", "Septiembre de 2026"],
           ["Modalidad", "Entrevista abierta, precedida de una demostración del sistema"],
           ["Entrevistador", "Diego Alejandro Elizalde Ortiz"],
           ["Registro", "Notas del entrevistador; las respuestas se reportan parafraseadas"],
           ["Consentimiento", "Verbal, para participar y para usar sus opiniones en este "
                              "documento"]],
          widths=[5.6, 10.3], size=9)
    caption(doc, "Tabla 39. Ficha técnica de la segunda entrevista.")


# --------------------------------------------------------------------------
def _desarrollo(doc):
    h2(doc, "22.3 Desarrollo")
    para(doc,
         "A diferencia de la sección 21, aquí no se aplicó un cuestionario. El entrevistador "
         "mostró el sistema en funcionamiento: la carga de un electrocardiograma, la "
         "clasificación del modelo y el recuadro que señala la derivación con la anomalía. "
         "Después pidió a la informante su opinión del proyecto y, en un segundo momento, le "
         "preguntó cómo veía, desde su experiencia, que una máquina participara en el "
         "diagnóstico.")
    para(doc,
         "Cuando se le mostró el trazado de un estudio con alteración, la informante ubicó la "
         "anomalía con una sola mirada. "
         "Ese hecho se registra aparte porque condicionó buena parte de su valoración.")


# --------------------------------------------------------------------------
def _respuestas(doc):
    h2(doc, "22.4 Respuestas registradas")
    para(doc,
         "La tabla siguiente agrupa lo dicho por la informante en cinco temas. Las cifras de "
         "ingreso y costo que aparecen en el tema R2 las dio como ejemplo ilustrativo y no "
         "constituyen un dato de mercado.")
    table(doc,
          ["Nº", "Tema", "Planteamiento de la informante"],
          [["R1", "Utilidad en servicios saturados",
            "El proyecto le pareció bien. Hay momentos con muchísima carga de trabajo, como en "
            "urgencias. Ahí le parece valioso que, mientras el médico revisa a un paciente, el "
            "programa vaya analizando los otros electrocardiogramas, de modo que el médico "
            "llegue directamente a ver dónde está la anomalía."],
           ["R2", "Costo-beneficio para el médico",
            "Pidió revisar la relación costo-beneficio desde el lado del médico. Puso un "
            "ejemplo: si un médico gana 300 pesos al día y la herramienta le cuesta 200, no le "
            "resulta redituable."],
           ["R3", "Valor para un médico experimentado",
            "Ubicó la anomalía del estudio de demostración con una sola mirada. Por eso dijo que, "
            "si la herramienta no le conviene en lo económico, no la usaría."],
           ["R4", "Imagen frente a señal digital",
            "Si existen herramientas que analizan el electrocardiograma directamente desde la "
            "señal del equipo, y su costo es parecido, preferiría usarlas. Pedir al usuario que "
            "tome una fotografía del trazado consume muchísimo tiempo."],
           ["R5", "La inteligencia artificial en la medicina",
            "No la ve ni bien ni mal: ya está, y opine lo que opine, ya está. Una máquina no da "
            "el respaldo de un médico. El médico puede explicar el porqué con base en su "
            "experiencia y en las fuentes que consultó para especializarse; la inteligencia "
            "artificial puede dar falsos positivos y falsos negativos. La herramienta no va a "
            "reemplazar al médico. Hay que saber manejarla y usarla adecuadamente."]],
          widths=[0.9, 3.6, 11.4], size=9)
    caption(doc, "Tabla 40. Respuestas de la informante agrupadas por tema.")


# --------------------------------------------------------------------------
def _alcance(doc):
    h2(doc, "22.5 Alcance de la evidencia obtenida")
    para(doc,
         "La informante aporta lo que le faltaba a la entrevista de la sección 21. Conoce el "
         "flujo real de un servicio de urgencias y ejerció también en el sector privado, donde "
         "el médico paga sus herramientas de trabajo con su propio ingreso. Su opinión sobre el "
         "costo (R2) procede, por tanto, de alguien que tomó ese tipo de decisiones. Lo mismo "
         "vale para su valoración de la carga de trabajo (R1) y para su postura sobre la "
         "inteligencia artificial (R5), que resume décadas de práctica.")
    para(doc,
         "La evidencia tiene cuatro límites. Se trata de una sola informante. La entrevista fue "
         "abierta y no quedó grabada, de modo que las respuestas se reportan a partir de las "
         "notas del entrevistador y no pueden tabularse junto a las encuestas de la sección 20. "
         "La informante está jubilada, por lo que su conocimiento del equipo y de los precios "
         "actuales puede no estar al día; su mención de herramientas que leen la señal (R4) es "
         "condicional («si hay») y no identifica un producto concreto. Por último, las cifras "
         "de R2 son un ejemplo para ilustrar una proporción.")
    note(doc,
         "Esta entrevista no atiende la solicitud SC-12, que pide un cardiólogo en ejercicio, ni "
         "la SC-13, que pide un responsable de decisión institucional. Sirve como contraste "
         "clínico y económico desde la práctica individual, y así se usa en lo que sigue.")


# --------------------------------------------------------------------------
def _hallazgos(doc):
    h2(doc, "22.6 Hallazgos clave")

    h3(doc, "22.6.1 El triaje en paralelo recupera respaldo")
    para(doc,
         "La informante describió, sin que se le propusiera, el uso que el proyecto declara en "
         "las secciones 5.3 y 7: el sistema analiza la cola de estudios mientras el médico "
         "atiende a otro paciente, y el médico llega al trazado sabiendo ya dónde mirar (R1). "
         "Ubicó ese valor precisamente en urgencias. El informante de la sección 21 había dicho "
         "lo contrario: la usaría después de su lectura, como verificación (D2), y no la "
         "recomendaría en urgencias (G3). Con dos informantes en desacuerdo, el punto de uso "
         "queda como pregunta abierta. La solicitud SC-08 se mantiene como modo adicional y no "
         "como sustituto del triaje.")

    h3(doc, "22.6.2 Para un médico experimentado la herramienta vende tiempo")
    para(doc,
         "La informante leyó el estudio de demostración de un vistazo (R3). Para alguien con su "
         "trayectoria, el sistema no descubre nada que ella no vea. Lo único que puede ofrecerle "
         "es tiempo cuando hay muchos estudios esperando, y ese tiempo compite con el costo de la "
         "herramienta. El hallazgo coincide con el usuario que el proyecto se propuso apoyar en "
         "la sección 8.1: el médico de primer contacto, no especialista, que sí puede ganar en "
         "detección. Conviene que la propuesta de valor distinga ambos perfiles en lugar de "
         "presentarlos como uno solo.")

    h3(doc, "22.6.3 El costo se decide también por médico")
    para(doc,
         "Hasta ahora el proyecto estimó su costo por institución: entre 57 y 152 dólares "
         "mensuales de infraestructura (sección 24), y la señal de precio de la sección 21 "
         "también se expresó por institución (E3). La informante introdujo otra unidad de "
         "análisis. En la práctica privada el médico decide y paga, y compara el costo de la "
         "herramienta con lo que gana en un día (R2). El proyecto no tiene hoy una estimación "
         "del costo por estudio ni por médico, así que no puede responder a su objeción. La "
         "solicitud SC-10 se amplía en ese sentido (véase SC-14) y el cálculo se desarrolla en la "
         "sección 24.")

    h3(doc, "22.6.4 La entrada fotográfica compite con la señal digital")
    para(doc,
         "La informante considera que tomar la fotografía del trazado cuesta demasiado tiempo y "
         "que, a costo parecido, preferiría una herramienta que lea la señal del equipo (R4). "
         "La objeción toca la decisión de diseño más característica del proyecto. El informante "
         "de la sección 21 la había aceptado con la condición de que la foto fuera de buena "
         "calidad (C2), y recibía los estudios en papel (A5). La lectura conjunta es que la "
         "entrada fotográfica se justifica donde sólo hay papel y pierde frente a la señal donde "
         "el electrocardiógrafo la entrega en formato digital. Buena parte de los equipos "
         "comerciales ya imprime una interpretación automática, de modo que en esos entornos el "
         "sistema compite con una herramienta que el médico ya tiene.")

    h3(doc, "22.6.5 La postura sobre la inteligencia artificial respalda la validación humana")
    para(doc,
         "La informante no rechazó la tecnología ni la celebró. La da por hecha, reconoce que "
         "puede equivocarse en ambos sentidos y sostiene que no reemplazará al médico, porque "
         "una máquina no respalda ni explica su conclusión como lo hace un especialista (R5). "
         "Esa postura coincide con el paradigma de la plataforma: el modelo propone y el médico "
         "autoriza, deniega o corrige, con su nombre registrado. Coincide también con el "
         "informante de la sección 21 (F1, F2) y con el riesgo R-09.")
    para(doc,
         "Su comentario deja además una exigencia que el sistema cubre sólo en parte. El "
         "recuadro sobre la derivación indica dónde está la anomalía, pero no por qué el modelo "
         "la clasificó así. Si el médico debe poder explicar el porqué, la interfaz tendría que "
         "acercarle los criterios que sostienen la predicción.")


# --------------------------------------------------------------------------
def _contraste(doc):
    h2(doc, "22.7 Contraste con la entrevista de la sección 21")
    table(doc,
          ["Tema", "Médico en formación (sección 21)", "Médica con trayectoria (sección 22)",
           "Lectura"],
          [["Punto de uso",
            "Después de su lectura, como verificación (D2). No la recomienda en urgencias (G3).",
            "Triaje en paralelo mientras atiende a otro paciente, sobre todo en urgencias (R1).",
            "Desacuerdo abierto. Ninguna de las dos opiniones basta para descartar la otra."],
           ["Entrada fotográfica",
            "Aceptable si la foto es de buena calidad (C2).",
            "Preferiría la señal digital a costo similar; la foto consume tiempo (R4).",
            "Ambos la tratan como una concesión que depende del entorno."],
           ["Costo",
            "Principal obstáculo para la adopción (B4); menos de $1 000 MXN al mes por "
            "institución (E3).",
            "Debe compensar al médico frente a su ingreso diario (R2).",
            "Coinciden en que el costo decide la adopción. El proyecto no lo ha estimado por "
            "médico ni por estudio."],
           ["Papel de la IA",
            "Apoyo rutinario bajo supervisión médica (F1); el cardiólogo deberá aprender a "
            "auditarla (F2).",
            "Ya está, no reemplaza al médico y hay que saber usarla (R5).",
            "Coinciden. Respaldan la validación humana obligatoria."],
           ["Riesgo del error",
            "Los falsos negativos son el riesgo principal (C6).",
            "Puede dar falsos positivos y falsos negativos (R5).",
            "Coinciden en el riesgo; ninguno fija cuál de los dos errores pesa más."]],
          widths=[2.6, 4.5, 4.5, 4.3], size=8.5)
    caption(doc, "Tabla 41. Contraste entre las dos entrevistas.")


# --------------------------------------------------------------------------
def _propuesta(doc):
    h2(doc, "22.8 Propuesta surgida de la entrevista: captura rápida para urgencias")
    para(doc,
         "A partir de R1 y R4, el Project Manager planteó un perfil de médico dentro de la "
         "aplicación móvil. Desde ese perfil el médico tomaría fotografías de estudios sueltos, "
         "sin vincularlos a un paciente, y los resultados aparecerían en la plataforma web "
         "como estudios independientes. El objetivo sería acortar el camino en urgencias, donde "
         "registrar primero al paciente retrasa la lectura.")
    para(doc,
         "El equipo evaluó la propuesta y decidió registrarla como solicitud de cambio diferida "
         "(SC-16), fuera del alcance del prototipo. Pesaron cuatro razones.")
    para(doc,
         "La primera es que no resuelve la objeción de fondo. La informante se quejó del tiempo "
         "que toma la fotografía (R4), y el modo propuesto sigue dependiendo de ella; sólo "
         "elimina el alta del paciente. La segunda es estructural. En la plataforma cada estudio "
         "pertenece a un paciente, y el permiso de un médico para ver un estudio se decide a "
         "partir de su relación con ese paciente. Un estudio sin paciente obliga a rehacer el "
         "control de acceso, las consultas del panel y las pruebas asociadas.")
    para(doc,
         "La tercera es normativa. Un estudio que no pertenece a ningún expediente rompe la "
         "trazabilidad que el proyecto defiende frente a la NOM-024-SSA3-2012; para conservarla, "
         "el estudio rápido tendría que poder vincularse después a un paciente, lo que añade "
         "otro flujo. La cuarta es de oportunidad. El proyecto está en la fase de pruebas, y la "
         "propuesta nace de una sola entrevista en la que el otro informante disponible "
         "desaconsejó el uso en urgencias.")
    note(doc,
         "La propuesta queda documentada como trabajo futuro. Si una entrevista posterior con un "
         "médico de urgencias en ejercicio confirma el valor del triaje en paralelo, el diseño "
         "debería partir de un estudio provisional vinculable a un paciente, no de un estudio "
         "sin dueño.")


# --------------------------------------------------------------------------
def _solicitudes(doc):
    h2(doc, "22.9 Solicitudes de cambio derivadas de la entrevista")
    para(doc,
         "Conforme al proceso de la sección 19.3, la numeración continúa la de la tabla 37.")
    table(doc,
          ["ID", "Solicitud", "Origen", "Tipo", "Aprobación requerida", "Estado"],
          [["SC-14", "Estimar el costo por estudio y por médico, y compararlo con un ingreso de "
                     "referencia del médico de práctica privada. Amplía SC-10.",
            "R2, R3", "Menor", "Project Manager", "**Calculada** (sección 24)"],
           ["SC-15", "Evaluar una segunda vía de entrada a partir de la señal digital que "
                     "exportan los electrocardiógrafos, junto a la fotografía.",
            "R4", "Mayor", "Asesores académicos", "**Propuesta**"],
           ["SC-16", "Modo de captura rápida para urgencias: estudio provisional tomado por el "
                     "médico desde la aplicación móvil, visible en la web y vinculable después "
                     "a un paciente.",
            "R1, sección 22.8", "Mayor", "Asesores académicos",
            "**Diferida** (trabajo futuro)"],
           ["SC-17", "Acercar al médico, junto a la predicción, los criterios que la sostienen, "
                     "además del recuadro sobre la derivación.",
            "R5", "Medio", "Responsable del componente",
            "**Parcial:** el estudio muestra las mediciones del trazo y, por derivación, el "
            "valor que se aparta de lo normal; no explica la decisión del clasificador"]],
          widths=[1.2, 5.6, 1.5, 1.4, 3.2, 3.0], size=8.5)
    caption(doc, "Tabla 42. Solicitudes de cambio derivadas de la segunda entrevista.")

    h2(doc, "22.9.1 Impacto en el documento")
    table(doc,
          ["Hallazgo", "Sección afectada", "Consecuencia"],
          [["Triaje en paralelo respaldado en urgencias (R1)",
            "Secciones 5.3, 7, 21.7.2",
            "La propuesta de valor original recupera respaldo; el punto de uso queda como "
            "desacuerdo entre informantes."],
           ["Costo evaluado por médico (R2, R3)",
            "Secciones 4.3, 7, 24",
            "Falta la estimación por estudio y por médico; se registra como SC-14."],
           ["Preferencia por la señal digital (R4)",
            "Secciones 10.1, 11.1",
            "La entrada fotográfica se acota a los entornos donde sólo hay papel."],
           ["IA sin respaldo explicativo propio (R5)",
            "Sección 13.1.2",
            "La validación humana queda respaldada; la explicación de la predicción pasa a "
            "SC-17."]],
          widths=[4.6, 3.3, 8.0], size=8.5)
    caption(doc, "Tabla 43. Trazabilidad de los hallazgos de la segunda entrevista.")


# --------------------------------------------------------------------------
def _etica(doc):
    h2(doc, "22.10 Consideraciones éticas")
    bullets(doc, [
        "La participación fue voluntaria y la informante aceptó que sus opiniones se usaran en "
        "este documento.",
        "El entrevistador reservó su nombre; se identifica sólo por su trayectoria y por los "
        "sectores en que ejerció.",
        "En la demostración se usaron estudios de conjuntos de datos públicos, sin datos de "
        "pacientes identificables.",
        "Se le indicó que el sistema es un prototipo académico sin certificación como "
        "dispositivo médico.",
    ])
