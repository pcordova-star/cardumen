@echo off
chcp 65001 >nul
title Cardumen
cd /d "%~dp0"
echo ============================================
echo   CARDUMEN - iniciando
echo ============================================
echo.

REM --- 1. Docker ---
docker info >nul 2>&1
if errorlevel 1 (
  echo [!] Docker Desktop no esta abierto o no esta instalado.
  echo     Instalalo desde https://www.docker.com/products/docker-desktop/
  echo     Abrelo, espera a que diga "Engine running" y vuelve a ejecutar este archivo.
  pause
  exit /b 1
)

REM --- 2. Archivo de configuracion ---
if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo [!] Se creo el archivo .env. Se abrira en el Bloc de notas:
  echo     completa LLM_API_KEY, ZEP_API_KEY y CARDUMEN_PASSWORD, guarda y cierra.
  notepad ".env"
)
findstr /r /c:"^CARDUMEN_PASSWORD=..*" ".env" >nul
if errorlevel 1 (
  echo [!] Falta definir CARDUMEN_PASSWORD en el archivo .env.
  echo     Sin contrasena, cualquiera con el enlace podria usar tus creditos de IA.
  notepad ".env"
)

REM --- 3. Levantar Cardumen ---
echo Iniciando Cardumen (solo la primera vez se instala y tarda varios minutos)...
REM Sin --build: si ya esta instalado, parte en segundos. Para actualizar usa actualizar-cardumen.bat
docker compose up -d
if errorlevel 1 (
  echo [!] No se pudo iniciar Cardumen. Revisa los mensajes de arriba.
  pause
  exit /b 1
)

echo Esperando a que el servidor responda...
:esperar
timeout /t 5 /nobreak >nul
curl -s http://localhost:5001/health >nul 2>&1
if errorlevel 1 goto esperar
echo [OK] Cardumen funcionando en http://localhost:5001
start "" http://localhost:5001
echo.

REM --- 4. Tunel publico gratis (Cloudflare) ---
where cloudflared >nul 2>&1
if errorlevel 1 (
  echo Instalando cloudflared, el tunel gratuito de Cloudflare...
  winget install --id Cloudflare.cloudflared -e --source winget --accept-source-agreements --accept-package-agreements
  echo.
  echo [!] Cierra esta ventana y vuelve a ejecutar iniciar-cardumen.bat para activar el enlace publico.
  pause
  exit /b 0
)

echo ============================================
echo  Creando enlace publico...
echo  Busca abajo una linea con una direccion
echo  https://....trycloudflare.com  ^<- ese es tu enlace.
echo  Cambia cada vez que reinicias el tunel.
echo  NO cierres esta ventana: si la cierras, el enlace deja de funcionar.
echo ============================================
cloudflared tunnel --url http://localhost:5001
