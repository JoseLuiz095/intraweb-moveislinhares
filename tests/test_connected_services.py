import io,json,os,time,unittest
from unittest.mock import patch
from cryptography.fernet import Fernet
import connected_services as service
import test_social
app=test_social.app

class ServiceRules(unittest.TestCase):
 def test_built_in_services_do_not_require_catalog_but_only_accept_known_services(self):
  self.assertTrue(service.allowed('email',[]));self.assertTrue(service.allowed('chat',[]));self.assertFalse(service.allowed('unknown',[]))
  self.assertEqual(service.SERVICES['chat']['origin'],'https://mlchat.moveislinhares.com.br')
 def test_encrypted_token_is_bound_to_owner_service_and_expiration(self):
  with patch.dict(os.environ,{'CONECTA_SMTP_KEY':Fernet.generate_key().decode()}):
   value={'token':'secret-session','expiresAt':int(time.time())+60};record={'secret':service.seal('owner','chat',value)}
   self.assertNotIn('secret-session',record['secret']);self.assertEqual(service.unseal('owner','chat',record)['token'],'secret-session')
   with self.assertRaises(service.ServiceError):service.unseal('other','chat',record)
   with self.assertRaises(service.ServiceError):service.unseal('owner','email',record)
   expired={'secret':service.seal('owner','chat',{**value,'expiresAt':1})};self.assertIsNone(service.unseal('owner','chat',expired))
 def test_zimbra_uses_native_login_and_never_exposes_mapping(self):
  user={'id':'u','email':'user@example.com','zimbraAccount':'legacy@example.com'}
  with patch.dict(os.environ,{'CONECTA_ZIMBRA_SSO_ENABLED':'1','CONECTA_ZIMBRA_PREAUTH_KEY':'a'*64}):
   self.assertFalse(service.enabled('email'))
   view=service.available(user,[])['email'];self.assertEqual(view['account'],'');self.assertFalse(view['autoLoginEnabled'])
   with self.assertRaises(service.ServiceError):service.zimbra_launch(user)

class ServiceHTTP(unittest.TestCase):
 def setUp(self):
  test_social.SocialTests.setUp(self);app.SERVICE_ATTEMPTS.clear();self.env=patch.dict(os.environ,{'CONECTA_SMTP_KEY':Fernet.generate_key().decode(),'CONECTA_ROCKET_IFRAME_ENABLED':'1'});self.env.start();self.addCleanup(self.env.stop)
  self.db.records['access']=[{'id':'chat','type':'Web','address':'https://mlchat.moveislinhares.com.br','active':True,'audience':['Loja'],'users':[]}]
 def req(self,path,user,payload=None,secure=True):
  h=object.__new__(app.H);h.path=path;h.client_address=('192.0.2.10',10);h.session=lambda:(user,{'csrf':'c'});h.headers={'Origin':('https' if secure else 'http')+'://conecta.example','Host':'conecta.example','X-CSRF-Token':'c'};result=[];h.send=lambda status,obj=None,cookie=None:result.append((status,obj))
  if payload is not None:
   raw=json.dumps(payload).encode();h.headers['Content-Length']=str(len(raw));h.rfile=io.BytesIO(raw);h.post()
  else:h.do_GET()
  return result[-1]
 def session(self):return {'token':'test-token','remoteUserId':'remote','expiresAt':int(time.time())+60,'account':'usuario'}
 def test_no_permission_and_no_https_block_authentication(self):
  with patch.object(service,'rocket_login') as login:
   body={'service':'chat','username':'test','password':'do-not-store','remember':True}
   self.assertEqual(self.req('/api/services/connect',self.admin,{**body,'service':'unknown'})[0],400);self.assertEqual(self.req('/api/services/connect',self.loja,body,secure=False)[0],400);login.assert_not_called()
 def test_own_token_not_returned_in_metadata_and_other_user_cannot_launch(self):
  with patch.object(service,'rocket_login',return_value=self.session()):
   status,data=self.req('/api/services/connect',self.loja,{'service':'chat','username':'test','password':'do-not-store','remember':True});self.assertEqual(status,200)
   self.assertNotIn('do-not-store',str(self.db.records));self.assertNotIn('test-token',str(self.db.records));self.assertNotIn('test-token',str(self.req('/api/services',self.loja)[1]))
   self.db.records['access'][0]['audience']=['Geral']
   self.assertEqual(self.req('/api/services/launch',self.admin,{'service':'chat'})[0],409)
   self.assertEqual(self.req('/api/services/launch',self.loja,{'service':'chat'})[0],200)
   self.assertEqual(self.req('/api/services/forget',self.loja,{'service':'chat'})[0],200)
   self.assertEqual(self.req('/api/services/launch',self.loja,{'service':'chat'})[0],409)
 def test_opt_out_does_not_persist_token(self):
  with patch.object(service,'rocket_login',return_value=self.session()):
   self.assertEqual(self.req('/api/services/connect',self.loja,{'service':'chat','username':'test','password':'secret','remember':False})[0],200)
   self.assertNotIn('secret',str(self.db.records));self.assertFalse(self.db.records['connected_service_sessions'][0].get('secret'))
 def test_user_disabled_while_connecting_blocks_token_delivery(self):
  def authenticate(*args,**kwargs):next(x for x in self.db.records['users'] if x['id']==self.loja['id'])['active']=False;return self.session()
  with patch.object(service,'rocket_login',side_effect=authenticate):
   status,data=self.req('/api/services/connect',self.loja,{'service':'chat','username':'test','password':'secret','remember':True});self.assertEqual(status,403);self.assertNotIn('test-token',str(data));self.assertNotIn('connected_service_sessions',self.db.records)

 def test_native_services_available_without_catalog_and_zimbra_has_no_mapping(self):
  self.db.records['access']=[]
  status,data=self.req('/api/services',self.loja);self.assertEqual(status,200)
  self.assertTrue(data['services']['email']['allowed']);self.assertTrue(data['services']['chat']['allowed']);self.assertFalse(data['services']['email']['autoLoginEnabled']);self.assertEqual(data['services']['email']['account'],'')
  self.assertEqual(self.req('/api/services/connect',self.loja,{'service':'email'})[0],409)
 def test_unauthenticated_request_cannot_read_service_metadata(self):
  h=object.__new__(app.H);h.path='/api/services';h.session=lambda:None;result=[];h.send=lambda status,obj=None,cookie=None:result.append((status,obj));h.do_GET();self.assertEqual(result[-1][0],401)
