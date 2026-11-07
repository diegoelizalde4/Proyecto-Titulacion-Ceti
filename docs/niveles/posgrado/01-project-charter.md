# El Project Charter de CardioDetect: análisis de posgrado

> **Nivel 3 de 3: posgrado.** Para lectores con formación de posgrado en dirección de proyectos,
> ingeniería de software o metodología. Da por leído el **nivel 2**, el Charter formal (versión 2.10, 116
> páginas, 25 de octubre), y lo analiza como artefacto de gobierno: línea base, control de cambios,
> gestión de riesgos, interesados, estimación y calidad de la evidencia de campo. El **nivel 1** está en
> `docs/niveles/basico/01-project-charter.md`. Estado al 6 de noviembre de 2026.

## 1. Un charter que funciona como registro vivo

En la guía del PMI, el acta de constitución autoriza el proyecto y fija su línea base de alto nivel; los
detalles viven en el plan de dirección y en los registros. El Charter de CardioDetect fusionó las tres
cosas: autorización, plan y registro de evidencia (encuestas, entrevistas, costos medidos, decisiones,
estado de las acciones de la matriz). Pasó de 1.0 a 2.10 en dos meses y a 116 páginas.

La fusión tiene una ventaja y un costo. La ventaja es la trazabilidad: cada decisión tiene su evidencia
en el mismo documento. El costo es que **no existe una línea base estable**: un acta que cambia en cada
versión deja de cumplir su función de referencia contra la cual medir desviaciones. La práctica estándar
es congelar una versión como línea base (con firmas) y registrar los cambios posteriores contra ella. La
hoja de aprobación existe desde la 2.9, sin firmas al 25 de octubre; hasta que se firme, el proyecto no
tiene una línea base formal.

## 2. Control de cambios: el proceso existe, la decisión no

El Charter define un proceso de control de cambios con solicitudes (SC), análisis de impacto y una
autoridad que aprueba según la magnitud. El registro muestra 20 solicitudes del trabajo de campo y 8
retroactivas. Al 25 de octubre, las que tocaban al Project Manager o a un componente tenían decisión, y
seguían abiertas 8 de los asesores, 8 retroactivas y 2 del equipo; la sesión con los asesores de octubre
se hizo sin decisiones.

Desde la teoría de gobierno de proyectos, esto es una **falla de la autoridad de decisión**, no del
proceso: el mecanismo está bien diseñado, pero el órgano que debe resolver los cambios mayores no los
resolvió. La consecuencia práctica es que el alcance real del proyecto lo fijaron los hechos (lo que se
construyó) y no la autoridad. La solicitud más pesada, ampliar las clases diagnósticas (SC-07), es
también la que más cambiaría el valor clínico del producto y la que sigue sin decisión.

Las ocho solicitudes retroactivas son un hallazgo honesto: cambios hechos sin solicitud previa,
registrados después. Es preferible a ocultarlos, y su número es un indicador de cuánto se desvió la
práctica del proceso declarado.

## 3. Riesgos: cualitativos y con una lección de medición

La matriz de riesgos es cualitativa (probabilidad e impacto en escala ordinal), adecuada para un
proyecto de este tamaño. Dos riesgos muestran cómo la medición cambia la gestión:

- **R-03, el crédito de Azure.** Con el costo estimado de lista (56 a 150 USD al mes) el crédito se
  agotaba antes de la presentación y el riesgo subió a alto. Al medir el gasto real por medidor (unos 41
  USD al mes) el agotamiento se movió a finales de noviembre y el riesgo bajó a medio. La lección es la de
  la gestión cuantitativa del riesgo: una estimación de lista sobreestimó el costo por un factor de 1.4 a
  3.7, y sólo la medición resolvió la incertidumbre.
- **R-14, la concentración del trabajo en una persona.** Registrado en la 2.10. El historial (71 commits
  de una sola cuenta en 17 días, según el registro de la versión) lo respalda. Es un riesgo de
  continuidad y de verificación independiente, y su tratamiento honesto en el documento es una fortaleza.

Un riesgo que la matriz trata de forma indirecta es el **sesgo de automatización** del médico: R-09
registra la desconfianza (19.2 % no confiaría), pero el riesgo opuesto, confiar de más, es el que más
daño puede hacer en un sistema humano en el ciclo y no tiene una entrada propia.

## 4. Interesados y responsabilidades

El registro de 13 interesados con poder e interés usa la cuadrícula clásica. El modelo de prominencia de
Mitchell, Agle y Wood (1997), que agrega legitimidad y urgencia al poder, ayuda a explicar una ausencia: el
interesado con más poder sobre la adopción (quien decide la compra en un hospital) no fue consultado, y el
Charter lo reconoce (SC-13 y el modelo económico sin contrastar). La matriz RACI cumple la regla de un solo
responsable que aprueba por fila, verificada con una aserción en el generador.

## 5. Estimación: un supuesto declarado en lugar de un dato

