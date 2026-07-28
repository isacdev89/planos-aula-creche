@echo off
chcp 65001 >nul
title Subir para o GitHub

echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║        📤  SUBIR PROJETO PARA O GITHUB  📤          ║
echo  ╚══════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

:: Verificar Git
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo  ❌ Git não encontrado!
    echo     Baixe em: https://git-scm.com/download/win
    pause & exit /b
)

set /p USUARIO="  👤 Seu usuario do GitHub (ex: isacdev89): "
set /p REPO="  📁 Nome do repositorio (ex: planos-aula-creche): "

echo.
echo  🔗 Configurando repositorio remoto...
git remote remove origin >nul 2>&1
git remote add origin https://github.com/%USUARIO%/%REPO%.git

echo  📤 Enviando para o GitHub...
git push -u origin main

if %errorlevel% == 0 (
    echo.
    echo  ✅ Projeto enviado com sucesso!
    echo  🌐 Acesse: https://github.com/%USUARIO%/%REPO%
) else (
    echo.
    echo  ⚠️  Erro ao enviar. Verifique:
    echo     1. O repositorio existe no GitHub?
    echo     2. Suas credenciais estao configuradas?
    echo     3. git config --global credential.helper manager
)

echo.
pause
