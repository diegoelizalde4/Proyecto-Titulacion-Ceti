# Servicio de IA de CardioDetect (FastAPI + XGBoost)
# Build:  docker build -t cardiodetect-ai .
# Run:    docker run -p 8000:8000 cardiodetect-ai
FROM python:3.12-slim

# Dependencias de sistema para OpenCV (headless)
RUN apt-get update && apt-get install -y --no-install-recommends \
        libglib2.0-0 libgl1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Instalar dependencias primero (mejor cache de capas).
COPY requirements.txt constraints.txt ./
# En el contenedor no hay entorno grafico, asi que se usa opencv-python-headless.
# El orden importa: opencv-python y opencv-python-headless comparten el paquete
# `cv2`, de modo que desinstalar el primero DESPUES de instalar el segundo borra
# los archivos compartidos y deja la imagen sin cv2 (el servicio no arrancaba).
# Por eso se desinstala antes, se reinstala headless y se comprueba el import.
RUN pip install --no-cache-dir -r requirements.txt -c constraints.txt \
    && pip uninstall -y opencv-python opencv-contrib-python \
    && pip install --no-cache-dir --force-reinstall -c constraints.txt opencv-python-headless \
    && python -c "import cv2; print('cv2 OK', cv2.__version__)"

# Codigo del pipeline + servicio
COPY *.py ./

# Modelo entrenado + baseline, versionados en el repo (ver .gitignore): fijan el
# modelo exacto que produce las metricas documentadas. La ultima linea carga el
# predictor completo para que un artefacto roto falle en el build y no al arrancar.
COPY outputs/model/model.pkl outputs/model/baseline.json ./outputs/model/
RUN python -c "from predict import EcgPredictor; print('Modelo', EcgPredictor().model_version, 'listo')"

ENV ECG_MODEL_PATH=outputs/model/model.pkl \
    ECG_BASELINE_PATH=outputs/model/baseline.json \
    PYTHONUNBUFFERED=1

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/health').status==200 else 1)"

CMD ["uvicorn", "serve:app", "--host", "0.0.0.0", "--port", "8000"]
