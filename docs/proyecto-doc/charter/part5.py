# -*- coding: utf-8 -*-
"""Referencias del Project Charter. Las secciones 20 a 24 viven en sus propios modulos."""
import seccion20
import seccion21
import seccion22
import seccion23
import seccion24
from charter_lib import (bullets, caption, h1, h2, h3, note, numbers, para,
                         table)

PEND = "—"


def build(doc):
    seccion20.build(doc)
    seccion21.build(doc)
    seccion22.build(doc)
    seccion23.build(doc)
    seccion24.build(doc)
    _referencias(doc)




# ==========================================================================
# 25. REFERENCIAS
# ==========================================================================
def _referencias(doc):
    h1(doc, "25. Referencias")

    h2(doc, "25.1 Normatividad y legislación")
    _refs(doc, [
        "Consejo de Salubridad General. (s.f.). *Cuadro Básico y Catálogo de Medicamentos*. "
        "Gobierno de México.",
        "Secretaría de Economía. (s.f.). *Ley Federal sobre Metrología y Normalización*. "
        "Diario Oficial de la Federación.",
        "Secretaría de Salud. (2012, 30 de noviembre). *Norma Oficial Mexicana "
        "NOM-024-SSA3-2012, Sistemas de información de registro electrónico para la salud. "
        "Intercambio de información en salud*. Diario Oficial de la Federación. "
        "https://dof.gob.mx/nota_detalle.php?codigo=5280847&fecha=30/11/2012",
        "Secretaría de Salud. (s.f.). *Ley General de Salud*. Diario Oficial de la Federación.",
    ])

    h2(doc, "25.2 Metodologías administrativas y de gestión")
    _refs(doc, [
        "Anderson, D. J. (2010). *Kanban: Successful evolutionary change for your technology "
        "business*. Blue Hole Press.",
        "Brown, T. (2008). Design thinking. *Harvard Business Review, 86*(6), 84–92.",
        "Drucker, P. F. (1954). *The practice of management*. Harper & Row.",
        "Ohno, T. (1988). *Toyota production system: Beyond large-scale production*. "
        "Productivity Press.",
        "Pande, P. S., Neuman, R. P., & Cavanagh, R. R. (2000). *The Six Sigma way: How GE, "
        "Motorola, and other top companies are honing their performance*. McGraw-Hill.",
        "Project Management Institute. (2021). *A guide to the project management body of "
        "knowledge (PMBOK guide)* (7a ed.). Project Management Institute.",
        "Ries, E. (2011). *The lean startup: How today's entrepreneurs use continuous "
        "innovation to create radically successful businesses*. Crown Business.",
        "Schwaber, K., & Sutherland, J. (2020). *The Scrum Guide: The definitive guide to "
        "Scrum — The rules of the game*. Scrum.org.",
        "Simon, H. A. (1969). *The sciences of the artificial*. MIT Press.",
    ])

    h2(doc, "25.3 Inteligencia artificial y conjuntos de datos")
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

    h2(doc, "25.4 Estado del arte (plataformas de referencia)")
    _refs(doc, [
        "Idoven. (2026). *Willem: Plataforma de inteligencia artificial para cardiología*. "
        "Recuperado del sitio oficial de Idoven.",
        "Powerful Medical. (2026). *PMcardio: AI that reads ECGs in seconds*. Recuperado del "
        "sitio oficial de Powerful Medical.",
    ])

    h2(doc, "25.5 Estándares tecnológicos y médicos")
    _refs(doc, [
        "Health Level Seven International. (s.f.). *HL7 Version 3 standard*.",
        "International Organization for Standardization. (2022). *ISO/IEC 27001:2022 — "
        "Information security, cybersecurity and privacy protection — Information security "
        "management systems — Requirements*.",
        "Microsoft. (s.f.). *Azure Well-Architected Framework*. Documentación oficial de "
        "Microsoft.",
        "National Electrical Manufacturers Association. (s.f.). *Digital Imaging and "
        "Communications in Medicine (DICOM)*.",
        "Organización Mundial de la Salud. (2019). *Clasificación Estadística Internacional de "
        "Enfermedades y Problemas Relacionados con la Salud (CIE-10)*.",
        "Regenstrief Institute. (s.f.). *Logical Observation Identifiers Names and Codes "
        "(LOINC)*.",
    ])

    h2(doc, "25.6 Herramientas de desarrollo")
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

    h2(doc, "25.7 Fuentes del análisis de costos")
    _refs(doc, [
        "Doctoralia. (s.f.). *¿Cuánto cuesta hacer un electrocardiograma?* [Preguntas y "
        "respuestas de médicos]. https://www.doctoralia.com.mx/preguntas-respuestas/"
        "cuanto-cuesta-hacer-un-electrocardiograma",
        "Dónde Estudiar. (2026). *¿Cuánto gana un cardiólogo en México 2026?* "
        "https://dondeestudiar.com.mx/cuanto-gana-un-cardiologo-en-mexico-2026/",
        "Microsoft. (2026). *Azure Retail Prices API* [Precios de Container Apps, Azure "
        "Database for PostgreSQL y Container Registry, región México Central; consultado el "
        "21 de septiembre de 2026]. https://prices.azure.com/api/retail/prices",
        "Saludiario. (2025). *Este es el monto de la beca que reciben los médicos residentes "
        "en México en 2025*. https://www.saludiario.com/este-es-el-monto-de-la-beca-que-"
        "reciben-los-medicos-residentes-en-mexico-en-2025/",
    ])


def _refs(doc, items):
    from docx.shared import Cm
    for it in items:
        p = para(doc, it)
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-1.0)
