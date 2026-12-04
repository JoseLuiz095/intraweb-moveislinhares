import io, os, tempfile, unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch, MagicMock
from cryptography.fernet import Fernet
import smtp_service
import configurar_smtp as cli

class SmtpImportTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.path=Path(self.temp.name)/'.env'
  self.path.write_text('\ufeff# Configuração\nSMTP_SERVER="smtp.example.com"\nSMTP_PORT=587\nEMAIL_REMETENTE=bot@example.com\nEMAIL_USUARIO_SMTP=service@example.com\nEMAIL_SENHA="abc=def"\nEMAIL_DESTINATARIOS=outro@example.com\nEMAIL_ASSUNTO=Automação\n',encoding='utf-8')
 def test_import_preserves_sender_credentials_and_does_not_import_bot_recipients(self):
  original=self.path.read_bytes()
  with patch.dict(os.environ,{'CONECTA_SMTP_KEY':Fernet.generate_key().decode()}):
   values=cli.read_env(self.path);config=cli.settings_from_env(values)
   self.assertEqual(config['sender'],'bot@example.com');self.assertEqual(config['username'],'service@example.com')
   self.assertEqual(config['security'],'starttls');self.assertEqual(config['port'],587);self.assertEqual(smtp_service.cipher().decrypt(config['passwordEncrypted'].encode()),b'abc=def')
   self.assertNotIn('EMAIL_DESTINATARIOS',values);self.assertNotIn('abc=def',str(config));self.assertEqual(self.path.read_bytes(),original)
 def test_isolated_test_sends_only_to_explicit_recipient_and_uses_no_database(self):
  with patch.dict(os.environ,{},clear=True),patch.object(smtp_service,'send') as send,redirect_stdout(io.StringIO()) as output:
   status=cli.main(['--arquivo-env',str(self.path),'--somente-testar','--testar-para','jose.luiz@moveislinhares.com'])
   self.assertEqual(status,0);self.assertEqual(send.call_count,1);self.assertEqual(send.call_args.args[1],'jose.luiz@moveislinhares.com');self.assertNotIn('CONECTA_SMTP_KEY',os.environ);self.assertNotIn('abc=def',output.getvalue())
 def test_tls_precedes_authentication(self):
  with patch.dict(os.environ,{'CONECTA_SMTP_KEY':Fernet.generate_key().decode()}):
   settings=cli.settings_from_env(cli.read_env(self.path));client=MagicMock();client.__enter__.return_value=client
   with patch.object(smtp_service.smtplib,'SMTP',return_value=client):smtp_service.send(settings,'jose.luiz@moveislinhares.com','Teste','Mensagem')
   names=[c[0] for c in client.mock_calls];self.assertLess(names.index('starttls'),names.index('login'));self.assertLess(names.index('login'),names.index('send_message'))
   self.assertEqual(str(client.send_message.call_args.args[0]['To']),'jose.luiz@moveislinhares.com')
 def test_missing_database_cannot_save_configuration(self):
  with patch.dict(os.environ,{'CONECTA_SECRET_KEY_PATH':str(Path(self.temp.name)/'private'/'platform.key')},clear=True),redirect_stderr(io.StringIO()) as err:
   self.assertEqual(cli.main(['--arquivo-env',str(self.path)]),1);self.assertIn('DATABASE_URL',err.getvalue());self.assertNotIn('abc=def',err.getvalue())
 def test_blank_public_url_allows_smtp_and_invalid_http_is_rejected(self):
  with patch.dict(os.environ,{'CONECTA_SMTP_KEY':Fernet.generate_key().decode()}):
   values=cli.read_env(self.path);self.assertEqual(cli.settings_from_env(values)['baseUrl'],'')
   with self.assertRaises(smtp_service.ConfigurationError):cli.settings_from_env(values,'http://example.com')
