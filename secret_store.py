"""Chave local fora do banco; compatível com a chave de ambiente das versões anteriores."""
import os,subprocess,threading
from pathlib import Path
from cryptography.fernet import Fernet
_LOCK=threading.Lock()
_PREPARED=set()
_FILES_PREPARED=set()
class SecretStoreError(ValueError):pass

def _private_directory(path):
 if path.is_symlink():raise SecretStoreError('O diretório da chave não pode ser um link simbólico.')
 path.mkdir(parents=True,exist_ok=True)
 if str(path) in _PREPARED:return
 if os.name=='nt':
  # DACL nova: usuário do processo, SYSTEM e administradores. Nenhum segredo é passado ao PowerShell.
  script="""$ErrorActionPreference='Stop';$p=$env:CONECTA_PRIVATE_KEY_DIR;$acl=New-Object System.Security.AccessControl.DirectorySecurity;$acl.SetAccessRuleProtection($true,$false);$ids=@([System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value,'S-1-5-18','S-1-5-32-544');foreach($id in $ids){$sid=New-Object System.Security.Principal.SecurityIdentifier($id);$rule=New-Object System.Security.AccessControl.FileSystemAccessRule($sid,'FullControl','ContainerInherit,ObjectInherit','None','Allow');$acl.AddAccessRule($rule)};Set-Acl -LiteralPath $p -AclObject $acl"""
  env=dict(os.environ,CONECTA_PRIVATE_KEY_DIR=str(path))
  result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',script],env=env,capture_output=True,timeout=15)
  if result.returncode:raise SecretStoreError('Não foi possível restringir as permissões da pasta da chave. Confira a conta que executa o servidor.')
 else:path.chmod(0o700)
 _PREPARED.add(str(path))

def cipher():
 value=os.environ.get('CONECTA_SMTP_KEY')
 if value:
  try:return Fernet(value.encode('ascii'))
  except (ValueError,UnicodeError):raise SecretStoreError('A chave CONECTA_SMTP_KEY do ambiente é inválida. Preserve a chave original da instalação.')
 path=Path(os.environ.get('CONECTA_SECRET_KEY_PATH') or Path(__file__).resolve().parent/'data'/'secrets'/'platform.key').absolute()
 with _LOCK:
  try:
   _private_directory(path.parent)
   if path.is_symlink():raise SecretStoreError('O arquivo de chave não pode ser um link simbólico.')
   if not path.exists():
    try:
     fd=os.open(str(path),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
     with os.fdopen(fd,'wb') as f:f.write(Fernet.generate_key());f.flush();os.fsync(f.fileno())
    except FileExistsError:pass
   if os.name!='nt':path.chmod(0o600)
   elif str(path) not in _FILES_PREPARED:
    result=subprocess.run(['icacls',str(path),'/reset','/q'],capture_output=True,timeout=15)
    if result.returncode:raise SecretStoreError('Não foi possível proteger o arquivo de chave. Confira as permissões da conta do servidor.')
    _FILES_PREPARED.add(str(path))
   value=path.read_bytes()
   if len(value)>128:raise ValueError()
   return Fernet(value)
  except SecretStoreError:raise
  except (OSError,ValueError,subprocess.SubprocessError):raise SecretStoreError('Não foi possível ler ou criar a chave local protegida. Confira as permissões e restaure a chave original se necessário.')
