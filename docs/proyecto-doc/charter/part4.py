# -*- coding: utf-8 -*-
"""Entregables, estado actual, riesgos y organizacion del proyecto."""
from charter_lib import (bullets, caption, h1, h2, h3, note, numbers, para,
                         table)


def build(doc):
    _entregables(doc)
    _estado(doc)
    _riesgos(doc)
    _organizacion(doc)


def _entregables(doc):
    h1(doc, "16. Entregables del Proyecto")

    h2(doc, "16.1 Entregables de software")
    bullets(doc, [
        "**Aplicación móvil para pacientes.** Código fuente de la aplicación multiplataforma "
        "en React Native con Expo, con las interfaces de captura fotográfica de "
        "electrocardiogramas y el visor de tratamientos y recetas médicas electrónicas, más el "
        "APK 1.4.0, publicado como versión del repositorio.",
        "**Aplicación web para médicos.** Código fuente en React y los archivos compilados "
        "listos para producción: panel de control clínico, flujo de validación "
        "Human-in-the-Loop, visualizador de regiones anómalas sobre la imagen original y motor "
        "de prescripción con firma electrónica simple.",
        "**Servidor backend y API.** Repositorio en Node.js/Express/TypeScript con la lógica "
        "de negocio, el esquema y la siembra de la base de datos, la abstracción de "
        "almacenamiento de imágenes, la bitácora de auditoría y los endpoints de la API REST "
        "conformes al contrato OpenAPI.",
        "**Microservicio de inteligencia artificial.** Código fuente del pipeline por capas y "
        "del clasificador, servicio HTTP con los endpoints de predicción y de salud, "
        "definición de contenedor y modelo entrenado versionado junto con la línea base "
        "estadística de la clase Normal utilizada por el localizador de anomalías.",
        "**Cuadernos de análisis.** Cuadernos ejecutables que documentan la extracción de la "
        "señal, el entrenamiento, la evaluación, los experimentos de control de validez y la "
        "comparación entre familias de modelos, más el script de la evaluación extendida del "
        "27 de septiembre con electrocardiogramas distintos.",
    ])

    h2(doc, "16.2 Entregables de infraestructura y datos")
    bullets(doc, [
        "**Esquema de base de datos relacional.** Definición versionada del esquema PostgreSQL "
        "con las tablas de usuarios, roles, expedientes, estudios, predicciones, validaciones, "
        "prescripciones, catálogo de medicamentos y bitácora de auditoría.",
        "**Entorno local reproducible.** Definición de composición de contenedores que levanta "
        "base de datos, backend, frontend y microservicio de IA con un solo comando.",
        "**Entorno de producción en la nube.** Servicios desplegados en Microsoft Azure y los "
        "scripts versionados de despliegue y de prueba de humo de la carpeta infra/azure.",
        "**Pipeline de integración y entrega continua.** Flujo automatizado que ejecuta "
        "análisis estático y pruebas, construye las imágenes de contenedor y realiza la prueba "
        "de humo del servicio de IA.",
    ])

    h2(doc, "16.3 Entregables de documentación técnica y académica")
    bullets(doc, [
        "**Project Charter.** El presente documento, como acta de constitución y referencia de "
        "alcance del proyecto.",
        "**Documento recepcional (memoria del proyecto).** Documento académico formal con el "
        "planteamiento del problema, la justificación, la metodología, los resultados del "
        "pipeline y del clasificador, y el rigor normativo de las recetas electrónicas.",
        "**Arquitectura del sistema.** Diagramas de arquitectura de software, modelo "
        "entidad-relación, casos de uso y diagramas de secuencia de los flujos críticos.",
        "**Manual de usuario.** Guía operativa para pacientes y para médicos especialistas.",
        "**Documentación de la API.** Especificación OpenAPI de la API REST y del contrato del "
        "microservicio de inteligencia artificial.",
        "**Protocolo y evidencia de pruebas.** Casos de prueba, resultados esperados, plantilla "
        "de registro y evidencia recabada durante la ventana de evaluación con usuarios.",
        "**Instrumentos y resultados de la investigación de campo.** Cuestionarios aplicados a "
        "médicos y usuarios, guion de la entrevista al especialista y análisis de sus "
        "resultados (secciones 20 a 24).",
        "**Documentos complementarios.** Ya entregados: el Documento Técnico, el Documento de "
        "Enmaquetado, el Documento de Pruebas (17 de septiembre), el documento de Necesidades "
        "del proyecto, el Reporte de titulación (24 de septiembre), la Matriz diagnóstica con "
        "su seguimiento, el documento extenso del módulo de inteligencia artificial (27 de "
        "septiembre) y los documentos técnicos del módulo de visión artificial y de la base de "
        "datos (5 de octubre).",
    ])


