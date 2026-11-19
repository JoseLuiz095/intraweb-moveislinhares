@echo off
cd /d "%~dp0"
if not exist configuracao-local.bat (
 echo Crie configuracao-local.bat conforme o LEIA_PRIMEIRO.txt.
 pause
 exit /b 1
)
call configuracao-local.bat
py -3 server.py --criar-admin
pause
