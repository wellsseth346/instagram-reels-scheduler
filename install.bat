@echo off
:: INSTALADOR DO INSTAGRAM REELS SCHEDULER
:: Execute este arquivo como ADMINISTRADOR (clique direito → Executar como administrador)

echo ============================================
echo  INSTALADOR - INSTAGRAM REELS SCHEDULER
echo ============================================
echo.

:: Verifica se está rodando como administrador
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [OK] Executando como administrador.
) else (
    echo [AVISO] Por favor, execute como ADMINISTRADOR.
    echo       Clique direito neste arquivo e escolha "Executar como administrador".
    pause
    exit /b 1
)

echo [1/4] Verificando Python...
where python >nul 2>&1
if %errorLevel% == 0 (
    echo [OK] Python encontrado.
    python --version
) else (
    echo [ERRO] Python não encontrado. Instale o Python primeiro em python.org
    pause
    exit /b 1
)

echo.
echo [2/4] Instalando ffmpeg (usando winget)...
winget install ffmpeg -s winget --accept-package-agreements --accept-source-agreements
if %errorLevel% == 0 (
    echo [OK] ffmpeg instalado.
) else (
    echo [AVISO] Não foi possível instalar ffmpeg automaticamente.
    echo       Instale manualmente em: https://ffmpeg.org/download.html
)

echo.
echo [3/4] Instalando bibliotecas Python...
pip install -r requirements.txt
if %errorLevel% == 0 (
    echo [OK] Bibliotecas instaladas.
) else (
    echo [ERRO] Falha ao instalar bibliotecas Python.
    pause
    exit /b 1
)

echo.
echo [4/4] Verificando instalação...
ffmpeg -version | head -1
python --version

echo.
echo ============================================
echo  INSTALAÇÃO CONCLUÍDA!
echo ============================================
echo.
echo Agora você pode:
echo   1. Copiar .env.example para .env e preencher seus dados
echo   2. Rodar: python test_instagram.py
echo.
pause
