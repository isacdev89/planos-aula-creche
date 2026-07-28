@echo off
chcp 65001 >nul
title 🌈 Planos de Aula - Creche
color 0D

echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║   🌈  SISTEMA DE PLANOS DE AULA - CRECHE  🌈         ║
echo  ║         Educação Infantil - Django                   ║
echo  ╚══════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

:: Verificar Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo  ❌ Python não encontrado!
    echo     Baixe em: https://www.python.org/downloads/
    pause & exit /b
)
echo  ✅ Python OK

:: Verificar Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo  ⚠️  Node.js não encontrado ^(necessário para exportar DOCX^)
    echo     Baixe em: https://nodejs.org/
    echo     O sistema funcionará, mas sem exportação de documentos.
) else (
    echo  ✅ Node.js OK
    if not exist "node_modules" (
        echo  📦 Instalando dependencias Node...
        call npm install --silent
    )
)

:: Verificar/criar venv
if not exist "venv\Scripts\activate.bat" (
    echo  🔧 Criando ambiente virtual...
    python -m venv venv
)

:: Ativar venv e instalar dependências Python
call venv\Scripts\activate.bat
echo  📦 Instalando dependencias Python...
pip install -r requirements.txt --quiet

:: Migrações
echo  🗄️  Preparando banco de dados...
python manage.py migrate --run-syncdb >nul 2>&1

:: Iniciar servidor
echo.
echo  ┌─────────────────────────────────────────────────┐
echo  │  🌐 Acesse:  http://localhost:8000              │
echo  │  🛑 Para parar: Ctrl+C                         │
echo  └─────────────────────────────────────────────────┘
echo.

start "" "http://localhost:8000"
python manage.py runserver 8000
pause
