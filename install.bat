@echo off
title Instalar Academic Writer Hub y Skills Dependientes
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
echo.
pause
