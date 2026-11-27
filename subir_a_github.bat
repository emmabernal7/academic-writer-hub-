@echo off
title Subir Academic Writer Hub a GitHub
cd /d "%~dp0"

echo =======================================================
echo   Sincronizando y subiendo Academic Writer Hub a GitHub
echo   Repositorio: emmabernal7/academic-writer-hub-
echo =======================================================
echo.

if exist "%USERPROFILE%\.gemini\config\skills\academic-writer-hub\SKILL.md" (
    echo [1/3] Sincronizando cambios desde la skill activa...
    xcopy /E /I /Y /Q "%USERPROFILE%\.gemini\config\skills\academic-writer-hub\*" "%~dp0" >nul
)

echo [2/3] Verificando cambios locales...
git add -A
git diff --cached --quiet
if %ERRORLEVEL% NEQ 0 (
    git commit -m "chore: sync academic-writer-hub skill updates"
) else (
    echo No hay cambios nuevos pendientes de commit.
)

echo [3/3] Subiendo a GitHub (origin/main)...
git push -u origin main

if %ERRORLEVEL% EQU 0 (
    echo.
    echo =======================================================
    echo   EXITO: Academic Writer Hub subido a GitHub!
    echo =======================================================
) else (
    echo.
    echo Ocurrio un inconveniente al subir. Revisa tus credenciales o conexion.
)

echo.
pause
