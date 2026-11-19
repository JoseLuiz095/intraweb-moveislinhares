@echo off
setlocal
cd /d "%~dp0"
if not exist configuracao-local.bat (
 echo Crie configuracao-local.bat conforme o LEIA_PRIMEIRO.txt.
 pause
 exit /b 1
)
call configuracao-local.bat
if not defined HOST set "HOST=0.0.0.0"
if not defined PORT set "PORT=8080"
echo Iniciando servidor. Mantenha esta janela aberta.
py -3 server.py
pause
