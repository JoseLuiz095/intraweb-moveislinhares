"""SMTP: autenticação cifrada em repouso; chave local protegida ou ambiente."""
import os, re, smtplib, ssl, socket
from email.headerregistry import Address
from email.message import EmailMessage
from urllib.parse import urlparse
from cryptography.fernet import InvalidToken
import secret_store
from datetime import datetime,timezone

class ConfigurationError(ValueError): pass

def cipher():
 try:return secret_store.cipher()
 except secret_store.SecretStoreError as e:raise ConfigurationError(str(e))

def key_ready():
 try:cipher();return True
 except ConfigurationError:return False

def valid_email(value):
 return isinstance(value,str) and len(value)<=254 and bool(re.fullmatch(r'[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+',value))

def normalize(data, previous=None):
 if not isinstance(data,dict):raise ConfigurationError('Configuração inválida.')
 old=previous or {}
 host=str(data.get('host','')).strip(); sender=str(data.get('sender','')).strip(); username=str(data.get('username','')).strip()
 name=str(data.get('senderName','')).strip(); base=str(data.get('baseUrl','')).strip().rstrip('/')
 try:port=int(data.get('port'))
 except (TypeError,ValueError):raise ConfigurationError('Porta SMTP inválida.')
 mode=data.get('security'); p=urlparse(base)
 reply=str(data.get('replyTo','')).strip()
 improvement_recipient=data.get('improvementRecipient',old.get('improvementRecipient',''))
 if not isinstance(improvement_recipient,str):raise ConfigurationError('Destinatário de melhorias inválido.')
 improvement_recipient=improvement_recipient.strip()
 if improvement_recipient and not valid_email(improvement_recipient):raise ConfigurationError('Destinatário de melhorias inválido.')
 active=data.get('active',True)
 if not isinstance(active,bool):raise ConfigurationError('Situação do cadastro inválida.')
 if reply and not valid_email(reply):raise ConfigurationError('E-mail para resposta inválido.')
 if not host or len(host)>253 or not re.fullmatch(r'[A-Za-z0-9.:-]+',host) or not 1<=port<=65535:raise ConfigurationError('Servidor ou porta SMTP inválidos.')
 if mode not in ('starttls','ssl'):raise ConfigurationError('Selecione STARTTLS ou TLS direto.')
 if not valid_email(sender) or any(x in name for x in '\r\n') or len(name)>150:raise ConfigurationError('Remetente inválido.')
 if base and (p.scheme!='https' or not p.hostname or p.username or p.password or p.query or p.fragment or p.path not in ('','/')):raise ConfigurationError('Informe a URL pública HTTPS do Conecta, sem caminho.')
 password=data.get('password','')
 if not isinstance(password,str) or len(password)>2048 or len(username)>255:raise ConfigurationError('Credenciais inválidas.')
 encrypted=cipher().encrypt(password.encode()).decode() if password else old.get('passwordEncrypted','')
 if username and not encrypted:raise ConfigurationError('Informe a senha SMTP.')
 return {'id':'smtp','host':host,'port':port,'security':mode,'username':username,'passwordEncrypted':encrypted,'sender':sender,'senderName':name,'baseUrl':base,'replyTo':reply,'improvementRecipient':improvement_recipient,'active':active,'updatedAt':datetime.now(timezone.utc).isoformat()}

def public_config(config):
 return {k:v for k,v in (config or {}).items() if k!='passwordEncrypted'} | {'passwordConfigured':bool((config or {}).get('passwordEncrypted'))}

def send(config,to,subject,body):
 if not config:raise ConfigurationError('SMTP ainda não configurado.')
 if config.get('active',True) is False:raise ConfigurationError('Salve e ative o cadastro SMTP antes de enviar.')
 if not valid_email(to):raise ConfigurationError('Destinatário inválido.')
 try:password=cipher().decrypt(config['passwordEncrypted'].encode()).decode() if config.get('passwordEncrypted') else ''
 except (InvalidToken,KeyError,UnicodeError):raise ConfigurationError('Não foi possível ler a credencial SMTP. Confira a chave do servidor.')
 msg=EmailMessage();msg['Subject']=subject;msg['From']=Address(display_name=config.get('senderName',''),addr_spec=config['sender']);msg['To']=to
 if config.get('replyTo'):msg['Reply-To']=config['replyTo']
 msg.set_content(body)
 context=ssl.create_default_context()
 if config['security']=='ssl':smtp=smtplib.SMTP_SSL(config['host'],config['port'],timeout=15,context=context)
 else:smtp=smtplib.SMTP(config['host'],config['port'],timeout=15)
 with smtp:
  if config['security']=='starttls':smtp.ehlo();smtp.starttls(context=context);smtp.ehlo()
  if config.get('username'):smtp.login(config['username'],password)
  smtp.send_message(msg)


def failure(error):
 code=getattr(error,'smtp_code',None)
 code=code if isinstance(code,int) else None
 if isinstance(error,ConfigurationError):return {'error':str(error),'category':'configuration'}
 if isinstance(error,smtplib.SMTPAuthenticationError):message='Autenticação recusada. Confira a conta, a senha de envio e a política SMTP do servidor.';category='authentication'
 elif isinstance(error,(ssl.SSLError,smtplib.SMTPNotSupportedError)):message='Falha na negociação TLS. Confira o certificado e a opção STARTTLS/TLS direto.';category='tls'
 elif isinstance(error,socket.gaierror):message='Não foi possível resolver o servidor SMTP por DNS no computador que executa o Conecta.';category='dns'
 elif isinstance(error,(TimeoutError,socket.timeout)):message='Tempo de conexão SMTP excedido. Confira rede, firewall e porta.';category='timeout'
 elif isinstance(error,smtplib.SMTPSenderRefused):message='O servidor recusou o remetente. Confira a permissão da conta para enviar por este endereço.';category='sender'
 elif isinstance(error,smtplib.SMTPRecipientsRefused):message='O servidor recusou o destinatário do teste.';category='recipient'
 else:message='Não foi possível concluir a conexão ou entrega SMTP. Confira servidor, porta e rede.';category='delivery'
 return {'error':message+(f' Código SMTP: {code}.' if code else ''),'category':category,**({'smtpCode':code} if code else {})}
