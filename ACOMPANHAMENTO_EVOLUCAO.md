# Acompanhamento — Conecta 0.4.0 — 02/12/2026

## Base e decisões confirmadas

- Fonte recebida: conecta-atualizacao-local-v0.3.34(2).zip; a solicitação citava (1), que não está disponível para comparar. Versão visual intermediária entregue: 0.3.35. Pacote ZIP sem histórico Git local.
- Tecnologias preservadas: React 18/Vite, Python http.server, psycopg/PostgreSQL, JWT HttpOnly + CSRF + sessão em memória. Autorização de acessos por grupos/usuários ativos no servidor. Favoritos em access_activity.
- SMTP inicial reutiliza a conta existente da automação. José Luiz (`jose.luiz@moveislinhares.com`) é apenas destinatário dos testes. Imagem de outra conta é referência do cadastro, não uma troca autorizada de remetente.
- Usuário autorizou priorizar tokens/sessões em vez de guardar senhas pessoais e confirmou acesso administrativo a Zimbra e Rocket.Chat. Origem atual confirmada: `http://192.168.0.96:8080` / `http://cdti07:8080`; origem HTTPS ainda não definida.
- Alteração administrativa de pasta prevalece para aquele acesso; preferências pessoais de outros itens permanecem. Grupo retirado não pode ser contornado pela organização pessoal.

## Entregue em código

- Visual institucional e login animado da 0.3.35 preservados, com controle de pausa/reduced motion; fontes locais e licenças em THIRD_PARTY_NOTICES.txt.
- PWA com manifest, ícones, botão/instruções de instalação, service worker somente para página de indisponibilidade; sem cache de API/dados autenticados.
- Menus E-mail e Rocket.Chat separados, iframe manual e alternativa de nova aba conforme autorização. Adaptadores oficiais de Zimbra Preauth e Rocket.Chat REST/postMessage, desabilitados por padrão até liberação externa. Tokens Rocket.Chat cifrados por usuário com consentimento e limite de 8h; preferência de abertura Zimbra sem senha pessoal. Nenhuma chave Zimbra no banco/frontend. Vinculação não é oferecida pelo endereço HTTP da rede.
- Cadastro SMTP remodelado conforme referência TaskAssociados: ativo, Reply-To, recarregar, estado salvo/data, senha vazia preserva a anterior, teste salvo com tempo/diagnóstico sem resposta sensível. Chave local protegida automática quando não existe chave de ambiente; legado preservado.
- Recuperação de senha com hash de token aleatório, 30 minutos, uso único, resposta genérica, revogação de sessões, cadastro de e-mail administrativo e URL HTTPS controlada.
- Pastas compartilhadas e pessoais, mover/ordenar/ocultar/restaurar, revisão administrativa e versão para concorrência. Segurar 3 segundos, arrastar por pointer, modo de ajuste animado e controles por teclado. Persistência em records, sem migração destrutiva de favoritos.
- Atualizador e publicador incluem novos módulos, public/manifest/fonts e guias. Backup/retorno e configuração externa documentados.

## Evidências de validação

- Build Vite aprovado; versão 0.4.0.
- 166 testes Python aprovados, incluindo SMTP, recuperação, pastas, autorização/isolamento e serviços; PostgreSQL e SMTP substituídos por simulação.
- 104 testes JavaScript aprovados, incluindo gesto de 3 segundos, mover por pointer, controles acessíveis, login, cadastro SMTP e comunicação de token somente à janela/origem correta. São testes de componentes/lógica, sem navegador real.
- npm audit de dependências de produção: 0 vulnerabilidades conhecidas reportadas na execução. Isso não constitui auditoria completa de segurança.
- Resposta inicial pública do correio sem X-Frame-Options/CSP impeditivos observados; nenhuma validação de sessão autenticada ou de todas as respostas do Zimbra. Rocket.Chat autenticado não validado.
- Referência TaskAssociados lida e comparada em código; anexo contém trechos C#, sem solução completa para compilar/executar. Não foi reproduzido seu envio real.

