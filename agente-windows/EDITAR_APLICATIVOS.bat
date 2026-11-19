@echo off
if not exist "%LOCALAPPDATA%\ConectaML\aplicativos.json" (
 echo Instale o agente primeiro para este usuario do Windows.
 pause
 exit /b 1
)
notepad.exe "%LOCALAPPDATA%\ConectaML\aplicativos.json"
