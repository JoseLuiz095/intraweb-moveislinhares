# Solicitação à infraestrutura — Rocket.Chat dentro do ML Conecta

## Objetivo

Permitir que o Rocket.Chat completo em https://mlchat.moveislinhares.com.br seja exibido em iframe dentro do ML Conecta. Cada usuário continuará entrando com suas próprias credenciais e mantendo as permissões do Rocket.Chat. Não é necessário criar conta compartilhada, liberar CORS globalmente ou compartilhar senha com o Conecta.

## Evidência do bloqueio

O HAR fornecido em 02/12/2026 contém duas requisições de navegação para https://mlchat.moveislinhares.com.br/ com:

| Informação | Valor observado |
| --- | --- |
| HTTP | 200 |
| Sec-Fetch-Dest | iframe |
| Sec-Fetch-Site | cross-site |
| Server | nginx |
| X-Frame-Options | SAMEORIGIN |
| CSP | Presente; sem frame-ancestors nessa resposta |

O SAMEORIGIN impede incorporar a página em uma origem diferente da do chat. O ML Conecta usa outro endereço, portanto a resposta pode chegar com HTTP 200 e ainda ser bloqueada no iframe. O Server nginx não identifica, sozinho, se o cabeçalho foi criado pelo Rocket.Chat, por esse proxy ou por uma configuração herdada. Identificar a camada antes de editar.

Esta captura comprova uma resposta normal do chat com bloqueio de incorporação. O diagnóstico anterior de Cloudflare 403 feito de outro ambiente não deve ser usado como causa desta captura. Erros 404 de favicon de outros sistemas no HAR são independentes deste bloqueio.

## Origens que devem ser permitidas

Origens atuais informadas para o Conecta:

```text
http://192.168.0.96:8080
http://cdti07:8080
```

A origem inclui protocolo, nome/IP e porta. Não é a URL do Rocket.Chat. Autorizar os dois endereços atuais somente para o uso interno autorizado. Quando o Conecta receber um domínio HTTPS oficial, atualizar a lista com a origem HTTPS real e retirar os endereços de transição quando deixarem de ser necessários. Não usar * ou liberar todos os subdomínios da empresa.

## Alterações solicitadas

### 1. Localizar a origem do cabeçalho

No vhost que publica mlchat.moveislinhares.com.br, verificar X-Frame-Options e CSP no upstream, no Nginx, em includes herdados e em eventuais camadas de borda. Comparar a resposta direta do upstream com a resposta pública usando o procedimento interno da infraestrutura. Não expor portas internas para realizar esse teste.

Não enviar configurações completas, HAR bruto, cookies, Authorization, tokens ou credenciais em chamados. Para conferência, enviar apenas status e os cabeçalhos X-Frame-Options/Content-Security-Policy sanitizados.

### 2. Substituir a restrição incompatível por uma lista de origens confiáveis

Na resposta do Rocket.Chat publicada, garantir política de incorporação equivalente a:

```http
Content-Security-Policy: frame-ancestors 'self' http://192.168.0.96:8080 http://cdti07:8080;
```

Essa diretiva permite o próprio site e as duas origens do Conecta, mantendo os demais sites bloqueados. Preservar as outras diretivas CSP existentes, como script-src, connect-src e style-src. Se já houver frame-ancestors em outra CSP, ajustar essa política também: múltiplas políticas são aplicadas conjuntamente, e adicionar uma segunda não libera uma restrição anterior mais severa.

Retirar o SAMEORIGIN conflitante apenas da resposta deste serviço. Não remover a proteção global de outros sites e não usar ALLOW-FROM, que é obsoleto. Não desativar toda a CSP. Não basta colocar headers no frontend Conecta: a correção precisa ocorrer na resposta do chat.

Exemplo parcial para Nginx atuando como reverse proxy, a ser incorporado à localização já existente do chat e revisado pela infraestrutura:

```nginx
# Somente no vhost/localizacao que publica mlchat.moveislinhares.com.br.
# Manter proxy_pass, WebSocket, timeouts, TLS e os demais headers existentes.
proxy_hide_header X-Frame-Options;
add_header Content-Security-Policy "frame-ancestors 'self' http://192.168.0.96:8080 http://cdti07:8080;" always;
```

