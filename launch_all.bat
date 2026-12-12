@echo off
chcp 65001 >nul
title JARVIS + 3D AI Launcher

echo ╔══════════════════════════════════════════════════════════════════╗
echo ║   JARVIS + 3D AI - LAUNCHER ÚNICO (BAT)                         ║
echo ║   Inicia Backend 3D AI + JARVIS PyQt automaticamente             ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.

set BASE_DIR=%~dp0
set JARVIS_DIR=%BASE_DIR%
set BACKEND_DIR=%BASE_DIR%\jarvis-3d-ai\backend
set FRONTEND_DIR=%BASE_DIR%\gui\jarvis_3d_frontend

echo [1/4] Verificando build do frontend...
if not exist "%FRONTEND_DIR%\index.html" (
    echo.
    echo ⚠️  Frontend 3D AI NÃO encontrado em:
    echo     %FRONTEND_DIR%
    echo.
    echo    Execute primeiro: build_and_deploy.bat
    echo    Ou manualmente:
    echo      cd jarvis-3d-ai\frontend ^& npm install ^& npm run build
    echo      copy dist\* gui\jarvis_3d_frontend\
    echo.
    set /p CONTINUE="Continuar mesmo assim? (s/N): "
    if /i not "%CONTINUE%"=="s" exit /b 1
) else (
    echo ✅ Frontend 3D AI encontrado
)
echo.

echo [2/4] Preparando backend 3D AI...
if not exist "%BACKEND_DIR%\venv\Scripts\python.exe" (
    echo    Criando venv e instalando dependências (primeira vez)...
    cd /d "%BACKEND_DIR%"
    python -m venv venv
    venv\Scripts\python.exe -m pip install -r requirements.txt
    cd /d "%BASE_DIR%"
)

echo [3/4] Iniciando BACKEND 3D AI (porta 8765)...
start "JARVIS 3D AI Backend" cmd /k "
    cd /d "%BACKEND_DIR%"
    venv\Scripts\activate.bat
    python main.py
"

echo [4/4] Aguardando backend ficar pronto...
timeout /t 3 >nul
:WAIT_BACKEND
curl -s http://localhost:8765/api/health >nul 2>&1
if errorlevel 1 (
    echo    Aguardando...
    timeout /t 2 >nul
    goto WAIT_BACKEND
)
echo ✅ Backend 3D AI online!
echo.

echo ╔══════════════════════════════════════════════════════════════════╗
echo ║   ✅ BACKEND INICIADO - Agora inicie o JARVIS                    ║
echo ║                                                                  ║
echo ║   Em OUTRO terminal, rode:                                       ║
echo ║      cd /d "%BASE_DIR%"                                         ║
echo ║      python main.py                                             ║
echo ║                                                                  ║
echo ║   Ou feche esta janela e rode python main.py normalmente        ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.

pause