@echo off
cd /d "%~dp0"
if not exist configuracao-local.bat (
 echo Crie configuracao-local.bat conforme o LEIA_PRIMEIRO.txt.
 pause
 exit /b 1
)
call configuracao-local.bat
set /p "ARQUIVO_SQLITE=Caminho completo do arquivo intraweb.db anterior: "
py -3 importar_sqlite.py "%ARQUIVO_SQLITE%"
pause
