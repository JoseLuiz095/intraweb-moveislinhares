@echo off
rem Copie para configuracao-local.bat e preencha sem compartilhar a senha.
set "DATABASE_URL=postgresql://intraweb:SENHA_AQUI@127.0.0.1:5432/intraweb"
rem Ajuste HOST e PORT conforme o servidor de aplicacao e rede.
rem set "HOST=127.0.0.1"
rem set "PORT=8080"
rem Use somente ao acessar a aplicacao por HTTPS confiavel.
rem set "INTRAWEB_SECURE_COOKIE=1"
