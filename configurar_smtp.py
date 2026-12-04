"""Importa somente SMTP do .env da automação; não executa scripts ou copia senhas."""
import argparse
import os
import sys
from pathlib import Path
import smtplib
import socket
import ssl
import smtp_service

KEYS={'SMTP_SERVER','SMTP_PORT','EMAIL_REMETENTE','EMAIL_USUARIO_SMTP','EMAIL_SENHA'}

def read_env(path):
 values={}
 for line in Path(path).read_text(encoding='utf-8-sig').splitlines():
  line=line.strip()
  if not line or line.startswith('#') or '=' not in line:continue
  name,value=line.split('=',1);name=name.strip()
  if name in KEYS:values[name]=value.strip().strip('"').strip("'")
 return values

def settings_from_env(values,base_url=''):
 required=('SMTP_SERVER','SMTP_PORT','EMAIL_REMETENTE','EMAIL_SENHA')
 if any(not values.get(key) for key in required):raise smtp_service.ConfigurationError('O arquivo precisa informar SMTP_SERVER, SMTP_PORT, EMAIL_REMETENTE e EMAIL_SENHA.')
 return smtp_service.normalize({'host':values['SMTP_SERVER'],'port':values['SMTP_PORT'],'security':'starttls','sender':values['EMAIL_REMETENTE'],'senderName':'Conecta Móveis Linhares','username':values.get('EMAIL_USUARIO_SMTP') or values['EMAIL_REMETENTE'],'password':values['EMAIL_SENHA'],'baseUrl':base_url})

def main(argv=None):
 parser=argparse.ArgumentParser(description='Reutilizar SMTP da automação no Conecta (STARTTLS).')
 parser.add_argument('--arquivo-env',required=True,help='Caminho do .env original; não será alterado.')
 parser.add_argument('--url-publica',default='',help='Origem HTTPS do Conecta. Necessária para recuperação de senha.')
 parser.add_argument('--somente-testar',action='store_true',help='Não grava no banco; exige --testar-para.')
 parser.add_argument('--testar-para',help='Enviar uma única mensagem de teste para este endereço.')
 parser.add_argument('--substituir',action='store_true',help='Autoriza substituir configuração SMTP já existente.')
 args=parser.parse_args(argv)
 if args.somente_testar and not args.testar_para:parser.error('--somente-testar exige --testar-para.')
 if args.testar_para and not smtp_service.valid_email(args.testar_para):parser.error('Destinatário inválido.')
 # Teste isolado usa chave transitória; nenhuma credencial é persistida.
 transient=args.somente_testar and not os.environ.get('CONECTA_SMTP_KEY')
 if transient:
  from cryptography.fernet import Fernet
  os.environ['CONECTA_SMTP_KEY']=Fernet.generate_key().decode()
 try:
  settings=settings_from_env(read_env(args.arquivo_env),args.url_publica)
  if not args.somente_testar:
   dsn=os.environ.get('DATABASE_URL')
   if not dsn:raise smtp_service.ConfigurationError('Carregue DATABASE_URL da instalação do Conecta.')
   import psycopg
   from psycopg.types.json import Jsonb
   with psycopg.connect(dsn) as c:
    c.execute("select pg_advisory_xact_lock(hashtextextended('conecta:smtp-config',0))")
    existing=c.execute("select 1 from records where kind='smtp_settings' and id='smtp'").fetchone()
    if existing and not args.substituir:raise smtp_service.ConfigurationError('Já existe SMTP configurado. Confira na administração ou utilize --substituir conscientemente.')
    c.execute("insert into records(kind,id,data) values('smtp_settings','smtp',%s) on conflict(kind,id) do update set data=excluded.data",(Jsonb(settings),))
   print('Configuração SMTP importada com credencial cifrada. O arquivo de origem foi preservado.')
  if args.testar_para:
   smtp_service.send(settings,args.testar_para,'Teste SMTP do Conecta','Mensagem de teste do Conecta Móveis Linhares usando a configuração SMTP da automação.')
   print('Mensagem de teste aceita pelo servidor SMTP. Confira a caixa de entrada e o spam do destinatário.')
  if not settings.get('baseUrl') and not args.somente_testar:print('Recuperação de senha aguarda configuração da URL pública HTTPS na administração.')
  return 0
 except smtp_service.ConfigurationError as e:print(str(e),file=sys.stderr);return 1
 except smtplib.SMTPAuthenticationError:print('Autenticação SMTP recusada. Confira a conta de envio no arquivo local.',file=sys.stderr);return 1
 except (ssl.SSLError,smtplib.SMTPNotSupportedError):print('Falha ao negociar TLS. Confira o certificado e suporte a STARTTLS.',file=sys.stderr);return 1
 except socket.gaierror:print('Não foi possível resolver o endereço do servidor SMTP por DNS neste ambiente.',file=sys.stderr);return 1
 except (smtplib.SMTPException,OSError):print('Falha ao ler o arquivo ou conectar/enviar pelo SMTP. Confira caminho, rede e servidor.',file=sys.stderr);return 1
 except Exception:print('Não foi possível concluir a importação. Confira dependências, chave e conexão/permissões do PostgreSQL.',file=sys.stderr);return 1
 finally:
  if transient:os.environ.pop('CONECTA_SMTP_KEY',None)

if __name__=='__main__':sys.exit(main())
