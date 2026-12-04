# Conecta 0.3.35 — refinamento visual

## Entrega desta etapa

Visual alinhado às referências https://www.moveislinhares.com.br/ e https://mloportunidades.moveislinhares.com.br/, conferidas em 02/12/2026. Foram observados amarelo institucional, vermelho, superfícies claras, hierarquia de títulos e Poppins no portal de oportunidades. O logotipo de cabeçalho veio do asset público do próprio site: https://moveislinhares.vteximg.com.br/arquivos/logo-header-ml.png?v=638370255709970000.

- Login com cabeçalho da marca, composição em duas áreas no desktop e empilhamento no celular; animação de conexões entre acessos, mural e agenda; entrada progressiva; opção de pausar; respeito a movimento reduzido e pausa da cena quando a aba perde visibilidade.
- Formulário com indicação de carregamento, bloqueio de submissões repetidas enquanto aguarda, controle para mostrar/ocultar senha, mensagem de erro anunciada e botão de recuperação existente.
- Recuperação e troca de senha usam a mesma apresentação do login, mantendo os endpoints e fluxos existentes.
- Refinamento de menu, cabeçalhos, cartões, tabelas administrativas, formulários, foco, espaçamento e contraste. E-mail SMTP e serviços receberam o mesmo padrão de controles, ícones e tipografia. O comportamento de salvar SMTP antes de testar permanece.
- Fonte local: não há requisição ao Google Fonts ou CDN para a apresentação. Bibliotecas são compiladas no pacote; chunks de React e Motion separados para cache e redução do arquivo principal. MIME de fontes acrescentado ao servidor Python.
- Versão identificada como 0.3.35 em VERSION, package.json e rodapé.

## Componentes prontos utilizados

| Componente | Versão | Origem | Licença | Aplicação |
|---|---|---|---|---|
| Motion | 14.14.0 | https://github.com/motiondivision/motion | MIT | Entrada progressiva, preferência por movimento reduzido; LazyMotion com domAnimation |
| Lucide React | 1.86.0 | https://github.com/lucide-icons/lucide | ISC | Ícones consistentes no menu, login e serviços |
| Fontsource Poppins | 5.3.0 | https://github.com/fontsource/fontsource | Fonte OFL-1.1 | Tipografia local nos pesos 400, 500, 600 e 700 |
| React Test Renderer | 18.3.1 | https://github.com/facebook/react | MIT | Somente desenvolvimento: testes de interação |

Compatibilidade React 18 conferida nos metadados dos pacotes. Motion e Lucide apresentavam atualização recente nos metadados consultados. `npm audit --omit=dev --json` retornou zero vulnerabilidades conhecidas de produção na consulta desta etapa; isso não constitui auditoria de segurança completa. Licenças de distribuição e dependências registradas em THIRD_PARTY_NOTICES.txt. Não foi importado código de templates ou scripts arbitrários dos repositórios.

## Arquivos principais

Novos: src/login.jsx, src/auth-shell.jsx, src/auth-shell.css, src/visual-theme.css, src/assets/linhares-oficial.png, tests/login-interaction.test.mjs, THIRD_PARTY_NOTICES.txt e este guia.

Ajustados: src/main.jsx, src/email-settings.jsx, src/integrated-services.jsx, src/integrated-services.css, server.py (MIME de fontes), package.json, package-lock.json, vite.config.js, VERSION, index.html, public/manifest.webmanifest, atualizar-local.ps1, ACOMPANHAMENTO_EVOLUCAO.md e dist compilado.

## Validação

- Build Vite concluído. Há avisos de diretivas `use client` dos pacotes React ignoradas no bundle Vite; não impediram a compilação. Os chunks finais ficaram abaixo de 500 kB cada.
- 97 testes JavaScript aprovados, incluindo 4 testes novos de interação do login: contrato de envio e bloqueio de duplicidade; mostrar/ocultar senha e comando de recuperação; mensagem de erro e liberação de nova tentativa; pausar e retomar a animação.
- 143 testes Python aprovados.
- Navegador da verificação bloqueou o endereço da prévia local por política de acesso. Layout, animação e acessibilidade visual precisam de revisão na instalação do usuário, inclusive em celular. Testes de componentes são simulados e não representam autenticação real em PostgreSQL.
- Não houve publicação no GitHub, implantação em servidor ou novo envio SMTP nesta etapa.

## Atualizar na instalação de testes

1. Faça backup do PostgreSQL e dos arquivos da instalação. Preserve configuracao-local.bat e, se já configurada, a chave CONECTA_SMTP_KEY.
2. Extraia o ZIP em uma pasta diferente da instalação atual.
3. Feche a janela do servidor e execute APLICAR_ATUALIZACAO.bat do pacote; informe a pasta da instalação atual. O atualizador faz backup dos arquivos substituídos e preserva a configuração local. O backup do banco é responsabilidade da operação.
4. Reabra a aplicação, pressione Ctrl+F5 e confira a versão 0.3.35. Saia da sessão para conferir o novo login. O reinício invalida as sessões, conforme o comportamento existente.
5. Confira em tela pequena e desktop: login, foco com teclado, mostrar senha, erro de credencial, animação pausada, preferência de movimento reduzido, recuperação, início, mural, serviços e SMTP. O teste real de recuperação depende de SMTP e URL configurados.
6. Para desenvolvimento: execute `npm ci`, `npm run build`, `node --test tests/*.test.mjs tests/*.test.js` e `python -m unittest discover -s tests -q` com os requisitos Python instalados.

A etapa visual não acrescenta tabelas. O pacote contém também os recursos de desenvolvimento das etapas anteriores, incluindo criação de password_resets na inicialização se ausente. Para recuperação de arquivos, feche o servidor e restaure a cópia anterior feita pelo atualizador. Qualquer restauração do PostgreSQL exige o backup e o procedimento operacional de banco; não há restauração automática do banco neste pacote.

## Pendências preservadas

SMTP real continua pendente; o último diagnóstico do usuário foi chave ausente/inválida. Não há confirmação de que a configuração local da chave ou o envio real foram concluídos. Pastas de acessos, conflitos administrativos, incorporação real de serviços, instalação do PWA e acesso externo continuam sujeitos às pendências descritas em ACOMPANHAMENTO_EVOLUCAO.md. Esta entrega não declara a conclusão de todas as melhorias do projeto original.
