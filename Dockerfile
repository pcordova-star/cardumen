# ---------- Etapa 1: compilar la interfaz web ----------
FROM node:22-slim AS frontend
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json ./frontend/
RUN npm ci --prefix frontend
COPY locales ./locales
COPY frontend ./frontend
RUN npm run build --prefix frontend

# ---------- Etapa 2: servidor (API + interfaz) ----------
FROM python:3.11

# uv (gestor de paquetes de Python)
COPY --from=ghcr.io/astral-sh/uv:0.9.26 /uv /uvx /bin/

WORKDIR /app

# Dependencias de Python primero (aprovecha la caché de Docker)
# Se omiten los paquetes de tarjeta gráfica (NVIDIA/CUDA, varios GB):
# Cardumen usa la IA por internet (OpenRouter), así que basta torch para CPU.
COPY backend/pyproject.toml backend/uv.lock ./backend/
RUN cd backend && uv sync --frozen \
      --no-install-package torch \
      --no-install-package triton \
      --no-install-package nvidia-cublas-cu12 \
      --no-install-package nvidia-cuda-cupti-cu12 \
      --no-install-package nvidia-cuda-nvrtc-cu12 \
      --no-install-package nvidia-cuda-runtime-cu12 \
      --no-install-package nvidia-cudnn-cu12 \
      --no-install-package nvidia-cufft-cu12 \
      --no-install-package nvidia-cufile-cu12 \
      --no-install-package nvidia-curand-cu12 \
      --no-install-package nvidia-cusolver-cu12 \
      --no-install-package nvidia-cusparse-cu12 \
      --no-install-package nvidia-cusparselt-cu12 \
      --no-install-package nvidia-nccl-cu12 \
      --no-install-package nvidia-nvjitlink-cu12 \
      --no-install-package nvidia-nvshmem-cu12 \
      --no-install-package nvidia-nvtx-cu12 \
 && uv pip install --python .venv/bin/python "torch==2.9.1" \
      --index-url https://download.pytorch.org/whl/cpu

# Código del proyecto + interfaz ya compilada
COPY . .
COPY --from=frontend /app/frontend/dist ./frontend/dist

# Todo (interfaz + API) se sirve desde un solo puerto
ENV SERVE_FRONTEND=1 \
    FLASK_HOST=0.0.0.0 \
    FLASK_PORT=5001
EXPOSE 5001

# --no-sync: no reinstalar la versión con NVIDIA al arrancar
ENV UV_NO_SYNC=1
WORKDIR /app/backend
CMD ["uv", "run", "--no-sync", "python", "run.py"]