El esfuerzo (1 620 horas-persona) se calculó con un supuesto declarado de 15 horas por semana por
integrante, y el costo de oportunidad (unos 225 mil pesos) con una tarifa de mercado. La versión 2.10
reconoce que el esfuerzo real no se puede reconstruir: la bitácora de horas nunca se llevó. Desde la
medición, es la diferencia entre una estimación paramétrica con un supuesto y una medición: el número es
útil para dimensionar, no para afirmar cuánto costó. Declararlo así es correcto; reportarlo como esfuerzo
real no lo sería.

## 6. Metodología administrativa: aplicada contra declarada

La versión 2.7 redujo la sección de metodología a lo que se aplicó de verdad, con evidencia, y quitó
enfoques mencionados sin aplicar. Es una corrección metodológica valiosa: muchos documentos académicos
enumeran marcos que no usan. Lo que queda:

| Enfoque | Evidencia de aplicación | Observación |
|---|---|---|
| Scrum | Sprints planeados de dos semanas | Sin artefactos completos (registro de producto, retrospectivas) en el repositorio |
| OKR | Metas con resultado reportado, incluido «no cumplido» | Uso correcto: el resultado clave falló y se reportó |
| DMAIC | Dos ciclos documentados (desfase y duplicados) | Aplicación interesante de un método de manufactura a defectos de un sistema de aprendizaje automático |

## 7. La evidencia de campo como investigación

Las secciones 20 a 23 son, en rigor, un componente de investigación dentro del Charter. Su calidad se
juzga con criterios de investigación, no de gestión:

| Criterio | Encuestas | Entrevistas |
|---|---|---|
| Muestreo | No probabilístico, por conveniencia | Informantes clave, dos |
| Validez del instrumento | No reportada (ni juicio de expertos ni consistencia interna) | Cuestionario de 36 reactivos en 7 bloques para la primera; abierta la segunda |
| Defectos reconocidos | Reactivo con opción sin etiqueta, no interpretado | Alcance de la evidencia por bloque, según lo que el informante puede sostener |
| Uso de los resultados | Priorizar cambios | Identificar tensiones y solicitudes de cambio |

La regla de peso por bloque de la primera entrevista (se da más peso a lo que el informante sostiene por
su formación) es una forma explícita de evaluar la credibilidad de cada afirmación, cercana a los
criterios de confiabilidad de la investigación cualitativa (Lincoln y Guba, 1985). Que el Charter
registre las tensiones sin resolverlas artificialmente es metodológicamente correcto.

## 8. Alineación estratégica e indicadores

Los indicadores de impacto I-1 a I-5 son la mejor parte de la versión 2.9 desde el punto de vista de la
evaluación: cada uno tiene definición operacional, meta, instrumento y momento de medición. Su debilidad
es que, al 25 de octubre, ninguno estaba medido salvo el costo (I-5). Un indicador sin medir es una
promesa de evaluación; el Charter lo declara así.

La alineación con los Objetivos de Desarrollo Sostenible y con el Programa Sectorial de Salud 2025-2030
cita metas y líneas de acción concretas, verificadas contra sus fuentes oficiales. Es una alineación
declarativa: muestra coherencia de propósito, no contribución medida.

## 9. Agenda para cerrar el proyecto

| Pendiente | Por qué importa |
|---|---|
| Firmar la hoja de aprobación | Fija la línea base contra la que se mide el cierre |
| Decidir las solicitudes abiertas, empezando por SC-07 | Define el alcance que el proyecto entrega y el que deja como trabajo futuro |
| Medir I-1 a I-4 o declarar por qué no | Convierte los indicadores en evidencia |
| Registrar el esfuerzo real desde ahora | Permite calibrar estimaciones futuras |
| Validar los instrumentos si se repiten | Hace interpretable la evidencia de campo |

## 10. Preguntas de un comité de posgrado

**¿Por qué tantas versiones del acta?** Porque se usó como registro vivo. El costo es la falta de línea
base, que se resuelve firmando una versión y registrando los cambios contra ella.

**¿El proyecto cumplió su alcance?** El alcance construido cumple los objetivos técnicos salvo la
sensibilidad de infarto y el QT; el alcance decidido por la autoridad está incompleto porque las
solicitudes mayores siguen abiertas.

**¿La evidencia de campo justifica el proyecto?** Justifica la dirección (interconsulta, probabilidades,
seguimiento del paciente) y señala su principal debilidad (cuatro clases). No justifica una estimación de
demanda.

## Lecturas de referencia

Citadas de memoria; conviene verificarlas antes de usarlas en un documento formal.

- Doerr, J. (2018). *Measure what matters*. Portfolio.
- Escobar-Pérez, J., y Cuervo-Martínez, Á. (2008). Validez de contenido y juicio de expertos: Una
  aproximación a su utilización. *Avances en Medición*.
- Lincoln, Y. S., y Guba, E. G. (1985). *Naturalistic inquiry*. SAGE.
- Mitchell, R. K., Agle, B. R., y Wood, D. J. (1997). Toward a theory of stakeholder identification and
  salience. *Academy of Management Review*.
- Project Management Institute. (2021). *A guide to the project management body of knowledge (PMBOK
  guide)* (7.ª ed.).
- Schwaber, K., y Sutherland, J. (2020). *The Scrum guide*.
