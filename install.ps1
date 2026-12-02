# INSTALADOR - INSTAGRAM REELS SCHEDULER
# Execute no PowerShell como administrador

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  INSTALADOR - INSTAGRAM REELS SCHEDULER" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Verifica administrador
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "[AVISO] Execute como ADMINISTRADOR (clique direito no PowerShell → Executar como administrador)" -ForegroundColor Yellow
    Write-Host ""
}

Write-Host "[1/4] Verificando Python..." -ForegroundColor Cyan
if (Get-Command python -ErrorAction SilentlyContinue) {
    Write-Host "[OK] Python encontrado:" -ForegroundColor Green
    python --version
} else {
    Write-Host "[ERRO] Python não encontrado. Instale em python.org" -ForegroundColor Red
    pause
    exit 1
}

Write-Host ""
Write-Host "[2/4] Instalando ffmpeg (winget)..." -ForegroundColor Cyan
winget install ffmpeg -s winget --accept-package-agreements --accept-source-agreements
if ($LASTEXITCODE -eq 0) {
    Write-Host "[OK] ffmpeg instalado." -ForegroundColor Green
} else {
    Write-Host "[AVISO] Não foi possível instalar ffmpeg automaticamente." -ForegroundColor Yellow
    Write-Host "       Instale manualmente em: https://ffmpeg.org/download.html" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "[3/4] Instalando bibliotecas Python..." -ForegroundColor Cyan
pip install -r requirements.txt
if ($LASTEXITCODE -eq 0) {
    Write-Host "[OK] Bibliotecas instaladas." -ForegroundColor Green
} else {
    Write-Host "[ERRO] Falha ao instalar bibliotecas Python." -ForegroundColor Red
    pause
    exit 1
}

Write-Host ""
Write-Host "[4/4] Verificando instalação..." -ForegroundColor Cyan
ffmpeg -version | Select-Object -First 1
python --version

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  INSTALAÇÃO CONCLUÍDA!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Próximos passos:" -ForegroundColor Cyan
Write-Host "  1. Copie .env.example para .env e preencha seus dados"
Write-Host "  2. Rode: python test_instagram.py" -ForegroundColor Cyan
Write-Host ""
pause
