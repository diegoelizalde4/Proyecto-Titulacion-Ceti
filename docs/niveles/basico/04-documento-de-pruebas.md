# El Documento de Pruebas de CardioDetect, explicado para cualquier persona

> **Nivel 1 de 3: básico.** Para quien no estudió ingeniería. Explica qué es probar un sistema, qué
> tipos de prueba tiene CardioDetect, qué encontraron y qué falta, con ejemplos de la vida diaria. El
> mismo tema en los otros niveles: **nivel 2, ingeniería**, el documento formal
> `docs/proyecto-doc/CardioDetect_Pruebas.docx` (versión 1.2 del 5 de octubre); **nivel 3, posgrado**,
> `docs/niveles/posgrado/04-documento-de-pruebas.md`. Estado al 6 de noviembre de 2026.

## En una frase

El Documento de Pruebas reúne la evidencia de que CardioDetect hace lo que promete: qué se probó, con
qué herramienta, qué salió bien, qué defectos aparecieron y qué falta probar, en especial con usuarios
reales.

## Qué es probar un sistema

Probar es comprobar con evidencia, no con buena fe. Antes de vender un coche, la fábrica revisa cada
pieza por separado, después revisa que las piezas encajen, enciende el motor, lo maneja en una pista y
al final deja que un cliente lo maneje. El software se prueba igual, en niveles:

| Nivel | Qué revisa | En el coche |
|---|---|---|
| Unitarias | Cada función por separado | Que cada tornillo y cada pieza cumplan su medida |
| Integración | Que las piezas trabajen juntas | Que el motor encaje con la transmisión |
| Humo | Que el sistema arranque y responda lo básico | Darle marcha y ver que encienda sin echar humo |
| Sistema | El sistema completo, como lo usaría alguien | Manejarlo en la pista |
| Aceptación | Que el usuario real lo acepte | Que el cliente lo maneje y diga «sí, esto quería» |

Las pruebas **automatizadas** son programas que prueban el programa: se escriben una vez y se corren
miles de veces, cada vez que alguien cambia algo.

## Cómo se aplicó: escribir la prueba primero

Parte del código se escribió con **TDD** (desarrollo guiado por pruebas): primero se escribe la prueba
de lo que el código debe hacer, se ve fallar, después se escribe el código hasta que pasa. Es como
escribir el examen antes de estudiar: obliga a tener claro qué se espera antes de empezar.

## Lo que se probó

### Las piezas (unitarias)

Cada componente tiene sus pruebas:

- **IA:** que el lector rechace una cara, un paisaje o una hoja en blanco; que lea los formatos de hoja;
  que reconozca el pulso de calibración en tres escalas; que el código del segundo factor coincida con
  los ejemplos oficiales del estándar.
- **Servidor:** que la contraseña sola no abra sesión; que un médico no vea pacientes ajenos; que un
  código ya usado se rechace; que las recetas, las citas y los mensajes funcionen.
- **Web y app:** que cada pantalla muestre lo correcto y que los botones hagan lo que dicen.

### Las uniones (integración)

- **El servidor contra una base de datos real** y contra un emulador del almacén de fotos de Azure. Las
  mismas pruebas corren contra la versión en memoria y contra la real; si una pasa y la otra no, hay un
  problema.
- **El servidor contra su contrato:** una prueba compara lo que responde el servidor con lo que dice el
  documento OpenAPI. Si alguien cambia uno sin el otro, la prueba falla.
- **Escenarios en lenguaje natural (BDD):** se escriben como «Dado un estudio prediagnosticado, cuando el
  médico lo autoriza, entonces el paciente ve el diagnóstico», y la computadora los ejecuta. Así un
  médico podría leer la prueba y entenderla.

### El sistema completo

- **Un robot en el navegador** (Playwright) entra a la web como lo haría un médico: inicia sesión con el
  segundo factor, abre un expediente y autoriza un prediagnóstico.
- **El desempeño del modelo:** con validación cruzada contando cada electrocardiograma una sola vez,
  exactitud de 0.903.
- **La robustez:** se degradaron fotos a propósito (más oscuras, borrosas, giradas, con ruido) para ver
  cuánto aguanta el lector. En una prueba de junio aguantó 31 de 32 condiciones; falló con un giro de 12
  grados.
- **El rendimiento:** cuánto tarda en responder.
- **En el teléfono real:** la app instalada en un celular, subiendo un electrocardiograma.

### Humo

