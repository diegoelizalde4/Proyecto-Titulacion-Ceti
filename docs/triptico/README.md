# Trípticos de CardioDetect

Cuatro trípticos para la presentación del 18 de noviembre de 2026: uno por cada nivel de la documentación y
uno de costos.
Hoja carta horizontal (279.4 × 215.9 mm), dos caras, pliegue tipo carta.

| Archivo | Para quién | Portada |
|---|---|---|
| `Triptico-1-Publico-general.pdf` | Visitantes, pacientes, familiares | Roja |
| `Triptico-2-Ingenieria.pdf` | Ingenieros y profesores: inteligencia artificial y ciberseguridad | Azul |
| `Triptico-3-Posgrado.pdf` | Sinodales con maestría o doctorado | Azul marino |
| `Triptico-4-Costos.pdf` | Evaluadores y cualquier persona: cuánto costó, cuánto cuesta la nube y cuánto sale cada estudio | Verde |
| `imprenta/*-imprenta.pdf` | Los mismos, para imprenta: rebase de 3 mm, marcas de corte y de doblez | |

## Cómo imprimir

- **Tamaño real (100 %),** sin «ajustar a la página». La franja de ECG del interior está a escala real
  (25 mm/s, 10 mm/mV) y el tríptico público invita a medirla.
- **Doble cara, volteando por el borde corto.**
- **Papel:** couché de 120 a 150 g si es en imprenta; bond de 90 g o más si es en oficina.
- En una impresora de oficina queda un margen blanco en el borde; el contenido está dentro de la zona
  segura.

## Cómo doblar

1. Pon la hoja con el **interior** hacia arriba (la cara con la franja de ECG).
2. Dobla el panel derecho hacia el centro, en la marca de abajo que queda a la derecha. Es 1.7 mm más
   angosto para que cierre sin abombarse.
3. Dobla el panel izquierdo encima. La portada queda al frente.

## Cómo cambiar algo

Los textos están en `publico.mjs`, `ingenieria.mjs`, `posgrado.mjs` y `costos.mjs`; los nombres del equipo
y de los asesores, en `comun.mjs`. Desde la raíz del repositorio:

```bash
node docs/triptico/build.mjs
```

El script revisa que nada se salga de su panel. Usa las fuentes de Google Fonts, así que necesita
conexión, y el Playwright instalado en `web/frontend`. El de costos no tiene cifras escritas a mano: las
pide a `docs/proyecto-doc/costos/exportar.py` con el Python de `ai/.venv`, así que sale igual que el
Charter (secciones 24 y 26) y cambia solo si se actualiza el modelo de costos.

Las cifras son las de la evaluación sin fuga del 27 de septiembre, las mismas de la lona y los discursos.
El tríptico de posgrado sólo cita referencias que ya están en los documentos de nivel 2.
