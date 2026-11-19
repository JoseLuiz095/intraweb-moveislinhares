import os, json, secrets, hashlib, hmac, time, re, sys, getpass, base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from pathlib import Path
from http.cookies import SimpleCookie
from threading import Lock
try:
 import psycopg
 from psycopg.types.json import Jsonb
except ImportError:
 raise SystemExit('Instale as dependencias: py -m pip install -r requirements.txt')
ROOT=Path(__file__).resolve().parent
DSN=os.environ.get('DATABASE_URL','')
if not DSN: raise SystemExit('Defina DATABASE_URL antes de iniciar. Consulte LEIA_PRIMEIRO.txt')
SESSIONS={}; ATTEMPTS={}; LOCK=Lock()
def conn(): return psycopg.connect(DSN)
def hashpw(p,s=None):
 s=s or secrets.token_hex(16);return s+'$'+hashlib.pbkdf2_hmac('sha256',p.encode(),bytes.fromhex(s),310000).hex()
def checkpw(p,h):
 try:return hmac.compare_digest(hashpw(p,h.split('$')[0]),h)
 except Exception:return False
def clean(u): return {k:v for k,v in u.items() if k!='passwordHash'}
def load(c,k):return [r[0] for r in c.execute('select data from records where kind=%s order by id',(k,)).fetchall()]
def put(c,k,v):c.execute('insert into records(kind,id,data) values(%s,%s,%s) on conflict(kind,id) do update set data=excluded.data',(k,v['id'],Jsonb(v)))
def init():
 with conn() as c:
  c.execute('create table if not exists records (kind text not null, id text not null, data jsonb not null, primary key(kind,id))')
  c.execute("create unique index if not exists intraweb_user_login_unique on records (lower(data->>'login')) where kind='users'")
  c.execute('create table if not exists access_activity (user_id text not null, access_id text not null, opens integer not null default 0, favorite boolean not null default false, last_opened timestamptz, primary key(user_id,access_id))')
  if not c.execute("select 1 from records where kind='groups' limit 1").fetchone():
   seed=json.loads((ROOT/'seed.json').read_text(encoding='utf8'))
   for k in ('access','groups'):
    for x in seed[k]:put(c,k,x)
   from datetime import datetime,timezone
   put(c,'posts',{'id':'exemplo-boas-vindas','title':'Bem-vindo à nova intraweb','body':'Este é um informativo de exemplo. A equipe de comunicação pode editar ou retirar esta publicação na administração.','category':'Comunicado','image':'','audience':['Geral'],'users':[],'published':True,'active':True,'author':'Comunicação interna','createdAt':datetime.now(timezone.utc).isoformat()})
def bootstrap():
 with conn() as c:
  if load(c,'users'):raise SystemExit('Ja existe usuario cadastrado; criacao cancelada.')
  name=input('Nome: ').strip();login=input('Login: ').strip();p=getpass.getpass('Senha: ');q=getpass.getpass('Confirme: ')
  if not name or not login or not p or p!=q:raise SystemExit('Dados invalidos.')
  put(c,'users',{'id':secrets.token_hex(12),'name':name,'login':login,'groups':['TI'],'role':'Administrador','active':True,'passwordHash':hashpw(p),'mustChangePassword':False})
 print('Administrador criado.')
def visible(item,u,groups):
 active={g['name'] for g in groups if g.get('active')}; ug=set(u.get('groups',[]))&active
 return bool(item.get('active',True) and ('Geral' in item.get('audience',[]) or ug.intersection(item.get('audience',[])) or u['id'] in item.get('users',[])))
