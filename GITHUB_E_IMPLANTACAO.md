> Atualização 0.4.0: consulte MIGRACAO_E_IMPLANTACAO_0_4_0.md para o estado atual. O repositório identificado é JoseLuiz095/intraweb-moveislinhares (main: 0.3.19); acesso disponível somente leitura. O texto abaixo registra os procedimentos e limitações da base. Nenhuma publicação/implantação foi feita nesta entrega.

# Versionamento e implantação

Este projeto reúne frontend React compilado, servidor Python e PostgreSQL externo. A aplicação Python serve os arquivos do frontend e a API na mesma origem. Basta apontar o `DATABASE_URL` para o banco correspondente e definir host/porta, desde que haja acesso e permissões. Esta entrega prepara a configuração, mas ainda precisa de testes e revisões antes de produção.

## Git e GitHub

O `.gitignore` exclui `configuracao-local.bat`, `.env`, certificados, bancos e backups. A proteção não remove segredos já rastreados ou incluídos em outros arquivos: revise `git status` e `git diff` antes de cada envio. O projeto contém URLs internas em `seed.json`; considere isso ao escolher a visibilidade do repositório. Não inclua banco de dados, senhas ou certificados no repositório.

Em um repositório existente, primeiro confira a branch e o estado:

```cmd
git status
git branch --show-current
git remote -v
```

Aplique as mudanças em branch própria após comparar os arquivos existentes. Em uma pasta nova sem repositório, o responsável poderá criar um repositório no GitHub e configurá-lo localmente:

```cmd
git init
git status
```

Conecte o endereço real do repositório escolhido pelo responsável e crie uma branch antes de publicar. Não há repositório de destino configurado nesta entrega. A versão sugerida fica em `VERSION`; o workflow de verificação roda o build React e a compilação sintática Python, mas não testa PostgreSQL ou Windows.

## Teste com banco externo

Copie `configuracao-local.exemplo.bat` para `configuracao-local.bat` e preencha o `DATABASE_URL` do banco autorizado. O PostgreSQL deve estar acessível a partir do servidor Python. O campo `HOST` define onde a aplicação escuta; `PORT` define a porta. Em ambiente com proxy reverso local, configure `HOST=127.0.0.1`; não exponha diretamente a aplicação à Internet. A documentação de teste está em `ATUALIZAR_SEM_PERDER_DADOS.txt`.

O caractere `@` de senha numa URL deve ser codificado como `%40`; no arquivo `.bat`, escreva `%%40`. Outros caracteres reservados também precisam de codificação de URL, e cada `%` deve ser duplicado no `.bat`. Não compartilhe o arquivo configurado.

Para HTTPS, é necessário implantar um proxy reverso configurado pela infraestrutura, com certificado confiável e preservação do cabeçalho `Host`. O cookie seguro é configurado por `INTRAWEB_SECURE_COOKIE=1` apenas quando o usuário acessa por HTTPS. Não configure o cookie seguro para acesso somente HTTP, pois o login pode deixar de funcionar.

## Pendências antes de produção

- Substituir ou adaptar o servidor de demonstração Python para uma plataforma de serviço adequada, com processos monitorados, desligamento e reinício controlados.
- Revisar autenticação e autorização, limitação de tentativas, configurações HTTP/TLS, armazenamento e renovação de sessão (hoje em memória), múltiplas instâncias e logs.
- Configurar HTTPS, domínio, proxy, firewall, política de credenciais e acesso restrito ao PostgreSQL.
- Validar o PostgreSQL real, a atualização com o banco existente, backups e restauração, inclusive imagens de informativos armazenadas no banco.
- Validar funcionamento e segurança do agente Windows. Ele permite chamar apenas identificadores configurados e exige confirmação, mas não verifica a origem da página solicitante.
- Definir como integrar usuários e perfis do ERP; esta integração não foi implementada.
- Realizar testes completos de autenticação, público de informativos, abertura de sistemas e acessibilidade no ambiente alvo.

A restrição anterior de 12 caracteres foi removida a pedido. É recomendável que a empresa defina uma política de senhas antes de produção. Uma senha vazia continua não sendo aceita.

## Atualização por GitHub preparada na versão 0.2.1

O pacote inclui `ATUALIZAR_PELO_GITHUB.bat`. A primeira execução solicita `dono/repositorio`; nas seguintes, lê o arquivo local `github-atualizacao.json`. Exige GitHub CLI instalado, autenticado e com permissão de leitura do repositório. A release mais recente precisa conter o asset `conecta-intranet-atualizacao.zip`, com os arquivos do pacote na raiz. A aplicação desse pacote exige confirmação do usuário, preserva a conexão e usa o atualizador local.

A seleção e a criação do repositório não foram realizadas. O usuário responsável deverá escolher um repositório confiável, realizar a publicação do código e criar uma release com o asset exato. Confira o conteúdo, as URLs internas e a ausência de credenciais antes de publicar. O workflow de verificação não cria release nem garante a segurança dos binários.

O script não verifica assinatura/checksum e não verifica se a versão da release é mais recente que a instalada. A distribuição automática para produção requer uma cadeia de publicação verificável e validação do processo de atualização no ambiente Windows.