def _estado(doc):
    h1(doc, "17. Estado Actual del Proyecto y Cambios respecto a la Versión Inicial")
    para(doc,
         "Esta sección documenta de manera explícita las diferencias entre la versión inicial "
         "de este documento y la ejecución real del proyecto. Registrarlas es un requisito del "
         "proceso de control de cambios descrito en la sección 19.3 y evita que la "
         "documentación describa un sistema distinto del construido.")

    h2(doc, "17.1 Cambios respecto a la versión inicial")
    table(doc,
          ["Aspecto", "Versión inicial", "Versión vigente", "Motivo"],
          [
              ["Nombre del proyecto",
               "Sistema para clasificación de enfermedades cardiacas mediante imágenes de "
               "electrocardiogramas",
               "**CardioDetect**",
               "Identidad de producto consolidada y utilizada en toda la documentación y las "
               "interfaces."],
              ["Modelo de IA", "Arquitectura tipo Vision Transformer (MaxViT)",
               "Lector de fotografías con visión clásica, que convierte el trazo a unidades "
               "físicas, más clasificador XGBoost",
               "Menor costo computacional, inferencia en CPU y mayor interpretabilidad "
               "clínica (ADR-001). El lector actual sustituyó el 24 de septiembre al pipeline "
               "de nueve capas de junio, que tomaba rostros por trazos y fallaba con hojas "
               "dobladas."],
              ["Backend", "Laravel (PHP)", "**Node.js + Express + TypeScript**",
               "El contrato OpenAPI es la fuente de verdad; la implementación en Node se pudo "
               "construir, ejecutar y verificar de extremo a extremo, y se confirmó como "
               "definitiva (ADR-006)."],
              ["Aplicación móvil", "Kotlin nativo para Android",
               "**React Native + Expo (TypeScript)**",
               "Permite ejecutar y verificar el prototipo sobre Android, iOS y web desde una "
               "sola base de código; la versión nativa queda como trabajo posterior (ADR-007)."],
              ["Formato del modelo", "Exportación a ONNX como unidad desplegable",
               "Modelo serializado dentro del **contenedor del microservicio**",
               "El cuello de botella es la visión por computadora, no el árbol de decisión; la "
               "exportación aportaba un beneficio marginal frente a su costo."],
              ["Configuración del modelo", "Conjunto completo de características",
               "**299 características** con pesos balanceados por clase (modelo 1.2.0)",
               "En junio se recomendó entrenar sólo con las 247 de morfología, pero el "
               "entrenamiento nunca las separó. Sin fuga ambas dan lo mismo (0.906 y 0.903); la "
               "selección se decide en el reentrenamiento pendiente."],
              ["Persistencia", "No especificada en detalle",
               "**PostgreSQL** con esquema versionado e imágenes servidas por enlace firmado",
               "Sin persistencia no hay evidencia presentable ni continuidad del trabajo de "
               "los evaluadores."],
              ["Infraestructura", "Container Apps para la IA, App Service para el backend y "
                                  "Azure Key Vault para los secretos",
               "**Container Apps para los tres servicios**; secretos en la configuración de "
               "cada contenedor",
               "Un solo entorno de contenedores simplifica el despliegue. Key Vault no se "
               "configuró; los secretos siguen fuera del repositorio."],
              ["Alcance funcional", "Captura, prediagnóstico, validación y recetas",
               "Se añadieron citas, mensajes, avisos, alertas de riesgo alto, expediente con "
               "archivos, pacientes compartidos y transferencias, y un panel de administración",
               "Pedidos del Product Owner en las rondas de septiembre. SC-01 y parte de SC-05 "
               "quedaron implementadas sin decisión formal de los asesores."],
              ["Resultado para el paciente", "El paciente consulta su estudio",
               "No ve el prediagnóstico de la IA: recibe el resultado validado y, si el estudio "
               "parece grave, un aviso con precauciones",
               "Una cifra sin revisión médica podía alarmar o tranquilizar sin fundamento "
               "(24 de septiembre)."],
              ["Validación empírica", "No contemplada",
               "**Encuestas aplicadas** a personal médico (n = 26 y n = 6) y a población general "
               "(n = 30), **entrevista estructurada** a un médico en formación en cardiología y "
               "**entrevista abierta** a una médica jubilada con trayectoria clínica",
               "Sustentar los requerimientos y la pertinencia clínica con evidencia de campo. "
               "Los resultados generaron veinte solicitudes de cambio (secciones 20 a 24)."],
              ["Norma de referencia", "NOM-024-SSA3-2010", "**NOM-024-SSA3-2012**",
               "La NOM-024-SSA3-2010 quedó sin efectos al entrar en vigor la de 2012 (DOF, "
               "30/11/2012). La norma vigente pide firma electrónica avanzada y no fija longitud "
               "de llave de cifrado; la firma simple se declara como limitación (sección 11.1)."],
          ],
          widths=[2.6, 4.0, 4.4, 4.9], size=8.5)
    caption(doc, "Tabla 11. Cambios registrados respecto a la versión inicial del documento.")

    h2(doc, "17.2 Estado de avance por componente")
    para(doc,
         "El estado corresponde al 5 de octubre de 2026 y se verificó ese día en Azure: el "
         "servicio de IA está en su cuarta versión desplegada (modelo 1.2.0), el backend en la "
         "séptima y el frontend en la octava, todas del 24 de septiembre. Las cifras de pruebas "
         "son de la corrida completa del 5 de octubre.")
    table(doc,
          ["Componente", "Estado", "Evidencia"],
          [
              ["Módulo de inteligencia artificial",
               "**Desplegado; reentrenamiento pendiente**",
               "Lector de fotografías por papel milimétrico, mediciones del trazo y "
               "clasificador (modelo 1.2.0) en un contenedor de Azure; 150 pruebas "
               "automatizadas. El lector se probó con 18 hojas reales de un hospital: leyó 14 y "
               "rechazó 4. Sin fuga, exactitud de 0.903 y sensibilidad para infarto de 0.60 "
               "(sección 17.3)."],
              ["Backend (API REST)",
               "**Completo y desplegado**",
               "API en Node con PostgreSQL y Blob Storage en Azure: expediente, pacientes "
               "compartidos entre médicos, citas, recetas con firma, mensajes, avisos, alertas "
               "de riesgo alto y administración; 222 pruebas automatizadas y 3 escenarios BDD."],
              ["Plataforma web",
               "**Completa y desplegada**",
               "Panel del médico con cola de riesgo, validación, expediente, recetas con firma, "
               "calendario de citas, mensajes y alertas en tiempo real, más el panel de "
               "administración; 69 pruebas automatizadas y 2 de punta a punta."],
              ["Aplicación móvil",
               "**Completa para la validación**",
               "APK 1.4.0 publicado en el repositorio e instalado en un teléfono Android: "
               "captura con escáner, resultados validados por el médico, recetas con alarma, "
               "citas, mensajes y avisos; 71 pruebas automatizadas."],
              ["Infraestructura",
               "**Desplegada**",
               "Azure Container Apps en México Central, con Container Registry, PostgreSQL "
               "flexible y Blob Storage; scripts de despliegue y de prueba de humo versionados "
               "en infra/azure; integración continua con ocho trabajos, en verde el 5 de "
               "octubre tras corregir una prueba de punta a punta que la tuvo en rojo desde el 24 "
               "de septiembre. No hay plantillas declarativas de infraestructura."],
              ["Seguridad",
               "**Implementada, con pendientes**",
               "Tokens de corta duración con renovación, roles, verificación en dos pasos, "
               "secretos fuera del repositorio, IA accesible sólo desde la red interna y "
               "bitácora de auditoría. Pendientes: firma electrónica avanzada e identidad "
               "federada. El análisis de seguridad del 24 y 27 de septiembre registró 28 "
               "brechas sin corregir, ninguna crítica."],
          ],
          widths=[3.6, 3.0, 9.3], size=9)
    caption(doc, "Tabla 12. Estado de avance por componente.")

    h2(doc, "17.3 Resultados de la evaluación del modelo")
    para(doc,
         "El 27 de septiembre una evaluación extendida encontró que el conjunto de datos repite "
         "archivos: sus 927 imágenes son 490 electrocardiogramas distintos. Las 239 imágenes "
         "de infarto son 30 archivos copiados hasta ocho veces, y las de Normal e Historial de "
         "Infarto están duplicadas. El entrenamiento partía el conjunto por imagen, de modo que "
         "119 de las 186 imágenes de prueba tenían una copia en el entrenamiento. Las cifras "
         "que reportaba este documento hasta la versión 2.6 estaban infladas por esa fuga. La "
         "tabla siguiente da las cifras con cada electrocardiograma una sola vez, y debe leerse "
         "junto con la advertencia de validez de la sección 18.2.")
    table(doc,
          ["Métrica", "Resultado"],
          [
              ["Exactitud en validación cruzada 5 × 5 con ECG distintos", "0.903 ± 0.019"],
              ["Exactitud fuera de pliegue, con intervalo de confianza al 95 %",
               "0.904 (0.875 a 0.927)"],
              ["F1 macro y ROC-AUC macro", "0.85 y 0.987"],
              ["Sensibilidad por clase",
               "Latidos Anormales 0.95 · **Infarto de Miocardio 0.60** (0.41 a 0.77) · Normal "
               "0.95 · Historial de Infarto 0.81"],
              ["Cifra publicada hasta el 24 de septiembre, con copias en entrenamiento y "
               "prueba", "0.968 de exactitud y 1.00 de sensibilidad para infarto"],
              ["Modelo entrenado sólo con variables de calibración (control)",
               "0.333 ± 0.009, cerca del azar (0.25): la forma de escanear no delata la clase"],
              ["Modelo sólo con morfología (247) frente al completo (299)", "0.906 frente a 0.903"],
              ["Prueba de permutación de etiquetas (50 permutaciones)",
               "p = 0.02; exactitud media con etiquetas al azar de 0.40"],
              ["Tiempo de la IA por fotografía en CPU",
               "3.1 s de media en el equipo de desarrollo; el clasificador, 13 ms (RNF-05: "
               "menos de 5 s)"],
              ["Lector con hojas reales de un hospital", "18 hojas: 14 leídas en su formato "
                                                         "correcto y 4 rechazadas"],
          ],
          widths=[6.4, 9.5], size=9)
    caption(doc, "Tabla 13. Resultados de la evaluación del clasificador sin fuga.")
    para(doc,
         "Los controles sostienen que el modelo aprende de la forma del trazo. El problema es "
         "el infarto agudo: con 30 casos distintos, cuatro de cada diez no se clasifican como "
         "tales. Con un umbral de 0.2 para esa clase la sensibilidad subiría a 0.83 con seis "
         "falsos positivos, pero la cifra es optimista mientras el umbral no se fije con "
         "validación anidada. El modelo desplegado no se ha reentrenado.")

    h2(doc, "17.4 Pendientes críticos antes de la presentación")
    para(doc,
         "Los cuatro pendientes que la versión 2.5 registraba para el despliegue de pruebas se "
         "resolvieron en septiembre: la interfaz de recetas con firma, los pasos de despliegue, "
         "la distribución de la aplicación y los casos de prueba. El 5 de octubre se resolvió "
         "otro: la integración continua volvió a verde en sus ocho trabajos. Los que siguen "
         "condicionan la presentación del 18 de noviembre.")
    numbers(doc, [
        "**Validación con el aplicativo.** Es el trabajo de campo que falta: sesiones del 19 "
        "al 30 de octubre en las que médicos y pacientes usan el sistema desplegado con tareas "
        "y fotografías reales, y en las que se mide el tiempo de lectura (SC-19). Antes hay que "
        "cerrar el protocolo, el formato de consentimiento y las cuentas de los evaluadores. El "
        "Documento de Pruebas del 17 de septiembre ya tiene los casos y la matriz de "
        "trazabilidad.",
        "**Decisión sobre el modelo.** Reentrenar partiendo el conjunto por archivo, fijar el "
        "umbral de infarto con validación anidada y redesplegar la IA, o presentar el modelo "
        "1.2.0 con las cifras sin fuga. En cualquier caso hay que corregir las cifras en los "
        "demás documentos del proyecto que todavía citan 96.8 % de exactitud.",
        "**Resolución de las solicitudes de cambio.** La sesión con los asesores de octubre "
        "se realizó sin decisiones. Las solicitudes que tocaban al Project Manager o a un "
        "componente ya tienen decisión registrada (sección 19.3.4); siguen abiertas ocho de "
        "los asesores, ocho retroactivas (sección 19.3.5) y dos del equipo. Las de mayor peso "
        "son la ampliación del alcance diagnóstico (SC-07) y el contraste del modelo "
        "económico (SC-10).",
        "**Contraste con un cardiólogo en ejercicio.** No quedan entrevistas por hacer. El "
        "contraste que pedía SC-12 se buscará invitando a un cardiólogo a la validación con el "
        "aplicativo, y la perspectiva de un responsable de compra (SC-13) queda como trabajo "
        "posterior a la presentación.",
        "**Continuidad del sistema en línea.** Con el gasto real de septiembre, el crédito de "
        "Azure for Students se agota entre el 25 y el 29 de noviembre, de siete a once días "
        "después de la presentación (sección 26.4). El margen es corto: el saldo se revisa "
        "cada semana, y hay que decidir con los asesores si el sistema sigue en línea después "
        "del 18 de noviembre.",
    ], num_id=3)


