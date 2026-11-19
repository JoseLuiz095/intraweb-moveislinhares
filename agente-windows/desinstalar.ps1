$key = 'HKCU:\Software\Classes\conecta-ml'
if (Test-Path $key) { Remove-Item -Path $key -Recurse -Force }
Write-Host 'Protocolo removido para este usuario. A configuracao foi preservada em %LOCALAPPDATA%\ConectaML.'