Después de cada despliegue, un script hace preguntas sencillas al sistema en la nube: ¿responde?,
¿rechaza a quien no tiene sesión?, ¿la contraseña sola no basta? Es la prueba de encender el coche.

## Lo que encontraron las pruebas

Lo más valioso de un documento de pruebas es lo que salió mal, porque eso no se habría sabido de otra
forma.

**Cinco defectos en un día.** El 17 de septiembre, al implementar las pruebas propuestas, aparecieron
cinco defectos que ninguna prueba anterior veía. El más grave no estaba en el sistema sino en la línea de
revisión automática: su archivo de configuración nunca había sido válido, así que esa revisión jamás se
había ejecutado. La primera versión del documento decía lo contrario, y la versión 1.1 lo corrigió.

**La sensibilidad de infarto.** El caso de prueba CP-28 pedía reconocer al menos 95 de cada 100 infartos
agudos. Con los datos repetidos parecía cumplirse; sin ellos, el modelo reconoce 60 de cada 100. En la
versión 1.2 (5 de octubre) el caso pasó a **fallido**. Que un documento de pruebas marque un caso como
fallido es buena señal: quiere decir que las pruebas miden de verdad.

**Una prueba que fallaba por la prueba.** Del 24 de septiembre al 5 de octubre, la línea de revisión
automática estuvo en rojo porque una prueba buscaba un enlace con el nombre de una paciente y, tras
rediseñar la lista, había cuatro con ese nombre. El defecto era de la prueba, no de la aplicación; se
corrigió.

## Estado al 6 de noviembre

El documento formal (versión 1.2) registra la ejecución del 17 de septiembre, con 283 pruebas, y dice
que la línea de revisión automática nunca se había ejecutado en GitHub. Desde entonces cambió:

| Dato | En el documento (17 de septiembre) | Hoy |
|---|---|---|
| Pruebas automatizadas | 283 | 512: 150 de la IA, 222 del servidor, 69 de la web y 71 de la app |
| Línea de revisión en GitHub | Nunca se había ejecutado | En verde desde el 5 de octubre, con sus ocho trabajos |
| Exactitud del modelo | 0.903 sin fuga (versión 1.2) | Igual |
| Pruebas de aceptación con usuarios | 0 ejecutadas, 14 propuestas | Ventana del 19 al 30 de octubre; sin resultados en el repositorio |

## Lo que falta: la aceptación

Todas las pruebas anteriores las hizo el equipo. Falta lo más importante para un sistema médico: que
médicos y pacientes reales lo usen y digan si lo aceptan. El documento propone 14 **casos de
aceptación**, 8 para médicos y 6 para pacientes, escritos en formato «dado, cuando, entonces». Por
ejemplo: «Dado un médico con cuenta nueva, cuando entra por primera vez, entonces configura su
autenticador y llega al panel». También fija **criterios de aceptación**, como que al menos 80 de cada
100 intentos de subir un electrocardiograma desde la app terminen bien.

Hay una pregunta que ninguna prueba automática responde y que el documento deja escrita: si los médicos
revisan el prediagnóstico con cuidado o lo autorizan por inercia. Ese riesgo, confiar de más en la
máquina, se llama sesgo de automatización, y sólo se mide observando a médicos reales.

## La matriz de pruebas

El documento tiene una **matriz de trazabilidad**: una tabla que conecta cada requisito del sistema con
los casos de prueba que lo verifican. Es como la lista de revisión de una casa nueva donde cada punto
del contrato tiene su casilla: «llave del agua: revisada el día tal». Si un requisito no tiene prueba, la
matriz lo deja ver.

## Preguntas frecuentes

**¿512 pruebas significan que no hay errores?** No. Significan que lo que se probó funciona. Lo que no se
probó (muchos usuarios a la vez, fotos de otros hospitales, la aceptación de los médicos) sigue
pendiente.

**¿Por qué el documento dice 283 y la presentación 512?** El documento formal registra la corrida del 17
de septiembre. Entre esa fecha y el 5 de octubre se agregaron pruebas con cada ronda de cambios.

## Para seguir

- **Nivel 2, ingeniería:** el documento formal, `docs/proyecto-doc/CardioDetect_Pruebas.docx`, y su PDF
  en `docs/pdf-gemini/04-Documento-de-pruebas.pdf`.
- **Nivel 3, posgrado:** `docs/niveles/posgrado/04-documento-de-pruebas.md`.
- **Las pruebas del modelo a fondo:** `docs/niveles/basico/10-modulo-de-ia.md`.