def _riesgos(doc):
    h1(doc, "18. Supuestos, Limitaciones y Riesgos")

    h2(doc, "18.1 Supuestos")
    para(doc, "Se asumen las siguientes condiciones para el desarrollo y el despliegue:")
    bullets(doc, [
        "**Disponibilidad del conjunto de datos.** El conjunto *ECG Images Dataset of Cardiac "
        "Patients* seguirá disponible públicamente durante toda la fase de desarrollo y "
        "entrenamiento.",
        "**Calidad mínima de la imagen del usuario.** Las fotografías subidas por los pacientes "
        "tendrán al menos resolución VGA, iluminación adecuada y enfoque suficiente para que "
        "el pipeline detecte el cuadriculado y las derivaciones; en caso contrario, la "
        "compuerta de validez las rechazará explícitamente.",
        "**Acceso a internet.** Tanto pacientes como médicos disponen de conexión estable; la "
        "aplicación móvil no contempla modo sin conexión.",
        "**Estandarización del ECG.** Los electrocardiogramas procesados cumplen el estándar "
        "internacional de 25 mm/s y 10 mm/mV con pulso de calibración estándar.",
        "**Disponibilidad de los servicios en la nube.** Los servicios de Microsoft Azure "
        "utilizados permanecerán disponibles bajo su acuerdo de nivel de servicio.",
        "**Alcance de la validación clínica.** No se realizará un estudio clínico formal con "
        "pacientes reales en esta fase; la validación se apoya en el conjunto de datos, en las "
        "pruebas con evaluadores y en la retroalimentación de especialistas.",
        "**Licenciamiento del software.** Las dependencias utilizadas mantendrán licencias "
        "permisivas durante el proyecto.",
        "**Disponibilidad del catálogo oficial de medicamentos.** El Cuadro Básico estará "
        "disponible en formato digital procesable durante el desarrollo.",
    ])

    h2(doc, "18.2 Limitaciones")
    para(doc,
         "Las limitaciones principales se describen en la sección 11. Se sintetizan aquí las "
         "más relevantes, junto con la advertencia de validez del modelo:")
    bullets(doc, [
        "**Advertencia de validez.** Las métricas del modelo provienen de un conjunto de datos "
        "homogéneo que repite archivos: 927 imágenes corresponden a 490 electrocardiogramas "
        "distintos, y sólo 30 son de infarto. Evaluado sin copias, el modelo da 0.903 de "
        "exactitud y 0.60 de sensibilidad para infarto (sección 17.3). Los experimentos de "
        "control descartan que el desempeño provenga de artefactos de calibración, pero **la "
        "exactitud del clasificador no se ha medido con fotografías reales con diagnóstico "
        "confirmado ni con una fuente de datos externa**. El lector sí se probó con 18 hojas "
        "reales de un hospital, de las que leyó 14. Las cifras deben interpretarse como el "
        "techo del desempeño en condiciones favorables, no como el desempeño esperado en "
        "campo.",
        "**Formatos de hoja.** El lector reconoce las disposiciones 3×4 y 6×2 con sus tiras de "
        "ritmo; cualquier otra se rechaza.",
        "**Solo cuatro clases diagnósticas.** El clasificador no detecta arritmias específicas "
        "más allá de las cuatro categorías del conjunto de datos utilizado.",
        "**Sin certificación regulatoria.** El sistema no cuenta con certificación de ninguna "
        "entidad regulatoria; es una herramienta de soporte académico bajo HITL, sin valor "
        "diagnóstico legal autónomo.",
        "**Procesamiento asíncrono.** El tiempo de inferencia hace al sistema adecuado para "
        "triaje asíncrono, no para monitoreo continuo en tiempo real.",
        "**Sin identidad federada.** La verificación en dos pasos está implementada con "
        "códigos TOTP; la identidad federada con un proveedor institucional sigue como "
        "diseño.",
    ])

    h2(doc, "18.3 Riesgos y estrategias de mitigación")
    table(doc,
          ["ID", "Riesgo", "Prob.", "Impacto", "Estrategia de mitigación"],
          [
              ["R-01", "Calidad del conjunto de datos insuficiente o sesgada", "Alta", "Alto",
               "**Materializado** (27 de septiembre). El conjunto repite archivos y sólo tiene "
               "30 infartos distintos. Mitigación: evaluación con electrocardiogramas "
               "distintos y cifras corregidas; pendientes el reentrenamiento partiendo por "
               "archivo y la búsqueda de más infartos distintos."],
              ["R-02", "Exactitud del modelo insuficiente", "Media", "Alto",
               "**Parcial.** La exactitud sin fuga (0.903) supera la meta de 0.85, pero la "
               "sensibilidad para infarto (0.60) no alcanza la de 0.95. Mitigación: umbral de "
               "infarto fijado con validación anidada, más casos de infarto y la validación "
               "humana obligatoria de cada estudio."],
              ["R-03", "Costo de la nube superior al presupuesto", "Media", "Alto",
               "**Vigilado.** El gasto real de septiembre fue de unos 40 USD al mes, en el "
               "extremo bajo del cálculo de la sección 24.2, porque la base de datos entra en "
               "los servicios gratuitos de la suscripción. Al 4 de octubre se habían gastado "
               "26.60 de los 100 USD del crédito, que alcanza hasta finales de noviembre "
               "(sección 26.4). Mitigación: saldo consultado cada semana y decisión con los "
               "asesores sobre el pago por uso después de la presentación."],
              ["R-04", "Cambio en la NOM-024-SSA3-2012 durante el desarrollo", "Baja", "Alto",
               "Modularización del motor de prescripción para que los cambios normativos "
               "requieran ajustes localizados; seguimiento de publicaciones oficiales."],
              ["R-05", "Incompatibilidad de imágenes reales de teléfono con el pipeline",
               "Alta", "Medio",
               "**Parcialmente mitigado.** El lector nuevo rechaza las fotos sin papel "
               "milimétrico y las hojas con filas cortadas, y leyó 14 de 18 hojas reales de un "
               "hospital. **Permanece abierto** hasta medir la exactitud con fotografías reales "
               "durante la validación con el aplicativo."],
              ["R-06", "Vulnerabilidad de seguridad en la API", "Media", "Crítico",
               "Tokens de expiración corta, segundo factor, control de acceso por roles, "
               "restricción de orígenes e IA sin acceso público. El análisis del 24 y 27 de "
               "septiembre registró 28 brechas sin corregir, ninguna crítica; las más serias "
               "son las sesiones que se renuevan sin límite, la falta de límite de intentos en "
               "el inicio de sesión y en la firma, y la ausencia de encabezados de seguridad."],
              ["R-07", "Pérdida de un integrante del equipo", "Baja", "Alto",
               "Documentación exhaustiva, decisiones registradas como ADR, repositorio "
               "accesible a todo el equipo y un suplente designado para cada actividad "
               "crítica (sección 25.5)."],
              ["R-08", "Retraso en los entregables de un sprint", "Media", "Medio",
               "Sprints de dos semanas con entregables verificables; definición de un producto "
               "mínimo por componente; iteración incremental."],
              ["R-09", "Resistencia del médico a usar la herramienta", "Media", "Alto",
               "**Confirmado empíricamente:** el 19.2 % del personal médico encuestado no "
               "confiaría en un prediagnóstico automatizado y el 28 % no validaría su "
               "sugerencia (sección 20.5.2). Mitigación: diseño centrado en el especialista, énfasis "
               "explícito en pantalla en que la IA es apoyo y no reemplazo, explicabilidad "
               "mediante el resaltado de anomalías (valorado por el 69.2 %) y capacitación de "
               "menos de 30 minutos."],
              ["R-10", "Dependencia de servicios externos", "Baja", "Medio",
               "Copias locales del conjunto de datos y respaldos; procedimientos de migración "
               "documentados."],
              ["R-11", "Despliegue manual no reproducible", "Baja", "Alto",
               "**Mitigado.** Los despliegues del 12 al 24 de septiembre se hicieron con "
               "scripts versionados en infra/azure, y cada uno terminó con una prueba de humo. "
               "Falta la infraestructura declarada como código."],
              ["R-12", "Evidencia de pruebas insuficiente para la defensa", "Media", "Alto",
               "**Parcialmente mitigado.** El Documento de Pruebas del 17 de septiembre tiene "
               "los casos y la matriz de trazabilidad, y el flujo clínico queda en PostgreSQL "
               "y en la bitácora. Falta la evidencia de la validación con usuarios."],
              ["R-13", "Uso indebido de la salida del sistema como diagnóstico",
               "Baja", "Crítico",
               "Aviso explícito en la interfaz y por escrito a los evaluadores; validación "
               "humana obligatoria antes de que cualquier predicción forme parte del "
               "expediente."],
              ["R-14", "Concentración de tareas críticas en el Project Manager", "Media",
               "Alto",
               "**Activo.** El Project Manager es Product Owner y responsable del módulo de "
               "IA, aprueba 11 de las 21 filas de la matriz RACI y tiene cinco de las once "
               "actividades críticas (sección 25.5). Mitigación: suplente en cada actividad, "
               "decisiones registradas y la operación del sistema a cargo de Diego Baca."],
              ["R-15", "Citar normas o leyes que ya no están vigentes", "Baja", "Alto",
               "**Materializado en septiembre:** la NOM-024-SSA3-2010 y la Ley Federal sobre "
               "Metrología y Normalización estaban sustituidas (versiones 2.4 y 2.6). "
               "Mitigación: verificar en el DOF cada fuente normativa antes de emitir una "
               "versión."],
          ],
          widths=[1.1, 3.9, 1.5, 1.5, 7.9], size=8.5)
    caption(doc, "Tabla 14. Matriz de riesgos del proyecto.")
    para(doc,
         "La sección 28.3.3 asigna a cada riesgo un responsable y el hecho que lo dispara, con "
         "su estado al 25 de octubre. La matriz se revisa en cada revisión de sprint y, hasta "
         "la presentación, el 30 de octubre, el 6 de noviembre y el 13 de noviembre.")


