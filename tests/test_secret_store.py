import os,stat,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from cryptography.fernet import Fernet
import secret_store,smtp_service

class SecretStoreTests(unittest.TestCase):
 def test_automatic_key_persists_and_decrypts_after_reload(self):
  with tempfile.TemporaryDirectory() as temp,patch.dict(os.environ,{'CONECTA_SMTP_KEY':'','CONECTA_SECRET_KEY_PATH':str(Path(temp)/'secrets'/'platform.key')}):
   first=secret_store.cipher();token=first.encrypt(b'segredo de teste');key=Path(os.environ['CONECTA_SECRET_KEY_PATH']).read_bytes();self.assertEqual(secret_store.cipher().decrypt(token),b'segredo de teste');self.assertEqual(Path(os.environ['CONECTA_SECRET_KEY_PATH']).read_bytes(),key)
   if os.name!='nt':self.assertEqual(stat.S_IMODE(Path(os.environ['CONECTA_SECRET_KEY_PATH']).stat().st_mode),0o600)
 def test_environment_key_has_priority_and_invalid_key_does_not_get_replaced(self):
  with tempfile.TemporaryDirectory() as temp,patch.dict(os.environ,{'CONECTA_SMTP_KEY':Fernet.generate_key().decode(),'CONECTA_SECRET_KEY_PATH':str(Path(temp)/'platform.key')}):
   secret_store.cipher();self.assertFalse(Path(os.environ['CONECTA_SECRET_KEY_PATH']).exists())
   with patch.dict(os.environ,{'CONECTA_SMTP_KEY':'invalid'}):
    with self.assertRaises(secret_store.SecretStoreError):secret_store.cipher()
 def test_reply_to_and_disabled_setting(self):
  with patch.dict(os.environ,{'CONECTA_SMTP_KEY':Fernet.generate_key().decode()}):
   settings=smtp_service.normalize({'host':'smtp.example.com','port':587,'security':'starttls','username':'a','password':'p','sender':'a@example.com','replyTo':'reply@example.com','active':False})
   self.assertEqual(settings['replyTo'],'reply@example.com');self.assertIn('updatedAt',settings)
   with self.assertRaises(smtp_service.ConfigurationError):smtp_service.send(settings,'to@example.com','Test','Body')
 def test_diagnostics_do_not_disclose_server_text(self):
  import smtplib
  result=smtp_service.failure(smtplib.SMTPAuthenticationError(535,b'secret-password should not appear'))
  self.assertEqual(result['smtpCode'],535);self.assertNotIn('secret-password',str(result))

 def test_corrupted_existing_key_is_preserved(self):
  with tempfile.TemporaryDirectory() as temp,patch.dict(os.environ,{'CONECTA_SMTP_KEY':'','CONECTA_SECRET_KEY_PATH':str(Path(temp)/'secrets'/'platform.key')}):
   path=Path(os.environ['CONECTA_SECRET_KEY_PATH']);path.parent.mkdir();path.write_bytes(b'not-a-valid-key')
   with self.assertRaises(secret_store.SecretStoreError):secret_store.cipher()
   self.assertEqual(path.read_bytes(),b'not-a-valid-key')
 def test_reply_to_header_and_starttls_use_saved_configuration(self):
  from unittest.mock import MagicMock
  with patch.dict(os.environ,{'CONECTA_SMTP_KEY':Fernet.generate_key().decode()}):
   settings=smtp_service.normalize({'host':'smtp.example.com','port':587,'security':'starttls','username':'sender','password':'private','sender':'a@example.com','senderName':'Conecta','replyTo':'reply@example.com'})
   with patch('smtp_service.smtplib.SMTP') as factory:
    smtp=factory.return_value
    smtp_service.send(settings,'dest@example.com','Teste','Mensagem');factory.assert_called_once_with('smtp.example.com',587,timeout=15)
    smtp.starttls.assert_called_once();smtp.login.assert_called_once_with('sender','private');message=smtp.send_message.call_args.args[0];self.assertEqual(str(message['Reply-To']),'reply@example.com');self.assertEqual(str(message['To']),'dest@example.com')
