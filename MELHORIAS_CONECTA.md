# Sugestões e próximos passos do Conecta

## Usar o portal na versão 0.4.6

1. Faça backup da instalação e do PostgreSQL. Extraia o pacote em outra pasta e execute `APLICAR_ATUALIZACAO.bat`, indicando a instalação atual. A atualização usa o cadastro SMTP existente e dispensa migração manual.
2. Entre como administrador. Em **Administração → E-mail SMTP → Cadastro de e-mail**, informe **Destinatário das sugestões de melhoria** e salve. Use a caixa da equipe que fará a triagem.
3. Entre com uma conta de colaborador, clique em **Sugerir melhoria** no canto inferior direito para abrir o card e envie um relato de homologação. Confirme o recebimento na caixa da equipe. O envio usa o SMTP ativo e inclui a identificação do autor obtida da sessão.
4. Abra E-mail e Rocket.Chat pelo menu lateral. A faixa superior destacada foi removida e os painéis continuam montados ao alternar entre os serviços. O menu de opções fica no canto inferior direito.
5. Confira a visualização em telas pequenas. A abertura incorporada do Rocket.Chat depende da liberação descrita em `LIBERACAO_ROCKETCHAT_INFRA.md`.

O destinatário começa em branco para a administração escolher a caixa correta. Se faltar configuração ou a entrega falhar, o formulário mantém o texto enquanto a página estiver aberta, inclusive ao fechar e reabrir o card. O portal envia o relato por e-mail e usa a caixa de destino como registro nesta versão. A aplicação limita a cinco tentativas por conta a cada dez minutos.

## Levantamento priorizado

| Prioridade | Melhoria proposta | Valor para a operação |
| --- | --- | --- |
| Alta | Publicar o Conecta em HTTPS com origem definida pela infraestrutura e validar o Rocket.Chat incorporado | Consolidar o endereço de acesso e viabilizar a homologação dos serviços e do PWA |
| Alta | Painel administrativo de saúde com status do banco, SMTP e serviços integrados | Distinguir indisponibilidade, falha de envio e bloqueio de incorporação |
| Alta | Histórico de sugestões com protocolo, responsável e status, além de fila de envio com tentativas controladas | Acompanhar a triagem e recuperar notificações que falharam |
| Média | Busca rápida no catálogo de acessos por nome, categoria ou apelido, respeitando os grupos | Encontrar sistemas com menos cliques |
| Média | Revisão da experiência móvel, incluindo menu, formulários administrativos, calendário e instalação do PWA | Facilitar o uso recorrente em telas pequenas |
| Média | Histórico de alterações administrativas em permissões, grupos e configurações | Identificar quem alterou um acesso e quando |
| Média | Homologação antes de atualizar, com roteiro de validação e restauração de backup | Reduzir o tempo de recuperação quando uma atualização falhar |

Sugestões para organizar a execução: começar pela origem HTTPS e pela liberação do chat, depois medir os relatos recebidos e usar o volume real para definir a prioridade do painel de triagem.

## Validação

Na versão 0.4.6, compilei o frontend e executei 109 testes JavaScript. O backend usa a mesma implementação da versão 0.4.4, que passou em 170 testes Python com SMTP simulado. A instalação no Windows, a inspeção visual em dispositivo real e o recebimento por SMTP ainda precisam de homologação no ambiente da empresa.