def _organizacion(doc):
    h1(doc, "19. Organización del Proyecto")

    h2(doc, "19.1 Roles y responsabilidades")
    para(doc,
         "El equipo está conformado por tres integrantes, con asignación clara de "
         "responsabilidades para garantizar especialización y trabajo en paralelo:")
    table(doc,
          ["Integrante", "Rol principal", "Responsabilidades"],
          [
              ["Diego Alejandro Elizalde Ortiz",
               "Project Manager y módulo de inteligencia artificial",
               "Coordinación general, gestión del backlog y de los sprints. Diseño, "
               "implementación y entrenamiento del pipeline por capas y del clasificador. "
               "Evaluación del modelo, experimentos de control de validez y compuerta de "
               "validez de señal. Documentación técnica del módulo de IA y comunicación con "
               "los asesores."],
              ["Diego Baca Bravo",
               "Backend y seguridad",
               "Diseño e implementación de la API REST, modelado y versionado del esquema "
               "PostgreSQL, integración con el microservicio de IA. Autenticación, control de "
               "acceso por roles, cifrado y gestión de secretos. Despliegue del backend y "
               "cumplimiento de la NOM-024-SSA3-2012 a nivel servidor."],
              ["Roman Armando Cruz Melendrez",
               "Frontend web y móvil",
               "Diseño e implementación de la aplicación móvil del paciente y de la plataforma "
               "web del especialista: panel clínico, visualización de estudios con anomalías "
               "resaltadas y motor de prescripción. Integración con la API REST y coordinación "
               "de los diseños de interfaz."],
          ],
          widths=[3.4, 3.2, 9.3], size=9)
    caption(doc, "Tabla 15. Roles y responsabilidades del equipo.")
    para(doc, "**Responsabilidades compartidas:**")
    bullets(doc, [
        "Revisión cruzada del código: cada integrante revisa el trabajo de los otros dos al "
        "menos una vez por sprint.",
        "Mantenimiento del contrato de la API: quien define un endpoint lo documenta, y los "
        "consumidores retroalimentan antes de congelarlo.",
        "Pruebas de integración de extremo a extremo del flujo completo.",
        "Presentaciones académicas y entregables documentales.",
    ])
    para(doc,
         "La sección 25.4 detalla estas responsabilidades por entregable en una matriz RACI, y "
         "la sección 25.5 asigna responsable y suplente a cada actividad crítica hasta la "
         "presentación del proyecto.")

    h2(doc, "19.2 Plan de comunicación")
    h3(doc, "19.2.1 Canales de comunicación")
    table(doc,
          ["Canal", "Propósito", "Frecuencia"],
          [
              ["Servidor de Discord del equipo",
               "Comunicación diaria asíncrona, con hilos por componente.", "Continua"],
              ["Grupo de mensajería instantánea",
               "Notificaciones urgentes y coordinación rápida.", "Bajo demanda"],
              ["Reunión semanal sincrónica",
               "Planificación de sprint, demostraciones y retrospectivas.", "Semanal"],
              ["Reunión con asesores",
               "Presentación de avances y retroalimentación académica.", "Quincenal"],
              ["Issues y discusiones del repositorio",
               "Seguimiento de defectos y discusiones técnicas asíncronas.", "Continua"],
              ["Correo institucional",
               "Comunicación formal con asesores y formalización de entregables.",
               "Cuando aplique"],
          ],
          widths=[4.6, 8.3, 3.0], size=9)

    h3(doc, "19.2.2 Rituales de comunicación")
    bullets(doc, [
        "**Daily asíncrono.** Cada integrante publica diariamente qué hizo, qué hará y qué lo "
        "bloquea.",
        "**Sincronización semanal.** Agenda fija: revisión de avances, planificación de la "
        "semana e identificación de riesgos.",
        "**Sprint Review.** Cada dos semanas se demuestran los entregables del sprint, con "
        "grabación disponible para los asesores.",
        "**Retrospectiva.** Tras la revisión, identificación de qué funcionó, qué no y qué "
        "acciones de mejora se adoptan.",
        "**Reuniones con asesores.** Quincenales, con presentación formal de avances y minuta "
        "de acuerdos.",
    ])

    h3(doc, "19.2.3 Matriz de escalamiento")
    table(doc,
          ["Tipo de incidencia", "Primer respondedor", "Escalamiento"],
          [
              ["Defecto crítico en producción", "Responsable del componente",
               "Project Manager → asesor técnico"],
              ["Decisión técnica no consensuada", "Equipo en la sincronización semanal",
               "Asesor técnico"],
              ["Cambio de alcance", "Project Manager", "Asesores académicos"],
              ["Bloqueo externo (nube, datos, servicios)", "Responsable del componente",
               "Project Manager"],
              ["Incidente que afecte datos de personas", "Responsable de seguridad",
               "Project Manager → asesores académicos"],
          ],
          widths=[5.2, 5.3, 5.4], size=9)
    caption(doc, "Tabla 16. Matriz de escalamiento.")

    h3(doc, "19.2.4 Minutas")
    para(doc,
         "Hasta septiembre las reuniones con asesores no dejaron minuta, y el diagnóstico de la "
         "matriz lo señaló como la falta que impedía demostrar que el control de cambios se "
         "ejecutaba. Desde esta versión cada reunión con asesores y cada sincronización en la "
         "que se decida una solicitud de cambio se registra con el formato siguiente, en la "
         "carpeta de bitácoras del repositorio.")
    table(doc,
          ["Campo", "Contenido"],
          [
              ["Fecha y modalidad", "Día, hora, presencial o en línea."],
              ["Asistentes", "Nombre y papel de cada persona."],
              ["Temas", "Puntos tratados, con la solicitud de cambio o el riesgo al que se "
                        "refieren."],
              ["Acuerdos", "Qué se decidió: aceptada, rechazada o diferida, con su "
                           "justificación."],
              ["Responsable y fecha", "Quién ejecuta cada acuerdo y para cuándo."],
              ["Pendientes", "Lo que pasa a la siguiente reunión."],
          ],
          widths=[4.0, 11.9], size=9)
    caption(doc, "Tabla 109. Formato de minuta.")
    para(doc,
         "La reunión con los asesores programada antes del 9 de octubre de 2026 se realizó, "
         "pero no resolvió ninguna solicitud de cambio. El registro de la sección 19.3.4 reúne "
         "las que les corresponden, para que se resuelvan antes de la presentación del 18 de "
         "noviembre.")

    h2(doc, "19.3 Control de cambios")
    para(doc,
         "Los cambios sobre el alcance, la arquitectura o los entregables se gestionan mediante "
         "un proceso formal para preservar la trazabilidad y evitar la expansión no "
         "controlada del alcance.")

    h3(doc, "19.3.1 Proceso de solicitud de cambio")
    numbers(doc, [
        "**Identificación.** Cualquier integrante o asesor puede proponer un cambio mediante "
        "una incidencia etiquetada como solicitud de cambio en el repositorio.",
        "**Evaluación.** El Project Manager evalúa el impacto en alcance funcional, cronograma, "
        "costo y riesgo técnico, normativo o de seguridad.",
        "**Decisión.** En la siguiente sincronización semanal se discute y se resuelve: "
        "aceptado (se incorpora al backlog con prioridad asignada), rechazado (se documenta la "
        "justificación) o diferido (se incorpora al backlog de un sprint futuro).",
        "**Documentación.** Todo cambio aceptado se refleja en el backlog, en el documento de "
        "arquitectura cuando aplique, en un ADR si modifica una decisión técnica previa y en "
        "este Project Charter.",
        "**Comunicación.** Los cambios mayores se comunican formalmente a los asesores en la "
        "siguiente reunión.",
    ], num_id=4)

    h3(doc, "19.3.2 Tipos de cambio y niveles de aprobación")
    table(doc,
          ["Tipo de cambio", "Ejemplo", "Aprobación requerida"],
          [
              ["Menor", "Refactorización de un módulo, ajuste de interfaz.",
               "Responsable del componente"],
              ["Medio", "Nuevo endpoint, cambio en el esquema de la base de datos.",
               "Acuerdo del equipo en la sincronización semanal"],
              ["Mayor", "Cambio de tecnología, ampliación de alcance.", "Asesores académicos"],
              ["Crítico", "Cambio que afecta entregables finales o el cronograma.",
               "Asesores académicos y comité de titulación"],
          ],
          widths=[3.0, 7.6, 5.3], size=9)
    caption(doc, "Tabla 17. Tipos de cambio y niveles de aprobación.")

    h3(doc, "19.3.3 Versionado y trazabilidad")
    bullets(doc, [
        "**Versionado semántico.** Cada componente sigue el esquema mayor.menor.parche.",
        "**Etiquetas en el control de versiones.** Cada entrega se etiqueta con notas de "
        "cambios.",
        "**Registros de decisiones de arquitectura.** Toda decisión técnica significativa se "
        "documenta en formato ADR, incluidas las que revierten decisiones previas.",
        "**Registro de cambios normativos.** Si la NOM-024-SSA3-2012 se actualiza durante el "
        "proyecto, se registra el cambio y su impacto en un documento dedicado.",
        "**Historial de versiones de este documento.** Se mantiene en la tabla siguiente.",
    ])
    table(doc,
          ["Versión", "Fecha", "Descripción del cambio", "Responsable"],
          [
              ["1.0", "05/03/2026", "Versión inicial del acta de constitución del proyecto.",
               "Equipo CardioDetect"],
              ["2.0", "07/09/2026",
               "Actualización integral: adopción del nombre CardioDetect; incorporación del "
               "índice y reordenamiento de resumen y abstract; nueva sección de metodología "
               "administrativa; actualización del stack tecnológico, de las métricas del "
               "modelo y de la matriz de riesgos; nuevas secciones de estado del proyecto, "
               "resultados de encuestas y entrevista al especialista.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.1", "07/09/2026",
               "Incorporación de los resultados de las dos encuestas aplicadas (sección 20): "
               "frecuencias por reactivo, análisis del reactivo abierto sobre garantías de "
               "seguridad, limitaciones de los instrumentos y seis solicitudes de cambio "
               "derivadas. Actualización de R-09 con evidencia empírica y del OKR O6.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.2", "08/09/2026",
               "Rediseño del instrumento de la entrevista al cardiólogo (sección 21): se sustituye el "
               "guion semiestructurado abierto por un cuestionario estructurado de 36 reactivos "
               "—33 cerrados y 3 abiertos— en siete bloques, con reactivos sobre el estado de la "
               "inteligencia artificial en la disciplina, la viabilidad del proyecto, la "
               "adopción institucional y las proyecciones a cinco años.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.3", "09/09/2026",
               "Incorporación de las respuestas de la entrevista (sección 21), con la síntesis por "
               "bloque, los hallazgos, las tensiones detectadas y siete solicitudes de cambio "
               "nuevas (SC-07 a SC-13). Se precisa el perfil del informante —médico que cursa la "
               "especialidad en cardiología y realiza el internado— y se acota, en consecuencia, "
               "el peso atribuible a cada bloque del cuestionario.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.4", "13/09/2026",
               "Actualización de la norma de referencia a la NOM-024-SSA3-2012 (DOF, "
               "30/11/2012), que dejó sin efectos a la NOM-024-SSA3-2010. Se corrigen las "
               "afirmaciones de cumplimiento: la norma vigente exige firma electrónica avanzada y "
               "no fija longitud de llave, por lo que la firma simple se declara como limitación "
               "(sección 11.1) y el cifrado de 128 bits como decisión de diseño (RNF-02).",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.5", "21/09/2026",
               "Incorporación de una segunda entrevista (sección 22), abierta, a una médica "
               "jubilada con trayectoria en hospitales públicos y privados. Se registran sus "
               "respuestas, el contraste con la entrevista de la sección 21, la propuesta de "
               "captura rápida para urgencias (diferida) y cuatro solicitudes de cambio nuevas "
               "(SC-14 a SC-17). Se añaden la encuesta exploratoria C a personal médico (sección 23, "
               "n = 6) y el análisis de costo por estudio para un hospital privado (sección "
               "24), con las solicitudes SC-18 a SC-20. La estimación de costo de la sección "
               "4.3 se corrige a 56–150 USD mensuales. Las referencias pasan a la sección 25.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.6", "29/09/2026",
               "Nueva sección 25 con el registro de interesados, la matriz de poder e interés, "
               "el plan de involucramiento, la matriz RACI, los responsables y suplentes de las "
               "actividades críticas, el cronograma planeado frente al real, el cronograma hasta "
               "la presentación del 18 de noviembre, la estimación del esfuerzo, el presupuesto "
               "y la duración del crédito de Azure. Se actualizan R-03 y R-07. La Ley Federal "
               "sobre Metrología y Normalización, abrogada en 2020, se sustituye por la Ley de "
               "Infraestructura de la Calidad. Se alinean con el sistema desplegado las "
               "secciones 11.3, 17.2, 17.4 y 18.2 y el estado del segundo factor en la "
               "sección 20.3.4. Las referencias pasan a la sección 26.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.7", "05/10/2026",
               "La sección 14 se reduce a los enfoques que se aplicaron, con su evidencia; salen "
               "la matriz comparativa de seis metodologías y las tablas de fases de Design "
               "Thinking y de DMAIC. Las cifras del modelo se sustituyen por las de la "
               "evaluación sin fuga del 27 de septiembre (sección 17.3), con los OKR, R-01 y "
               "R-02 ajustados. Las secciones 6, 9.3, 10, 11.2, 15, 16 y 17 describen el sistema "
               "desplegado: lector de fotografías, Container Apps y funciones añadidas en "
               "septiembre. El gasto de Azure se sustituye por el real medido (secciones 24.2, "
               "25.9 y 25.10, R-03). SC-01, SC-03, SC-05, SC-09 y SC-17 pasan a implementadas o "
               "parciales. Las tablas se renumeran por las que salieron de la sección 14.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.8", "05/10/2026",
               "Nueva sección 26, Gastos del Proyecto, con el gasto real de Azure por recurso, "
               "medidor y semana, la proyección del crédito, el software (incluida la "
               "suscripción de Claude Pro), la depreciación del equipo, la electricidad, el "
               "internet, el trabajo del equipo, el trabajo de campo, el presupuesto "
               "consolidado, el calendario mensual y el control del gasto; las secciones 25.8 a "
               "25.10 pasan a ella y las referencias a la sección 27. La concesión gratuita de "
               "Container Apps se valúa a la tarifa medida, lo que ajusta la sección 24. Nueva "
               "sección 15.3 con las normas ISO e IEC de calidad de referencia. Las cifras de "
               "pruebas pasan a la corrida del 5 de octubre (512 pruebas) y la integración continua "
               "queda en verde.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.9", "20/10/2026",
               "Atiende los elementos con valoración 3 de la matriz diagnóstica. La sección 5 "
               "cita la OMS, el INEGI y Cook et al. y separa los ejes confirmados de la demora, "
               "que sigue sin medirse (5.5). La sección 7 contrasta la justificación con el "
               "trabajo de campo (7.1) y define cinco indicadores de impacto (7.2). La sección 9 "
               "se vincula con las metas 3.4 y 9.5 de los ODS y con el Programa Sectorial de "
               "Salud 2025-2030 (9.5 y 9.6). Nuevas secciones 12.3 y 12.4 con la pregunta, las "
               "hipótesis, el tipo de estudio y la matriz de congruencia. Se registran ADR-008 y "
               "ADR-009, el formato de minuta (19.2.4), el registro de decisiones (19.3.4) y "
               "ocho solicitudes retroactivas (19.3.5). Nueva sección 27 con la autorización, "
               "los hitos, la estructura de desglose del trabajo, los criterios de éxito, el "
               "plan de contingencia, el cierre y la hoja de aprobación, tomados de la "
               "comparación con otro Charter del CETI. Las referencias pasan a la sección 28.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.10", "25/10/2026",
               "Nueva sección 28 con las 46 acciones que fijó la matriz diagnóstica del 13 de "
               "septiembre, el lugar del documento donde se atiende cada una y su estado, y las "
               "cinco acciones prioritarias. Se completan las acciones que dependían sólo de este "
               "documento: objetivos con meta, fecha y OKR (28.3.1), criterios de aceptación de "
               "los requerimientos y ocho requerimientos agregados (28.3.2), responsable y "
               "disparador de cada riesgo (28.3.3) y recursos desplegados en Azure (28.3.4). La "
               "matriz de riesgos suma R-14 y R-15, el objetivo de la sección 12.2 deja de "
               "prometer entrevistas a especialistas y se agregan referencias de metodología de "
               "la investigación (29.9). Las referencias pasan a la sección 29.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.11", "12/11/2026",
               "Se agrega a Blanca Ruth Sandoval Alvarez a los asesores del proyecto, por su "
               "apoyo en la revisión metodológica de este documento y del reporte de titulación: "
               "portada, registro de interesados (I-01, sección 25) y hoja de aprobación (27.7).",
               "Diego Alejandro Elizalde Ortiz"],
          ],
          widths=[1.6, 2.2, 8.6, 3.5], size=9)
    caption(doc, "Tabla 18. Historial de versiones del Project Charter.")
    _registro_decisiones(doc)


