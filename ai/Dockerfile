# Servicio de IA de CardioDetect (FastAPI + XGBoost)
# Build:  docker build -t cardiodetect-ai .
# Run:    docker run -p 8000:8000 cardiodetect-ai
#
# El modelo no se copia: outputs/ no se versiona y el pickle de XGBoost depende de
# la version de la libreria. Se entrena aqui, con las mismas versiones que usa el
# servicio, a partir de outputs/model/features.csv (unico archivo local requerido).
FROM python:3.12-slim

# Dependencias de sistema para OpenCV (headless)
RUN apt-get update && apt-get install -y --no-install-recommends \
        libglib2.0-0 libgl1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Instalar dependencias primero (mejor cache de capas).
# opencv-python se quita ANTES de instalar la variante headless: ambas escriben en
# el mismo paquete cv2 y desinstalarla despues borraria los archivos de headless.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && pip uninstall -y opencv-python \
    && pip install --no-cache-dir opencv-python-headless

# Codigo del pipeline + servicio
COPY *.py ./

# Modelo + baseline. Mismos parametros que las metricas reportadas
# (class_weight=balanced); --min-accuracy corta el build si el modelo sale mal y la
# ultima linea carga el predictor completo (cv2 incluido) para fallar aqui y no al arrancar.
COPY outputs/model/features.csv ./outputs/model/features.csv
RUN python train_model.py --features outputs/model/features.csv --output-dir outputs/model \
        --class-weight balanced --min-accuracy 0.90 \
    && python build_features.py --baseline-from outputs/model/features.csv \
        --output-dir outputs/model \
    && python -c "from predict import EcgPredictor; print('Modelo', EcgPredictor().model_version, 'listo')"

ENV ECG_MODEL_PATH=outputs/model/model.pkl \
    ECG_BASELINE_PATH=outputs/model/baseline.json \
    PYTHONUNBUFFERED=1

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/health').status==200 else 1)"

CMD ["uvicorn", "serve:app", "--host", "0.0.0.0", "--port", "8000"]
