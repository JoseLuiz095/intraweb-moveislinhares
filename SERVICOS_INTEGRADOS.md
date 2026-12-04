# Serviços integrados — regra vigente na versão 0.4.2

## Disponibilidade e autenticação

Conforme decisão do usuário, E-mail e Rocket.Chat são módulos nativos disponíveis por padrão para todos os usuários autenticados e ativos do Conecta. Não precisam de registros no cadastro Acessos, vínculo por grupo ou campo de conta Zimbra no cadastro de usuários. Isso não libera os demais acessos nem altera seus públicos, grupos, favoritos e organização pessoal.

- Zimbra: https://correio.moveislinhares.com.br
- Rocket.Chat: https://mlchat.moveislinhares.com.br

Cada pessoa entra com suas próprias credenciais no serviço aberto na aba interna. A disponibilidade do menu não autentica a pessoa no serviço e não concede permissões internas do Zimbra/Rocket.Chat. O login Conecta continua obrigatório e a troca de senha inicial continua exigida quando marcada.

## Zimbra

O campo Conta Zimbra vinculada foi removido da administração. O Conecta não usa mais mapeamento administrativo, e-mail de recuperação ou chave de domínio para entrar no Zimbra. Variáveis antigas CONECTA_ZIMBRA_* não habilitam pré-autenticação nesta versão. Dados de vínculo antigos, se existentes no banco, são preservados sem uso e não são retornados pela API de usuários.

Entre com usuário e senha na própria página do Zimbra dentro do iframe. A senha pessoal de e-mail não é solicitada nem salva pelo Conecta. Uma sessão já existente poderá ser reutilizada conforme os cookies do Zimbra e as políticas do navegador. O Conecta não consegue preencher ou ler o formulário de outro domínio. Não precisa gerar, enviar ou recadastrar uma chave Preauth para esta implementação.

## Rocket.Chat

A abertura manual também é padrão e não exige habilitar a API de autenticação. Entre na tela do Rocket.Chat incorporado. Se a integração opcional de token da versão anterior estiver configurada, ela continua disponível em HTTPS mediante consentimento por usuário; não é necessária para abrir o serviço.

Para usar essa opção, configure no administrador Rocket.Chat as opções de Iframe Integration (Enable Receive e origens de recebimento/envio) conforme a versão instalada, limitadas à origem HTTPS do Conecta. Habilite CONECTA_ROCKET_IFRAME_ENABLED=1 no ambiente privado do Conecta somente após configurar o serviço. A senha fornecida para esse fluxo é transmitida ao Rocket.Chat sem persistência no Conecta; somente o token opt-in fica cifrado por usuário e com validade limitada. Um usuário não pode recuperar o vínculo de outro.

Esquecer vínculo apaga o token guardado no Conecta. Use Sair no próprio serviço para encerrar seus cookies/sessões externas, especialmente em computador compartilhado. Encerrar o Conecta fecha os painéis, mas não revoga automaticamente sessões dos outros sistemas.

## Incorporação e rede

Os endereços atuais do Conecta informados são http://192.168.0.96:8080 e http://cdti07:8080. A abertura manual do iframe pode ocorrer por esses endereços, se o destino permitir. A vinculação opcional por token continua exigindo HTTPS no Conecta.

A correção 0.4.2 elimina o bloqueio local por ausência de acesso cadastrado. Ela não contorna X-Frame-Options, CSP frame-ancestors, cookies ou desafios de proteção do provedor. Em diagnóstico anterior daqui, o Rocket.Chat retornou uma resposta Cloudflare 403 com SAMEORIGIN; não foi comprovado se a mesma resposta ocorre no navegador da empresa ou após autenticação.

Para operar em iframe, permita a origem real do Conecta nos serviços/proxies, preservando proteções para as demais origens. Não use wildcard nem remova globalmente CSP. Confira as respostas após login, redirecionamentos, cookies, anexos e permissões de dispositivos. Um iframe carregado não comprova autenticação. A opção de nova aba permanece disponível.

Para HTTPS e acesso externo, a TI precisa definir DNS, certificado confiável, proxy e liberações de rede. Não exponha a porta 8080 ou o PostgreSQL diretamente à Internet. Os guias de implantação e exemplo de proxy existentes continuam aplicáveis; as antigas instruções de vinculação de conta/preauth Zimbra foram substituídas por este documento.

## Homologação

1. Entre em uma conta Conecta ativa sem grupos e sem acessos Web cadastrados; abra E-mail e Rocket.Chat. Os módulos devem mostrar as páginas externas, sem a mensagem local de serviço não disponibilizado.
2. Faça login diretamente no Zimbra e no Rocket.Chat; confira a conta e os acessos próprios de cada sistema.
3. Alterne entre abas e início sem recarregar; confira manutenção do documento. Sessões externas podem expirar por política do próprio serviço.
4. Confira que usuários não autenticados não conseguem consultar a API de serviços. Usuário inativo ou obrigado a trocar senha continua bloqueado.
5. Confirme que acessos comuns restritos por grupo continuam restritos. Nenhum registro de acesso é criado automaticamente no banco.
6. Se houver vínculo Rocket.Chat opcional, teste isolamento, consentimento, esquecimento e conta Conecta desativada durante a conexão.

## Referências

https://developer.rocket.chat/docs/iframe-integration-sending-commands
https://developer.rocket.chat/v1-api/apidocs/login-with-username-and-password

A estrutura de iframe/abas foi implementada em React sem copiar código proprietário ou tokens do Optidata. A manutenção de sessão real nos serviços continua pendente de homologação no ambiente da empresa.