# Solicitudes de cambio: clave, tipo, quien aprueba (seccion 19.3.2), estado y decision
DECISIONES = [
    ("SC-01", "Mayor", "Asesores", "Implementada (17/09)",
     "Sin decisión de los asesores (sesión de octubre)"),
    ("SC-02", "Medio", "Equipo", "Propuesta", "Sin decisión"),
    ("SC-03", "Menor", "Responsable del componente", "Implementada",
     "Aceptada al implementarse"),
    ("SC-04", "Menor", "Responsable del componente", "Propuesta", "Sin decisión"),
    ("SC-05", "Mayor", "Asesores", "Parcial",
     "Sin decisión de los asesores (sesión de octubre)"),
    ("SC-06", "Menor", "Project Manager", "Diferida",
     "29/09: el único trabajo de campo que queda es la validación con el aplicativo; el "
     "reactivo 4 se reporta como no interpretable"),
    ("SC-07", "Mayor", "Asesores", "Propuesta", "Sin decisión de los asesores (sesión de octubre)"),
    ("SC-08", "Medio", "Equipo", "Propuesta", "Sin decisión"),
    ("SC-09", "Menor", "Responsable del componente", "Implementada",
     "Aceptada al implementarse"),
    ("SC-10", "Mayor", "Asesores", "Propuesta", "Sin decisión de los asesores (sesión de octubre)"),
    ("SC-11", "Mayor", "Asesores", "Propuesta", "Sin decisión de los asesores (sesión de octubre)"),
    ("SC-12", "Menor", "Project Manager", "Aceptada",
     "29/09: el cardiólogo en ejercicio se invita a la validación con el aplicativo"),
    ("SC-13", "Menor", "Project Manager", "Diferida",
     "29/09: queda para después de la presentación"),
    ("SC-14", "Menor", "Project Manager", "Cerrada", "21/09: calculada en la sección 24"),
    ("SC-15", "Mayor", "Asesores", "Propuesta", "Sin decisión de los asesores (sesión de octubre)"),
    ("SC-16", "Mayor", "Asesores", "Diferida", "21/09: trabajo futuro; falta ratificarla"),
    ("SC-17", "Medio", "Responsable del componente", "Parcial",
     "Aceptada en parte: mediciones por derivación"),
    ("SC-18", "Menor", "Asesores", "Propuesta", "Sin decisión de los asesores (sesión de octubre)"),
    ("SC-19", "Menor", "Project Manager", "Aceptada",
     "29/09: se mide en la validación del 19 al 30 de octubre"),
    ("SC-20", "Mayor", "Asesores", "Propuesta", "Sin decisión de los asesores (sesión de octubre)"),
]

