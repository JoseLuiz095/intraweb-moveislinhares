@echo off
setlocal DisableDelayedExpansion
set "CONECTA_PUBLISH_SOURCE=%~f0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "$t=Get-Content -LiteralPath $env:CONECTA_PUBLISH_SOURCE -Raw; $parts=$t -split '(?m)^#--POWERSHELL--\r?$',2; if($parts.Count -ne 2){Write-Error 'Script incompleto'; exit 1}; & ([scriptblock]::Create($parts[1]))"
set "RESULT=%ERRORLEVEL%"
echo.
pause
exit /b %RESULT%
#--POWERSHELL--
$ErrorActionPreference = 'Stop'
$repo = 'JoseLuiz095/intraweb-moveislinhares'
$url = 'https://github.com/JoseLuiz095/intraweb-moveislinhares.git'
$branch = 'main'
$work = $null
$exitCode = 0
try {
 Write-Host '============================================================'
 Write-Host ' CONECTA - PUBLICAR VERSAO NO GITHUB'
 Write-Host '============================================================'
 Write-Host "Repositorio: $url"
 foreach ($tool in @('git','gh')) {
  if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) { throw "Ferramenta $tool nao encontrada. Instale Git for Windows e GitHub CLI." }
 }
 & gh auth status
 if ($LASTEXITCODE -ne 0) {
  Write-Host 'Vamos conectar sua conta do GitHub pelo navegador.'
  & gh auth login --hostname github.com --git-protocol https --web
  if ($LASTEXITCODE -ne 0) { throw 'Login nao concluido. Execute este arquivo novamente para tentar.' }
  & gh auth setup-git --hostname github.com
  if ($LASTEXITCODE -ne 0) { throw 'Nao foi possivel configurar a autenticacao do Git.' }
 }
 $login = ((& gh api user --jq '.login') | Out-String).Trim()
 if ($LASTEXITCODE -ne 0 -or -not $login) { throw 'Nao foi possivel identificar a conta autenticada.' }
 $id = ((& gh api user --jq '.id') | Out-String).Trim()
 if ($LASTEXITCODE -ne 0 -or $id -notmatch '^\d+$') { throw 'Nao foi possivel identificar a conta autenticada.' }
 $json = (& gh repo view $repo --json viewerPermission,isPrivate,isArchived | Out-String)
 if ($LASTEXITCODE -ne 0) { throw 'Nao foi possivel consultar o repositorio. Verifique o acesso.' }
 $info = $json | ConvertFrom-Json
 if ($info.isArchived) { throw 'O repositorio esta arquivado.' }
 if ($info.viewerPermission -notin @('ADMIN','MAINTAIN','WRITE')) { throw "A conta $login nao possui permissao de escrita neste repositorio." }
 Write-Host "Conta autenticada: $login"
 $source = Split-Path -Parent $env:CONECTA_PUBLISH_SOURCE
 if (-not (Test-Path -LiteralPath (Join-Path $source 'VERSION') -PathType Leaf)) {
  $source = (Read-Host 'Informe o caminho da pasta da versao do Conecta').Trim().Trim('"')
 }
 if (-not $source -or -not (Test-Path -LiteralPath $source -PathType Container)) { throw 'Pasta de origem invalida.' }
 $source = (Resolve-Path -LiteralPath $source).Path
 foreach ($path in @('VERSION','server.py','personal_events.py','package.json','package-lock.json','src\main.jsx','dist\index.html','APLICAR_ATUALIZACAO.bat','atualizar-local.ps1')) {
  if (-not (Test-Path -LiteralPath (Join-Path $source $path) -PathType Leaf)) { throw "Pacote incompleto: $path. Se baixou um ZIP, extraia-o por completo." }
 }
 $version = (Get-Content -LiteralPath (Join-Path $source 'VERSION') -Raw).Trim()
 if ($version -notmatch '^\d+\.\d+\.\d+$') { throw 'O arquivo VERSION precisa conter uma versao como 0.3.13.' }
 $tag = 'v' + $version
 $package = Get-Content -LiteralPath (Join-Path $source 'package.json') -Raw | ConvertFrom-Json
 if ($package.version -ne $version) { throw 'VERSION e package.json indicam versoes diferentes.' }
 Write-Host "Origem: $source"
 Write-Host "Versao: $tag"
 $tempBase = Join-Path ([System.IO.Path]::GetTempPath()) ('conecta-publicar-' + [guid]::NewGuid().ToString('N'))
 New-Item -ItemType Directory -Path $tempBase -ErrorAction Stop | Out-Null
 $work = $tempBase
 $clone = Join-Path $work 'repositorio'
 Write-Host 'Obtendo a branch main em uma pasta temporaria...'
 & git clone --single-branch --branch $branch -- $url $clone
 if ($LASTEXITCODE -ne 0) { throw 'Nao foi possivel clonar o repositorio. Confira rede, Git e autenticacao.' }
 $refs = (& git -C $clone ls-remote --tags origin "refs/tags/$tag" | Out-String).Trim()
 if ($LASTEXITCODE -ne 0) { throw 'Nao foi possivel conferir as tags remotas.' }
 if ($refs) { throw "A tag $tag ja existe. Atualize VERSION para uma nova versao; nada foi enviado." }
 # Copia somente os arquivos de projeto conhecidos; nunca copia a pasta de dados ou a configuracao local.
 $files = @('VERSION','.gitignore','access_folders.py','connected_services.py','secret_store.py','smtp_service.py','configurar_smtp.py','SMTP_REUTILIZAR_AUTOMACAO.md','SERVICOS_INTEGRADOS.md','MIGRACAO_E_IMPLANTACAO_0_4_0.md','MELHORIAS_CONECTA.md','TELA_ENXUTA_0_4_3.md','LIBERACAO_ROCKETCHAT_INFRA.md','ARQUIVOS_ALTERADOS_0_4_3.txt','CORRECAO_SERVICOS_0_4_2.md','ARQUIVOS_ALTERADOS_0_4_2.txt','ABAS_INTEGRADAS_0_4_1.md','ARQUIVOS_ALTERADOS_0_4_1.txt','ENTREGA_V0_4_0.md','ARQUIVOS_ALTERADOS_0_4_0.txt','ACOMPANHAMENTO_EVOLUCAO.md','VISUAL_V0_3_35.md','THIRD_PARTY_NOTICES.txt','server.py','personal_events.py','tasks.py','polls.py','layout_preferences.py','publication_schedule.py','preview.py','CONECTA.bat','PREVIA_VISUAL.bat','PREVIA_REDE.bat','LEIA_TESTE_RAPIDO.txt','PUBLICAR_CONECTA_GITHUB.bat','FONTES_CALENDARIO.md','package.json','package-lock.json','requirements.txt','vite.config.js','index.html','seed.json','importar_sqlite.py','APLICAR_ATUALIZACAO.bat','INICIAR_SERVIDOR_REDE.bat','CRIAR_ADMINISTRADOR.bat','IMPORTAR_BANCO_ANTERIOR.bat','configuracao-local.exemplo.bat','LEIA_PRIMEIRO.txt','LEIA_ATUALIZACAO.txt','LEIA_ATUALIZACAO_LOCAL.txt','CLOUDFLARE_HOMOLOGACAO.md','wrangler.preview.jsonc','ATUALIZAR_SEM_PERDER_DADOS.txt','GITHUB_E_IMPLANTACAO.md','ATUALIZAR_E_INICIAR.bat','atualizar-local.ps1','ATUALIZAR_PELO_GITHUB.bat','atualizar-github.ps1')
 foreach ($name in $files) {
  $from = Join-Path $source $name
  if (Test-Path -LiteralPath $from -PathType Leaf) { Copy-Item -LiteralPath $from -Destination (Join-Path $clone $name) -Force }
 }
 $extensions = @('.js','.jsx','.mjs','.css','.json','.html','.py','.md','.txt','.bat','.ps1','.yml','.yaml','.png','.jpg','.jpeg','.webp','.svg','.ico','.woff','.woff2','.webmanifest','.conf')
 foreach ($name in @('public','deploy','src','dist','tests','.github','agente-windows')) {
  $from = Join-Path $source $name
  if (-not (Test-Path -LiteralPath $from -PathType Container)) { continue }
  $items = Get-ChildItem -LiteralPath $from -Recurse -File -Force | Where-Object {
   ($_.Attributes -band [IO.FileAttributes]::ReparsePoint) -eq 0 -and
   $_.Extension.ToLowerInvariant() -in $extensions -and
   $_.FullName -notmatch '[\\/](node_modules|__pycache__|\.git|\.venv|venv|data|_backups)[\\/]' -and
   $_.Name -notmatch '^(\.env(?:\..*)?|configuracao-local\.bat|github-atualizacao\.json)$'
  }
  foreach ($item in $items) {
   $relative = $item.FullName.Substring($source.Length).TrimStart([char[]]'\/')
   $to = Join-Path $clone $relative
   $parent = Split-Path -Parent $to
   if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
   Copy-Item -LiteralPath $item.FullName -Destination $to -Force
  }
 }
 & git -C $clone add -A
 if ($LASTEXITCODE -ne 0) { throw 'Falha ao preparar alteracoes para o commit.' }
 $staged = @(& git -C $clone diff --cached --name-only)
 if ($LASTEXITCODE -ne 0) { throw 'Falha ao listar alteracoes.' }
 $unsafe = @($staged | Where-Object { $_ -match '(^|/)(configuracao-local\.bat|github-atualizacao\.json|\.env(?:\..*)?)(/|$)' -or $_ -match '(^|/)(data|_backups|node_modules)/' -or $_ -match '\.(pem|key|pfx|p12|db|sqlite|sqlite3|dump|backup|log)$' })
 if ($unsafe.Count) { throw 'Foram detectados arquivos locais ou possivelmente sensiveis. Publicacao interrompida.' }
 Write-Host ''
 if ($staged.Count) {
  Write-Host 'Alteracoes preparadas para revisao:'
  & git -C $clone status --short
  & git -C $clone --no-pager diff --cached --stat
 } else { Write-Host 'Os arquivos selecionados ja correspondem ao codigo em main; sera criada somente a release.' }
 if (-not $info.isPrivate) {
  Write-Host ''
  Write-Host 'ATENCAO: O REPOSITORIO E PUBLICO.' -ForegroundColor Yellow
  Write-Host 'Arquivos como seed.json podem conter nomes de sistemas e enderecos internos.' -ForegroundColor Yellow
  Write-Host 'Revise o conteudo do projeto e o efeito de publica-lo antes de prosseguir.' -ForegroundColor Yellow
 }
 Write-Host "Serao enviados o codigo para main e uma release $tag com o ZIP de atualizacao."
 Write-Host 'Nao inclui configuracao-local.bat, banco de dados ou backups da pasta de origem.'
 if ((Read-Host 'Para confirmar, digite PUBLICAR').Trim() -cne 'PUBLICAR') { throw 'Publicacao cancelada antes do envio.' }
 if ($staged.Count) {
  & git -C $clone -c "user.name=$login" -c "user.email=$id+$login@users.noreply.github.com" commit -m "Atualiza Conecta $tag"
  if ($LASTEXITCODE -ne 0) { throw 'Falha ao criar o commit local.' }
  & git -C $clone push origin "HEAD:refs/heads/$branch"
  if ($LASTEXITCODE -ne 0) { throw 'Falha no push. Nenhum envio foi forcado. Se a branch mudou, execute novamente e revise as alteracoes.' }
 }
 $asset = Join-Path $work 'conecta-intranet-atualizacao.zip'
 & git -C $clone archive --format=zip "--output=$asset" HEAD
 if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $asset -PathType Leaf)) { throw 'Codigo pode ter sido enviado, mas nao foi possivel gerar o ZIP da release. Execute novamente.' }
 $commit = ((& git -C $clone rev-parse HEAD) | Out-String).Trim()
 if ($LASTEXITCODE -ne 0 -or $commit -notmatch '^[0-9a-f]{40,64}$') { throw 'Nao foi possivel identificar o commit da release.' }
 & gh release create $tag $asset --repo $repo --target $commit --title "Conecta $tag" --notes "Atualizacao do Conecta $tag."
 if ($LASTEXITCODE -ne 0) { throw 'O codigo pode ter sido enviado, mas a release falhou. Execute novamente; se a tag ja existir, confira a release no GitHub.' }
 Write-Host ''
 Write-Host "Publicacao concluida: https://github.com/$repo/releases/tag/$tag" -ForegroundColor Green
} catch {
 Write-Host "ERRO: $($_.Exception.Message)" -ForegroundColor Red
 $exitCode = 1
} finally {
 if ($work -and (Test-Path -LiteralPath $work)) { Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue }
}
exit $exitCode
