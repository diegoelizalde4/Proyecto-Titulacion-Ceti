# Servicio de IA de CardioDetect (FastAPI + XGBoost)
# Build:  docker build -t cardiodetect-ai .
# Run:    docker run -p 8000:8000 cardiodetect-ai
FROM python:3.12-slim

# Dependencias de sistema para OpenCV (headless)
RUN apt-get update && apt-get install -y --no-install-recommends \
        libglib2.0-0 libgl1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Instalar dependencias primero (mejor cache de capas)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir "fastapi>=0.110" "uvicorn[standard]>=0.29" \
                                  "python-multipart>=0.0.9" \
    && pip install --no-cache-dir opencv-python-headless \
    && pip uninstall -y opencv-python || true

# Codigo del pipeline + servicio
COPY *.py ./
# Modelo entrenado + baseline (genera con build_features.py + train_model.py)
COPY outputs/model/model.pkl outputs/model/baseline.json ./outputs/model/

ENV ECG_MODEL_PATH=outputs/model/model.pkl \
    ECG_BASELINE_PATH=outputs/model/baseline.json \
    PYTHONUNBUFFERED=1

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/health').status==200 else 1)"

CMD ["uvicorn", "serve:app", "--host", "0.0.0.0", "--port", "8000"]
