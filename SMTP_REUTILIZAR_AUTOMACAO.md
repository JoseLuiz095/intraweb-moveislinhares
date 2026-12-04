# SMTP reutilizado — configuração e teste 0.4.0

## Referências realmente examinadas

O pacote `scripts(5).zip` contém a automação e seu `.env`; foram identificadas as chaves SMTP_SERVER, SMTP_PORT, EMAIL_REMETENTE, EMAIL_USUARIO_SMTP e EMAIL_SENHA. O Conecta pode importar somente esses campos. O remetente e o usuário continuam sendo os existentes, sem copiar lista de destinatários ou assunto da automação. O `.env` e suas credenciais não estão neste pacote.

O arquivo `TaskAssociados_Configuracao_Email.zip` contém trechos C# de configuração, envio e teste, não uma solução completa executável. A análise confirmou uso de System.Net.Mail.SmtpClient, credenciais autenticadas, EnableSsl (STARTTLS na porta 587), remetente/Reply-To, configuração ativa salva no banco, proteção da senha por DataProtection e senha vazia para preservar o valor anterior. Não foi possível compilar/executar esse projeto isoladamente nem repetir sua conexão SMTP. O sucesso relatado pelo usuário não comprova que o computador do Conecta alcance o mesmo servidor.

Foram adaptados os comportamentos à base Python existente, sem adicionar um backend .NET: cadastro, recarregar, estado salvo, Reply-To, ativo, senha cifrada, diagnóstico seguro e teste usando somente o cadastro salvo. STARTTLS na porta 587 equivale ao modo informado pela referência; TLS direto na 465 continua uma opção distinta. A imagem de referência não autoriza trocar automaticamente conta, remetente ou servidor por outra conta.

José Luiz é **destinatário** do teste: `jose.luiz@moveislinhares.com`, conforme confirmação. Não foi alterado para `.com.br` nem usado como conta de envio. Confira a grafia no ambiente antes de enviar caso o destinatário real tenha mudado.

## Primeiro teste no servidor onde a automação funciona

Extraia o projeto e execute no CMD da máquina que roda o Conecta, substituindo o caminho pelo arquivo local real:

```bat
py -3 -m pip install -r requirements.txt
py -3 configurar_smtp.py --arquivo-env "C:\CAMINHO_DOS_SCRIPTS\.env" --somente-testar --testar-para jose.luiz@moveislinhares.com
```

Envia uma única mensagem usando chave temporária em memória, sem alterar banco ou arquivo original. Sucesso significa aceitação pelo SMTP; confirme o recebimento e spam. Não cole senha nem arquivo .env em mensagens.

A tentativa anterior neste ambiente falhou na resolução DNS antes de autenticar. Nenhum envio real foi confirmado. É necessário executar esse teste na rede da empresa.

## Configurar pelo formulário

1. Faça backup e aplique em homologação conforme MIGRACAO_E_IMPLANTACAO_0_4_0.md.
2. Inicie pelo inicializador habitual. Se já existir `CONECTA_SMTP_KEY`, preserve-a. Sem chave de ambiente, a aplicação cria `data\secrets\platform.key` com acesso restrito. Ela deve entrar no backup seguro, separada do banco. No Windows, confira as ACLs com a conta real do serviço; se a proteção não puder ser criada, a tela informa o bloqueio e não grava senha sem proteção.
3. Entre como administrador em E-mail SMTP/Cadastro de e-mail. Preencha servidor e conta existentes, porta 587 e STARTTLS conforme a automação. Nome do remetente é um nome de apresentação; não precisa ser outro e-mail. Preencha Reply-To apenas se necessário e mantenha Cadastro ativo.
4. Deixe senha vazia para conservar a já cadastrada; para o primeiro cadastro, informe a senha localmente. Clique Salvar cadastro e confira estado e data de alteração. A API nunca devolve a senha cifrada ou em texto.
5. Envie o teste para o destinatário indicado. Enquanto houver alterações pendentes ou cadastro inativo/não salvo, o teste é bloqueado. O teste usa exatamente a configuração salva; não tenta servidores ou contas alternativos silenciosamente.

O endereço público HTTPS do Conecta é **opcional para o teste SMTP**. Ele deve ser a origem futura do portal, não o correio; é obrigatório para links de recuperação. Hoje o portal informado é HTTP em 192.168.0.96:8080 / cdti07:8080, portanto não preencha um endereço de correio ou domínio fictício como se fosse HTTPS do Conecta.

## Importar a configuração existente para o cadastro

Use a mesma conta Windows e chave/caminho utilizados pelo servidor Conecta:

```bat
call configuracao-local.bat
py -3 configurar_smtp.py --arquivo-env "C:\CAMINHO_DOS_SCRIPTS\.env"
```

Exige DATABASE_URL válido e tabela records da instalação. Não substitui SMTP já cadastrado; para substituição deliberada, use `--substituir`. O importador sempre aplica o padrão STARTTLS da automação. Depois confira o cadastro administrativo. `--url-publica "https://DOMINIO_REAL_DO_CONECTA"` é opcional, somente quando esse endereço estiver definido e funcionando.

## Como interpretar falhas

| Resultado | Verificar no servidor Conecta |
| --- | --- |
| Não configurado / não salvo | Salvar e conferir a mensagem junto ao botão; não houve tentativa de conexão |
| Proteção da senha indisponível | Permissão da pasta privada, conta executora, chave de ambiente válida e chave original do cadastro |
| DNS | Resolução do hostname SMTP nesse computador; compare com a máquina da automação |
| Timeout / conexão | Host, porta, firewall, rota e antivírus; não é prova de senha incorreta |
| TLS | STARTTLS versus TLS direto e certificado válido; não desativar validação |
| Autenticação / 535 | Conta, senha atual, política SMTP/AUTH e permissão da conta |
| Remetente recusado | Permissão da conta para enviar pelo endereço configurado |
| Destinatário recusado | Endereço e política do servidor de destino |
| Aceito, mas não chegou | Caixa de spam, fila e rastreamento no servidor; aceitação não garante entrega final |

As mensagens não reproduzem a resposta bruta do servidor SMTP, pois ela pode conter dados sensíveis. Quando disponível, exibem apenas categoria e código numérico.

## Recuperação de senha

Cada usuário precisa de seu e-mail administrativo cadastrado e único. O link vai para esse e-mail, não para o destinatário do teste. A origem HTTPS salva no SMTP precisa apontar para o Conecta. Tokens aleatórios são armazenados somente por hash no PostgreSQL, expiram em 30 minutos, valem uma vez e invalidam sessões Conecta após troca. O fluxo retorna resposta genérica para não revelar contas. Sem SMTP ativo ou URL pública, o envio da recuperação não está operacional, ainda que o formulário esteja disponível.

Testes automatizados cobrem o fluxo, permissões, preservação/cifra, STARTTLS antes de autenticar, Reply-To, ativo, diagnóstico sem segredos, expiração/uso único e mudança de senha/e-mail. SMTP, entrega, PostgreSQL e Windows reais continuam pendentes de homologação.