# Cambios hechos sin solicitud previa, registrados de forma retroactiva
RETROACTIVAS = [
    ("SC-21", "Verificación en dos pasos con Google Authenticator para médico y paciente, y "
              "dispositivos de confianza en la aplicación", "13/09", "Mayor",
     "La sección 11.3 la excluía"),
    ("SC-22", "Citas con calendario, horario de atención y solicitud desde la aplicación",
     "12/09", "Mayor", "Fuera del alcance de la sección 10"),
    ("SC-23", "Alta del paciente por el médico con código de activación", "13/09", "Medio",
     "Nuevo flujo y nuevos endpoints"),
    ("SC-24", "Expediente con notas, imágenes y archivos", "12/09", "Medio",
     "Cambio en el esquema de datos"),
    ("SC-25", "Panel de administración y transferencia de pacientes entre médicos",
     "17/09 y 18/09", "Medio", "Nuevos endpoints; la transferencia complementa SC-01"),
    ("SC-26", "Mensajes entre paciente y médico, avisos y anuncios", "18/09", "Mayor",
     "Fuera del alcance de la sección 10"),
    ("SC-27", "Eliminación de estudios cargados por error", "23/09", "Menor",
     "Ajuste del flujo de estudios"),
    ("SC-28", "Alerta en tiempo real de estudios de riesgo alto; el paciente deja de ver el "
              "prediagnóstico de la IA y recibe un aviso con precauciones", "24/09", "Mayor",
     "Cambia lo que el paciente recibe"),
]


