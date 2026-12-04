# Conecta 0.4.2 — serviços padrão e login Zimbra direto

## Resultado

Corrigida a mensagem “Este serviço ainda não foi disponibilizado para seu usuário”: E-mail e Rocket.Chat passam a estar disponíveis para todos os usuários Conecta autenticados/ativos, sem precisar de Acessos ou grupos específicos. Essa alteração de regra foi confirmada expressamente pelo usuário. Os demais acessos continuam respeitando as permissões administrativas anteriores.

Removido o campo Conta Zimbra vinculada da administração e desativada a pré-autenticação Zimbra. O usuário entra no próprio serviço incorporado. O Conecta não solicita nem grava a senha pessoal do Zimbra. O e-mail para recuperação de senha Conecta continua existindo e mantém sua finalidade.

Abas internas da 0.4.1 preservadas. Rocket.Chat continua com login manual padrão e opção de token cifrado, somente quando a integração externa estiver habilitada e o usuário optar por ela em HTTPS.

## Atualizar

Faça backup dos arquivos, configuração, chave privada e PostgreSQL conforme MIGRACAO_E_IMPLANTACAO_0_4_0.md. Extraia o ZIP em outra pasta, feche o servidor antigo e execute APLICAR_ATUALIZACAO.bat escolhendo a instalação atual. Confira /api/version = 0.4.2, entre novamente e atualize o navegador com Ctrl+F5.

Não há nova dependência, migração manual, exclusão de registros ou necessidade de recadastrar usuários. O atualizador preserva configuracao-local.bat e data. A inicialização do backend continua usando o esquema idempotente já existente. Não copie uma configuração privada do pacote sobre a sua: o pacote não contém configuração real.

## Arquivos e validação

Alterados: connected_services.py, server.py, src/integrated-services.jsx, src/service-workspace.jsx, src/main.jsx, configuracao-local.exemplo.bat, testes de serviços, versão/build e guias. Listagem completa em ARQUIVOS_ALTERADOS_0_4_2.txt. Sem mudanças nas regras SMTP, favoritos ou pastas.

Build aprovado; 107 testes JavaScript e 168 testes Python aprovados. Testes cobrem disponibilidade sem catálogo, domínios de destino fixos, exigência de autenticação, Zimbra sem vínculo/Preauth, privacidade dos tokens Rocket.Chat, bloqueio de conta desativada e regressões existentes. Testes de banco/serviços usam simulação; testes de UI usam componentes React.

Não houve validação de login real, cookies, iframe em navegador/celular, atualização Windows, PostgreSQL real ou liberações Cloudflare/CSP do ambiente da empresa. Nada publicado ou implantado. A correção remove a restrição do Conecta; restrições externas continuam conforme SERVICOS_INTEGRADOS.md.
