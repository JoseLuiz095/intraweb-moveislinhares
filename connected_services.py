"""Serviços nativos: login Zimbra no próprio serviço e Rocket.Chat REST/iframe. URLs fixas."""
import hashlib,hmac,json,os,re,ssl,time
import urllib.request,urllib.error,urllib.parse
import smtp_service
from cryptography.fernet import InvalidToken

SERVICES={'email':{'name':'E-mail','origin':'https://correio.moveislinhares.com.br'},'chat':{'name':'Rocket.Chat','origin':'https://mlchat.moveislinhares.com.br'}}
class ServiceError(ValueError):pass
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None

def allowed(service,access=None):
 # Serviços nativos disponíveis a qualquer sessão Conecta autenticada.
 # Isso não altera as permissões do catálogo de acessos.
 return service in SERVICES

def available(user,access):
 return {service:{**info,'allowed':allowed(service,access),'autoLoginEnabled':enabled(service),'account':''} for service,info in SERVICES.items()}

def enabled(service):
 return service=='chat' and os.environ.get('CONECTA_ROCKET_IFRAME_ENABLED')=='1'

def rocket_login(username=None,password=None,code=None,resume=None):
 data={'resume':resume} if resume else {'user':username,'password':password}
 if code:data['code']=code
 request=urllib.request.Request(SERVICES['chat']['origin']+'/api/v1/login',data=json.dumps(data).encode(),headers={'Content-Type':'application/json','Accept':'application/json'},method='POST')
 opener=urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
 try:
  with opener.open(request,timeout=15) as response:
   raw=response.read(524289)
   if len(raw)>524288:raise ServiceError('Resposta do Rocket.Chat excedeu o limite.')
   result=json.loads(raw)
  if not isinstance(result,dict) or not isinstance(result.get('data'),dict):raise ServiceError('Resposta de autenticação do Rocket.Chat inválida.')
  data=result['data'];token=data.get('authToken');remote=data.get('userId')
  if result.get('status')!='success' or not isinstance(token,str) or not 1<=len(token)<=8192 or not isinstance(remote,str) or not 1<=len(remote)<=254:raise ServiceError('O Rocket.Chat não retornou uma sessão válida. Confira as credenciais, 2FA e permissões da integração.')
  account=data.get('me',{}).get('username') if isinstance(data.get('me'),dict) else username
  return {'token':token,'remoteUserId':remote,'account':account[:254] if isinstance(account,str) else '', 'expiresAt':int(time.time())+28800}
 except urllib.error.HTTPError as e:raise ServiceError('Rocket.Chat recusou a conexão (HTTP '+str(e.code)+'). Confira credenciais, 2FA e a liberação da integração.')
 except (OSError,ssl.SSLError):raise ServiceError('Não foi possível conectar ao Rocket.Chat. Confira DNS, rede e certificado no servidor do Conecta.')
 except (ValueError,TypeError) as e:
  if isinstance(e,ServiceError):raise
  raise ServiceError('Resposta de autenticação do Rocket.Chat inválida.')

def seal(user_id,service,session):
 return smtp_service.cipher().encrypt(json.dumps({'userId':user_id,'service':service,**session}).encode()).decode()

def unseal(user_id,service,record):
 if not record or not record.get('secret'):return None
 try:
  value=json.loads(smtp_service.cipher().decrypt(record['secret'].encode()))
  if value.get('userId')!=user_id or value.get('service')!=service:raise ServiceError('A sessão salva não pertence a este usuário e serviço.')
  if int(value.get('expiresAt',0))<=time.time():return None
  return value
 except (InvalidToken,ValueError,TypeError,KeyError):raise ServiceError('A sessão salva expirou ou não pôde ser lida. Conecte novamente.')

def zimbra_launch(user):
 raise ServiceError('Entre com sua conta na própria tela do Zimbra. O Conecta não vincula contas de e-mail no cadastro de usuários.')
