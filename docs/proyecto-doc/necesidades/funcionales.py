# -*- coding: utf-8 -*-
"""Necesidades funcionales, del modulo de IA y de datos."""
from doclib import caption, h1, h2, note, para, table

# ID | Necesidad | Por que | Origen | Prioridad
W = [1.6, 4.6, 5.4, 2.3, 2.0]
HDR = ["ID", "Necesidad", "Por qué se necesita", "Origen", "Prioridad"]


def build(doc):
    _funcionales(doc)
    _ia(doc)
    _datos(doc)


# --------------------------------------------------------------------------
def _funcionales(doc):
    h1(doc, "4. Necesidades funcionales")
    para(doc,
         "Reúne el software que falta por construir. Se separa la plataforma web del médico de la "
         "aplicación del paciente, porque su estado de avance es distinto: la web tiene un hueco "
         "concreto y grande, mientras que la aplicación móvil tiene varios pequeños que impiden "
         "ponerla en manos de un evaluador.")

    h2(doc, "4.1 Plataforma web del médico")
    para(doc,
         "El flujo clínico está completo hasta la validación del estudio. Lo que falta se "
         "concentra en la emisión de recetas y en los ajustes que pidió el trabajo de campo.")
    table(doc, HDR, [
        ["**N-F01**", "Interfaz de emisión de recetas y modal de firma electrónica",
         "El backend está implementado y probado, y los diseños existen, pero no hay pantalla que "
         "los use. Con «se prueba todo» como criterio, es el hueco funcional más grande del "
         "sistema.", "P0-6", "**Bloqueante**"],
        ["**N-F02**", "Notas clínicas del expediente",
         "Están documentadas en el Documento Técnico pero no existen en el código. Si no se "
         "implementan, hay que corregir el documento para que no dé a entender que sí.",
         "P1-5", "Importante"],
        ["**N-F03**", "Cobertura de pruebas de las pantallas críticas",
         "Hay tres pruebas y sólo cubren el acceso. Estudio y validación, que son el corazón del "
         "producto, no tienen ninguna.", "P1-6", "Importante"],
        ["**N-F04**", "Mostrar la confianza como porcentaje y como categoría de riesgo",
         "El 65.4 % del personal médico encuestado prefiere el porcentaje, pero el informante de "
         "la entrevista prefiere la categoría. Mostrar ambas resuelve el conflicto sin elegir "
         "bando.", "SC-03, SC-09", "Importante"],
        ["**N-F05**", "Vista tabular como presentación primaria del expediente",
         "El 70.8 % prefiere tablas numéricas sobre gráficas de tendencia. Hoy la gráfica tiene "
         "el peso visual.", "SC-04", "Posterior"],
        ["**N-F06**", "Acceso compartido al expediente para interconsulta",
         "Es el reactivo con más consenso de toda la encuesta: 24 de 26 personas lo necesitan. El "
         "modelo de acceso vigente ata cada expediente a un solo médico.", "SC-01", "Posterior"],
        ["**N-F07**", "Exportación del informe y del ECG en PDF y JSON",
         "Dos tercios del personal médico lo consideran requisito para anexarlo a otros sistemas. "
         "La interoperabilidad externa está hoy fuera de alcance.", "SC-02", "Posterior"],
        ["**N-F08**", "Modo de verificación posterior a la lectura del médico",
         "El informante usaría el sistema después de su propia lectura, no antes. Hoy sólo existe "
         "el triaje previo.", "SC-08", "Posterior"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 9. Necesidades funcionales de la plataforma web.")

    h2(doc, "4.2 Aplicación móvil del paciente")
    para(doc,
         "La auditoría del 8 de septiembre encontró la aplicación más avanzada de lo previsto: "
         "seis pantallas, cliente de API completo, subida desde cámara y galería con recorte, "
         "verificación de tipos limpia y seis pruebas en verde. Lo que falta no es funcionalidad "
         "central, sino lo necesario para que un evaluador la instale y la use sin tropiezos.")
    table(doc, HDR, [
        ["**N-F09**", "Cuenta de Expo y perfil de compilación apuntando al backend real",
         "El archivo de configuración y la identidad de la aplicación ya están declarados, pero "
         "sin cuenta no se genera el paquete instalable.", "P0-M1", "**Bloqueante**"],
        ["**N-F10**", "Dirección del backend desplegado en lugar del valor de desarrollo",
         "El valor por defecto sirve para el emulador, no para un teléfono real: en un "
         "dispositivo físico la aplicación no encuentra el servidor.", "P0-M2", "**Bloqueante**"],
        ["**N-F11**", "Persistencia de la sesión en almacenamiento seguro",
         "El token vive en una variable de módulo. Al cerrar la aplicación el evaluador vuelve al "
         "acceso y pierde el hilo de la prueba.", "P0-M3", "**Bloqueante**"],
        ["**N-F12**", "Mostrar al paciente la imagen de su electrocardiograma",
         "La pantalla de detalle muestra clase, confianza y hallazgos, pero no el trazado. Como "
         "la imagen se sirve por enlace firmado relativo, habrá que anteponer el host de la API.",
         "P1-M4", "Importante"],
        ["**N-F13**", "Pantallas diseñadas y no implementadas",
         "Faltan registro, detalle de receta y bienvenida, que sí existen en el maquetado.",
         "P1-M6", "Importante"],
        ["**N-F14**", "Estados de error, carga y vacío en la aplicación",
         "Hay dieciséis diseños de estados y la aplicación resuelve pocos.", "P1-M7",
         "Importante"],
        ["**N-F15**", "Manejo del botón físico de retroceso en Android",
         "La navegación es un estado local sin control del botón: el retroceso cierra la "
         "aplicación en lugar de volver a la pantalla previa.", "P1-M8", "Importante"],
        ["**N-F16**", "Decisión entre el prototipo multiplataforma y la versión nativa",
         "El scaffold de Kotlin sigue vacío y la documentación menciona ambas vías. Hay que "
         "decidir cuál se presenta y alinear el documento.", "P1-M9", "Importante"],
        ["**N-F17**", "Notificaciones de recordatorio de medicación",
         "El 43.3 % de la población encuestada las desearía y un 26.7 % adicional las "
         "consideraría. El seguimiento activo está hoy excluido del alcance.", "SC-05",
         "Posterior"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 10. Necesidades funcionales de la aplicación móvil.")


# --------------------------------------------------------------------------
def _ia(doc):
    h1(doc, "5. Necesidades del módulo de inteligencia artificial")
    para(doc,
         "El módulo de inteligencia artificial es el componente más maduro del sistema: el "
         "pipeline funciona, el modelo está entrenado y versionado, el servicio corre en "
         "contenedor y la suite acumula 84 pruebas. Sus necesidades no son de terminación, sino "
         "de alcance y de robustez frente a condiciones reales.")
    table(doc, HDR, [
        ["**N-IA01**", "Ampliar el alcance diagnóstico a taquiarritmias, bradiarritmias y "
                       "alteraciones de la conducción",
         "El informante clínico calificó las cuatro clases actuales como insuficientes para ser "
         "útiles y nombró estas tres familias. No es una ampliación incremental: exige un "
         "conjunto de datos distinto y reentrenar el modelo por completo.", "SC-07, C1, G2",
         "Importante"],
        ["**N-IA02**", "Escáner de documento en el propio teléfono",
         "Recortar y enderezar la fotografía antes de subirla es la vía prevista para cerrar el "
         "riesgo R-05. La cámara con recorte manual ya existe; falta la detección automática de "
         "bordes.", "P2, R-05", "Importante"],
        ["**N-IA03**", "Detección automática de la disposición del trazado",
         "El pipeline físico está calibrado para la disposición de tres filas por cuatro "
         "columnas. En otros formatos cae al extractor genérico y pierde la calibración en "
         "milivoltios.", "P2, §18.2 del Charter", "Posterior"],
        ["**N-IA04**", "Exportación del clasificador a un formato de inferencia portable",
         "Aportaría poco: el cuello de botella es la visión por computadora, no el árbol de "
         "decisión, y la unidad desplegable seguirá siendo el contenedor.", "P2", "Posterior"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 11. Necesidades del módulo de inteligencia artificial.")
    note(doc,
         "N-IA01 es la necesidad de mayor consecuencia de todo el documento. Cumplirla cambia el "
         "alcance declarado en las secciones 10 y 11 del Project Charter, obliga a conseguir un "
         "conjunto de datos nuevo (N-D03) y a repetir la evaluación completa del modelo. "
         "Postergarla es una opción legítima, pero deja en pie la objeción clínica registrada.")


# --------------------------------------------------------------------------
def _datos(doc):
    h1(doc, "6. Necesidades de datos y de fuentes de evidencia")
    para(doc,
         "Recoge los conjuntos de datos que faltan y los informantes que aún no se han "
         "consultado. Las necesidades relativas al diseño de los instrumentos y al procedimiento "
         "de recolección están en la sección 3, para no duplicarlas.")
    para(doc,
         "Es la categoría donde el proyecto está más expuesto en su parte cuantitativa. Las "
         "métricas del modelo proceden de un conjunto de datos homogéneo que repite archivos: "
         "evaluado con cada electrocardiograma una sola vez, da 0.903 de exactitud y 0.60 de "
         "sensibilidad para infarto, porque sólo tiene 30 infartos distintos. Los experimentos de control descartan que el desempeño venga de "
         "artefactos de calibración, pero **el modelo sigue sin validarse con fotografías reales "
         "tomadas con teléfono**.")
    table(doc, HDR, [
        ["**N-D01**", "Fotografías reales de electrocardiogramas tomadas con teléfono",
         "Cierra el riesgo R-05, el único que la auditoría mantiene abierto con probabilidad "
         "alta. Sin ellas, las métricas describen el techo del desempeño en condiciones "
         "favorables, no lo que ocurrirá en campo.", "P1-8, R-05", "**Bloqueante**"],
        ["**N-D02**", "Conjunto de datos externo para validación independiente",
         "Contrastar el modelo con una fuente distinta de la de entrenamiento es la prueba de "
         "fuego de su validez. PTB-XL está identificado como candidato, con la salvedad de que es "
         "señal cruda y no imagen.", "P2, §8.20 del Documento Técnico", "Importante"],
        ["**N-D03**", "Conjunto etiquetado de arritmias y trastornos de conducción",
         "Es la condición material de N-IA01: sin datos etiquetados de esas entidades no hay "
         "manera de ampliar el clasificador.", "SC-07", "Importante"],
        ["**N-D04**", "Electrocardiogramas reales con expedientes seudonimizados",
         "La decisión tomada el 6 de septiembre fija usar trazados reales con identidad ficticia. "
         "Da fidelidad donde importa, la señal, sin activar obligaciones de protección de datos "
         "que hoy no están implementadas.", "Decisión 1", "**Bloqueante**"],
        ["**N-D05**", "Entrevista a un cardiólogo en ejercicio",
         "El informante actual es un médico en formación. Las respuestas sobre alcance "
         "diagnóstico y sobre la prioridad de la sensibilidad merecen contraste con un "
         "especialista con trayectoria.", "SC-12", "Importante"],
        ["**N-D06**", "Entrevista a un responsable de decisión institucional",
         "El bloque de adopción de la entrevista lo respondió alguien sin participación en "
         "compras ni presupuestos, de modo que el proyecto no tiene evidencia real sobre cómo "
         "decide una institución.", "SC-13", "Importante"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 12. Necesidades de datos y de fuentes de evidencia.")
