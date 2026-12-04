# Conecta 0.4.3 — tela enxuta e diagnóstico do chat

Removidas as faixas extras acima dos serviços: título duplicado, Aplicativo integrado, Abrir dentro do Conecta, Recarregar, ajuda em linha e Fechar visualização. Permanecem as abas e o serviço, aproveitando a altura disponível. As opções ocasionais (nova aba, ajuda e vínculo opcional do Rocket.Chat) ficam num menu de três pontos junto às abas, fechado por padrão e sem criar uma linha adicional. Erros reais continuam visíveis. A tela cheia do navegador pode ser atualizada normalmente pelo usuário.

A estrutura do painel usa o espaço restante abaixo do cabeçalho móvel sem reservar a altura das barras antigas. Nenhuma senha, token, regra SMTP, banco, pasta ou autorização foi alterada. Os dois módulos continuam disponíveis para usuários autenticados conforme a 0.4.2, com login Zimbra na própria tela.

O usuário confirmou acesso ao Zimbra. O HAR recebido mostra o Rocket.Chat respondendo HTTP 200 a navegações de iframe, com X-Frame-Options SAMEORIGIN. A correção desse bloqueio deve ser aplicada pela infraestrutura no serviço/proxy, não pelo frontend Conecta. O guia LIBERACAO_ROCKETCHAT_INFRA.md contém evidência sanitizada, origens, alterações e critérios de aceite. Não foi aplicado nenhum ajuste no servidor externo, e não se declara o chat funcionando.

Validação: build e 108 testes JavaScript aprovados. O novo teste verifica ausência das barras e opções fechadas por padrão; os demais testes verificam iframe persistente, sessões privadas, login direto e regressões do frontend. Os 168 testes Python da 0.4.2 não foram repetidos, pois o backend não foi alterado. Não houve teste visual em navegador real/celular nesta etapa. O HAR original não foi incluído na distribuição por poder conter dados de sessão.

Atualização: faça o backup habitual, extraia em outra pasta, feche a versão antiga e execute APLICAR_ATUALIZACAO.bat escolhendo a instalação atual. Confirme /api/version = 0.4.3 e atualize o navegador com Ctrl+F5. Sem migração de banco nem dependência nova. Configuração privada e dados preservados pelo procedimento existente. Nada publicado ou implantado nesta entrega.

Arquivos alterados: src/service-workspace.jsx/css, src/service-tabs.css, src/main.jsx (identificação do modo de serviço e versão), tests/service-workspace-interaction.test.mjs, VERSION/package.json/package-lock.json, atualizador/publicador, notas e dist. Inventário em ARQUIVOS_ALTERADOS_0_4_3.txt.
