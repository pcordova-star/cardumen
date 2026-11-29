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
COPY backend/pyproject.toml backend/uv.lock ./backend/
RUN cd backend && uv sync --frozen

# Código del proyecto + interfaz ya compilada
COPY . .
COPY --from=frontend /app/frontend/dist ./frontend/dist

# Todo (interfaz + API) se sirve desde un solo puerto
ENV SERVE_FRONTEND=1 \
    FLASK_HOST=0.0.0.0 \
    FLASK_PORT=5001
EXPOSE 5001

WORKDIR /app/backend
CMD ["uv", "run", "--frozen", "python", "run.py"]
