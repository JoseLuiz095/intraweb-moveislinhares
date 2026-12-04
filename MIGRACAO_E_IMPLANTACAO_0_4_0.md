# Atualizar para 0.4.0 preservando dados

## Antes de aplicar

Base examinada: ZIP 0.3.34 recebido, cujo arquivo local termina em `(2).zip`. A solicitação citava `(1).zip`; não foi possível comparar um segundo arquivo ausente. A versão visual intermediária foi 0.3.35. O repositório `JoseLuiz095/intraweb-moveislinhares`, branch `main`, informa VERSION 0.3.19 na consulta de 02/12/2026. Não assumir que ele ou a instalação `192.168.0.96:8080` já contém esta entrega. Consulte `/api/version` na instalação e compare os arquivos antes de atualizar/publicar.

1. Separe uma instalação e uma cópia do PostgreSQL para homologação. Registre pasta atual, versão e conta Windows que executa o Python. O servidor atual usa uma única instância/processo; sessões e limites de tentativas são em memória.
2. Faça backup verificado do PostgreSQL. Use o procedimento existente da TI. Exemplo com nomes a substituir, senha solicitada de forma interativa:

   ```cmd
   pg_dump -h HOST_DO_BANCO -p 5432 -U USUARIO_DO_BACKUP -d NOME_DO_BANCO -W -Fc -f C:\BackupProtegido\conecta-antes-0.4.0.dump
   pg_restore --list C:\BackupProtegido\conecta-antes-0.4.0.dump
   ```

   Listar o arquivo não substitui testar a restauração em um banco separado. Não use comandos de limpeza/restauração sobre a produção como teste.
3. Guarde a pasta da aplicação e a configuração privada `configuracao-local.bat`, além de `github-atualizacao.json`, se existente. Preserve ACLs e acesso restrito. **O backup de arquivos do atualizador não substitui o backup do banco e dos segredos.**
4. Proteja e copie separadamente a chave existente `CONECTA_SMTP_KEY`, ou o arquivo `data\secrets\platform.key` (ou caminho definido em `CONECTA_SECRET_KEY_PATH`). A chave é necessária para ler a senha SMTP e tokens salvos. Copie também a configuração Zimbra privada, se habilitada. Não coloque esses arquivos no ZIP público/Git.
5. Encerre o servidor antigo antes de aplicar. O atualizador confere a porta padrão/configurada e recusa atualizar com ela ocupada.

## Aplicação e banco

Extraia o ZIP completo em uma pasta diferente da instalação. Execute `APLICAR_ATUALIZACAO.bat` e selecione a pasta atual que contém `configuracao-local.bat`. O script instala requirements Python, faz backup dos arquivos de código listados, copia os novos módulos/front e inicia o servidor. Ele preserva a configuração local e a pasta `data`. Não importa um banco nem substitui favoritos.

O front compilado está em `dist`; Node não é necessário para executar o pacote pronto. Para recompilar fontes: `npm ci` e `npm run build`. Para rodar a suíte: `node --test tests/*.test.mjs tests/*.test.js` e `py -3 -m unittest discover -s tests -v`. No CMD Windows, a expansão de curingas do Node depende da versão; execute os testes pelo workflow Linux ou PowerShell com a lista de arquivos quando necessário.

O `init()` de `server.py` executa o DDL idempotente existente e cria `password_resets` e seu índice se ainda não existirem. Não há ALTER/DELETE das tabelas de acessos/favoritos para as pastas. A conta do banco precisa das permissões de criação/alteração já exigidas pelo inicializador. A inicialização preserva os registros existentes; a carga seed só ocorre se ainda não houver grupos, conforme regra anterior.

Novos registros na tabela JSONB `records`, com chave primária `(kind,id)` existente:

| kind | Dono / conteúdo |
| --- | --- |
| access_folders | Pastas compartilhadas administradas |
| access_organizations | Organização privada por ID do usuário |
| service_preferences | Preferência privada de abertura automática |
| connected_service_sessions | Token cifrado e validade por usuário/serviço; registro sem secret após esquecer |
| smtp_settings | Mesmo registro smtp, com Reply-To, ativo e data de alteração |

Acessos recebem `folderId` e `placementRevision` ao serem salvos pelo administrador. Acessos anteriores continuam funcionando sem esses campos. Favoritos/counters permanecem em `access_activity`, sem regravação por organizar/ocultar. Não há migração destrutiva ou script manual obrigatório. Consulta de conferência, sem alteração de dados:

```sql
SELECT kind, COUNT(*) FROM records GROUP BY kind ORDER BY kind;
SELECT COUNT(*) AS total_favoritos FROM access_activity WHERE favorite;
SELECT COUNT(*) AS total_acessos FROM records WHERE kind = 'access';
```

Compare contagens antes/depois; novas pastas e preferências aumentam somente seus próprios kinds. Não exporte o campo data de smtp_settings ou sessões em chamados/logs.

## Chave local e SMTP

Se `CONECTA_SMTP_KEY` existir no ambiente, ela continua prioritária e deve ser preservada. Uma chave inválida não é substituída automaticamente. Se não existir, a primeira utilização cria `data\secrets\platform.key` de forma exclusiva/persistente. Linux: pasta 700 e arquivo 600. Windows: PowerShell restringe a pasta à conta executora, SYSTEM e Administradores, e icacls aplica a herança restrita ao arquivo. **O mecanismo Windows está implementado, mas não foi executado neste ambiente Linux.** Homologue as ACLs na conta real de serviço e configure um caminho restrito acessível a ela caso necessário.

