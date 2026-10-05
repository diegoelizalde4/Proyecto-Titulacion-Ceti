# -*- coding: utf-8 -*-
"""Cierre: resumen general del proceso, anexo del modelo de IA y referencias."""
from docxlib import (parte, h1, h2, para, bullets, numbered, code, image, table,
                     flujo, page_break)


def build():
    parte("V", "Cierre",
          "El recorrido completo del proceso, el modelo de inteligencia artificial que distingue "
          "a este proyecto y las fuentes donde se apoya cada afirmación del documento.")
    _resumen()
    page_break()
    _anexo_ia()
    page_break()
    _referencias()


# =====================================================================
def _resumen():
    h1(19, "Resumen general del proceso")

    h2("19.1 El recorrido completo")
    para("El proyecto avanzó en el orden que marca la guía. Cada etapa dependía de la anterior: "
         "sin arquitectura no había forma de elegir tecnologías, y sin base de datos ni API no "
         "tenía sentido programar el backend.")
    flujo([
        ("1 · Idea del proyecto", "Clasificar ECG con validación médica"),
        ("2 · Enmaquetado", "47 pantallas diseñadas en sus cuatro estados"),
        ("3 · Arquitectura", "Clientes, API, base de datos y microservicio de IA"),
        ("4 · Tecnologías", "React, Node, PostgreSQL, Python y Docker"),
        ("5 · Base de datos", "Entidades, relaciones y script"),
        ("6 · API", "Contrato OpenAPI congelado"),
        ("7 · Backend", "Rutas, orquestación y auditoría"),
        ("8 · Frontend", "Pantallas conectadas al diseño"),
        ("9 · Integración", "Frontend con API, API con IA y base de datos"),
        ("10 · Autenticación", "Tokens, roles y firma de recetas"),
        ("11 · CRUD", "Operaciones sobre estudios y recetas"),
        ("12 · Validaciones", "Cuatro niveles de comprobación"),
        ("13 · Pruebas", "442 pruebas automáticas y pruebas del sistema desplegado"),
        ("14 · Seguridad", "Segundo factor, roles, cifrado y bitácora"),
        ("15 · Usabilidad", "Requisitos de las encuestas llevados a la interfaz"),
        ("16 · Corrección de errores", "Trece defectos registrados y corregidos"),
        ("17 · Despliegue", "Azure Container Apps y APK universal"),
        ("18 · Documentación y manuales", "Manual de usuario y manual técnico"),
        ("19 · Aplicación funcional", "Sistema publicado y en pruebas con usuarios"),
    ], titulo="Etapas del desarrollo")

    h2("19.2 Etapas y evidencias")
    para("La tabla enlaza cada etapa con la evidencia que la respalda y con el lugar del documento "
         "o del repositorio donde puede comprobarse.")
    table(
        ["Etapa", "Tema", "Evidencia", "Dónde está"],
        [
            ["1", "Arquitectura", "Diagrama del sistema", "Sección 1, figuras 1 y 2"],
            ["2", "Tecnologías", "Tabla de herramientas y justificación", "Sección 2"],
            ["3", "Base de datos", "DER, diccionario y script", "Sección 3, figura 4"],
            ["4", "API", "Tabla de endpoints y ejemplos", "Sección 4, figura 5"],
            ["5", "Backend", "API funcional y código", "Sección 5, figura 6"],
            ["6", "Frontend", "Interfaces funcionales", "Sección 6, figuras 7 a 14"],
            ["7", "Integración", "Frontend conectado al backend", "Sección 7, figura 15"],
            ["8", "Autenticación", "Inicio de sesión y firma", "Sección 8, figuras 16 y 17"],
            ["9", "CRUD", "Gestión completa de estudios y recetas", "Sección 9, figuras 18 a 20"],
            ["10", "Validaciones", "Formularios y reglas", "Sección 10, figuras 21 a 23"],
            ["11", "Pruebas", "Suites automáticas y pruebas en Azure", "Sección 11"],
            ["12", "Seguridad", "Amenazas y controles", "Sección 12"],
            ["13", "Usabilidad", "Requisitos de usuario atendidos", "Sección 13"],
            ["14", "Corrección de errores", "Registro de defectos", "Sección 14"],
            ["15", "Despliegue", "Recursos y versiones en Azure", "Sección 15"],
            ["16", "Documentación", "Mapa de documentos", "Sección 16"],
            ["17", "Manual de usuario", "Tareas de médico, paciente y administrador", "Sección 17"],
            ["18", "Manual técnico", "Instalación, pruebas, compilación y despliegue", "Sección 18"],
        ],
        widths=[1.0, 2.6, 4.6, 3.4],
    )

    h2("19.3 Estado del sistema")
    para("El sistema está publicado en Azure y funciona de principio a fin; el 5 de octubre "
         "corrían la IA en su versión 4 (modelo 1.2.0), el backend en la 7 y el frontend en la "
         "8. El paciente envía la foto de su electrocardiograma desde la app, la IA la analiza en "
         "unos 3 segundos, el médico valida el resultado en la web y emite una receta firmada "
         "que el paciente ve en su teléfono. El paciente no ve el prediagnóstico de la IA hasta "
         "que el médico lo valida; si el estudio parece grave, recibe un aviso con precauciones "
         "y el médico una alerta en tiempo real. El acceso exige segundo factor y cada decisión "
         "queda en la bitácora.")
    para("Quedan tres tareas abiertas. El modelo tiene una sensibilidad de 0.60 para el infarto "
         "agudo cuando se evalúa sin copias (anexo A.6), y hay que decidir si se reentrena. Las "
         "pruebas de aceptación con médicos y pacientes están diseñadas y se aplicarán del 19 al "
         "30 de octubre. Y la exactitud del clasificador con fotografías reales sigue sin "
         "medirse.")