class H(BaseHTTPRequestHandler):
 def send(self,status,obj=None,cookie=None):
  b=json.dumps(obj,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Length',str(len(b)))
  if cookie:self.send_header('Set-Cookie',cookie)
  self.end_headers();self.wfile.write(b)
 def cookie(self):
  try:c=SimpleCookie();c.load(self.headers.get('Cookie',''));return c.get('sid').value if c.get('sid') else ''
  except Exception:return ''
 def session(self):
  sid=self.cookie()
  with LOCK:
   s=SESSIONS.get(sid)
   if not s or s['expires']<time.time():SESSIONS.pop(sid,None);return None
  with conn() as c:u=next((x for x in load(c,'users') if x['id']==s['uid'] and x.get('active')),None)
  return (u,s) if u else None
 def do_GET(self):
  path=urlparse(self.path).path
  if path=='/api/version':return self.send(200,{'version':(ROOT/'VERSION').read_text(encoding='utf8').strip(),'application':'conecta-intranet'})
  s=self.session()
  if path=='/api/session':return self.send(200,{'user':clean(s[0]),'csrf':s[1]['csrf']} if s else {'user':None})
  if path=='/api/data':
   if not s:return self.send(401,{'error':'Faça login.'})
   u=s[0]
   if u.get('mustChangePassword'):return self.send(403,{'error':'Altere sua senha.'})
   with conn() as c:
    groups=load(c,'groups');access=load(c,'access');posts=load(c,'posts');users=load(c,'users');activity=c.execute('select access_id,opens,favorite from access_activity where user_id=%s',(u['id'],)).fetchall()
   allowed=[a for a in access if visible(a,u,groups)]
   feed=[p for p in posts if visible(p,u,groups) and p.get('published')]
   admin=u['role']=='Administrador'
   return self.send(200,{'access':allowed,'feed':sorted(feed,key=lambda x:x.get('createdAt',''),reverse=True),'activity':{x[0]:{'opens':x[1],'favorite':x[2]} for x in activity},'admin':{'access':access,'posts':posts,'groups':groups,'users':[clean(x) for x in users]} if admin else None})
  p=(ROOT/'dist'/path.lstrip('/')).resolve();dist=(ROOT/'dist').resolve()
  if path=='/':p=dist/'index.html'
  if not p.is_relative_to(dist) or not p.is_file():return self.send(404,{'error':'Não encontrado.'})
  b=p.read_bytes();typ={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.svg':'image/svg+xml'}.get(p.suffix,'application/octet-stream')
  self.send_response(200);self.send_header('Content-Type',typ);self.send_header('Cache-Control','no-cache' if p.suffix=='.html' else 'public, max-age=31536000, immutable' if p.parent.name=='assets' else 'no-cache');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' data: http: https:; style-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'");self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_POST(self):
  try:self.post()
  except (ValueError,KeyError,TypeError,psycopg.IntegrityError):self.send(400,{'error':'Dados inválidos ou já cadastrados.'})
 def post(self):
  origin=self.headers.get('Origin','');op=urlparse(origin)
  if not origin or op.netloc!=self.headers.get('Host') or op.scheme not in ('http','https'):return self.send(403,{'error':'Origem inválida.'})
  n=int(self.headers.get('Content-Length','0'))
  if n>4500000:return self.send(413,{'error':'Dados excedem o limite.'})
  o=json.loads(self.rfile.read(n) or b'{}');path=urlparse(self.path).path
  if path=='/api/login':
   ip=self.client_address[0];now=time.time()
   with LOCK:
    ATTEMPTS[ip]=[t for t in ATTEMPTS.get(ip,[]) if t>now-900]
    if len(ATTEMPTS[ip])>=10:return self.send(429,{'error':'Muitas tentativas. Aguarde 15 minutos.'})
   with conn() as c:u=next((x for x in load(c,'users') if x.get('login','').lower()==str(o.get('login','')).strip().lower() and x.get('active')),None)
   if not u or not checkpw(str(o.get('password','')),u['passwordHash']):
    with LOCK:ATTEMPTS[ip].append(time.time())
    return self.send(401,{'error':'Usuário ou senha inválidos.'})
   sid=secrets.token_urlsafe(32);csrf=secrets.token_urlsafe(32)
   with LOCK:ATTEMPTS.pop(ip,None);SESSIONS[sid]={'uid':u['id'],'csrf':csrf,'expires':now+28800}
   return self.send(200,{'user':clean(u),'csrf':csrf},'sid='+sid+'; Path=/; HttpOnly; SameSite=Strict'+('; Secure' if os.environ.get('INTRAWEB_SECURE_COOKIE')=='1' else ''))
  s=self.session()
  if not s:return self.send(401,{'error':'Sessão expirada.'})
  u,session=s
  if not hmac.compare_digest(self.headers.get('X-CSRF-Token',''),session['csrf']):return self.send(403,{'error':'Sessão inválida.'})
  if path=='/api/logout':
   with LOCK:SESSIONS.pop(self.cookie(),None)
   return self.send(200,{'ok':True},'sid=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0')
  if path=='/api/change-password':
   p=str(o.get('password',''))
   if not checkpw(str(o.get('old','')),u['passwordHash']) or not p:return self.send(400,{'error':'Senha atual inválida ou nova senha não informada.'})
   u['passwordHash']=hashpw(p);u['mustChangePassword']=False
   with conn() as c:put(c,'users',u)
   return self.send(200,{'user':clean(u)})
  if u.get('mustChangePassword'):return self.send(403,{'error':'Altere sua senha.'})
  if path in ('/api/open','/api/favorite'):
   with conn() as c:
    a=next((x for x in load(c,'access') if x['id']==o.get('id')),None)
    if not a or not visible(a,u,load(c,'groups')):return self.send(404,{'error':'Acesso indisponível.'})
    if path=='/api/open':c.execute('insert into access_activity(user_id,access_id,opens,last_opened) values(%s,%s,1,now()) on conflict(user_id,access_id) do update set opens=access_activity.opens+1,last_opened=now()',(u['id'],a['id']))
    else:c.execute('insert into access_activity(user_id,access_id,favorite) values(%s,%s,%s) on conflict(user_id,access_id) do update set favorite=excluded.favorite',(u['id'],a['id'],bool(o.get('favorite'))))
   return self.send(200,{'ok':True})
  if u['role']!='Administrador':return self.send(403,{'error':'Acesso restrito à administração.'})
  if path not in ('/api/access','/api/groups','/api/users','/api/posts'):return self.send(404,{'error':'Não encontrado.'})
  k=path.rsplit('/',1)[-1];v=o.get('item')
  if not isinstance(v,dict) or not isinstance(v.get('id'),str) or len(v['id'])>100:raise ValueError()
  if k!='posts' and not str(v.get('name','')).strip():raise ValueError()
  with conn() as c:
   old=next((x for x in load(c,k) if x['id']==v['id']),None)
   if k=='users':
    if not v.get('login') or v.get('role') not in ('Administrador','Colaborador') or not isinstance(v.get('groups'),list):raise ValueError()
    if u['id']==v['id'] and (not v.get('active') or v['role']!='Administrador'):return self.send(400,{'error':'Você não pode remover seu próprio perfil administrador.'})
    pw=str(v.pop('password',''))
    if pw:
     v['passwordHash']=hashpw(pw);v['mustChangePassword']=True
    elif old:v['passwordHash']=old['passwordHash'];v['mustChangePassword']=old.get('mustChangePassword',False)
    else:return self.send(400,{'error':'Informe a senha inicial.'})
   if k=='groups' and old and old['name']!=v['name']:return self.send(400,{'error':'Renomear grupos não está disponível.'})
   if k in ('access','posts'):
    if not isinstance(v.get('audience'),list) or not isinstance(v.get('users'),list):raise ValueError()
    if k=='access':
     for key in ('address','installUrl'):
      val=v.get(key,'')
      if val and (key=='installUrl' or v.get('type')=='Web') and urlparse(val).scheme not in ('http','https'):return self.send(400,{'error':'Endereço web deve usar HTTP ou HTTPS.'})
     local=v.get('localAppId','')
     if not isinstance(local,str) or (local and not re.fullmatch('[a-z0-9_-]{1,40}',local)):raise ValueError()
    else:
     if not str(v.get('title','')).strip() or not str(v.get('body','')).strip():return self.send(400,{'error':'Informe título e texto.'})
     image=v.get('image','')
     if image:
      if not re.match(r'^data:image/(png|jpeg|webp);base64,',image):return self.send(400,{'error':'Imagem deve ser PNG, JPEG ou WEBP.'})
      raw=base64.b64decode(image.split(',',1)[1],validate=True)
      if len(raw)>2*1024*1024:return self.send(400,{'error':'Imagem deve ter até 2 MB.'})
      if not (raw.startswith(b'\x89PNG\r\n\x1a\n') or raw.startswith(b'\xff\xd8\xff') or (raw[:4]==b'RIFF' and raw[8:12]==b'WEBP')):raise ValueError()
     from datetime import datetime,timezone
     v['createdAt']=old.get('createdAt') if old else datetime.now(timezone.utc).isoformat();v['author']=old.get('author') if old else u['name'];v['active']=True
   put(c,k,v)
  if k=='users' and (pw or not v.get('active')):
   with LOCK:
    for sid in list(SESSIONS):
     if SESSIONS[sid]['uid']==v['id'] and sid!=self.cookie():del SESSIONS[sid]
  return self.send(200,{'ok':True})
init()
if __name__=='__main__':
 if '--criar-admin' in sys.argv:bootstrap()
 else:
  host=os.environ.get('HOST','127.0.0.1');port=int(os.environ.get('PORT','8080'));print(f'Intraweb iniciada: http://{host}:{port}',flush=True);ThreadingHTTPServer((host,port),H).serve_forever()
