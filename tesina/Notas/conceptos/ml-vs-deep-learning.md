---
tipo: concepto
titulo: ML clásico vs Deep Learning (y costo de procesamiento)
estado: 🟡 borrador
tags: [ia, decisiones, eficiencia]
---

# Por qué ML clásico (XGBoost) y no Deep Learning

> Decisión central del módulo de IA: clasificar con **ML clásico sobre features clínicas** en lugar de
> una **red neuronal profunda** sobre los píxeles. No es solo una preferencia técnica: tiene
> consecuencias directas en **interpretabilidad**, **datos requeridos** y **consumo de procesamiento**.

## El enfoque de CardioDetect
En vez de meter la imagen cruda a una CNN, el pipeline **digitaliza la señal** (mV/s) y extrae **299
features clínicas** ([[feature-engineering-clinico]]); sobre esa tabla, clasifica con **XGBoost**
([[xgboost]], ver [[ADR-001-clasificador-xgboost]]).

## Razones (4 ejes)
1. **Datos:** el dataset es pequeño (~928 imágenes). El *deep learning* sobre imágenes suele necesitar
   **decenas de miles** de ejemplos para no sobreajustar; el ML clásico sobre features rinde bien con
   pocos datos.
2. **Interpretabilidad (clínica / [[hitl]]):** cada feature tiene significado fisiológico (desnivel ST,
   amplitud R…) y se explica con SHAP. Una CNN es una **caja negra**, difícil de defender ante un médico.
3. **Costo de procesamiento (clave):**
   - El modelo XGBoost ocupa **pocos MB** y corre en **CPU en milisegundos**; la inferencia completa
     (imagen→señal→features→clase) cumple el **RNF-05 (< 5 s en CPU)** sin GPU.
   - Una CNN de imagen típica tiene **millones de parámetros**, suele requerir **GPU** para entrenar e
     inferir con baja latencia, y un modelo mucho más pesado (decenas–cientos de MB).
   - En la nube esto se traduce en **menor costo y energía**: el servicio de IA corre en **Azure
     Container Apps con *scale-to-zero*** en CPU, sin necesidad de instancias con GPU (caras y de
     arranque lento). Mitiga el riesgo **R-03 (costo Azure)**.
4. **Trazabilidad y mantenimiento:** un fallo se rastrea hasta una feature/capa concreta; reentrenar es
   barato y rápido.

## Matiz honesto
El *deep learning* **no** se descarta para siempre: con un dataset grande de **fotos reales** podría
superar al pipeline actual en robustez. Se contempla una **CNN 1D opcional** sobre la señal ya
digitalizada (no sobre píxeles) **solo si** la accuracy cae bajo el umbral — manteniendo el bajo costo
porque opera sobre la señal 1D, no sobre la imagen completa.

## Enlaces
- [[ADR-001-clasificador-xgboost]] · [[xgboost]] · [[feature-engineering-clinico]] · [[onnx]]
- Eficiencia/infra: [[componente-infraestructura]] · RNF-05, R-03 · [[limitaciones-validez]]