## Bloqueios e próximos passos externos

1. Homologar no PostgreSQL real e Windows da empresa: backup/restauração, permissões da chave, instalação/atualização e regressões. Nesta máquina não há servidor PostgreSQL nem PowerShell para validar esses ambientes.
2. Executar o teste SMTP no servidor onde a automação funciona e confirmar recebimento em José Luiz. Tentativa anterior daqui falhou em DNS antes da autenticação; nenhum envio real confirmado.
3. Definir HTTPS/DNS/proxy/certificado e política de acesso externo. Endereços atuais são internos/HTTP. Não houve teste pela rede externa.
4. Configurar iframe/cookies e integração nos administradores dos serviços. Zimbra: chave de domínio privada e vínculo administrativo por conta; Rocket.Chat: origem/iframe/API. Não enviar segredos no chat. Homologar contas distintas, 2FA e revogação.
5. Validar layout e interação real em desktop, Android e iOS, instalar PWA via HTTPS e verificar offline. A abertura da prévia local em navegador foi bloqueada pela política do ambiente; não se tentou contornar esse bloqueio.
6. Publicar após comparar main com a base recebida: o repositório JoseLuiz095/intraweb-moveislinhares informa VERSION 0.3.19; acesso disponível pull=true/push=false e GitHub CLI sem autenticação. Nenhum commit/push/release/implantação realizado.

Próxima operação recomendada: aplicar o pacote numa cópia de homologação da instalação e executar o teste SMTP local. Procedimentos: MIGRACAO_E_IMPLANTACAO_0_4_0.md, SMTP_REUTILIZAR_AUTOMACAO.md e SERVICOS_INTEGRADOS.md.


## Continuidade 0.4.1 — abas internas (02/12/2026)

Usuário confirmou Zimbra e Rocket.Chat (a referência a ChatGPT foi corrigida). HTML autenticado do Optidata comprovou iframe comum para domínio próprio do provedor; referências de autenticação do anexo não foram copiadas. Implementados ServiceTabs, manutenção do iframe ao alternar módulos/início, remoção por autorização e painel central compacto. Build e 106 testes JS aprovados; backend sem mudanças, suíte Python anterior não repetida. Não houve teste autenticado dos serviços, atualização Windows, navegador/celular, publicação ou implantação. Próximo passo operacional: homologar 0.4.1 e configurar HTTPS/incorporação dos destinos existentes com SERVICOS_INTEGRADOS.md. Leia ABAS_INTEGRADAS_0_4_1.md para limites e procedimento.


## Continuidade 0.4.2 — serviços para todos (02/12/2026)

Usuário confirmou disponibilidade padrão dos dois serviços a todos os usuários autenticados. Eliminada dependência de catálogo/grupos somente para E-mail/Rocket.Chat; catálogo e demais regras de acesso mantidos. Removido campo administrativo Zimbra e desligada pré-autenticação; credenciais entram no próprio serviço. Dados legados preservados sem uso/retorno na API. Build, 107 testes JS e 168 Python aprovados, com backend/serviços simulados. Guia vigente SERVICOS_INTEGRADOS.md substitui instruções antigas de Preauth. Publicação/implantação e homologação real continuam pendentes. Nova entrega 0.4.2.


## Continuidade 0.4.3 — 02/12/2026
Usuário confirmou Zimbra funcionando e pediu redução das barras. Removidos os controles redundantes, opções em menu junto às abas, área central usa altura restante. Build e 108 testes JS aprovados; backend não alterado, Python não repetido. HAR da empresa comprova chat HTTP 200 com SAMEORIGIN em requisições iframe cross-site, substituindo a hipótese anterior de Cloudflare para essa captura. Guia sanitizado LIBERACAO_ROCKETCHAT_INFRA.md entregue para a equipe de infraestrutura; nenhum servidor externo alterado. Login/cookies/celular após liberação seguem pendentes.