O proxy_hide_header trata um header vindo do upstream; não elimina um add_header X-Frame-Options que o próprio Nginx acrescente. Se o SAMEORIGIN for gerado no Nginx, ajustar sua definição/inclusão de forma específica para este vhost. Não criar outra location / duplicada nem substituir a configuração inteira por esse exemplo.

Antes de usar add_header, revisar a herança da versão instalada do Nginx: acrescentar uma diretiva em outro contexto pode afetar a herança dos demais headers. Manter as proteções existentes efetivamente presentes e validar o resultado. O exemplo não foi aplicado ou testado contra a configuração real.

### 3. Revisar o painel Rocket.Chat, se ele gerar a restrição

Caminho nas versões documentadas: Manage/Gerenciar > Workspace > Settings/Configurações > General/Geral.

Revisar:
- Restrict access inside any Iframe.
- Options to X-Frame-Options.

Se for necessário desativar a restrição ampla do aplicativo para permitir incorporação externa, primeiro preparar a política frame-ancestors limitada no proxy de publicação. A proteção não deve ficar simplesmente desativada e aberta para qualquer site. Manter Enable Content-Security-Policy ativo. Nomes/localização podem variar conforme a versão; registrar a versão instalada.

Enable Receive e Receive Origins, em Iframe Integration, são necessários para o fluxo opcional de comandos/token do Conecta. Não são a correção do SAMEORIGIN nem requisito para mostrar o login manual. Se esse fluxo opcional for adotado, configurar a origem HTTPS exata do Conecta como origem de recebimento/envio e homologar separadamente. Não usar wildcard.

### 4. Validar e aplicar com retorno disponível

Fazer cópia da configuração vigente e registrar os valores anteriores das opções do aplicativo. Validar sintaxe do Nginx e aplicar reload controlado conforme o ambiente (serviço, container ou balanceador), sem assumir que é necessário reiniciar o servidor inteiro. Em erro, restaurar a configuração anterior e validar novamente. Não alterar o Zimbra, que o usuário já confirmou conseguir acessar.

## Critérios de aceite

1. A navegação do chat dentro do Conecta recebe a política frame-ancestors autorizando a origem usada, sem o bloqueio SAMEORIGIN conflitante.
2. O login do Rocket.Chat aparece dentro da aba do Conecta usando os endereços autorizados. Entrar com conta própria e verificar mensagens/permissões corretas.
3. Testar leitura, envio de mensagem, anexos e WebSocket. Preservar os headers de Upgrade/Connection do proxy e a conexão HTTPS/WSS existentes; o HAR analisado não comprova uma falha de WebSocket, portanto não alterá-los sem evidência.
4. Alternar para E-mail e voltar ao chat. Validar em desktop e em tela pequena.
5. Uma origem externa não autorizada continua impedida de incorporar o chat.
6. Se, após corrigir o header, o login retornar à tela inicial ou não mantiver sessão, analisar os cookies/SameSite e a política do navegador. Isso é uma segunda investigação; não concluir que remover SAMEORIGIN garante o fluxo inteiro.
7. Manter o acesso direto a https://mlchat.moveislinhares.com.br funcionando.

Conferência inicial de headers no Windows/PowerShell, sem exibir cookies e sem usar HEAD:

```powershell
curl.exe -sS -D - -o NUL "https://mlchat.moveislinhares.com.br/" | Select-String -Pattern '^HTTP/','^X-Frame-Options:','^Content-Security-Policy:'
```

O comando ajuda a conferir a resposta pública, mas não substitui o teste no navegador da empresa após limpar cache/atualizar a página, incluindo as respostas após autenticação. Se o comando receber um desafio da borda, comparar com a navegação real, sem desativar proteções indiscriminadamente.

## Retorno esperado da infraestrutura

- Versão do Rocket.Chat e camada que gerava SAMEORIGIN.
- Confirmação das origens liberadas e da política aplicada, sem segredos.
- Resultado de abertura/login no iframe e do bloqueio em origem não autorizada.
- Eventuais pendências de cookies, HTTPS, borda ou proxy.

## Referências oficiais

https://docs.rocket.chat/docs/general
https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Frame-Options
https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors
https://nginx.org/en/docs/http/ngx_http_headers_module.html
https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_hide_header
