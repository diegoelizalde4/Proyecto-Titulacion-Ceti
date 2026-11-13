# Costos de CardioDetect

Una sola fuente para las cifras de gastos del proyecto. La usan el Project Charter (secciones 24 y 26),
el Reporte de titulación (sección 1.4) y el Enmaquetado (sección 15.7). Ningún generador escribe
cifras de costos a mano: todas salen de `modelo.py`.

| Archivo | Qué es |
|---|---|
| `modelo.py` | Supuestos con su fuente, precios de lista de Azure y todas las cuentas: gasto real por recurso y medidor, gasto semanal, proyección del crédito, precio de lista mensual, costo por estudio, software, depreciación, electricidad, internet, trabajo del equipo, presupuesto consolidado y calendario mensual. `python modelo.py` imprime todo para revisarlo. |
| `exportar.py` | Imprime en JSON las cifras que usa el tríptico de costos (`docs/triptico/costos.mjs`), para que tampoco ahí se escriban a mano. |
| `descargar.py` | Baja el detalle de uso de Azure (sólo lectura) y reescribe `datos/azure_uso_diario.csv`. |
| `datos/azure_uso_diario.csv` | Detalle de uso por día, recurso y medidor, del 12 de septiembre al 5 de octubre de 2026 (307 filas). Sin identificadores de la cuenta. |
| `datos/azure_precios_mexicocentral.csv` | Precios de lista de los medidores que usa el sistema, región México Central, consultados el 5 de octubre de 2026 en la Retail Prices API. |

## Actualizar al cierre de cada mes

```bash
ai/.venv/Scripts/python.exe docs/proyecto-doc/costos/descargar.py 2026-09-01 2026-10-31
```

Después se cambia `CORTE` en `modelo.py` al último día completo, se corre `modelo.py` para revisar y
se regeneran los documentos (`charter/build_charter.py`, `../reporte-titulacion/build.py`,
`enmaquetado/build.py`).

## Cosas que no son obvias

- **La API de consumo en el ámbito de la suscripción sólo da el mes en curso.** La suscripción está
  en un contrato MCA; para pedir un rango de fechas hay que consultar el perfil de facturación.
  `descargar.py` lo descubre solo.
- **`az.cmd` rompe las URL con `&`** al pasarlas por `cmd.exe`. `descargar.py` llama al Python de la
  CLI de Azure directamente.
- **Cost Management (`/query`) limita mucho las consultas** (responde 429 tras unas cuantas); el
  detalle de uso no tiene ese problema.
- **La concesión gratuita de Container Apps** (180 000 vCPU-s y 360 000 GiB-s al mes) se consume en
  el orden en que ocurre el uso. Con réplicas en reposo vale 1.62 USD al mes, no 5.76: por eso el 1 de
  cada mes casi no hay cargo de contenedores.
- **PostgreSQL B1ms, su almacenamiento y Blob Storage aparecen con medidores «Free»**: entran en los
  servicios gratuitos de Azure for Students. A precio de lista la base de datos costaría 17.70 USD al
  mes.
