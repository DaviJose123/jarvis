@echo off
chcp 65001 >nul
echo ╔═══════════════════════════════════════════════════════════════════════════════╗
echo ║   JARVIS 3D AI - Build & Deploy Script                                        ║
echo ║   Compila frontend React e copia para projeto JARVIS                          ║
echo ╚═══════════════════════════════════════════════════════════════════════════════╝
echo.

set JARVIS_3D_AI_ROOT=C:\Users\rosan\AppData\Local\Claude-3p\local-agent-mode-sessions\b950beea\00000000\6e88108d\outputs\jarvis-3d-ai
set JARVIS_PROJECT=F:\jarvis
set FRONTEND_BUILD=%JARVIS_3D_AI_ROOT%\frontend\dist
set DEST_DIR=%JARVIS_PROJECT%\gui\jarvis_3d_frontend

echo [1/4] Verificando estrutura...
if not exist "%JARVIS_3D_AI_ROOT%" (
    echo ERRO: Pasta jarvis-3d-ai nao encontrada em %JARVIS_3D_AI_ROOT%
    pause
    exit /b 1
)

echo [2/4] Instalando dependencias e compilando frontend React...
cd /d "%JARVIS_3D_AI_ROOT%\frontend"
if not exist "node_modules" (
    echo Instalando dependencias npm...
    npm install
    if errorlevel 1 (
        echo ERRO: Falha ao instalar dependencias
        pause
        exit /b 1
    )
)

echo Compilando build de producao...
npm run build
if errorlevel 1 (
    echo ERRO: Falha no build do React
    pause
    exit /b 1
)

echo [3/4] Copiando build para projeto JARVIS...
if exist "%DEST_DIR%" rmdir /s /q "%DEST_DIR%"
mkdir "%DEST_DIR%"
xcopy /E /I /Y "%FRONTEND_BUILD%\*" "%DEST_DIR%\"
echo Copiado para: %DEST_DIR%

echo [4/4] Copiando arquivos Python modificados...
copy /Y "%JARVIS_3D_AI_ROOT%\..\jarvis_core.py" "%JARVIS_PROJECT%\jarvis_core.py" >nul
copy /Y "%JARVIS_3D_AI_ROOT%\..\main_panel.py" "%JARVIS_PROJECT%\gui\main_panel.py" >nul
echo Arquivos Python atualizados.

echo.
echo ╔═══════════════════════════════════════════════════════════════════════════════╗
echo ║   ✅ BUILD CONCLUÍDO COM SUCESSO!                                             ║
echo ╠═══════════════════════════════════════════════════════════════════════════════╣
echo ║                                                                              ║
echo ║   Para testar:                                                               ║
echo ║                                                                              ║
echo ║   1. Inicie o backend 3D AI (em outro terminal):                             ║
echo ║      cd %JARVIS_3D_AI_ROOT%\backend                                         ║
echo ║      python -m venv venv                                                    ║
echo ║      venv\Scripts\activate                                                  ║
echo ║      pip install -r requirements.txt                                        ║
echo ║      python main.py                                                         ║
echo ║                                                                              ║
echo ║   2. Inicie o JARVIS principal:                                              ║
echo ║      cd %JARVIS_PROJECT%                                                    ║
echo ║      python main.py                                                         ║
echo ║                                                                              ║
echo ║   3. No JARVIS, diga ou digite:                                              ║
echo ║      "Jarvis, abra 3D AI"                                                   ║
echo ║      "Jarvis, mostre o motor V8 em 3D"                                      ║
echo ║      "Jarvis, visualizador 3D"                                              ║
echo ║                                                                              ║
echo ║   4. No menu lateral, clique em "3D AI" (ícone 🔮)                          ║
echo ║                                                                              ║
echo ╚═══════════════════════════════════════════════════════════════════════════════╝
pause