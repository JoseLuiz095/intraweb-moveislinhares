$ErrorActionPreference = 'Stop'
try {
  $dir = Join-Path $env:LOCALAPPDATA 'ConectaML'
  New-Item -ItemType Directory -Path $dir -Force | Out-Null
  Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'abrir.ps1') -Destination (Join-Path $dir 'abrir.ps1') -Force
  $config = Join-Path $dir 'aplicativos.json'
  if (-not (Test-Path -LiteralPath $config)) { Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'aplicativos-exemplo.json') -Destination $config }
  $key = 'HKCU:\Software\Classes\conecta-ml'
  New-Item -Path $key -Force | Out-Null
  Set-Item -Path $key -Value 'URL:Conecta ML'
  New-ItemProperty -Path $key -Name 'URL Protocol' -Value '' -PropertyType String -Force | Out-Null
  $commandKey = "$key\shell\open\command"
  New-Item -Path $commandKey -Force | Out-Null
  $ps = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
  $script = Join-Path $dir 'abrir.ps1'
  $command = '"' + $ps + '" -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "' + $script + '" "%1"'
  Set-Item -Path $commandKey -Value $command
  Write-Host 'Agente instalado para este usuario do Windows.'
  Write-Host "Configuracao: $config"
  Write-Host 'Feche e reabra o navegador antes do teste.'
} catch { Write-Host "Falha na instalacao: $($_.Exception.Message)"; exit 1 }
