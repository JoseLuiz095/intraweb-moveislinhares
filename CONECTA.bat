@echo off
setlocal
cd /d "%~dp0"
:menu
cls
echo ============================================================
echo  CONECTA - TESTAR, ATUALIZAR E PUBLICAR
echo ============================================================
echo.
echo  1 - Abrir previa visual sem banco de dados
echo  2 - Atualizar uma instalacao existente
echo  3 - Publicar esta versao no GitHub
echo  4 - Abrir previa para outras maquinas da rede
echo  0 - Sair
echo.
choice /c 12340 /n /m "Escolha uma opcao: "
if errorlevel 5 exit /b 0
if errorlevel 4 goto rede
if errorlevel 3 goto publicar
if errorlevel 2 goto atualizar
call "%~dp0PREVIA_VISUAL.bat"
goto menu
:atualizar
call "%~dp0APLICAR_ATUALIZACAO.bat"
goto menu
:publicar
call "%~dp0PUBLICAR_CONECTA_GITHUB.bat"
goto menu
:rede
call "%~dp0PREVIA_REDE.bat"
goto menu
