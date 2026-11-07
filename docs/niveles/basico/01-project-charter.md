# El Project Charter de CardioDetect, explicado para cualquier persona

> **Nivel 1 de 3: básico.** Para quien no estudió ingeniería ni administración de proyectos. Explica qué
> es el Project Charter, qué dice cada parte y qué se hizo para cada una, con ejemplos de la vida diaria.
> El mismo tema en los otros niveles: **nivel 2, ingeniería**, el documento formal
> `docs/proyecto-doc/Project Charter CardioDetect.docx` (versión 2.10, 116 páginas); **nivel 3,
> posgrado**, `docs/niveles/posgrado/01-project-charter.md`. Estado al 6 de noviembre de 2026: la
> versión vigente es la 2.10 del 25 de octubre.

## En una frase

El Project Charter es el acta de nacimiento y el contrato del proyecto: dice qué problema se resuelve,
qué se va a construir y qué no, quién hace qué, cuánto cuesta, qué puede salir mal y cómo se sabe si se
logró; el de CardioDetect, además, registra lo que dijeron los médicos y cómo eso cambió el proyecto.

## Qué es un Project Charter

Cuando una familia construye una casa, antes de poner un ladrillo firma un contrato con el arquitecto:
qué casa se va a hacer, cuántos cuartos, cuánto cuesta, en qué fecha se entrega y quién responde por
qué. El Project Charter (acta de constitución del proyecto) es ese contrato para un proyecto de
software. Lo propone la guía del PMI, la asociación internacional de administración de proyectos, y el
CETI lo pide como entregable.

El de CardioDetect empezó en una versión 1.0 corta y creció hasta la 2.10, de 116 páginas, porque se fue
actualizando con lo que el equipo aprendió. Se genera con un programa propio a partir del contenido, para
que las tablas se numeren solas y las cifras vengan siempre de la misma fuente.

## Las partes, agrupadas por la pregunta que responden

| Pregunta | Secciones |
|---|---|
| ¿Qué problema hay y quién más lo ha atacado? | 3 Introducción, 4 Estado del arte, 5 Problemática |
| ¿Qué se propone? | 6 Descripción general, 7 Necesidad de negocio, 8 Impacto social, 9 Alineación estratégica |
| ¿Hasta dónde llega y dónde no? | 10 Alcance, 11 Límites y restricciones |
| ¿Qué se quiere lograr y cómo se sabe? | 12 Objetivos, pregunta, hipótesis y tipo de estudio |
| ¿Qué debe hacer el sistema? | 13 Requerimientos funcionales y no funcionales |
| ¿Cómo se trabaja? | 14 Metodología administrativa, 15 Enfoque técnico y normas |
| ¿Qué se entrega? | 16 Entregables |
| ¿Dónde estamos? | 17 Estado actual y cambios |
| ¿Qué puede salir mal? | 18 Supuestos, limitaciones y riesgos |
| ¿Quién hace qué? | 19 Organización, comunicación y control de cambios |
| ¿Qué dijeron los médicos y la gente? | 20 Encuestas, 21 y 22 Entrevistas, 23 Encuesta C |
| ¿Cuánto cuesta? | 24 Costo por estudio, 26 Gastos del proyecto |
| ¿Quién participa, cuándo y con qué presupuesto? | 25 Interesados, responsabilidades, cronograma y presupuesto |
| ¿Cómo se autoriza y se cierra? | 27 Autorización, hitos, criterios de éxito y cierre |
| ¿Qué se hizo con la matriz diagnóstica? | 28 Las acciones de la matriz y su estado |
| ¿De dónde salen los datos? | 29 Referencias |

## 1. El problema (secciones 3 a 5)

Las enfermedades del corazón son la primera causa de muerte en México (189 210 defunciones en 2023,
según el INEGI). El electrocardiograma es el estudio que las detecta primero, pero leerlo bien es
difícil y muchos aparatos sólo imprimen la hoja. El Charter divide el problema en tres partes:

1. **Diagnóstica:** la lectura depende de la experiencia del médico y hay pocos especialistas.
2. **De seguimiento:** el paciente sale con papeles que pierde u olvida.
3. **Tecnológica:** las herramientas automáticas necesitan la señal digital, que muchas clínicas no
   tienen.

El **estado del arte** revisa quién más hace algo parecido. Se compararon dos plataformas comerciales:
PMcardio, que lee fotos de ECG en el celular para triaje, e Idoven, que analiza señales en la nube. La
comparación sirvió para ubicar a CardioDetect: lee fotos como la primera, pero integra expediente,
recetas y validación médica obligatoria.

## 2. La propuesta y su justificación (secciones 6 a 9)

