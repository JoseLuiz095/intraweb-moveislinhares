@echo off
rem Copie para configuracao-local.bat e preencha sem compartilhar a senha.
set "DATABASE_URL=postgresql://intraweb:SENHA_AQUI@127.0.0.1:5432/intraweb"
rem Ajuste HOST e PORT conforme o servidor de aplicacao e rede.
rem set "HOST=127.0.0.1"
rem set "PORT=8080"
rem Use somente ao acessar a aplicacao por HTTPS confiavel.
rem set "INTRAWEB_SECURE_COOKIE=1"

rem SMTP e tokens: sem CONECTA_SMTP_KEY, usa data\secrets\platform.key automaticamente.
rem Se ja ha uma chave CONECTA_SMTP_KEY na instalacao, PRESERVE-A.
rem Caminho alternativo deve ser privado, persistente e incluido no backup seguro:
rem set "CONECTA_SECRET_KEY_PATH=C:\ConectaSegredos\platform.key"
rem Integracoes automaticas desabilitadas por padrao; leia SERVICOS_INTEGRADOS.md.
rem set "CONECTA_ROCKET_IFRAME_ENABLED=1"
