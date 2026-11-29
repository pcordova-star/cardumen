@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Deteniendo Cardumen...
docker compose down
echo Listo. Cardumen esta detenido.
pause