Não execute a importação SMTP com uma conta Windows diferente da que roda a aplicação sem planejar as permissões da chave. Se houver SMTP cifrado antigo, restaure a chave original para continuar lendo-o; a geração de uma nova chave não recupera dados antigos. Se a chave foi perdida, será necessário recadastrar a senha e refazer vínculos de serviços.

Siga SMTP_REUTILIZAR_AUTOMACAO.md para importar/testar a conta existente. O destinatário inicial é José Luiz, `jose.luiz@moveislinhares.com`, e não uma nova conta de envio. Servidor/usuário/remetente já existentes não são substituídos por valores da imagem de referência.

## Rede, HTTPS e acesso externo

Confirmado: Conecta HTTP em `192.168.0.96:8080` / `cdti07:8080`. Não há domínio público, proxy, certificado ou liberação externa confirmados. Um IP privado não é acessível diretamente pela Internet. Não exponha a porta 8080 ou PostgreSQL ao público.

A TI deve definir nome DNS HTTPS, certificado válido, proxy reverso (IIS/Nginx conforme ambiente), DNS interno/externo e firewall/NAT ou VPN conforme a política da empresa. Há um exemplo Nginx em `deploy/nginx-conecta.exemplo.conf`; ele é apenas ponto de partida e deve ser adaptado. O proxy precisa preservar Host, encaminhar a origem HTTPS correta e não registrar corpos de API. Se estiver no mesmo servidor, mantenha Python em HOST=127.0.0.1; proxy remoto exige firewall restrito ao IP do proxy. Ao adotar proxy local, os antigos acessos HTTP por IP deixam de ser a entrada da aplicação.

Configure `INTRAWEB_SECURE_COOKIE=1` somente quando os usuários entrarem pelo HTTPS. Os POSTs exigem Origin igual ao Host. Defina a mesma origem HTTPS em SMTP > endereço público para recuperação; não informe o domínio do correio nesse campo. Revise rate limiting no proxy antes de publicação externa: com proxy local o backend vê o IP do proxy, e seus limites atuais são por processo/memória. O servidor `http.server` não fornece TLS, supervisão ou múltiplas instâncias de produção por conta própria.

Valide a partir de rede externa autorizada (por exemplo celular fora do Wi-Fi): DNS, certificado, login, permissões, recuperação, PWA e serviços. Esse teste ainda não ocorreu. As configurações específicas dos serviços estão em SERVICOS_INTEGRADOS.md.

## Pastas e conflitos

- A autorização continua exclusivamente administrativa, por grupos/usuários e situação ativa.
- O usuário pode criar/renomear/excluir pastas pessoais, mover, ordenar, ocultar/restaurar sem mudar outros usuários nem favoritos.
- Uma mudança administrativa de pasta invalida o posicionamento/ocultação/ordem pessoal **daquele acesso** e aplica a pasta administrativa. Os demais itens mantêm ajustes. Renomear um acesso ou pasta, sem mudar sua localização, preserva a organização pessoal.
- Excluir pasta administrativa move seus acessos para Sem pasta com nova revisão. Excluir pasta pessoal move somente suas atribuições pessoais para Sem pasta.
- Retirar autorização ou desativar o acesso o remove imediatamente dos dados retornados. A preferência privada pode permanecer guardada; se a mesma autorização for restabelecida e a revisão administrativa não tiver mudado, o ajuste pessoal volta a ser aplicável.
- Versão e revisão impedem gravações sobre estado obsoleto; a tela solicita atualização quando há conflito.
- Segure 3 segundos para ajustar, arraste para pasta ou outro acesso da mesma pasta; há botão Organizar, seletor, setas e ocultar/restaurar para teclado. Esc encerra. Favoritos continuam em sua seção. Toque real e persistência em PostgreSQL real devem ser homologados.

## Homologação e retorno

Após aplicar, confira `/api/version` = 0.4.0, entre novamente e use Ctrl+F5 se necessário. Compare dados/contagens, login, grupos, favoritos, agente Windows, mural, calendário/tarefas e permissões anteriores. Execute os testes de pastas e serviços descritos neste pacote com duas contas. Teste envio SMTP e recebimento real, validade/uso único do link e troca de senha. Instale o PWA em HTTPS em Android/Chrome e Safari/iOS. Confira as ACLs antes de produção.

Para retornar código, pare a nova aplicação e restaure o backup completo anterior dos arquivos (incluindo dist e módulos) ou a cópia íntegra da instalação. Preserve/restaure sua configuração e a mesma chave. Não inicie dois servidores sobre a mesma porta. Os novos kinds de registros podem permanecer sem serem usados pela versão anterior. Se for necessário restaurar banco, faça primeiro backup do estado pós-atualização e restaure a cópia validada em banco separado; só aponte DATABASE_URL após conferência, para não perder alterações posteriores. Nunca apague a chave ou dados como tentativa de rollback.

## GitHub e implantação

Nenhum push, release ou implantação foi executado. O conector tem pull=true/push=false e o gh local não está autenticado. O servidor da empresa não está acessível para administração neste ambiente. A versão em main é inferior à base recebida; compare a branch remota antes de publicar. O script PUBLICAR_CONECTA_GITHUB.bat foi atualizado para incluir os novos módulos, PWA/fonts/guias, mantendo o fluxo de revisão e sem force push. Ele depende de Git/GitHub CLI autenticado com escrita na máquina que executar a publicação. O pacote para atualização via release deve se chamar `conecta-intranet-atualizacao.zip`, conforme o procedimento já existente.
