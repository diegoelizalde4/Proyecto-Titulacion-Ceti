---
tipo: concepto
titulo: Human-in-the-Loop (HITL)
estado: 🟡 borrador
tags: [etica, ia, clinico]
---

# Human-in-the-Loop (HITL)

> Paradigma en el que la IA **no decide sola**: emite un prediagnóstico y un humano experto
> —el médico— autoriza, deniega o corrige la decisión final. La responsabilidad clínica
> permanece en la persona.

## Detalle
En CardioDetect el flujo es: el sistema clasifica el ECG y muestra clase predicha + confianza
por clase + anomalías resaltadas; el médico **valida** (autorizar / denegar / corregir clase)
y solo entonces se emite la receta. Cada acción queda en una **bitácora de auditoría inmutable**.

## Por qué importa en CardioDetect
Es el **corazón ético y funcional** del sistema y la razón por la que el producto puede usarse
de forma responsable sin ser un dispositivo médico certificado. No es un extra: es requisito.

## Enlaces
- Capítulo: [[02-Marco-Teorico]] · [[06-Desarrollo-Web-Movil]]
- Relacionados: [[componente-web]] · [[componente-seguridad]]
