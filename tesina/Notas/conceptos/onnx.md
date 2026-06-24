---
tipo: concepto
titulo: ONNX (formato de modelo)
estado: 🟡 borrador
tags: [ia, despliegue]
---

# ONNX

> *Open Neural Network Exchange*: formato abierto e interoperable para serializar modelos de ML
> y ejecutarlos con un runtime optimizado, independiente del framework de entrenamiento.

## Detalle
- El modelo entrenado se **exporta a ONNX** y se sirve desde el endpoint `/predict` de FastAPI.
- Permite inferencia rápida en CPU (objetivo **< 5 s**, RNF-05) sin arrastrar todo el stack de
  entrenamiento al contenedor de producción.

## Por qué importa en CardioDetect
El microservicio de IA corre en **Azure Container Apps con scale-to-zero**; un modelo ONLY-inference
ligero reduce el tamaño de imagen, el arranque en frío y el costo.

## Enlaces
- Componente: [[componente-ia]] · Despliegue: [[08-Despliegue]] · Modelo: [[xgboost]]
