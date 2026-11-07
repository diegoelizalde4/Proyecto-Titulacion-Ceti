# El documento de Necesidades de CardioDetect: análisis de posgrado

> **Nivel 3 de 3: posgrado.** Para lectores con formación de posgrado en ingeniería de requisitos,
> dirección de proyectos o metodología. Da por leído el **nivel 2**, el documento formal (90
> necesidades, regenerado el 5 de octubre), y lo analiza como modelo de dependencias, como esquema de
> priorización y como diagnóstico del diseño de investigación. El **nivel 1** está en
> `docs/niveles/basico/05-necesidades.md`. Estado al 6 de noviembre de 2026.

## 1. Qué clase de artefacto es

El documento no es una especificación de requisitos (eso es la sección 13 del Charter) ni un plan (eso es
el cronograma). Es un **análisis de brechas** entre el estado del proyecto y un estado objetivo
(completo, probado con usuarios y sostenible), expresado como necesidades con justificación, origen y
prioridad. En la terminología de la ingeniería de requisitos (ISO/IEC/IEEE 29148), se parece a las
necesidades de los interesados antes de su transformación en requisitos, con la diferencia de que
incluye necesidades del propio proceso de investigación.

Dos propiedades de calidad lo distinguen de una lista de pendientes:

1. **Trazabilidad hacia el origen.** Cada necesidad apunta a una fuente real: un pendiente de una
   auditoría, una solicitud de cambio o una decisión. Es la trazabilidad pre-requisito que Gotel y
   Finkelstein (1994) identificaron como la más descuidada y la más útil para entender por qué existe un
   requisito.
2. **Autoverificación de conteos.** Un script recuenta las necesidades del documento generado por
   categoría y prioridad y detecta la desincronización con los totales escritos. Es una salvaguarda
   pequeña contra un error común en documentos largos.

## 2. Priorización

Las tres prioridades (bloqueante, importante, posterior) son una escala ordinal de urgencia, cercana a
MoSCoW sin la categoría de exclusión. No se ponderan valor y costo por separado, lo que impide ordenar
dentro de una misma prioridad por retorno. Un esquema de valor sobre costo, o un análisis de Kano para
las funcionales (qué necesidades son básicas, de desempeño o de entusiasmo para el médico), daría un
orden más fino donde hace falta.

El reparto (24 bloqueantes, 53 importantes y 13 posteriores sobre 90) es sano para el momento en que se
escribió: casi un tercio bloqueaba, lo que coincide con un proyecto a mitad del camino.

## 3. Las cadenas como camino crítico

La figura de las dos cadenas es un grafo de dependencias entre necesidades bloqueantes que converge en la
ventana de pruebas. Leído con el método del camino crítico, cada cadena es una secuencia de actividades
sin holgura entre sí, y el inicio de la ventana depende de la más larga. El documento observa algo que la
teoría predice: la cadena metodológica era más corta y más barata, y sin embargo estaba sin empezar, así
que era la que determinaba la fecha. En términos de dirección de proyectos, el recurso escaso no era el
tiempo de cómputo sino la decisión con el asesor metodológico.

La necesidad sin dependencias (la interfaz de recetas y firma) está bien tratada: no aparece en las
cadenas, pero condiciona el alcance de la prueba, y por eso se recomienda atacarla primero. Es la
heurística de iniciar temprano lo que no tiene predecesores y sí tiene sucesores importantes.

## 4. El 40 % metodológico como diagnóstico

La conclusión más fuerte del documento es una lectura del propio reparto: las necesidades metodológicas
son el 40 % del total y 10 de las 24 bloqueantes, porque el proyecto se construyó como desarrollo de
software y el aparato de investigación se armó después, sobre la evidencia que ya existía. Es un
diagnóstico de **secuencia invertida**: en investigación aplicada, la pregunta, las variables y los
criterios de éxito deberían anteceder a la construcción del artefacto que se evalúa.

La consecuencia metodológica se ve en los otros documentos: las hipótesis se redactaron el 24 de
septiembre, con resultados ya conocidos (nivel 3 del reporte, sección 2.2). El documento de Necesidades
lo anticipó y lo dijo antes que nadie. Su valor como pieza de autoevaluación está en esa franqueza.

## 5. Qué se atendió y qué no

| Cadena | Necesidad | Estado al 6 de noviembre |
|---|---|---|
| Técnica | Despliegue, recursos, almacenamiento y secretos | Atendidas (desde el 12 de septiembre) |
| Técnica | Dirección real en la app y paquete instalable | Atendidas (APK 1.4.0) |
| Sin dependencias | Recetas y firma en la web | Atendida |
| Metodológica | Pregunta e hipótesis | Atendidas (reporte del 24 de septiembre; Charter 2.9) |
| Metodológica | Variables operacionalizadas, matriz de congruencia, criterios de éxito | Atendidas en el Charter 2.9 |
| Convergencia | Protocolo, evaluadores y ECG reales | En curso al 25 de octubre; sin resultados en el repositorio |
| IA | Ampliar clases (N-IA01) | Sin decisión (SC-07) |

La cadena técnica se cerró primero, a pesar de ser la más larga, porque dependía de una sola persona con
capacidad de ejecutarla; la metodológica dependía de decisiones compartidas. Es la ley de los cuellos de
botella aplicada a la toma de decisiones.

## 6. Limitaciones del documento

- **Prioridad sin fecha.** Una necesidad bloqueante sin fecha límite no permite saber cuándo deja de ser
  recuperable.
- **Sin estado.** El documento es una foto: no registra cuándo se atiende cada necesidad. La tabla de la
  sección 5 tuvo que reconstruirse desde otros documentos.
- **Totales escritos a mano.** El verificador detecta la desincronización, pero no la corrige; generar los
  totales desde los datos la eliminaría.

## 7. Preguntas de un comité de posgrado

**¿Qué diferencia hay entre necesidad y requisito?** Una necesidad describe una carencia del proyecto o
de un interesado; un requisito, una propiedad que el sistema debe tener. Varias necesidades de este
documento no producen requisitos de software (las metodológicas, las académicas, las económicas).

**¿Por qué el componente más maduro no tiene bloqueantes?** Porque el módulo de IA ya funcionaba de punta
a punta; sus necesidades eran de mejora (clases, validación externa), no de completitud.

## Lecturas de referencia

Citadas de memoria; conviene verificarlas antes de usarlas en un documento formal.

- Gotel, O., y Finkelstein, A. (1994). An analysis of the requirements traceability problem. *IEEE
  International Conference on Requirements Engineering*.
- ISO/IEC/IEEE 29148:2018. *Systems and software engineering: Life cycle processes: Requirements
  engineering*.
- Kano, N., et al. (1984). Attractive quality and must-be quality. *Journal of the Japanese Society for
  Quality Control*.
