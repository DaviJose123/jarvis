<#
.SYNOPSIS
    JARVIS 3D AI - Build & Deploy Script (PowerShell)
    Compila frontend React e copia para projeto JARVIS
#>

$JARVIS_3D_AI_ROOT = "C:\Users\rosan\AppData\Local\Claude-3p\local-agent-mode-sessions\b950beea\00000000\6e88108d\outputs\jarvis-3d-ai"
$JARVIS_PROJECT = "F:\jarvis"
$FRONTEND_BUILD = Join-Path $JARVIS_3D_AI_ROOT "frontend\dist"
$DEST_DIR = Join-Path $JARVIS_PROJECT "gui\jarvis_3d_frontend"

Write-Host "╔═══════════════════════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║   JARVIS 3D AI - Build & Deploy Script                                        ║" -ForegroundColor Cyan
Write-Host "║   Compila frontend React e copia para projeto JARVIS                          ║" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/4] Verificando estrutura..." -ForegroundColor Yellow
if (-not (Test-Path $JARVIS_3D_AI_ROOT)) {
    Write-Host "ERRO: Pasta jarvis-3d-ai não encontrada em $JARVIS_3D_AI_ROOT" -ForegroundColor Red
    Read-Host "Pressione Enter para sair"
    exit 1
}

Write-Host "[2/4] Instalando dependências e compilando frontend React..." -ForegroundColor Yellow
Set-Location "$JARVIS_3D_AI_ROOT\frontend"
if (-not (Test-Path "node_modules")) {
    Write-Host "Instalando dependências npm..." -ForegroundColor Gray
    npm install
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERRO: Falha ao instalar dependências" -ForegroundColor Red
        Read-Host "Pressione Enter para sair"
        exit 1
    }
}

Write-Host "Compilando build de produção..." -ForegroundColor Gray
npm run build
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERRO: Falha no build do React" -ForegroundColor Red
    Read-Host "Pressione Enter para sair"
    exit 1
}

Write-Host "[3/4] Copiando build para projeto JARVIS..." -ForegroundColor Yellow
if (Test-Path $DEST_DIR) {
    Remove-Item -Recurse -Force $DEST_DIR
}
New-Item -ItemType Directory -Force -Path $DEST_DIR | Out-Null
Copy-Item -Path "$FRONTEND_BUILD\*" -Destination $DEST_DIR -Recurse -Force
Write-Host "Copiado para: $DEST_DIR" -ForegroundColor Green

Write-Host "[4/4] Copiando arquivos Python modificados..." -ForegroundColor Yellow
Copy-Item -Path "$JARVIS_3D_AI_ROOT\..\jarvis_core.py" -Destination "$JARVIS_PROJECT\jarvis_core.py" -Force
Copy-Item -Path "$JARVIS_3D_AI_ROOT\..\main_panel.py" -Destination "$JARVIS_PROJECT\gui\main_panel.py" -Force
Write-Host "Arquivos Python atualizados." -ForegroundColor Green

Write-Host ""
Write-Host "╔═══════════════════════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║   ✅ BUILD CONCLUÍDO COM SUCESSO!                                             ║" -ForegroundColor Green
Write-Host "╠═══════════════════════════════════════════════════════════════════════════════╣" -ForegroundColor Cyan
Write-Host "║                                                                              ║" -ForegroundColor Cyan
Write-Host "║   Para testar:                                                               ║" -ForegroundColor Cyan
Write-Host "║                                                                              ║" -ForegroundColor Cyan
Write-Host "║   1. Inicie o backend 3D AI (em outro terminal):                             ║" -ForegroundColor Cyan
Write-Host "║      cd $JARVIS_3D_AI_ROOT\backend                                          ║" -ForegroundColor Gray
Write-Host "║      python -m venv venv                                                    ║" -ForegroundColor Gray
Write-Host "║      venv\Scripts\Activate.ps1                                              ║" -ForegroundColor Gray
Write-Host "║      pip install -r requirements.txt                                        ║" -ForegroundColor Gray
Write-Host "║      python main.py                                                         ║" -ForegroundColor Gray
Write-Host "║                                                                              ║" -ForegroundColor Cyan
Write-Host "║   2. Inicie o JARVIS principal:                                              ║" -ForegroundColor Cyan
Write-Host "║      cd $JARVIS_PROJECT                                                     ║" -ForegroundColor Gray
Write-Host "║      python main.py                                                         ║" -ForegroundColor Gray
Write-Host "║                                                                              ║" -ForegroundColor Cyan
Write-Host "║   3. No JARVIS, diga ou digite:                                              ║" -ForegroundColor Cyan
Write-Host "║      'Jarvis, abra 3D AI'                                                   ║" -ForegroundColor Yellow
Write-Host "║      'Jarvis, mostre o motor V8 em 3D'                                      ║" -ForegroundColor Yellow
Write-Host "║      'Jarvis, visualizador 3D'                                              ║" -ForegroundColor Yellow
Write-Host "║                                                                              ║" -ForegroundColor Cyan
Write-Host "║   4. No menu lateral, clique em '3D AI' (ícone 🔮)                          ║" -ForegroundColor Cyan
Write-Host "║                                                                              ║" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan

Read-Host "Pressione Enter para sair"