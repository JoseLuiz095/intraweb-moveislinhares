param([string]$Link)
Add-Type -AssemblyName System.Windows.Forms
function Aviso([string]$texto) { [void][System.Windows.Forms.MessageBox]::Show($texto, 'Conecta - acesso local', 'OK', 'Warning') }
try {
  if (-not ($Link -cmatch '^conecta-ml://abrir/([a-z0-9_-]{1,40})/?$')) { Aviso 'Solicitacao invalida.'; exit 1 }
  $id = $Matches[1]
  $config = Join-Path $env:LOCALAPPDATA 'ConectaML\aplicativos.json'
  $items = Get-Content -LiteralPath $config -Raw -Encoding UTF8 | ConvertFrom-Json
  $found = @(foreach ($item in $items) {
    if (($item.id -is [string]) -and ($item.id -ceq $id)) { $item }
  })
  if ($found.Count -ne 1) { Aviso "Aplicativo '$id' nao configurado ou duplicado neste computador. Contate a TI."; exit 1 }
  if ($found[0].caminho -isnot [string] -or [string]::IsNullOrWhiteSpace($found[0].caminho)) { Aviso "Caminho invalido para '$id'. Verifique aplicativos.json."; exit 1 }
  $path = [Environment]::ExpandEnvironmentVariables([string]($found[0].caminho))
  if (-not [System.IO.Path]::IsPathRooted($path)) { Aviso 'O caminho configurado deve ser absoluto.'; exit 1 }
  $ext = [System.IO.Path]::GetExtension($path).ToLowerInvariant()
  if ($ext -notin @('.exe', '.lnk', '.rdp')) { Aviso 'Permitidos somente arquivos .exe, .lnk ou .rdp.'; exit 1 }
  if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { Aviso "Arquivo nao encontrado:`n$path`nContate a TI para configurar o acesso."; exit 1 }
  $reply = [System.Windows.Forms.MessageBox]::Show("Deseja abrir '$id'?`n`nArquivo: $path", 'Conecta - confirmar abertura', 'YesNo', 'Question')
  if ($reply -ne [System.Windows.Forms.DialogResult]::Yes) { exit 0 }
  Start-Process -FilePath $path -ErrorAction Stop
} catch { Aviso "Nao foi possivel abrir o aplicativo: $($_.Exception.Message)"; exit 1 }
