# Homologação do Conecta 0.4.10

## O que aconteceu no Cloudflare

O Vite 5.4.21 gerou a pasta `dist` e o Cloudflare registrou `Success: Build command completed`. Na etapa seguinte, `npx wrangler deploy` tentou configurar o Vite automaticamente e exigiu Vite 6 ou superior. Os avisos de diretiva `use client` não interromperam a compilação. Esta versão atualiza o Vite para 6.4.6 e inclui configuração explícita para a prévia estática.

O Conecta instalado usa o servidor Python para entregar a interface, as rotas `/api` e o login. O PostgreSQL continua ligado ao Python. Para a homologação funcional, use **Cloudflare Access → Tunnel → Conecta no Windows**, com o banco de homologação no servidor.

## Liberar o teste completo

1. No Windows, confirme que o ambiente aponta para o banco `conecta_hml` e que o servidor de homologação está na porta 8081. Preserve a configuração local e faça o backup do banco antes de rodar `APLICAR_ATUALIZACAO.bat`. O cadastro reaproveita a tabela `records`; não há script SQL adicional. O reinício encerra as sessões abertas. Para backup, no SQL Shell use a sua conta administrativa para conferir o banco. Em um Prompt de Comando com as ferramentas do PostgreSQL no PATH, use `pg_dump -h 127.0.0.1 -U postgres -Fc -f conecta_hml_antes_048.dump conecta_hml` e confira o arquivo com `pg_restore --list conecta_hml_antes_048.dump`. Preserve também o backup de arquivos da instalação, inclusive a configuração local que guarda a chave do SMTP. Se precisar voltar a versão, pare o Conecta e restaure os arquivos do backup criado pelo atualizador. Em caso de recuperação de dados, restaure o dump primeiro em um banco novo para conferência.
2. Inicie o Conecta no mesmo servidor onde o `cloudflared` roda. Confirme a versão no PowerShell desse servidor:
   ```powershell
   (Invoke-RestMethod 'http://127.0.0.1:8081/api/version').version
   ```
   O retorno esperado é `0.4.10`. Se o túnel roda em outra máquina, use o IP interno do servidor e a porta de homologação no destino, com acesso pela rede interna restrito ao conector.
3. No Cloudflare One, em **Access controls → Applications**, crie ou confira o aplicativo **Self-hosted** para o hostname HTTPS de homologação. Configure uma política **Allow** com os e-mails do grupo de testes. As pessoas precisam dessa liberação para abrir tanto o login quanto o formulário de solicitação.
4. No painel Cloudflare, abra **Networking → Tunnels**, selecione o túnel e crie uma rota **Published application** com o mesmo hostname. Se o túnel roda no próprio servidor, configure **Service URL** como `http://127.0.0.1:8081`. Use o hostname que a empresa disponibilizar. O acesso externo usa HTTPS e o Conecta deve rodar com `INTRAWEB_SECURE_COOKIE=1`. Mantenha a porta 5432 restrita ao ambiente interno.
5. Abra o endereço HTTPS em uma janela privativa fora da rede, por exemplo via 4G. Confira a barreira do Access, depois o login do Conecta. Em uma conta de teste, solicite o cadastro e confirme que o login permanece bloqueado até a aprovação. Faça o teste negativo com uma conta que esteja fora da política do Access.

Para esses testes, o Worker criado pela integração Git não é necessário. A rota de homologação deve apontar ao Tunnel e o hostname escolhido não deve estar em uso por outro aplicativo. Nenhum token do Cloudflare, senha do PostgreSQL ou configuração SMTP deve entrar no Git.

Fontes: [Cloudflare Tunnel](https://developers.cloudflare.com/tunnel/get-started/) e [Aplicativos Self-hosted](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/).

## Prévia estática no Workers Builds, se a equipe usar

Para um Worker separado, configure:

| Campo | Valor |
| --- | --- |
| Diretório raiz | Pasta que contém `package.json` e `wrangler.preview.jsonc` |
| Build command | `npm run build` |
| Deploy command | `npx --yes wrangler@4.171.0 deploy --config wrangler.preview.jsonc` |

Ajuste o campo `name` do arquivo para o nome exato do Worker usado na configuração do Cloudflare. Faça uma simulação acrescentando `--dry-run` ao comando antes de publicar. O arquivo declara `dist` como ativos estáticos e dispensa a configuração automática do Vite. Ele mantém os endereços públicos padrão desativados. Qualquer uso remoto da prévia depende de uma rota dedicada, protegida pelo Access. Essa prévia só entrega os arquivos da interface. A validação de login, cadastro, PostgreSQL e SMTP usa a rota do Tunnel.

Fonte: [Ativos estáticos do Workers](https://developers.cloudflare.com/workers/static-assets/binding/).

## Solicitações de conta

- Sem uma conta no Conecta, clique em **Solicitar conta** na tela de login e informe nome, e-mail corporativo, usuário e uma senha exclusiva com pelo menos 12 caracteres.
- Em **Administração → Solicitações de conta**, a TI deve confirmar a identidade e o e-mail por um canal conhecido, selecionar os grupos de que a pessoa precisa e aprovar ou recusar. A fila está disponível a quem já tem o perfil **Administrador** no Conecta.
- A fila aberta é atualizada a cada 15 segundos. Faça o envio e consulte a fila usando o mesmo endereço de homologação. O formulário confirma quando a solicitação foi registrada e informa conflitos de usuário ou e-mail antes de retornar ao login.
- A aprovação libera a função **Colaborador**. Os grupos são selecionados pelo administrador e podem ficar em branco. A pessoa entra com os dados escolhidos no formulário.
- A fila não envia aviso automático por e-mail. Combine o retorno com o usuário pelo canal da TI. O e-mail preenchido no formulário deve ser confirmado durante a revisão.
- A aplicação guarda apenas o hash da senha. Quando a solicitação é decidida, a fila descarta o hash. Em caso de aprovação, ele é transferido para o cadastro definitivo.

## Validar a instalação do PWA

1. Em Chrome ou Edge em uma janela normal, abra o endereço HTTPS da homologação. Passe pelo Cloudflare Access e entre no Conecta.
2. Clique em **Instalar Conecta** no menu. Se o navegador apresentar a confirmação de instalação, aceite. Se aparecerem instruções, siga o caminho pelo menu do navegador. No iPhone ou iPad, use o Safari e **Compartilhar → Adicionar à Tela de Início**. Ative **Abrir como App da Web** se essa opção aparecer.
3. Feche a aba original, abra pelo novo ícone e confira se o Conecta inicia em uma janela de aplicativo. A autenticação pode ser solicitada novamente. Repita pelo 4G para validar a rota externa.
4. Com o aplicativo aberto, desative a conexão e tente recarregar. A tela **Sem conexão com o Conecta** deve aparecer. Acessos, dados e login dependem do servidor.

Os endereços internos HTTP por IP ou pelo nome do servidor servem para validar a aplicação. Use o HTTPS da homologação para validar a instalação no dispositivo.
