# -*- coding: utf-8 -*-
"""Referencias del Project Charter. Las secciones 20 a 28 viven en sus propios modulos."""
import seccion20
import seccion21
import seccion22
import seccion23
import seccion24
import seccion25
import seccion26
import seccion27
import seccion28
from charter_lib import (bullets, caption, h1, h2, h3, note, numbers, para,
                         table)

PEND = "—"


def build(doc):
    seccion20.build(doc)
    seccion21.build(doc)
    seccion22.build(doc)
    seccion23.build(doc)
    seccion24.build(doc)
    seccion25.build(doc)
    seccion26.build(doc)
    seccion27.build(doc)
    seccion28.build(doc)
    _referencias(doc)




# ==========================================================================
# 29. REFERENCIAS
# ==========================================================================
def _referencias(doc):
    h1(doc, "29. Referencias")

    h2(doc, "29.1 Normatividad y legislación")
    _refs(doc, [
        "Consejo de Salubridad General. (s.f.). *Cuadro Básico y Catálogo de Medicamentos*. "
        "Gobierno de México.",
        "Congreso de la Unión. (2020, 1 de julio). *Ley de Infraestructura de la Calidad*. "
        "Diario Oficial de la Federación. "
        "https://dof.gob.mx/nota_detalle.php?codigo=5596009&fecha=01/07/2020",
        "Secretaría de Salud. (2012, 30 de noviembre). *Norma Oficial Mexicana "
        "NOM-024-SSA3-2012, Sistemas de información de registro electrónico para la salud. "
        "Intercambio de información en salud*. Diario Oficial de la Federación. "
        "https://dof.gob.mx/nota_detalle.php?codigo=5280847&fecha=30/11/2012",
        "Secretaría de Salud. (s.f.). *Ley General de Salud*. Diario Oficial de la Federación.",
    ])

    h2(doc, "29.2 Evidencia epidemiológica y planeación en salud")
    _refs(doc, [
        "Cook, D. A., Oh, S.-Y., & Pusic, M. V. (2020). Accuracy of physicians' "
        "electrocardiogram interpretations: A systematic review and meta-analysis. *JAMA "
        "Internal Medicine, 180*(11), 1461–1470. https://doi.org/10.1001/jamainternmed.2020.3989",
        "Instituto Nacional de Estadística y Geografía. (2024). *Estadísticas de defunciones "
        "registradas (EDR) 2023* [Comunicado de prensa]. INEGI. https://www.inegi.org.mx/",
        "Organización de las Naciones Unidas. (2015). *Transformar nuestro mundo: la Agenda 2030 "
        "para el Desarrollo Sostenible* (A/RES/70/1). https://undocs.org/es/A/RES/70/1",
        "Secretaría de Salud. (2025, 4 de septiembre). *Programa Sectorial de Salud 2025-2030*. "
        "Diario Oficial de la Federación. https://sidof.segob.gob.mx/notas/5767240",
        "World Health Organization. (2021, 11 de junio). *Cardiovascular diseases (CVDs)* [Hoja "
        "informativa]. https://www.who.int/news-room/fact-sheets/detail/cardiovascular-diseases-(cvds)",
    ])

    h2(doc, "29.3 Metodologías administrativas y de gestión")
    _refs(doc, [
        "Anderson, D. J. (2010). *Kanban: Successful evolutionary change for your technology "
        "business*. Blue Hole Press.",
        "Brown, T. (2008). Design thinking. *Harvard Business Review, 86*(6), 84–92.",
        "Drucker, P. F. (1954). *The practice of management*. Harper & Row.",
        "Pande, P. S., Neuman, R. P., & Cavanagh, R. R. (2000). *The Six Sigma way: How GE, "
        "Motorola, and other top companies are honing their performance*. McGraw-Hill.",
        "Project Management Institute. (2021). *A guide to the project management body of "
        "knowledge (PMBOK guide)* (7a ed.). Project Management Institute.",
        "Schwaber, K., & Sutherland, J. (2020). *The Scrum Guide: The definitive guide to "
        "Scrum — The rules of the game*. Scrum.org.",
    ])

    h2(doc, "29.4 Inteligencia artificial y conjuntos de datos")
    _refs(doc, [
        "Araf, I., Idri, A., & Chairi, I. (2024). Cost-sensitive learning for imbalanced "
        "medical data: A review. *Artificial Intelligence Review, 57*(4), 80.",
        "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. En "
        "*Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery "
        "and Data Mining* (pp. 785–794). ACM.",
        "Khan, A. H., & Hussain, M. (2021). *ECG images dataset of cardiac patients* (V2) "
        "[Conjunto de datos]. Mendeley Data. https://doi.org/10.17632/gwbz3fsgp8.2",
        "Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model "
        "predictions. En *Advances in Neural Information Processing Systems 30* (pp. "
        "4765–4774).",
        "Makowski, D., Pham, T., Lau, Z. J., Brammer, J. C., Lespinasse, F., Pham, H., "
        "Schölzel, C., & Chen, S. H. A. (2021). NeuroKit2: A Python toolbox for "
        "neurophysiological signal processing. *Behavior Research Methods, 53*, 1689–1696.",
        "Pan, J., & Tompkins, W. J. (1985). A real-time QRS detection algorithm. *IEEE "
        "Transactions on Biomedical Engineering, BME-32*(3), 230–236.",
    ])

    h2(doc, "29.5 Estado del arte (plataformas de referencia)")
    _refs(doc, [
        "Idoven. (2026). *Willem: Plataforma de inteligencia artificial para cardiología*. "
        "Recuperado del sitio oficial de Idoven.",
        "Powerful Medical. (2026). *PMcardio: AI that reads ECGs in seconds*. Recuperado del "
        "sitio oficial de Powerful Medical.",
    ])

    h2(doc, "29.6 Estándares tecnológicos y médicos")
    _refs(doc, [
        "Health Level Seven International. (s.f.). *HL7 Version 3 standard*.",
        "International Electrotechnical Commission. (2015). *IEC 62304:2006+AMD1:2015. Medical "
        "device software — Software life cycle processes*. IEC.",
        "International Organization for Standardization. (2015). *ISO 9001:2015. Quality "
        "management systems — Requirements*. ISO.",
        "International Organization for Standardization. (2016). *ISO 13485:2016. Medical "
        "devices — Quality management systems — Requirements for regulatory purposes*. ISO.",
        "International Organization for Standardization. (2019). *ISO 14971:2019. Medical "
        "devices — Application of risk management to medical devices*. ISO.",
        "International Organization for Standardization. (2021). *ISO/IEC/IEEE 29119-3:2021. "
        "Software and systems engineering — Software testing — Part 3: Test documentation*. ISO.",
        "International Organization for Standardization. (2022). *ISO/IEC 27001:2022 — "
        "Information security, cybersecurity and privacy protection — Information security "
        "management systems — Requirements*.",
        "International Organization for Standardization. (2023). *ISO/IEC 25010:2023. Systems "
        "and software engineering — Systems and software Quality Requirements and Evaluation "
        "(SQuaRE) — Product quality model*. ISO.",
        "Microsoft. (s.f.). *Azure Well-Architected Framework*. Documentación oficial de "
        "Microsoft.",
        "National Electrical Manufacturers Association. (s.f.). *Digital Imaging and "
        "Communications in Medicine (DICOM)*.",
        "Organización Mundial de la Salud. (2019). *Clasificación Estadística Internacional de "
        "Enfermedades y Problemas Relacionados con la Salud (CIE-10)*.",
        "Regenstrief Institute. (s.f.). *Logical Observation Identifiers Names and Codes "
        "(LOINC)*.",
    ])

    h2(doc, "29.7 Herramientas de desarrollo")
    _refs(doc, [
        "Docker Inc. (s.f.). *Docker: Plataforma de contenedores*. Documentación oficial.",
        "Expo. (s.f.). *Expo: Framework y plataforma para aplicaciones React Native*. "
        "Documentación oficial.",
        "FastAPI. (s.f.). *FastAPI: Framework web moderno y de alto rendimiento para Python*. "
        "Documentación oficial.",
        "GitHub. (s.f.). *GitHub Actions: Automatización de flujos de integración y entrega "
        "continua*. Documentación oficial.",
        "Meta Open Source. (s.f.). *React: Biblioteca de JavaScript para construir interfaces "
        "de usuario*. Documentación oficial.",
        "OpenJS Foundation. (s.f.). *Express: Framework web minimalista para Node.js*. "
        "Documentación oficial.",
        "PostgreSQL Global Development Group. (s.f.). *PostgreSQL: The world's most advanced "
        "open source relational database*. Documentación oficial.",
    ])

    h2(doc, "29.8 Fuentes del análisis de costos y del presupuesto")
    _refs(doc, [
        "Anthropic. (2026). *Plans & pricing* [Precios de Claude; consultado el 5 de octubre de "
        "2026]. https://claude.com/pricing",
        "Cámara de Diputados del H. Congreso de la Unión. (2024). *Ley del Impuesto sobre la "
        "Renta* (última reforma publicada en el DOF el 1 de abril de 2024). "
        "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf",
        "Doctoralia. (s.f.). *¿Cuánto cuesta hacer un electrocardiograma?* [Preguntas y "
        "respuestas de médicos]. https://www.doctoralia.com.mx/preguntas-respuestas/"
        "cuanto-cuesta-hacer-un-electrocardiograma",
        "Dónde Estudiar. (2026). *¿Cuánto gana un cardiólogo en México 2026?* "
        "https://dondeestudiar.com.mx/cuanto-gana-un-cardiologo-en-mexico-2026/",
        "El Imparcial. (2026, 7 de marzo). *Telmex aumenta velocidades de internet Infinitum en "
        "México sin subir precios: así cambian los paquetes de fibra óptica*. "
        "https://www.elimparcial.com/dinero/2026/03/07/telmex-aumenta-velocidades-de-internet-"
        "infinitum-en-mexico-sin-subir-precios-asi-cambian-los-paquetes-de-fibra-optica/",
        "Google. (s.f.). *Primeros pasos con Play Console* [Ayuda de Play Console]. "
        "https://support.google.com/googleplay/android-developer/answer/6112435?hl=es",
        "HP. (2026). *Laptops con procesador AMD Ryzen 5* [Tienda HP México; consultado el 5 de "
        "octubre de 2026]. https://www.hp.com/mx-es/shop/laptops.html",
        "Instituto Mexicano para la Competitividad. (2025). *Compara Carreras 2025*. IMCO. "
        "https://imco.org.mx/wp-content/uploads/2025/11/Documento_Compara-Carreras-2025.pdf",
        "Microsoft. (2026a). *About the Azure for Students program* [Azure Education Hub]. "
        "Microsoft Learn. https://learn.microsoft.com/en-us/azure/education-hub/"
        "azure-dev-tools-teaching/azure-students-program",
        "Microsoft. (2026b). *Azure Retail Prices API* [Precios de Container Apps, Azure "
        "Database for PostgreSQL, Container Registry, Blob Storage, Log Analytics y "
        "transferencia de datos, región México Central; consultado el 21 de septiembre y el 5 "
        "de octubre de 2026]. https://prices.azure.com/api/retail/prices",
        "Microsoft. (2026c). *Billing in Azure Container Apps*. Microsoft Learn. "
        "https://learn.microsoft.com/en-us/azure/container-apps/billing",
        "MIT Sloan Management Review México. (2025, 25 de noviembre). *Estas son las 10 "
        "carreras mejor pagadas de México en 2025*. https://www.mitsloanreview.mx/"
        "universitarios/estas-son-las-10-carreras-mejor-pagadas-de-mexico-en-2025/",
        "Saludiario. (2025). *Este es el monto de la beca que reciben los médicos residentes "
        "en México en 2025*. https://www.saludiario.com/este-es-el-monto-de-la-beca-que-"
        "reciben-los-medicos-residentes-en-mexico-en-2025/",
        "UnoTV. (2026, 10 de junio). *CFE confirma que las tarifas domésticas de junio de 2026 "
        "van de 1 a 4 pesos por kWh según tu consumo registrado*. https://www.unotv.com/"
        "nacional/las-tarifas-domesticas-de-cfe-van-de-1-a-4-pesos-por-kwh-en-junio-de-2026/",
        "Xataka México. (2024, 13 de agosto). *Samsung Galaxy M35: triple cámara de 50 MP, 128 "
        "GB y un súper precio de solo 3,499 pesos en Amazon México*. https://www.xataka.com.mx/"
        "seleccion/samsung-galaxy-m35-triple-camara-50-mp-128-gb-super-precio-solo-3-499-pesos-"
        "amazon-mexico",
    ])

    h2(doc, "29.9 Metodología de la investigación y validación de instrumentos")
    _refs(doc, [
        "Escobar-Pérez, J., & Cuervo-Martínez, Á. (2008). Validez de contenido y juicio de "
        "expertos: Una aproximación a su utilización. *Avances en Medición, 6*, 27–36.",
        "Hernández-Sampieri, R., & Mendoza Torres, C. P. (2018). *Metodología de la "
        "investigación: Las rutas cuantitativa, cualitativa y mixta*. McGraw-Hill "
        "Interamericana.",
    ])


def _refs(doc, items):
    from docx.shared import Cm
    for it in items:
        p = para(doc, it)
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-1.0)
