# 2026-09-18 — La IA ubica la cuadrícula antes de cortar las derivaciones

## El fallo

Diego subió la foto de un ECG del dataset mostrado en un monitor. En «Derivaciones detectadas»
todos los recuadros quedaron una fila más arriba: el encabezado del reporte se leyó como la fila de
I, aVR, V1 y V4, y los hallazgos marcados cayeron sobre el texto del encabezado.

La causa estaba en la capa 2. El detector buscaba la cuadrícula por su color rosa y, si no lo
encontraba, por densidad de tinta oscura. En la foto el rosa se perdió y el marco negro del monitor
contó como tinta: el recuadro de la «cuadrícula» abarcó la foto completa. Todo lo que viene después
(filas, columnas, pulso de calibración) se buscó dentro de ese recuadro equivocado. La corrección
por trazos de la ronda del 17 (capa 3b) no alcanzó, porque también buscaba las filas en la foto
entera y contó otra vez el renglón del encabezado.

## Lo que se cambió

Se agregó `ai/ecg_grid.py` como nueva capa 2. Primero ubica la cuadrícula y sólo después se
analiza lo que hay dentro:

1. Si la rejilla rosa se ve (imágenes limpias del dataset), el recuadro sale igual que antes y la
   imagen no se toca. Las 929 imágenes del dataset siguen dando exactamente las mismas características
   con que se entrenó el modelo.
2. Si no, busca el **marco** de la cuadrícula: las dos líneas horizontales y las dos verticales que
   la encierran. Antes estima la inclinación de la foto por perfil de proyección y la endereza, porque
   una línea girada dos grados no sobrevive a un filtro de líneas horizontales. Entre los rectángulos
   posibles prefiere el que tiene las cuatro líneas terminando en las esquinas; eso descarta la doble
   raya del encabezado y el borde del monitor.
3. Endereza la foto con la perspectiva de esas cuatro esquinas y la lleva al lienzo de las imágenes
   del dataset (2213 × 1572, cuadrícula en x 68–2176, y 283–1517). Normaliza el contraste para que
   el umbral fijo de las capas siguientes separe el trazo de la rejilla.
4. Un candidato sólo se acepta si, ya enderezado, las cuatro filas de trazo caen donde las pone el
   formato 3 × 4 + ritmo (medido en 40 imágenes: 0.146, 0.390, 0.636 y 0.880 del alto, con desvío
   de 0.002). Una hoja de otro formato (6 × 2, GE de cinco filas) no pasa esta prueba y se queda
   sin enderezar, en lugar de forzarla al molde equivocado.

Con la cuadrícula ubicada, las filas se buscan por los trazos **dentro** de ella. Si el pulso de
calibración de la foto no se puede medir (tapa cortada, reflejo), se usa la escala del lienzo, que
es la misma de las imágenes con que se entrenó el modelo.

Los recuadros de cada derivación se calculan en el lienzo y se devuelven también en coordenadas de
la foto tal como se subió, para que «Hallazgos marcados» los dibuje en su sitio.

## Lo que ve el médico

La respuesta de la IA trae `quality.grid`: `rosa`, `marco` o `estimada`. En la web:

- Cuando la foto se enderezó aparece la pestaña **«Cuadrícula ubicada»**, con el marco encontrado
  en verde sobre la foto original.
- «Derivaciones detectadas» muestra la foto ya enderezada con los 13 recuadros.
- Si la cuadrícula no se ubicó, el estudio avisa que la IA estimó dónde está cada derivación y
  pide revisarlas antes de validar.

## Resultados

Sobre la foto de la captura de Diego, los 13 recuadros quedaron en su derivación (antes, corridos
una fila). Ya no se marcan hallazgos sobre el encabezado.

Para medirlo con más de una foto se simularon 40 «fotos de pantalla» a partir de imágenes del
dataset: sin rosa, con contraste reducido, marco oscuro, perspectiva aleatoria de hasta ±40 px por
esquina, desenfoque y JPEG.

| | Pipeline anterior | Con la capa 2 nueva |
|---|---|---|
| Cuadrícula ubicada | — | 40 de 40, todas a menos de 20 px de la esquina real |
| Misma clase que la imagen limpia | 16 de 40 | 34 de 40 |
| Tiempo por imagen | 0.7 s | 1.1 s |

Las seis que todavía cambian de clase ya tienen las derivaciones bien cortadas; la diferencia viene
de la señal (desenfoque y compresión alteran amplitudes finas). Una de ellas pasó de MI a Normal:
es el caso que más importa y sigue abierto. La simulación no sustituye a fotos reales de celular.

`ECG_GRID_LEGACY=1` desactiva el enderezado para repetir la comparación.

## Pruebas

`ai/tests/test_grid.py` (13): ubica el marco de una foto simulada con perspectiva, cada derivación
cae en su lugar de la foto, las filas coinciden con la imagen limpia, el dataset no se endereza y
las hojas de otro formato no se fuerzan. Suite de IA completa: 117 en verde.

## Pendiente

- Reconstruir la imagen de la IA (`cardio-ia:v3`) y desplegarla. El modelo no cambió.
- Probar con fotos reales tomadas con el escáner de la app.