La **descripción general** presenta los cuatro componentes: la app del paciente, la web del médico con
recetas, el módulo de inteligencia artificial y el servidor en la nube con su seguridad.

La **necesidad de negocio** responde «¿por qué alguien lo usaría o pagaría?». En la versión 2.9 se
acotó honestamente: el sistema sirve para cuatro clases de diagnóstico y para alteraciones de la
frecuencia y del QRS que se detectan por medición. Además se definieron cinco **indicadores de
impacto**, que son las preguntas con las que se mediría si el sistema sirve en la práctica:

| Indicador | La pregunta | La meta |
|---|---|---|
| I-1 | ¿El médico lee más rápido con el prediagnóstico? | Menos tiempo con la ayuda que sin ella |
| I-2 | ¿Qué tanto coincide el médico con la IA? | Que autorice sin corregir 85 de cada 100 |
| I-3 | ¿La cola pone arriba los infartos? | 95 de cada 100 infartos confirmados marcados como riesgo alto |
| I-4 | ¿Los casos graves se revisan antes? | Menos horas hasta la validación en riesgo alto que en bajo |
| I-5 | ¿Cuánto cuesta cada estudio? | Menos de 3 pesos con 1 000 estudios al mes |

La **alineación estratégica** conecta el proyecto con metas más grandes: los Objetivos de Desarrollo
Sostenible de la ONU (salud y bienestar, y también industria e innovación) y el Programa Sectorial de
Salud 2025-2030 del gobierno de México, con las líneas de acción concretas que apoya. Es como explicar en
una solicitud de beca cómo el proyecto ayuda a los objetivos de quien da la beca.

## 3. El alcance y los límites (secciones 10 y 11)

El **alcance** es el plano del terreno: lo que sí se construye. Los **límites** son la barda: lo que
queda fuera a propósito. Decir qué no se hace es tan importante como decir qué sí, porque evita
promesas que nadie pidió y discusiones al final.

Fuera del alcance quedaron, entre otras cosas: que el sistema diagnostique sin médico, que sea un
dispositivo médico certificado, la interoperabilidad con otros sistemas de hospitales y la firma
electrónica avanzada de recetas. Este último punto es una limitación declarada: la norma mexicana de
expedientes electrónicos (NOM-024-SSA3-2012) pide firma avanzada y el sistema tiene una firma simple con
contraseña.

## 4. Objetivos, pregunta e hipótesis (sección 12)

El **objetivo general** es desarrollar e implantar en la nube un sistema que lea la foto de un
electrocardiograma, mida sus intervalos, proponga una de cuatro clases y someta esa propuesta al
médico. Se desglosa en siete **objetivos específicos**, uno por componente, cada uno con una forma de
comprobarse.

En la versión 2.9 se agregó la **pregunta de investigación** y cuatro **hipótesis** (H1 a H4), las mismas
del reporte de titulación. Una hipótesis es una afirmación que se puede comprobar o refutar con un
número: por ejemplo, «la señal reconstruida de una foto basta para clasificar con una exactitud de al
menos 0.85». También se declaró el **tipo de estudio**: investigación aplicada, experimental en la parte
técnica (se cambiaba la versión del sistema y se medía el efecto) y descriptiva en la parte de campo
(encuestas y entrevistas que describen una situación sin intervenir). Una **matriz de congruencia**
conecta cada objetivo con su hipótesis, su indicador, su instrumento y su resultado, como un índice que
amarra todo.

## 5. Requerimientos (sección 13)

Los requerimientos son la lista de lo que el sistema debe hacer. Hay dos tipos:

| Tipo | Qué son | Ejemplo |
|---|---|---|
| Funcionales (RF) | Lo que el sistema hace | «El paciente sube la foto de su ECG desde la app» |
| No funcionales (RNF) | Cómo debe hacerlo | «Responder en menos de 5 segundos sin tarjeta gráfica» |

En la versión 2.10 cada requerimiento quedó con un **criterio de aceptación**: la condición exacta para
decir «esto ya está» y la prueba que lo comprueba. Es como la lista de revisión de una casa nueva antes
de recibirla: «la llave del agua abre y no gotea».

## 6. Cómo se trabajó (secciones 14 y 15)

La **metodología administrativa** explica cómo se organizó el trabajo. En la versión 2.7 se redujo a lo
que de verdad se aplicó:

| Enfoque | Qué es | Cómo se usó |
|---|---|---|
| Scrum | Trabajo en «sprints» cortos, con una entrega revisable al final de cada uno | Sprints planeados de dos semanas |
| OKR | Objetivos con resultados clave medibles | Por ejemplo, exactitud de al menos 0.85: se cumplió (0.903); sensibilidad de infarto de al menos 0.95: no se cumplió (0.60) |
| DMAIC | Método de mejora de calidad de las fábricas: definir, medir, analizar, mejorar y controlar | Se aplicó a dos problemas del modelo: el desfase entre entrenamiento y servicio del 17 de septiembre y los archivos repetidos del 27 |

