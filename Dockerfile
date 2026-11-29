FROM python:3.11

# Node.js (>=18) para compilar la interfaz
RUN apt-get update \
  && apt-get install -y --no-install-recommends nodejs npm \
  && rm -rf /var/lib/apt/lists/*

# uv (gestor de paquetes de Python)
COPY --from=ghcr.io/astral-sh/uv:0.9.26 /uv /uvx /bin/

WORKDIR /app

# Dependencias primero (aprovecha la caché de Docker)
COPY package.json package-lock.json ./
COPY frontend/package.json frontend/package-lock.json ./frontend/
COPY backend/pyproject.toml backend/uv.lock ./backend/
RUN npm ci --prefix frontend \
  && cd backend && uv sync --frozen

# Código del proyecto
COPY . .

# Compila la interfaz web (queda en frontend/dist)
RUN npm run build --prefix frontend

# Todo (interfaz + API) se sirve desde un solo puerto
ENV SERVE_FRONTEND=1 \
    FLASK_HOST=0.0.0.0 \
    FLASK_PORT=5001
EXPOSE 5001

WORKDIR /app/backend
CMD ["uv", "run", "python", "run.py"]