# =====================================================================
def _anexo_ia():
    h1("Anexo A", "Modelo de Inteligencia Artificial")
    para("La guía describe un sistema de tres capas. CardioDetect añade una cuarta pieza que no "
         "aparece en ese esquema y que da sentido al proyecto: el modelo que interpreta el "
         "electrocardiograma. Este anexo resume cómo funciona y por qué se tomaron sus decisiones.")

    h2("A.1 Qué hace")
    para("El modelo recibe la fotografía de un ECG impreso y devuelve una de cuatro clases con su "
         "probabilidad, además de la localización de las anomalías que sostienen esa lectura. No "
         "emite diagnósticos: produce una sugerencia que el médico revisa.")
    table(
        ["Clase", "Significado"],
        [
            ["MI", "Infarto de miocardio"],
            ["HB", "Latidos anormales"],
            ["PMI", "Historial de infarto"],
            ["Normal", "Sin hallazgos patológicos"],
        ],
        widths=[2.0, 9.0],
    )

    h2("A.2 De la fotografía a la señal")
    para("El punto de partida es una imagen de papel cuadriculado con doce derivaciones. El "
         "analizador recorre nueve capas: carga la imagen, detecta el cuadriculado, encuentra las "
         "líneas de referencia, calcula los divisores de fila y de columna, identifica las doce "
         "derivaciones más la tira de ritmo y extrae el trazo de cada una.")
    image("ia-input.jpg", 13.0, "Entrada del modelo: fotografía de un ECG impreso.")
    image("ia-capas.jpg", 15.0,
          "Detección por capas: cuadriculado, filas, columnas y derivaciones.")

    h2("A.3 Calibración física")
    para("Un electrocardiograma se imprime con dos escalas internacionales: 25 milímetros por "
         "segundo en horizontal y 10 milímetros por milivoltio en vertical. El trazo incluye un "
         "pulso de calibración que equivale exactamente a 1 mV por 200 ms. El sistema lo detecta y "
         "con él convierte los píxeles a milivoltios y segundos reales.")
    image("ia-calibracion.jpg", 4.0, "Pulso de calibración usado para fijar la escala.")
    para("Tras la calibración, la señal queda organizada en trece derivaciones con quinientas "
         "muestras cada una, en unidades físicas. Esa es la forma que consume el resto del "
         "proceso.")
    image("ia-waveforms.jpg", 15.0, "Señal reconstruida por derivación.")

    h2("A.4 Características y clasificación")
    para("El clasificador no trabaja sobre la curva cruda sino sobre un vector de unas 299 "
         "características que la resumen: estadísticas por derivación y medidas clínicas como la "
         "frecuencia cardiaca, las amplitudes de las ondas R, S y T, y el desnivel del segmento "
         "ST. Con ese vector, un modelo XGBoost estima la probabilidad de cada clase.")
    image("nb-pca.png", 10.0,
          "Proyección en dos dimensiones: las clases se agrupan de forma separable.")

    h2("A.5 Localización de anomalías")
    para("Para explicar la predicción, el sistema compara cada medida clínica con la población "
         "normal mediante su z-score. Las que se desvían más de tres desviaciones estándar se "
         "marcan como anomalías, con su derivación y su recuadro sobre la imagen.")
    image("ia-mi-overlay.jpg", 15.0, "Anomalías localizadas sobre un ECG de clase MI.")

    h2("A.6 Resultados")
    para("Las primeras evaluaciones dieron una exactitud de 0.95 a 0.97 y una sensibilidad de "
         "1.000 para el infarto. El 27 de septiembre se encontró que el conjunto de datos repite "
         "archivos: sus 927 imágenes son 490 electrocardiogramas distintos, y los 239 infartos "
         "son 30 archivos copiados hasta ocho veces. Como la partición se hacía por imagen, el "
         "modelo se evaluaba con copias de lo que ya había visto. Con cada electrocardiograma una "
         "sola vez, la exactitud es de 0.903 ± 0.019 en validación cruzada 5 × 5, y la "
         "sensibilidad por clase es de 0.95 para el latido anormal, 0.60 para el infarto (con "
         "intervalo de 0.41 a 0.77), 0.95 para el normal y 0.81 para el historial de infarto.")
    image("rep-confusion-sinfuga.png", 9.5,
          "Matriz de confusión sin fuga: 490 electrocardiogramas distintos, fuera de pliegue.")
    para("La prioridad del recall fue una decisión clínica: en este dominio es preferible una "
         "falsa alarma que dejar pasar un infarto. Con 30 infartos distintos esa prioridad no se "
         "alcanza, y por eso la validación del médico es obligatoria en cada estudio.")

    h2("A.7 ¿Aprende cardiología o un atajo?")
    para("Unas métricas tan altas obligaban a comprobar que el modelo no estuviera aprovechando "
         "alguna peculiaridad del conjunto de datos. Se entrenaron modelos con subconjuntos de "
         "características para ver de dónde venía la exactitud.")
    image("nb-validez.png", 12.0,
          "Prueba de control con el modelo de junio, antes de quitar las copias.")
    para("Repetida sin copias, la prueba sostuvo su conclusión. Entrenar sólo con los datos de "
         "calibración dio 0.333, cerca del azar para cuatro clases. Entrenar sólo con la "
         "morfología del trazo dio 0.906, lo mismo que el modelo completo con 0.903, y una "
         "prueba de permutación de etiquetas dio p = 0.02. Hay señal diagnóstica real.")

    h2("A.8 Por qué XGBoost")
    para("Se compararon seis familias de modelos sobre las mismas características, midiendo "
         "exactitud, latencia y tamaño. Repetida sin copias, la comparación dejó a XGBoost con "
         "0.903, a Random Forest con 0.879, con diferencia significativa, y a la regresión "
         "logística, el perceptrón multicapa y la máquina de vectores de soporte con 0.890, sin "
         "diferencia significativa.")
    image("nb-mlcomp.png", 15.5,
          "Comparación de modelos con el conjunto de junio, antes de quitar las copias.")
    para("XGBoost ofreció el mejor equilibrio entre acierto y costo, que es el criterio que impone "
         "el límite de cinco segundos por imagen. Frente al "
         "aprendizaje profundo, el modelo clásico necesita menos datos, corre en CPU sin tarjeta "
         "gráfica y permite auditar qué mira.")
    image("nb-shap.png", 10.5, "Importancia global de las características por clase.")
    para("El análisis de importancia confirmó que las variables más influyentes tienen sentido "
         "cardiológico: amplitud de la onda T, desnivel del segmento ST, amplitud del complejo QRS "
         "y frecuencia cardiaca.")

    h2("A.9 Limitaciones")
    para("El modelo es un prototipo académico y no está revisado por especialistas ni certificado "
         "como dispositivo médico. Su limitación conocida es la distancia entre el conjunto de "
         "entrenamiento y una fotografía real: las imágenes del dataset son bastante más limpias "
         "que una foto de teléfono.")
    image("nb-domaingap.png", 15.5,
          "Imagen del conjunto de entrenamiento frente a una fotografía real.")
    para("Esa diferencia se traslada a la señal extraída, que resulta más ruidosa. Por eso las "
         "métricas de laboratorio no pueden extrapolarse sin más al uso real, y la validación con "
         "fotografías de teléfono sigue pendiente.")


