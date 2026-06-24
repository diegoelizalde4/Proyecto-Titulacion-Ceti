---
tipo: concepto
titulo: Limitaciones y amenazas a la validez
estado: 🟡 borrador
tags: [ia, etica, validez, limitaciones]
---

# Limitaciones, validez y disclaimer médico

> CardioDetect es un **prototipo / prueba de concepto** académico. Esta nota concentra las
> limitaciones honestas del módulo de IA y el marco bajo el cual debe interpretarse.

## Disclaimer médico (importante)
- Las imágenes con las que trabaja el sistema son **imágenes médicas**, pero el sistema **NO es un
  dispositivo médico certificado** ni una solución revisada y validada por **médicos especialistas**.
- Surge como **posible tecnología asistencial** dentro del campo, no como sustituto del juicio
  clínico. Opera bajo [[hitl]]: la IA **propone** un prediagnóstico y el **médico decide** (autoriza,
  corrige o rechaza). La responsabilidad diagnóstica es **siempre humana**.
- No se ha realizado validación clínica prospectiva ni aprobación regulatoria (p. ej. COFEPRIS).
  Cualquier uso es **académico / demostrativo**.

## El dataset es demasiado limpio → prototipo
Ver [[dataset-khan-hussain]]. El dataset son escaneos prístinos (~2213×1572 px, muy nítidos), mientras
que una foto real de celular es ~10× menos nítida y trae sombras, perspectiva y arrugas. Hay una
**brecha de dominio** (*domain gap*) entre entrenamiento y despliegue (**R-05**). Por eso las métricas
≈0.97 se reportan **explícitamente** como "sobre datos limpios", no como desempeño en campo.

## Amenazas a la validez (medidas, no asumidas)
- **Atajos de adquisición / *shortcut learning*** (Geirhos et al., 2020): se **probó** que el modelo
  no clasifica por la calibración (modelo solo-calibración ≈ azar) y que la **morfología** porta la
  señal (≈ modelo completo). Existe señal diagnóstica genuina, pero falta validación externa.
- **Origen único de datos** (un parque de equipos / un protocolo): no se descartan sesgos sutiles sin
  datos externos (PTB-XL, fotos reales).
- **Desbalance de clases** (Normal 284 ↔ PMI 172): mitigado con métricas macro, estratificación y
  enfoque **sensible al costo** (ver [[ADR-005-prioridad-recall]]).
- **Tiras cortas (~3 s/derivación)**: limita métricas de variabilidad de largo plazo.

## Trabajo futuro de validación
1. Validación externa con **PTB-XL** (señal cruda 12 derivaciones).
2. **Fotos reales** de celular + escáner de documento (cerrar R-05).
3. Revisión por **cardiólogo** sobre un conjunto de casos (UAT clínica).

## Enlaces
- [[dataset-khan-hussain]] · [[hitl]] · [[ADR-005-prioridad-recall]] · Capítulos: [[07-Pruebas-Resultados]] · [[09-Conclusiones]]