Que el Charter diga «no cumplido» junto a una meta es una decisión de honestidad: el documento reporta
lo que pasó, no lo que se quería que pasara.

El **enfoque técnico** resume las buenas prácticas (pruebas automáticas, contratos antes de programar,
revisión de cada cambio) y, desde la versión 2.8, las **normas ISO** de referencia: la 9001 de calidad,
la 25010 de calidad de software, la 29119 de pruebas, la 27001 de seguridad de la información y la 14971
de gestión de riesgos en dispositivos médicos, ésta sólo en parte. El documento aclara que el proyecto no
está certificado en ninguna.

## 7. Estado, supuestos y riesgos (secciones 17 y 18)

La sección 17 lleva el **estado actual**: qué cambió respecto a la versión inicial (por ejemplo, Node.js
en lugar de Laravel y React Native en lugar de Kotlin), qué tanto avanzó cada componente y los resultados
del modelo con las cifras sin fuga.

La sección 18 es el **plan de contingencia**. Un riesgo es algo que podría pasar y dañaría el proyecto;
para cada uno se anota qué tan probable es, qué tan grave sería y qué se hace para evitarlo o
enfrentarlo, como el seguro de un coche. Algunos de la tabla:

| Riesgo | Qué podría pasar | Qué se hizo |
|---|---|---|
| R-03 | Que se acabe el crédito de Azure antes de la presentación | Se midió el gasto real: alcanza hasta finales de noviembre |
| R-05 | Que el modelo no funcione igual con fotos reales | Se probó con 20 fotos reales; falta validación con diagnóstico confirmado |
| R-09 | Que los médicos no confíen en la IA | Se confirmó en la encuesta: 19.2 % no confiaría; por eso la validación médica es obligatoria |
| R-14 | Que el trabajo se concentre en una persona | Se registró en la versión 2.10 |
| R-15 | Citar normas que ya no están vigentes | Se revisó cada norma contra su fuente oficial |

## 8. Quién hace qué (secciones 19 y 25)

La **organización** define roles: Diego Elizalde como Project Manager y responsable de la IA, Diego Baca
del backend, la base de datos y la nube, y Roman Cruz de la web y la app. La sección 25 agrega una
**matriz RACI**, una tabla que dice para cada entregable quién lo hace (R), quién responde por él (A), a
quién se le consulta (C) y a quién se le informa (I). Es como el reparto de tareas para organizar una
boda: quién cotiza, quién decide, a quién se le pregunta y a quién sólo se le avisa.

La misma sección tiene el **registro de interesados** (13 personas o grupos a los que el proyecto afecta
o que lo afectan), el **cronograma** semanal hasta la presentación del 18 de noviembre y el
**presupuesto**. El esfuerzo del equipo se estimó con un supuesto declarado de 15 horas por semana por
integrante (1 620 horas en total) y una tarifa de mercado, lo que da un costo de oportunidad de unos 225
mil pesos: lo que valdría ese trabajo si se pagara.

El **control de cambios** explica cómo se cambia el plan: cualquier integrante o asesor propone una
**solicitud de cambio** (SC), se analiza su impacto y alguien con autoridad la aprueba. Es como cambiar
los planos de una casa en obra: se hace por escrito y con firma, no de palabra.

## 9. Lo que dijeron los médicos y la gente (secciones 20 a 23)

Ésta es la parte que más cambió el proyecto. El equipo salió a preguntar.

| Instrumento | A quién | Cuántos |
|---|---|---|
| Encuesta A | Médicos | 26 |
| Encuesta B | Población general | 30 |
| Encuesta C | Médicos, exploratoria | 6 |
| Entrevista 1 | Médico en formación en cardiología | 1, cuestionario de 36 preguntas |
| Entrevista 2 | Médica con trayectoria en hospitales públicos y privados | 1, conversación abierta |

Algunos hallazgos y lo que provocaron:

- **El 92.3 % de los médicos necesita consultar casos con colegas.** Se agregó compartir y transferir
  pacientes entre médicos.
- **El 65.4 % prefiere ver la probabilidad en porcentaje.** El sistema muestra los cuatro porcentajes.
- **El 65.4 % pide exportar a PDF.** Quedó registrado como solicitud de cambio.
- **El médico en formación dijo que cuatro clases no bastan** para que la herramienta sea útil; pidió
  arritmias y alteraciones de la conducción. Es el hallazgo más fuerte en contra del proyecto y quedó
  como la solicitud de cambio más importante (SC-07).