# =====================================================================
def _referencias():
    h1("Anexo B", "Referencias y contratos del proyecto")
    para("Las afirmaciones del documento se apoyan en artefactos del repositorio. Estos son los "
         "que conviene consultar para verificar cada apartado.")
    table(
        ["Apartado", "Artefacto"],
        [
            ["Arquitectura", "docs/proyecto-doc/assets/diag-arquitectura.svg"],
            ["Tecnologías", "web/backend/package.json · web/frontend/package.json · ai/requirements.txt"],
            ["Base de datos", "docs/db/ERD.md · docs/db/schema.sql · web/backend/src/store/schema.sql"],
            ["API", "docs/api/openapi.yaml"],
            ["Contrato de la IA", "docs/api/ia-openapi.yaml · docs/api/ia-service.md"],
            ["Backend", "web/backend/src/ (routes, store, services, middleware)"],
            ["Frontend", "web/frontend/src/ · web/diseno-figma/*.svg"],
            ["Móvil", "mobile/diseno-figma/*.svg · mobile/expo-app/"],
            ["Integración", "web/docker-compose.yml · web/frontend/vite.config.ts"],
            ["Autenticación", "docs/SEGURIDAD.md · web/backend/src/auth/"],
            ["Validaciones", "web/backend/src/routes/*.ts · ai/signal_quality.py"],
            ["Pruebas", ".github/workflows/ci.yml · web/backend/tests/ · ai/tests/"],
            ["Modelo de IA", "ai/ · ai/notebooks/CardioDetect_Modelo_IA.ipynb"],
            ["Seguridad", "docs/SEGURIDAD.md · web/backend/src/auth/totp.ts · web/backend/src/configCheck.ts"],
            ["Corrección de errores", "docs/cambios/ · ai/compare_features.py"],
            ["Despliegue", "infra/azure/ · docs/CONTEXTO-SESION.md"],
            ["App móvil", "mobile/expo-app/scripts/actualizar-apk.ps1 · mobile/expo-app/app.json"],
        ],
        widths=[3.2, 8.4],
        mono_cols=(1,),
    )
    para("Las figuras del modelo de IA proceden del cuaderno de análisis, que contiene el código "
         "que las genera. Las capturas de pantalla se exportaron de los diseños vectoriales del "
         "repositorio.")