def _registro_decisiones(doc):
    h3(doc, "19.3.4 Registro de decisiones sobre las solicitudes de cambio")
    para(doc,
         "El registro reúne en un solo lugar el estado de las veinte solicitudes de las "
         "secciones 20 a 24 y quién debe decidir cada una según la sección 19.3.2. Las decisiones "
         "que correspondían al Project Manager o al responsable de un componente ya están "
         "tomadas y llevan su fecha. Las que corresponden al equipo o a los asesores siguen "
         "abiertas.")
    table(doc,
          ["Clave", "Tipo", "Decide", "Estado", "Decisión registrada"],
          [list(d) for d in DECISIONES],
          widths=[1.4, 1.5, 3.4, 2.6, 7.0], size=8)
    caption(doc, "Tabla 110. Registro de decisiones sobre las solicitudes de cambio.")
    abiertas = sum(1 for d in DECISIONES if d[4].startswith("Sin decisión de los asesores"))
    para(doc,
         "Quedan %s solicitudes para los asesores, además de ratificar SC-16 y de las ocho "
         "retroactivas de la sección 19.3.5, y dos para el equipo (SC-02 y SC-08). La de mayor "
         "peso es SC-07, la ampliación del alcance diagnóstico. SC-01 y SC-05 ya están "
         "implementadas del todo o en parte y su aprobación sería retroactiva."
         % ["cero", "una", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve",
            "diez"][abiertas])

    h3(doc, "19.3.5 Cambios implementados sin solicitud previa")
    para(doc,
         "Entre el 12 y el 24 de septiembre el sistema creció con pedidos del Product Owner que "
         "no pasaron por el proceso de la sección 19.3.1. Se registran aquí como solicitudes "
         "retroactivas, con el tipo que les corresponde por la sección 19.3.2, para que los "
         "asesores las aprueben o pidan revertirlas. Desde el 13 de septiembre cada cambio "
         "tiene su bitácora en la carpeta docs/cambios del repositorio.")
    table(doc,
          ["Clave", "Cambio", "Fecha", "Tipo", "Motivo del tipo"],
          [list(r) for r in RETROACTIVAS],
          widths=[1.4, 7.4, 2.1, 1.5, 3.5], size=8.5)
    caption(doc, "Tabla 111. Solicitudes de cambio registradas de forma retroactiva.")
