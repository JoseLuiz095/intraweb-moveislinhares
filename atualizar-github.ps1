$ErrorActionPreference='Stop'
$work=$null
try {
  Write-Host 'CONECTA - ATUALIZAR DE UMA RELEASE DO GITHUB'
  if(-not (Get-Command gh -ErrorAction SilentlyContinue)){throw 'GitHub CLI (gh) nao encontrado. Esta opcao precisa do gh instalado e autenticado.'}
  & gh auth status
  if($LASTEXITCODE -ne 0){throw 'GitHub CLI nao esta autenticado. Execute gh auth login antes de continuar.'}
  $config=Join-Path $PSScriptRoot 'github-atualizacao.json'
  if(Test-Path -LiteralPath $config -PathType Leaf){$repo=[string]((Get-Content -LiteralPath $config -Raw | ConvertFrom-Json).repository)}
  else {
    Write-Host 'Informe o repositorio que voce controla, por exemplo: empresa/nome-do-repositorio.'
    $repo=(Read-Host 'Repositorio').Trim()
    if($repo -match '^https://github\.com/([^/]+)/([^/?#]+?)(?:\.git)?/?$') {$repo=$Matches[1]+'/'+$Matches[2]}
    if($repo -match '^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$'){ @{repository=$repo} | ConvertTo-Json | Set-Content -LiteralPath $config -Encoding UTF8 }
  }
  if($repo -notmatch '^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$'){throw 'Repositorio invalido; use dono/nome.'}
  Write-Host "Repositorio configurado: $repo"
  $work=Join-Path ([System.IO.Path]::GetTempPath()) ('conecta_'+[guid]::NewGuid().ToString('N'))
  New-Item -ItemType Directory -Path $work -Force | Out-Null
  Write-Host 'Baixando conecta-intranet-atualizacao.zip da release mais recente...'
  & gh release download --repo $repo --pattern 'conecta-intranet-atualizacao.zip' --dir $work
  if($LASTEXITCODE -ne 0){throw 'Falha no download. Confira repositorio, permissao e arquivo da release.'}
  $zip=Join-Path $work 'conecta-intranet-atualizacao.zip'
  if((Get-Item -LiteralPath $zip).Length -gt 20MB){throw 'Pacote maior que o limite de 20 MB.'}
  Add-Type -AssemblyName System.IO.Compression.FileSystem
  $archive=[System.IO.Compression.ZipFile]::OpenRead($zip)
  try {
    if($archive.Entries.Count -gt 500){throw 'Pacote contem arquivos demais.'}
    $total=0
    foreach($entry in $archive.Entries){
      $total+=$entry.Length
      if($total -gt 100MB){throw 'Pacote descompactado excede 100 MB.'}
      $n=$entry.FullName.Replace('\','/')
      if($n.StartsWith('/') -or $n -match '(^|/)\.\.(/|$)' -or $n -match '^[A-Za-z]:' ){throw 'Pacote contem caminho inseguro.'}
    }
  } finally {$archive.Dispose()}
  $extract=Join-Path $work 'pacote';Expand-Archive -LiteralPath $zip -DestinationPath $extract
  $updater=Join-Path $extract 'atualizar-local.ps1'
  if(-not (Test-Path -LiteralPath $updater -PathType Leaf)){throw 'Pacote invalido: atualizador nao encontrado na raiz.'}
  Write-Host 'Execute apenas releases que voce reconhece e confia.'
  $approve=Read-Host "Aplicar o pacote baixado de $repo? Digite SIM"
  if($approve -cne 'SIM'){throw 'Atualizacao cancelada.'}
  & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $updater
  if($LASTEXITCODE -ne 0){throw 'A aplicacao do pacote foi interrompida; confira a mensagem acima.'}
} catch {Write-Host "ERRO: $($_.Exception.Message)" -ForegroundColor Red;exit 1}
finally {if($work -and (Test-Path -LiteralPath $work)){Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue}}
