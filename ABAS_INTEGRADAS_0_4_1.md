# Conecta 0.4.1 — Zimbra e Rocket.Chat em abas internas

Escopo confirmado: Zimbra e Rocket.Chat. ChatGPT não faz parte desta entrega.

## O que foi adaptado

- Área central ampliada, com cabeçalho compacto e ajuda recolhida, para o sistema incorporado ocupar a maior parte da tela.
- Abas dos serviços já abertos, além das entradas E-mail e Rocket.Chat no menu lateral.
- Cada serviço autorizado é carregado na primeira abertura. Alternar entre e-mail, chat e outras páginas do Conecta oculta o painel sem recriar o iframe. Isso preserva o documento em memória durante a navegação interna, sem prometer que o serviço externo não encerre a sessão por sua própria política.
- Uma atualização completa do navegador, saída do Conecta, troca de usuário, perda de autorização ou falha de carregamento dos dados pode desmontar os painéis. A persistência da sessão externa continua dependendo dos cookies do serviço ou do vínculo já implementado.
- Abas com semântica acessível, foco e navegação por setas/Home/End. Painéis ocultos não participam da navegação por teclado.
- Retirada de autorização remove o painel; a organização visual não concede acesso. Usuário sem autorização recebe uma mensagem, sem iframe carregado.
- Rocket.Chat recebe permissão de uso de câmera/microfone/compartilhamento de tela no iframe, sujeita à autorização do navegador e à configuração do serviço. Não há concessão automática desses dispositivos nem garantia de chamadas sem homologação.

## O que a análise do Optidata comprovou

O HTML autenticado fornecido contém um iframe `external-app` para `https://moveislinhares.work.optidata.cloud/`. O código público analisado possui controle de aplicativos e referência à janela do iframe. A presença de um adaptador Tauri indica suporte opcional a aplicativo desktop; não é requisito para o iframe web observado.

A implementação do Conecta reproduz o comportamento de área incorporada com gerenciamento de abas, usando React existente. Não copia código proprietário, marcas, tokens, URLs de login automático ou credenciais do Optidata.

Os destinos do Conecta foram preservados:
- E-mail: https://correio.moveislinhares.com.br
- Rocket.Chat: https://mlchat.moveislinhares.com.br

Não foi substituído o correio corporativo pelo domínio do provedor observado no Optidata. A confirmação de que se trata da mesma caixa não autoriza reutilizar a autenticação da outra plataforma.

## Instalar a atualização

1. Faça o backup habitual da aplicação, configuração, banco e chave privada conforme MIGRACAO_E_IMPLANTACAO_0_4_0.md.
2. Extraia o ZIP 0.4.1 em pasta diferente da instalação. Feche a aplicação antiga e execute APLICAR_ATUALIZACAO.bat, escolhendo a pasta atual.
3. O atualizador preserva configuracao-local.bat e data. Não há nova dependência ou migração de banco nesta versão; o backend permanece o da 0.4.0.
4. Inicie pelo inicializador habitual, confira /api/version = 0.4.1 e entre novamente. Use Ctrl+F5 se necessário.
5. Abra E-mail e Rocket.Chat pelo menu. As abas aparecem conforme a primeira abertura. Alterne entre elas e o início; confira que a página externa não é recarregada pela troca interna.

## Dependências externas que permanecem

A interface de abas não contorna X-Frame-Options, CSP, bloqueio Cloudflare ou políticas de cookies. Na consulta anterior deste ambiente, o chat devolveu um desafio Cloudflare 403 com SAMEORIGIN; isso precisa ser investigado na infraestrutura, sem presumir que seja a resposta do Rocket.Chat autenticado.

O Conecta informado ainda usa http://192.168.0.96:8080 / http://cdti07:8080. A abertura manual pode ser utilizada se os serviços permitirem. A vinculação/reutilização de tokens permanece bloqueada pelo endereço HTTP de rede. Para autenticação integrada, configure HTTPS do Conecta e as liberações administrativas de cada serviço conforme SERVICOS_INTEGRADOS.md. Não use wildcard nem desative políticas globalmente para imitar o resultado visual.

O iframe continua sujeito às políticas dos serviços mesmo usando o mesmo formato do Optidata. Não foi confirmado login real, manutenção de sessão, chamadas ou comportamento de cookies nesta entrega.

## Validação

Build Vite e 106 testes JavaScript aprovados. Novos testes verificam manutenção da mesma instância de iframe ao alternar módulos/voltar ao início, desmontagem por retirada de autorização e navegação acessível. Os testes anteriores de integração verificam envio de token apenas à janela/origem esperada, ausência de vinculação pelo HTTP de rede e alternativa manual.

O backend não foi alterado nesta versão. A suíte Python da 0.4.0 teve 166 testes aprovados; não foi repetida nesta alteração de frontend. Testes de componentes não substituem validação em navegador/celular nem serviços reais. A política do ambiente impediu abrir a prévia local no navegador nas etapas anteriores, e não foi tentado contorná-la.

Nada publicado no GitHub nem implantado no servidor da empresa. A versão principal remota anteriormente consultada era 0.3.19 e o acesso disponível era somente leitura; compare o estado remoto e a instalação antes de publicar.

## Arquivos desta alteração

Novos: src/service-tabs.jsx, src/service-tabs.css, tests/service-tabs.test.mjs e este guia.
Alterados: src/main.jsx, src/service-workspace.jsx/css, VERSION, package.json, package-lock.json, scripts de atualização/publicação, notas e dist. Relação completa comparada ao pacote 0.4.0 em ARQUIVOS_ALTERADOS_0_4_1.txt.
