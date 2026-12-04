import io, json, os, re, time, unittest
from unittest.mock import patch
from cryptography.fernet import Fernet
import smtp_service
from test_social import app, DB, Cursor

class ResetDB(DB):
 def __init__(self):super().__init__();self.resets={}
 def execute(self,sql,args=()):
  if sql.startswith('delete from password_resets'):
   if 'returning user_id' in sql:
    row=self.resets.pop(args[0],None)
    return Cursor([(row[0],)] if row and row[1]>time.time() else [])
   self.resets={k:v for k,v in self.resets.items() if v[0]!=args[0] and v[1]>time.time()};return Cursor()
  if sql.startswith('insert into password_resets'):
   self.resets[args[0]]=(args[1],time.time()+1800);return Cursor()
  return super().execute(sql,args)

class RecoveryTests(unittest.TestCase):
 def setUp(self):
  self.key=Fernet.generate_key().decode();self.env=patch.dict(os.environ,{'CONECTA_SMTP_KEY':self.key});self.env.start();self.addCleanup(self.env.stop)
  self.db=ResetDB();app.conn=lambda:self.db;app.load=lambda c,k:list(c.records.get(k,[]));app.put=lambda c,k,v:c.put(k,v);app.RESET_ATTEMPTS.clear();app.SESSIONS.clear()
  self.admin={'id':'a','name':'Admin','login':'admin','email':'a@example.com','role':'Administrador','groups':[],'active':True,'passwordHash':app.hashpw('old')}
  self.user={'id':'u','name':'User','login':'user','email':'u@example.com','role':'Colaborador','groups':[],'active':True,'passwordHash':app.hashpw('old')}
  self.db.records['users']=[self.admin,self.user]
  self.input={'host':'smtp.example.com','port':587,'security':'starttls','username':'user','password':'secret','sender':'system@example.com','senderName':'Conecta','baseUrl':'https://conecta.example.com'}
 def req(self,method,path,user=None,payload=None):
  h=object.__new__(app.H);h.path=path;h.client_address=('127.0.0.1',1);h.session=lambda:(user,{'csrf':'c','jti':'current'}) if user else None;h.headers={'Origin':'https://conecta.example.com','Host':'conecta.example.com','X-CSRF-Token':'c'};out=[];h.send=lambda status,obj=None,cookie=None:out.append((status,obj))
  if method=='POST':
   raw=json.dumps(payload or {}).encode();h.headers['Content-Length']=str(len(raw));h.rfile=io.BytesIO(raw);h.post()
  else:h.do_GET()
  return out[-1]
 def test_settings_admin_only_password_never_returned(self):
  self.assertEqual(self.req('POST','/api/smtp',self.user,{'settings':self.input})[0],403)
  status,resp=self.req('POST','/api/smtp',self.admin,{'settings':self.input});self.assertEqual(status,200);self.assertNotIn('secret',str(resp));self.assertTrue(resp['settings']['passwordConfigured'])
  record=self.db.records['smtp_settings'][0];self.assertNotIn('secret',str(record));self.assertEqual(self.req('GET','/api/smtp',self.user)[0],403)
  self.assertEqual(self.req('GET','/api/smtp',self.admin)[1]['settings']['username'],'user')
 def test_recovery_is_single_use_invalidates_sessions_and_is_generic(self):
  self.db.put('smtp_settings',smtp_service.normalize(self.input));app.SESSIONS['s']={'uid':'u','csrf':'c','expires':time.time()+60}
  with patch.object(smtp_service,'send') as send:
   status,known=self.req('POST','/api/forgot-password',payload={'email':'u@example.com'});unknown=self.req('POST','/api/forgot-password',payload={'email':'missing@example.com'})[1]
   self.assertEqual(known,unknown);self.assertEqual(status,200);self.assertEqual(send.call_count,1)
   token=re.search(r'#redefinir-senha=([A-Za-z0-9_-]+)',send.call_args.args[3]).group(1)
  self.assertNotIn(token,str(self.db.resets));self.assertEqual(self.req('POST','/api/reset-password',payload={'token':token,'password':'new'})[0],200)
  self.assertEqual(self.req('POST','/api/reset-password',payload={'token':token,'password':'other'})[0],400)
  self.assertTrue(app.checkpw('new',self.db.records['users'][-1]['passwordHash']));self.assertNotIn('s',app.SESSIONS)
 def test_expired_token_cannot_reset(self):
  import hashlib
  token='token-exemplo';self.db.resets[hashlib.sha256(token.encode()).hexdigest()]=('u',time.time()-1)
  self.assertEqual(self.req('POST','/api/reset-password',payload={'token':token,'password':'new'})[0],400)
 def test_bad_url_or_key_rejected_and_secret_remains_when_editing(self):
  saved=smtp_service.normalize(self.input);edited=smtp_service.normalize({**self.input,'password':''},saved);self.assertEqual(edited['passwordEncrypted'],saved['passwordEncrypted'])
  with self.assertRaises(smtp_service.ConfigurationError):smtp_service.normalize({**self.input,'baseUrl':'http://bad.example'})
  with patch.dict(os.environ,{'CONECTA_SMTP_KEY':'bad'}):
   with self.assertRaises(smtp_service.ConfigurationError):smtp_service.normalize(self.input)

 def test_key_status_is_admin_only_and_does_not_return_key(self):
  status,response=self.req('GET','/api/smtp',self.admin)
  self.assertEqual(status,200);self.assertTrue(response['keyReady']);self.assertNotIn(self.key,str(response))
  with patch.dict(os.environ,{'CONECTA_SMTP_KEY':'invalida'}):self.assertFalse(self.req('GET','/api/smtp',self.admin)[1]['keyReady'])
  self.assertEqual(self.req('GET','/api/smtp',self.user)[0],403)


 def test_improvement_uses_admin_recipient_and_authenticated_sender(self):
  settings={**self.input,'improvementRecipient':'ti@example.com'}
  self.assertEqual(self.req('POST','/api/smtp',self.admin,{'settings':settings})[0],200)
  payload={'title':'Busca de acessos','description':'Permitir busca por apelidos.',
           'recipient':'forged@example.com','name':'Outra pessoa'}
  with patch.object(smtp_service,'send') as send:
   self.assertEqual(self.req('POST','/api/improvements',payload=payload)[0],401)
   send.assert_not_called()
   self.assertEqual(self.req('POST','/api/improvements',self.user,payload)[0],200)
   _,recipient,subject,body=send.call_args.args
   self.assertEqual(recipient,'ti@example.com')
   self.assertEqual(subject,'Sugestão de melhoria — Conecta')
   self.assertIn('User (user)',body)
   self.assertIn(payload['description'],body)
   self.assertNotIn('Outra pessoa',body)

 def test_improvement_validation_and_smtp_failure(self):
  payload={'title':'Busca','description':'Adicionar apelidos.'}
  self.addCleanup(app.IMPROVEMENT_ATTEMPTS.clear)
  app.IMPROVEMENT_ATTEMPTS.clear()
  with patch.object(smtp_service,'send') as send:
   self.assertEqual(self.req('POST','/api/improvements',self.user,payload)[0],503)
   self.db.put('smtp_settings',smtp_service.normalize({**self.input,'improvementRecipient':'ti@example.com'}))
   self.assertEqual(self.req('POST','/api/improvements',self.user,{**payload,'description':'  '})[0],400)
   send.assert_not_called()
   send.side_effect=OSError('sensitive')
   status,body=self.req('POST','/api/improvements',self.user,payload)
   self.assertEqual(status,502)
   self.assertNotIn('sensitive',str(body))
   for _ in range(4):
    self.assertEqual(self.req('POST','/api/improvements',self.user,payload)[0],502)
   self.assertEqual(self.req('POST','/api/improvements',self.user,payload)[0],429)
