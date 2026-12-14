@echo off
chcp 65001 >nul
title Cardumen - actualizar
cd /d "%~dp0"
echo ============================================
echo  Actualizando Cardumen con la version nueva
echo  Usa esto solo despues de descargar una version nueva desde GitHub.
echo  Puede tardar varios minutos. NO cierres esta ventana.
echo ============================================
docker compose build
if errorlevel 1 (
  echo [!] La actualizacion fallo. Revisa los mensajes de arriba.
  pause
  exit /b 1
)
docker compose up -d --force-recreate
echo.
echo Listo. Ahora abre iniciar-cardumen.bat para obtener el enlace.
pause