- **El médico en formación la usaría después de su propia lectura**, para verificar; la **médica con
  trayectoria la usaría antes**, para decidir a quién atender primero en urgencias. Son dos usos
  distintos y el Charter deja ese desacuerdo abierto, sin forzar una lectura.

Las encuestas y las entrevistas generaron 20 solicitudes de cambio (SC-01 a SC-20); después se
registraron otras ocho de forma retroactiva, por cambios hechos sin solicitud previa. El Charter también reconoce los defectos de sus
propios instrumentos: una pregunta de la encuesta B salió con una opción sin etiqueta y esas respuestas
no se interpretaron, y las encuestas no son representativas de toda la población; sirven para decidir,
no para estimar porcentajes nacionales.

## 10. Lo que cuesta (secciones 24 y 26)

El equipo midió el gasto real de Azure en el portal, medidor por medidor: 26.60 dólares del 12 de
septiembre al 4 de octubre, unos 41 dólares al mes de forma estable. Con eso calculó el **costo por
estudio**: para un médico solo, con 25 a 30 electrocardiogramas por semana, sale caro (de 8 a 26 pesos
por estudio); para un hospital con mil estudios al mes sale de 1 a 3 pesos, menos del 1 % de lo que se
cobra por un electrocardiograma. La conclusión fue que el sistema tendría sentido vendido por hospital y
por volumen, no por médico.

## 11. Autorización, hitos y cierre (sección 27)

La versión 2.9 agregó cómo se autoriza y se cierra el proyecto: los **hitos** (puntos de control con
fecha y evidencia), los **criterios de éxito**, el plan de contingencia y una **hoja de aprobación** para
firmas. Un hito se da por alcanzado cuando existe su evidencia, no cuando llega la fecha. Al 25 de
octubre, la hoja de aprobación existía sin firmas, la validación con el aplicativo estaba en curso y la
presentación del 18 de noviembre seguía pendiente.

## 12. Las acciones de la matriz diagnóstica (sección 28)

Una maestra evaluó el proyecto con una matriz diagnóstica de 16 elementos y pidió entregar el Charter
con todas las acciones de esa matriz atendidas. En la versión 2.10 (25 de octubre), las 16 acciones se
partieron en 46 más pequeñas, cada una con dónde se atiende y su estado:

| Estado | Acciones |
|---|---|
| Cumplidas | 30 |
| Parciales | 7 |
| En curso | 4 |
| Pendientes | 3 |
| Diferidas | 2 |

Las pendientes y parciales dependen de dos cosas: que los asesores decidan las solicitudes de cambio y
que termine la validación con el aplicativo.

## La historia de las versiones

| Versión | Fecha | Qué se hizo |
|---|---|---|
| 1.0 | Inicio del proyecto | Acta original, exportada de Google Docs |
| 2.1 a 2.4 | Septiembre | Reescritura completa; encuestas, entrevista y norma NOM-024-SSA3-2012 actualizada |
| 2.5 | 21 de septiembre | Segunda entrevista, encuesta C y costo por estudio |
| 2.6 | 29 de septiembre | Interesados, RACI, cronograma y presupuesto |
| 2.7 | 5 de octubre | Metodología reducida a lo aplicado, cifras sin fuga y gasto real de Azure |
| 2.8 | 5 de octubre | Gastos del proyecto y normas ISO |
| 2.9 | 20 de octubre | Indicadores, alineación con el Programa Sectorial, hipótesis, autorización y cierre |
| 2.10 | 25 de octubre | Las 46 acciones de la matriz diagnóstica y criterios de aceptación |

## Preguntas frecuentes

**¿Por qué es tan largo?** Porque además de planear, registra la evidencia: encuestas, entrevistas,
costos medidos y decisiones. Un Charter típico es más corto; éste también funciona como bitácora del
proyecto.

**¿Está firmado?** Al 25 de octubre la hoja de aprobación estaba lista, sin firmas.

**¿Dice algo que no salió bien?** Sí, a propósito: metas no cumplidas, defectos de las encuestas,
desacuerdos entre médicos y riesgos como la concentración del trabajo.

## Para seguir

- **Nivel 2, ingeniería:** el documento formal, `docs/proyecto-doc/Project Charter CardioDetect.docx`
  (versión 2.10), y su PDF en `docs/pdf-gemini/01-Project-Charter.pdf`.
- **Nivel 3, posgrado:** `docs/niveles/posgrado/01-project-charter.md`, con el análisis de la gestión,
  los riesgos y la validez de la evidencia de campo.
