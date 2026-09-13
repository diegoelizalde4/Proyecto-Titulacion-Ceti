# -*- coding: utf-8 -*-
"""Necesidades de infraestructura, seguridad, economicas, de equipo y academicas."""
from doclib import caption, h1, h2, note, para, table

W = [1.6, 4.6, 5.4, 2.3, 2.0]
HDR = ["ID", "Necesidad", "Por qué se necesita", "Origen", "Prioridad"]


def build(doc):
    _infra(doc)
    _seguridad(doc)
    _economicas(doc)
    _equipo(doc)
    _academicas(doc)


# --------------------------------------------------------------------------
def _infra(doc):
    h1(doc, "7. Necesidades de infraestructura y despliegue")
    para(doc,
         "Los cuatro componentes se construyen y arrancan en local con un solo comando, y la "
         "integración continua verifica cada cambio. Lo que no existe es el puente hacia la nube: "
         "el trabajo de despliegue termina hoy en un marcador de posición dentro del flujo "
         "automatizado, y no hay infraestructura declarada como código.")
    table(doc, HDR, [
        ["**N-I01**", "Pasos de despliegue documentados o infraestructura como código",
         "El despliegue es manual y no reproducible. Es la necesidad de la que dependen casi "
         "todas las demás de esta categoría y varias de la aplicación móvil.", "P0-4",
         "**Bloqueante**"],
        ["**N-I02**", "Suscripción de Azure con los recursos aprovisionados",
         "Hacen falta el grupo de recursos, los contenedores para la IA y el backend, la base de "
         "datos administrada, el almacenamiento de objetos y el almacén de secretos.", "P0-4",
         "**Bloqueante**"],
        ["**N-I03**", "Almacenamiento de objetos para las imágenes en lugar del volumen local",
         "La imagen del ECG se guarda en disco. En contenedores administrados el disco es "
         "efímero: sin volumen persistente o almacenamiento externo, las imágenes se pierden al "
         "reiniciar.", "Registro de cambios", "**Bloqueante**"],
        ["**N-I04**", "Secretos cargados antes del primer arranque",
         "La verificación de configuración aborta el proceso en producción si faltan el secreto "
         "de firma, los orígenes permitidos, la clave de servicio de la IA o la cadena de "
         "conexión. Es deliberado, pero obliga a tenerlos listos de antemano.", "P0-5",
         "**Bloqueante**"],
        ["**N-I05**", "Observabilidad: registro estructurado y trazas",
         "Si algo falla durante la evaluación no habrá manera de diagnosticarlo. Con evaluadores "
         "externos y una ventana corta, perder un fallo por falta de trazas cuesta caro.",
         "P1-9", "Importante"],
        ["**N-I06**", "Respaldos y política de retención de los datos de prueba",
         "No hay nada definido. La evidencia que se presente ante el jurado depende de que esos "
         "datos sobrevivan.", "P1-10", "Importante"],
        ["**N-I07**", "Autoescalado programado y ejecución por eventos",
         "Reduce el costo fuera del horario de atención. No condiciona la evaluación.", "P2",
         "Posterior"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 13. Necesidades de infraestructura y despliegue.")


# --------------------------------------------------------------------------
def _seguridad(doc):
    h1(doc, "8. Necesidades de seguridad y cumplimiento")
    para(doc,
         "Conviene ser preciso con el estado real, porque aquí la distancia entre lo documentado "
         "y lo implementado es la mayor de todo el proyecto. **Está implementado**: autenticación "
         "por token con contraseñas derivadas mediante scrypt, control de acceso por rol, "
         "restricción de orígenes, verificación de configuración que impide arrancar en "
         "producción con valores de desarrollo, imágenes servidas por enlace firmado y bitácora "
         "de auditoría persistente. **Está diseñado y documentado, pero no implementado**: todo "
         "el modelo de identidad federada con segundo factor.")
    note(doc,
         "Esa diferencia debe presentarse ante el jurado como lo que es: un modelo de seguridad "
         "diseñado, no un modelo operando. Afirmar lo contrario sería insostenible ante cualquier "
         "revisión del código.")
    table(doc, HDR, [
        ["**N-S01**", "Autenticación federada con segundo factor obligatorio",
         "El acceso actual emite tokens propios con usuarios sembrados en código. El modelo "
         "aprobado delega la identidad a un proveedor externo con segundo factor.", "P1-1",
         "Importante"],
        ["**N-S02**", "Firma de recetas con código temporal dedicado",
         "Hoy la firma usa una segunda contraseña. El modelo aprobado exige un código temporal "
         "independiente del factor de acceso, para máxima separación.", "P1-1", "Importante"],
        ["**N-S03**", "Verificación de cédula profesional y rol de administrador",
         "La regla acordada es que sólo un médico con cédula verificada pueda firmar recetas. No "
         "existe el rol que realiza esa verificación.", "P1-1", "Importante"],
        ["**N-S04**", "Límites de tasa y cabeceras de seguridad",
         "El acceso y la firma quedan expuestos a fuerza bruta. La documentación menciona estos "
         "controles y el código no los tiene.", "P1-2", "Importante"],
        ["**N-S05**", "HTTPS forzado y política de transporte estricto",
         "No hay redirección ni cabecera de transporte estricto; la protección depende por "
         "completo de la plataforma que aloje el servicio.", "P1-3", "Importante"],
        ["**N-S06**", "Cifrado de campos clínicos sensibles en reposo",
         "El cifrado en tránsito existe y el proveedor cifra el almacenamiento, pero los campos "
         "sensibles no se cifran en la capa de aplicación como exige el RNF-02.",
         "§20.3.4, RNF-02", "Importante"],
        ["**N-S07**", "Ruta de certificación sanitaria documentada",
         "La certificación apareció como condición de adopción institucional. El proyecto la "
         "excluye de su alcance, pero necesita documentar qué exigiría alcanzarla.", "SC-11",
         "Posterior"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 14. Necesidades de seguridad y cumplimiento normativo.")


# --------------------------------------------------------------------------
def _economicas(doc):
    h1(doc, "9. Necesidades económicas")
    para(doc,
         "El proyecto tiene un costo de operación acotado y conocido, y un modelo de "
         "sostenimiento que nunca se ha contrastado con nadie que decida presupuestos. Esa es la "
         "asimetría que esta sección registra.")
    table(doc, HDR, [
        ["**N-E01**", "Presupuesto de operación en la nube durante la evaluación",
         "El gasto estimado es de 40 a 85 dólares mensuales para la API, la base de datos, el "
         "microservicio de IA y el almacenamiento. Debe estar disponible durante toda la "
         "ventana.", "§4.15 del Documento Técnico", "**Bloqueante**"],
        ["**N-E02**", "Cuenta para la generación del paquete instalable de la aplicación móvil",
         "Sin ella no se produce el archivo que instalarán los evaluadores.", "P0-M1",
         "**Bloqueante**"],
        ["**N-E03**", "Contraste del modelo de sostenimiento con un responsable presupuestal",
         "La única señal de precio disponible —por debajo de mil pesos mensuales— procede de un "
         "médico en formación sin participación en decisiones de compra. Sirve como indicio, no "
         "como dato de mercado.", "SC-10", "Importante"],
        ["**N-E04**", "Estimación del costo de la certificación sanitaria",
         "Es la barrera de entrada al uso institucional y hoy el proyecto no sabe cuánto cuesta "
         "ni cuánto tarda.", "SC-11, E2", "Posterior"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 15. Necesidades económicas.")


# --------------------------------------------------------------------------
def _equipo(doc):
    h1(doc, "10. Necesidades de conocimiento, asesoría y personas")
    para(doc,
         "El equipo son tres personas con las tres líneas de trabajo cubiertas. Las necesidades "
         "de esta categoría no son de capacidad, sino de conocimiento que el equipo no posee y de "
         "interlocutores externos que aún no tiene.")
    table(doc, HDR, [
        ["**N-C01**", "Asesoría clínica recurrente y de mayor trayectoria",
         "El interlocutor clínico actual está en formación. Decisiones como el alcance "
         "diagnóstico o el umbral de exactitud exigible piden un criterio consolidado.",
         "SC-12, §21.5 del Charter", "Importante"],
        ["**N-C02**", "Conocimiento de etiquetado clínico de arritmias",
         "Ampliar el clasificador exige entender cómo se etiquetan las entidades que se van a "
         "añadir. Nadie del equipo tiene esa formación.", "SC-07", "Importante"],
        ["**N-C03**", "Conocimiento de la ruta regulatoria sanitaria",
         "Ninguno de los integrantes ha recorrido un proceso de certificación de software médico "
         "ni conoce sus requisitos.", "SC-11", "Posterior"],
        ["**N-C04**", "Práctica en infraestructura declarada como código",
         "El despliegue sigue siendo manual en parte porque el equipo no ha trabajado antes con "
         "herramientas de aprovisionamiento declarativo.", "P0-4", "Importante"],
        ["**N-C05**", "Interlocutor institucional para la evidencia de adopción",
         "Ni las encuestas ni la entrevista alcanzaron a quien decide compras, requisitos y "
         "presupuesto en una institución de salud.", "SC-13", "Importante"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 16. Necesidades de conocimiento, asesoría y personas.")


# --------------------------------------------------------------------------
def _academicas(doc):
    h1(doc, "11. Necesidades académicas y de titulación")
    para(doc,
         "El proyecto tiene un destinatario final que no es un usuario clínico sino un jurado. "
         "Esa condición añade una exigencia que el desarrollo por sí solo no cubre: **la prueba "
         "tiene que dejar evidencia**.")
    table(doc, HDR, [
        ["**N-A01**", "Documento recepcional terminado",
         "Es el entregable académico principal. La memoria se redacta en paralelo al desarrollo y "
         "se alimenta de los documentos técnicos ya producidos.", "§16.3 del Charter",
         "**Bloqueante**"],
        ["**N-A02**", "Manual de usuario para paciente y para médico",
         "Está comprometido como entregable y no existe. Además es lo que necesitarán los "
         "evaluadores para usar el sistema sin acompañamiento.", "§16.3 del Charter",
         "Importante"],
        ["**N-A03**", "Evidencia de la ventana de pruebas, capturada y ordenada",
         "Sin registro de casos, resultados y decisiones, la evaluación no es presentable. "
         "Depende de N-D08 y de que la persistencia funcione en la nube.", "P1-12, Decisión 5",
         "**Bloqueante**"],
        ["**N-A04**", "Resolución de las trece solicitudes de cambio abiertas",
         "Cada una debe quedar aceptada, rechazada o diferida con su justificación, conforme al "
         "proceso de control de cambios del propio Charter. Dejarlas sin resolver deja el "
         "documento incoherente.", "§19.3 del Charter", "Importante"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 17. Necesidades académicas y de titulación.")
