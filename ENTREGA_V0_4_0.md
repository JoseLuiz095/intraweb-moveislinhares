# Conecta 0.4.0 — entrega para homologação

A evolução foi implementada sobre o projeto recebido, preservando a autorização atual, favoritos, mural, calendário, tarefas e agente Windows. O pacote inclui fontes, dependências declaradas/lockfile, front compilado, testes, scripts de atualização e guias de implantação. Não contém configuração real, banco ou chaves.

## Resultado por requisito

| Área | Implementação | Evidência e limite |
| --- | --- | --- |
| Visual e mobile | Tema institucional, login animado, formulários/cards/menu responsivos | Build e testes de componentes aprovados; conferir layout em telas/dispositivos reais |
| PWA | Manifest, ícones, instalação assistida, modo standalone e página offline | Artefatos compilados/HTTP local; instalação em dispositivo e HTTPS real pendentes |
| Acesso externo | Guia e exemplo de proxy HTTPS | Origem atual HTTP 192.168.0.96:8080 / cdti07:8080; DNS/certificado/firewall externo não configurados nem testados |
| E-mail / Rocket.Chat | Menus separados, iframe/nova aba, adaptadores de autenticação e vínculo privado | Testes de permissão/token/origem aprovados; habilitação dos serviços e login real pendentes |
| SMTP | Formulário da referência, Reply-To, ativo, senha preservada/protegida, teste salvo e diagnóstico | Testes simulados aprovados; autenticação/envio/recebimento reais pendentes |
| Recuperação | Solicitação, token com hash/validade/uso único e troca de senha | Testes aprovados; depende de SMTP ativo, e-mail cadastrado, HTTPS e homologação no banco real |
| Pastas | Admin/grupos e personalização por usuário, conflito administrativo, ocultar/restaurar e favoritos preservados | Testes de autorização/isolamento/revisão aprovados; persistência e concorrência em PostgreSQL real pendentes |
| Organização | Segurar 3s, arrastar, animação e controles acessíveis | Pointer/hold e controles testados em React; toque/mouse físico pendentes |
| Atualização | Lista de cópia/publicação atualizada, sem DDL destrutivo, backup/rollback documentados | Scripts revisados; execução Windows e restauração reais pendentes |
| GitHub / servidor | Preparação e verificação de acesso/versionamento | main informa 0.3.19; acesso sem escrita; nada publicado ou implantado |

## Verificações executadas

- `npm run build`: aprovado.
- `node --test tests/*.test.mjs tests/*.test.js`: **104 aprovados**.
- `python3 -m unittest discover -s tests -q`: **166 aprovados**.
- `npm audit --omit=dev --json`: **0 vulnerabilidades de produção reportadas** na execução.
- Cobertura funcional relevante: autenticação/CSRF/recuperação, autorização por grupos, organização pessoal/administrativa e conflitos, favoritos, tokens privados/opt-in/expiração, origem/janela de iframe, bloqueio de vinculação por HTTP, SMTP salvo/inativo/senha preservada/STARTTLS/Reply-To/erros sem segredo, regressões de mural/tarefas/calendário.

Os testes de banco e serviços usam simulação. Testes React não comprovam dimensões renderizadas, arraste em celular ou instalação PWA. Nenhum e-mail real foi confirmado. Não há resultado de produção presumido a partir do build.

## Arquivos principais

| Arquivos | Alteração |
| --- | --- |
| access_folders.py; src/access-organizer.jsx/css | Regras de pastas, revisão, personalização e controles/gestos |
| connected_services.py; src/service-workspace.jsx/css | Integração separada e adaptadores Zimbra/Rocket.Chat |
| secret_store.py; smtp_service.py; configurar_smtp.py | Chave protegida, cadastro/envio/importação SMTP |
| server.py; preview.py | APIs/autorização/persistência e prévia isolada |
| src/email-settings.jsx/css | Cadastro SMTP e recuperação |
| src/main.jsx; src/access-home.jsx; src/integrated-services.jsx | Navegação, telas e organização |
| src/pwa-install.jsx; src/visual-theme.css; public/* | Instalação PWA, responsividade e identidade visual |
| src/auth-shell.jsx/css; src/login.jsx | Login animado da etapa 0.3.35 preservado |
| tests/*; .github/workflows/* | Novos cenários e verificação contínua |
| atualizar-local.ps1; PUBLICAR_CONECTA_GITHUB.bat; configuracao-local.exemplo.bat | Distribuição e configuração sem segredos |
| VERSION; package.json; package-lock.json; dist/* | Versão e compilação 0.4.0 |

A relação exata de arquivos novos/alterados comparados ao ZIP-base está em ARQUIVOS_ALTERADOS_0_4_0.txt. O diretório de trabalho conserva o nome de origem, mas VERSION e o pacote identificam 0.4.0.

## Componentes e referências

Mantidos React 18/Vite e o backend Python/PostgreSQL, com cryptography para Fernet. A etapa visual usa Motion 14.14.0 (MIT), Lucide React 1.86.0 (ISC) e Poppins 5.3.0 (OFL-1.1). As dependências foram compatibilizadas pelo build/testes; avisos/licenças estão em THIRD_PARTY_NOTICES.txt. Nenhuma nova biblioteca de drag-and-drop ou cofre externo foi adicionada nesta etapa.

TaskAssociados foi referência de comportamento do SMTP; o anexo é parcial e não foi executado. Protocolos Zimbra/Rocket.Chat foram verificados na documentação oficial, com URLs em SERVICOS_INTEGRADOS.md. Senhas pessoais desses serviços não são armazenadas. A chave administrativa Zimbra somente é configurada no ambiente protegido, se a empresa optar por habilitar Preauth; não existe login automático ativo sem essa configuração.

## Aplicação e ações da TI

1. Leia MIGRACAO_E_IMPLANTACAO_0_4_0.md e faça backup verificado do banco, aplicação/configuração e chave privada.
2. Extraia o ZIP em outra pasta e aplique na **homologação** com APLICAR_ATUALIZACAO.bat; confira /api/version = 0.4.0 e entre novamente.
3. Teste SMTP para José Luiz conforme SMTP_REUTILIZAR_AUTOMACAO.md na máquina da empresa; informe somente a categoria/código do erro, sem credenciais, se falhar.
4. Defina HTTPS do Conecta e libere/configure serviços com SERVICOS_INTEGRADOS.md. O link Zimbra já é conhecido; falta configurar o portal e os serviços, não descobrir um novo link de e-mail.
5. Homologue critérios reais listados nos guias, compare o repositório antes de publicar e use uma conta com escrita para GitHub/servidor. O pacote preparado não altera a instalação existente automaticamente.
