@echo off
setlocal
cd /d "%~dp0"
echo CONECTA - PREVIA VISUAL
echo Dados de exemplo em memoria. Nenhum banco ou configuracao real sera usado.
echo Feche esta janela ou pressione Ctrl+C para encerrar.
where py >nul 2>nul
if errorlevel 1 goto python
py -3 "%~dp0preview.py" %*
if errorlevel 1 pause
exit /b
:python
where python >nul 2>nul
if errorlevel 1 goto sem_python
python "%~dp0preview.py" %*
if errorlevel 1 pause
exit /b
:sem_python
echo Python 3 nao encontrado. Instale Python 3 e abra este arquivo novamente.
pause
exit /b 1
