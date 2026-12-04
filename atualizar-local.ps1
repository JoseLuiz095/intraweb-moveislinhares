param([string]$Origem = $PSScriptRoot)
$ErrorActionPreference = 'Stop'
try {
  Write-Host '============================================================'
  Write-Host ' CONECTA - ATUALIZAR E INICIAR'
  Write-Host '============================================================'
  Write-Host 'A conexao e os dados do PostgreSQL serao preservados.'
  Write-Host ''
  $source = (Resolve-Path -LiteralPath $Origem).Path
  foreach ($required in @('VERSION', 'server.py', 'dist\index.html', 'INICIAR_SERVIDOR_REDE.bat')) {
    if (-not (Test-Path -LiteralPath (Join-Path $source $required) -PathType Leaf)) { throw "Pacote incompleto: arquivo $required nao encontrado. Extraia todo o ZIP." }
  }
  $version = (Get-Content -LiteralPath (Join-Path $source 'VERSION') -Raw).Trim()
  if ($version -notmatch '^\d+\.\d+\.\d+$') { throw 'Versao invalida no pacote.' }
  Write-Host "Versao deste pacote: $version"
  $candidates = @(@('C:\IntrawebSocial','C:\IntrawebSocial_Atualizado') | Where-Object { Test-Path -LiteralPath (Join-Path $_ 'configuracao-local.bat') -PathType Leaf })
  if ($candidates.Count -eq 1) { $default=$candidates[0]; $typed=Read-Host "Pasta que voce usa para iniciar a intraweb [$default]"; $destination=if ($typed.Trim()) {$typed.Trim().Trim('"')} else {$default} }
  elseif ($candidates.Count -gt 1) {
    Write-Host 'Foram encontradas instalacoes com configuracao. Selecione a que voce usa:'
    for($i=0;$i -lt $candidates.Count;$i++){Write-Host "  $($i+1) - $($candidates[$i])"}
    Write-Host '  0 - Informar outro caminho'
    $option=Read-Host 'Digite o numero'
    if ($option -eq '0') { $destination=(Read-Host 'Caminho da pasta utilizada').Trim().Trim('"') }
    elseif ($option -match '^\d+$' -and [int]$option -ge 1 -and [int]$option -le $candidates.Count) { $destination=$candidates[[int]$option-1] }
    else { throw 'Opcao invalida. Nenhum arquivo foi alterado.' }
  } else { $destination=(Read-Host 'Informe o caminho da pasta atual da intraweb').Trim().Trim('"') }
  if (-not $destination -or -not (Test-Path -LiteralPath (Join-Path $destination 'configuracao-local.bat') -PathType Leaf)) { throw 'A pasta nao possui configuracao-local.bat. Informe a pasta em que a intraweb ja funcionava.' }
  $destination=(Resolve-Path -LiteralPath $destination).Path
  if ($destination.TrimEnd('\') -ieq $source.TrimEnd('\')) { throw 'Extraia este pacote em uma pasta DIFERENTE da instalacao atual e execute novamente.' }
  if (-not (Test-Path -LiteralPath (Join-Path $destination 'server.py') -PathType Leaf)) { throw 'server.py nao encontrado na pasta selecionada. Nenhuma alteracao foi feita.' }
  Write-Host "Instalacao selecionada: $destination"
  $configPath=Join-Path $destination 'configuracao-local.bat'
  $configText=Get-Content -LiteralPath $configPath -Raw
  $port=8080
  if ($configText -match '(?im)^\s*set\s+"PORT=(\d{1,5})"\s*$') { $port=[int]$Matches[1] }
  if ($port -lt 1 -or $port -gt 65535) { throw 'Porta invalida na configuracao.' }
  $client=New-Object System.Net.Sockets.TcpClient
  $occupied=$false
  try { $pending=$client.ConnectAsync('127.0.0.1',$port); if($pending.Wait(700) -and $client.Connected){$occupied=$true} } catch {} finally {$client.Dispose()}
  if ($occupied) { throw "A porta $port ja esta em uso. Feche a janela da intraweb anterior e execute este atualizador novamente. Nenhum arquivo foi alterado." }
  & py -3 -c 'import psycopg' 2>$null
  if ($LASTEXITCODE -ne 0) { throw 'Python 3 ou dependencia psycopg indisponivel. Consulte LEIA_PRIMEIRO.txt antes de atualizar.' }
  Write-Host 'Conferindo dependencias Python da nova versao...'
  & py -3 -m pip install -r (Join-Path $source 'requirements.txt')
  if ($LASTEXITCODE -ne 0) { throw 'Nao foi possivel instalar as dependencias. Nenhum arquivo da instalacao foi alterado.' }
  $backup=Join-Path $destination ('_backups\antes_'+(Get-Date -Format 'yyyyMMdd_HHmmss_fff'))
  New-Item -ItemType Directory -Path $backup -Force | Out-Null
  $files=@('LEIA_ATUALIZACAO_LOCAL.txt','CLOUDFLARE_HOMOLOGACAO.md','wrangler.preview.jsonc','VISUAL_V0_3_35.md','THIRD_PARTY_NOTICES.txt','configurar_smtp.py','SMTP_REUTILIZAR_AUTOMACAO.md','smtp_service.py','access_folders.py','connected_services.py','secret_store.py','SERVICOS_INTEGRADOS.md','MIGRACAO_E_IMPLANTACAO_0_4_0.md','MELHORIAS_CONECTA.md','TELA_ENXUTA_0_4_3.md','LIBERACAO_ROCKETCHAT_INFRA.md','ARQUIVOS_ALTERADOS_0_4_3.txt','CORRECAO_SERVICOS_0_4_2.md','ARQUIVOS_ALTERADOS_0_4_2.txt','ABAS_INTEGRADAS_0_4_1.md','ARQUIVOS_ALTERADOS_0_4_1.txt','ENTREGA_V0_4_0.md','ARQUIVOS_ALTERADOS_0_4_0.txt','ACOMPANHAMENTO_EVOLUCAO.md','server.py','personal_events.py','tasks.py','polls.py','layout_preferences.py','publication_schedule.py','preview.py','CONECTA.bat','PREVIA_VISUAL.bat','PREVIA_REDE.bat','LEIA_TESTE_RAPIDO.txt','PUBLICAR_CONECTA_GITHUB.bat','FONTES_CALENDARIO.md','VERSION','package.json','package-lock.json','requirements.txt','vite.config.js','index.html','importar_sqlite.py','INICIAR_SERVIDOR_REDE.bat','CRIAR_ADMINISTRADOR.bat','IMPORTAR_BANCO_ANTERIOR.bat','configuracao-local.exemplo.bat','LEIA_PRIMEIRO.txt','ATUALIZAR_SEM_PERDER_DADOS.txt','GITHUB_E_IMPLANTACAO.md','ATUALIZAR_E_INICIAR.bat','atualizar-local.ps1','ATUALIZAR_PELO_GITHUB.bat','atualizar-github.ps1','LEIA_ATUALIZACAO.txt','.gitignore')
  $dirs=@('deploy','dist','public','src','agente-windows','.github','tests')
  foreach ($name in $files+$dirs) { $old=Join-Path $destination $name; if(Test-Path -LiteralPath $old){Copy-Item -LiteralPath $old -Destination $backup -Recurse -Force} }
  Write-Host 'Backup dos arquivos anteriores realizado.'
  foreach ($name in $files) { $from=Join-Path $source $name; if(Test-Path -LiteralPath $from -PathType Leaf){Copy-Item -LiteralPath $from -Destination (Join-Path $destination $name) -Force} }
  foreach ($name in $dirs) {
    $from=Join-Path $source $name
    if(Test-Path -LiteralPath $from -PathType Container){
      $to=Join-Path $destination $name;New-Item -ItemType Directory -Path $to -Force | Out-Null
      Get-ChildItem -LiteralPath $from -Force | Copy-Item -Destination $to -Recurse -Force
    }
  }
  Write-Host 'Arquivos atualizados. A configuracao do banco foi preservada.'
  Start-Process -FilePath (Join-Path $destination 'INICIAR_SERVIDOR_REDE.bat') -WorkingDirectory $destination
  $ok=$false
  for($i=0;$i -lt 12;$i++) {
    Start-Sleep -Milliseconds 750
    try {$info=Invoke-RestMethod -Uri "http://127.0.0.1:$port/api/version" -TimeoutSec 2; if($info.application -eq 'conecta-intranet' -and $info.version -eq $version){$ok=$true;break}} catch {}
  }
  if($ok){
    Write-Host "Servidor respondeu com a versao $version." -ForegroundColor Green
    Write-Host 'Se a tela anterior continuar aparecendo, pressione Ctrl+F5 no navegador.'
    Start-Process "http://127.0.0.1:$port/"
  } else {
    Write-Host 'Nao foi possivel confirmar a inicializacao. Confira a janela do servidor e envie a mensagem sem a senha.' -ForegroundColor Yellow
  }
} catch { Write-Host "ERRO: $($_.Exception.Message)" -ForegroundColor Red; exit 1 }
