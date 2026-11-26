import os, json, secrets, hashlib, hmac, time, re, sys, getpass, base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from pathlib import Path
from http.cookies import SimpleCookie
from threading import Lock
from datetime import datetime, timezone, timedelta
import personal_events
import tasks
import polls
try:
 import psycopg
 from psycopg.types.json import Jsonb
except ImportError:
 raise SystemExit('Instale as dependencias: py -m pip install -r requirements.txt')
ROOT=Path(__file__).resolve().parent
DSN=os.environ.get('DATABASE_URL','')
if not DSN: raise SystemExit('Defina DATABASE_URL antes de iniciar. Consulte LEIA_PRIMEIRO.txt')
SESSIONS={}; ATTEMPTS={}; LOCK=Lock()
MANAGED_AREAS={'events','stories','posts'}
def can_manage(user, area):
 permissions=user.get('adminPermissions')
 return user.get('role')=='Administrador' or area in MANAGED_AREAS and isinstance(permissions,list) and area in permissions
AVATARS={'', '🦁', '🐱', '🐶', '🐼', '🦊', '🐻', '🐨', '🐸', '🐧', '🐯', '🌻', '⭐'}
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
  c.execute('create table if not exists social_likes (post_id text not null, user_id text not null, primary key(post_id,user_id))')
  c.execute("alter table social_likes add column if not exists reaction text not null default 'like'")
  personal_events.create_schema(c)
  tasks.create_schema(c)
  c.execute('create table if not exists social_comments (id bigserial primary key, post_id text not null, user_id text not null, author text not null, body text not null, created_at timestamptz not null default now())')
  c.execute('create index if not exists social_comments_post_idx on social_comments(post_id,id)')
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
def story_live(story, now=None):
 try:
  if not story.get('published') or not story.get('active', True):return False
  published=datetime.fromisoformat(story['publishedAt'].replace('Z','+00:00'))
  expires=datetime.fromisoformat(story['expiresAt'].replace('Z','+00:00'))
  now=now or datetime.now(timezone.utc)
  return published.tzinfo is not None and expires.tzinfo is not None and published<=now<expires
 except (ValueError,TypeError,KeyError,AttributeError):return False
def story_expired(story, now=None):
 try:
  expires=datetime.fromisoformat(story['expiresAt'].replace('Z','+00:00'))
  return bool(story.get('published') and expires.tzinfo is not None and expires<=(now or datetime.now(timezone.utc)))
 except (ValueError,TypeError,KeyError,AttributeError):return False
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
    groups=load(c,'groups');access=load(c,'access');posts=load(c,'posts');stories=load(c,'stories');events=load(c,'events');users=load(c,'users');activity=c.execute('select access_id,opens,favorite,last_opened from access_activity where user_id=%s',(u['id'],)).fetchall();personal=personal_events.list_personal(c,u['id'])
   with conn() as c:
    task_records=load(c,'task_lists');task_lists=tasks.select_lists(c,u,groups,task_records);task_management=tasks.management(u,groups,users,task_records);poll_items=polls.project(load(c,'polls'),load(c,'poll_votes'),u,groups)
   allowed=[a for a in access if visible(a,u,groups)]
   feed=[p for p in posts if visible(p,u,groups) and p.get('published')]
   active_stories=[p for p in stories if story_live(p) and visible(p,u,groups)]
   interactions={p['id']:{'likes':0,'liked':False,'reaction':None,'reactions':{},'comments':[]} for p in feed}
   if interactions:
    with conn() as c:
     postids=list(interactions)
     likes=c.execute('select post_id,user_id,reaction from social_likes where post_id = any(%s)',(postids,)).fetchall()
     comments=c.execute('select id,post_id,author,body,created_at from social_comments where post_id = any(%s) order by id',(postids,)).fetchall()
    for postid,userid,reaction in likes:
     interactions[postid]['likes']+=1
     counts=interactions[postid]['reactions'];counts[reaction]=counts.get(reaction,0)+1
     if userid==u['id']:interactions[postid]['liked']=True;interactions[postid]['reaction']=reaction
    for ident,postid,author,body,created in comments:
     interactions[postid]['comments'].append({'id':ident,'author':author,'body':body,'createdAt':created.isoformat()})
   admin=u['role']=='Administrador'
   permissions={k for k in MANAGED_AREAS if can_manage(u,k)}
   management=None
   if admin or permissions:
    management={'access':access if admin else [],'posts':posts if can_manage(u,'posts') else [],'stories':stories if can_manage(u,'stories') else [],'events':events if can_manage(u,'events') else [],'groups':groups if admin else [{k:g.get(k) for k in ('id','name','active')} for g in groups],'users':[clean(x) for x in users] if admin else [{k:x.get(k) for k in ('id','name','active')} for x in users]}
   return self.send(200,{'user':clean(u),'access':allowed,'feed':sorted(feed,key=lambda x:x.get('publishedAt') or x.get('createdAt') or '',reverse=True),'stories':sorted(active_stories,key=lambda x:x.get('publishedAt',''),reverse=True),'events':[e for e in events if visible(e,u,groups)],'personalEvents':personal,'taskLists':task_lists,'taskManagement':task_management,'polls':poll_items,'interactions':interactions,'activity':{x[0]:{'opens':x[1],'favorite':x[2],'lastOpened':x[3].isoformat() if x[3] else None} for x in activity},'admin':management})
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
  if path in ('/api/task-lists','/api/task-progress'):
   try:
    with conn() as c:
     groups=load(c,'groups');users=load(c,'users')
     if path=='/api/task-lists':result=tasks.save(c,u,o.get('item'),groups,users,Jsonb)
     else:tasks.progress(c,u,groups,o.get('listId'),o.get('itemId'),o.get('date'),o.get('done'));result=None
    return self.send(200,{'ok':True,**({'item':result} if result else {})})
   except tasks.Forbidden as e:return self.send(403,{'error':str(e)})
   except tasks.NotFound as e:return self.send(404,{'error':str(e)})
   except tasks.Conflict as e:return self.send(409,{'error':str(e)})
   except (ValueError,TypeError,KeyError) as e:return self.send(400,{'error':str(e) or 'Dados inválidos.'})
  if path=='/api/personal-events':
   with conn() as c: item=personal_events.save_personal(c,u['id'],o.get('item'),Jsonb)
   return self.send(200,{'ok':True,'item':item}) if item else self.send(404,{'error':'Compromisso não encontrado.'})
  if path=='/api/personal-events-delete':
   with conn() as c: deleted=personal_events.delete_personal(c,u['id'],o.get('id'))
   return self.send(200,{'ok':True}) if deleted else self.send(404,{'error':'Compromisso não encontrado.'})
  if path in ('/api/polls','/api/poll-vote'):
   with conn() as c:
    groups=load(c,'groups')
    if path=='/api/polls':
     if not polls.can_create(u,groups):return self.send(403,{'error':'Sem permissão para criar enquetes.'})
     try:item=polls.create(o.get('item'),u,groups)
     except tasks.Forbidden as e:return self.send(403,{'error':str(e)})
     c.execute('select pg_advisory_xact_lock(hashtextextended(%s,0))',(item['id'],))
     if any(x['id']==item['id'] for x in load(c,'polls')):return self.send(409,{'error':'Enquete já cadastrada.'})
     put(c,'polls',item)
    else:
     ident=o.get('id');option=o.get('optionId')
     if not tasks.valid_id(ident) or not isinstance(option,str):raise ValueError()
     c.execute('select pg_advisory_xact_lock(hashtextextended(%s,0))',(polls.vote_id(ident,u['id']),))
     poll=next((x for x in load(c,'polls') if x['id']==ident),None)
     try:record=polls.vote(poll,u,groups,option)
     except tasks.NotFound as e:return self.send(404,{'error':str(e)})
     put(c,'poll_votes',record)
   return self.send(200,{'ok':True})
  if path in ('/api/post-like','/api/post-reaction','/api/post-comment'):
   postid=o.get('id')
   if not isinstance(postid,str):raise ValueError()
   with conn() as c:
    post=next((x for x in load(c,'posts') if x['id']==postid),None)
    if not post or not post.get('published') or not visible(post,u,load(c,'groups')):return self.send(404,{'error':'Post indisponível.'})
    if path in ('/api/post-like','/api/post-reaction'):
     if post.get('allowReactions',True) is False:return self.send(403,{'error':'Reações desativadas para este post.'})
     if path=='/api/post-like':
      if not isinstance(o.get('liked'),bool):raise ValueError()
      reaction='like' if o['liked'] else None
     else:
      reaction=o.get('reaction')
      if reaction is not None and reaction not in ('like','love','haha','wow','sad','celebrate'):raise ValueError()
     if reaction:c.execute('insert into social_likes(post_id,user_id,reaction) values(%s,%s,%s) on conflict(post_id,user_id) do update set reaction=excluded.reaction',(postid,u['id'],reaction))
     else:c.execute('delete from social_likes where post_id=%s and user_id=%s',(postid,u['id']))
    else:
     if post.get('allowComments',True) is False:return self.send(403,{'error':'Comentários desativados para este post.'})
     body=o.get('body')
     if not isinstance(body,str) or not body.strip() or len(body.strip())>1000:return self.send(400,{'error':'O comentário deve conter de 1 a 1.000 caracteres.'})
     c.execute('insert into social_comments(post_id,user_id,author,body) values(%s,%s,%s,%s)',(postid,u['id'],u['name'],body.strip()))
   return self.send(200,{'ok':True})
  if path in ('/api/open','/api/favorite'):
   with conn() as c:
    a=next((x for x in load(c,'access') if x['id']==o.get('id')),None)
    if not a or not visible(a,u,load(c,'groups')):return self.send(404,{'error':'Acesso indisponível.'})
    if path=='/api/open':c.execute('insert into access_activity(user_id,access_id,opens,last_opened) values(%s,%s,1,now()) on conflict(user_id,access_id) do update set opens=access_activity.opens+1,last_opened=now()',(u['id'],a['id']))
    else:c.execute('insert into access_activity(user_id,access_id,favorite) values(%s,%s,%s) on conflict(user_id,access_id) do update set favorite=excluded.favorite',(u['id'],a['id'],bool(o.get('favorite'))))
   return self.send(200,{'ok':True})
  if path=='/api/story-republish':
   if not can_manage(u,'stories'):return self.send(403,{'error':'Sem permissão para administrar stories.'})
   source_id=o.get('id')
   if not isinstance(source_id,str) or not source_id or len(source_id)>100:raise ValueError()
   with conn() as c:
    old=next((x for x in load(c,'stories') if x['id']==source_id),None)
    if not old:return self.send(404,{'error':'Story não encontrado.'})
    if not story_expired(old):return self.send(409,{'error':'Somente stories expirados podem ser republicados.'})
    now=datetime.now(timezone.utc)
    new={**old,'id':secrets.token_hex(16),'sourceStoryId':old['id'],'createdAt':now.isoformat(),'author':u['name'],'createdBy':u['id'],'published':True,'active':True,'publishedAt':now.isoformat(),'expiresAt':(now+timedelta(days=7)).isoformat()}
    put(c,'stories',new)
   return self.send(200,{'ok':True,'id':new['id']})
  if path not in ('/api/access','/api/groups','/api/users','/api/posts','/api/stories','/api/events'):return self.send(404,{'error':'Não encontrado.'})
  k=path.rsplit('/',1)[-1]
  if not can_manage(u,k):return self.send(403,{'error':'Sem permissão para esta área administrativa.'})
  v=o.get('item')
  if not isinstance(v,dict) or not isinstance(v.get('id'),str) or len(v['id'])>100:raise ValueError()
  if k not in ('posts','stories','events') and not str(v.get('name','')).strip():raise ValueError()
  with conn() as c:
   old=next((x for x in load(c,k) if x['id']==v['id']),None)
   if k=='stories' and old and story_expired(old):return self.send(409,{'error':'Este story expirou. Use Republicar para preservar o histórico.'})
   if k=='users':
    perms=v.get('adminPermissions',[])
    if not isinstance(perms,list) or any(not isinstance(x,str) or x not in MANAGED_AREAS for x in perms) or len(set(perms))!=len(perms):raise ValueError()
    if not isinstance(v.get('avatar',''),str) or v.get('avatar','') not in AVATARS:return self.send(400,{'error':'Avatar inválido.'})
    if not v.get('login') or v.get('role') not in ('Administrador','Colaborador') or not isinstance(v.get('groups'),list):raise ValueError()
    if u['id']==v['id'] and (not v.get('active') or v['role']!='Administrador'):return self.send(400,{'error':'Você não pode remover seu próprio perfil administrador.'})
    pw=str(v.pop('password',''))
    if pw:
     v['passwordHash']=hashpw(pw);v['mustChangePassword']=True
    elif old:v['passwordHash']=old['passwordHash'];v['mustChangePassword']=old.get('mustChangePassword',False)
    else:return self.send(400,{'error':'Informe a senha inicial.'})
   if k=='groups':
    if old and old['name']!=v['name']:return self.send(400,{'error':'Renomear grupos não está disponível.'})
    try:tasks.valid_managers(v,load(c,'users'))
    except (ValueError,TypeError,KeyError) as e:return self.send(400,{'error':str(e) or 'Gestores inválidos.'})
   if k=='events':
    v['createdBy']=old.get('createdBy') if old else u['id']
    v['recurrence']=tasks.normalize_recurrence(v.get('recurrence',old.get('recurrence') if old else None))
    v['time']=tasks.normalize_time(v.get('time',old.get('time','') if old else ''))
    if not isinstance(v.get('title'),str) or not v['title'].strip() or len(v['title'])>200:raise ValueError()
    if not isinstance(v.get('eventDate'),str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',v['eventDate']):raise ValueError()
    datetime.strptime(v['eventDate'],'%Y-%m-%d')
    if not isinstance(v.get('audience'),list) or not isinstance(v.get('users'),list) or not (v['audience'] or v['users']):raise ValueError()
    if not isinstance(v.get('body',''),str) or len(v.get('body',''))>3000:raise ValueError()
    if v.get('category') not in ('Evento','Feriado','Contabilidade','Aviso','Promoções'):raise ValueError()
    if not isinstance(v.get('location',''),str) or len(v.get('location',''))>150:raise ValueError()
    if not isinstance(v.get('active'),bool):raise ValueError()
   if k in ('access','posts','stories'):
    if not isinstance(v.get('audience'),list) or not isinstance(v.get('users'),list):raise ValueError()
    if k=='access':
     for key in ('address','installUrl'):
      val=v.get(key,'')
      if val and (key=='installUrl' or v.get('type')=='Web') and urlparse(val).scheme not in ('http','https'):return self.send(400,{'error':'Endereço web deve usar HTTP ou HTTPS.'})
     local=v.get('localAppId','')
     if not isinstance(local,str) or (local and not re.fullmatch('[a-z0-9_-]{1,40}',local)):raise ValueError()
    else:
     if not str(v.get('title','')).strip():return self.send(400,{'error':'Informe o título.'})
     if k=='posts' and not str(v.get('body','')).strip():return self.send(400,{'error':'Informe o texto.'})
     if k=='stories' and not str(v.get('body','')).strip() and not v.get('image'):return self.send(400,{'error':'O story precisa de texto ou imagem.'})
     for option in ('allowReactions','allowComments'):
      if option in v and not isinstance(v[option],bool):raise ValueError()
     event_date=v.get('eventDate','')
     if event_date:
      if not isinstance(event_date,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',event_date):raise ValueError()
      datetime.strptime(event_date,'%Y-%m-%d')
     image=v.get('image','')
     if image:
      if not re.match(r'^data:image/(png|jpeg|webp);base64,',image):return self.send(400,{'error':'Imagem deve ser PNG, JPEG ou WEBP.'})
      raw=base64.b64decode(image.split(',',1)[1],validate=True)
      if len(raw)>2*1024*1024:return self.send(400,{'error':'Imagem deve ter até 2 MB.'})
      if not (raw.startswith(b'\x89PNG\r\n\x1a\n') or raw.startswith(b'\xff\xd8\xff') or (raw[:4]==b'RIFF' and raw[8:12]==b'WEBP')):raise ValueError()
     now=datetime.now(timezone.utc)
     v['createdBy']=old.get('createdBy') if old else u['id'];v['createdAt']=old.get('createdAt') if old else now.isoformat();v['author']=old.get('author') if old else u['name'];v['active']=True
     if k=='posts':
      if v.get('published'):
       v['publishedAt']=(old.get('publishedAt') or old.get('createdAt') or now.isoformat()) if old and old.get('published') else now.isoformat()
      else:v['publishedAt']=None
     if k=='stories':
      if v.get('published'):
       if not old or not old.get('published') or not old.get('publishedAt') or not old.get('expiresAt'):
        v['publishedAt']=now.isoformat();v['expiresAt']=(now+timedelta(days=7)).isoformat()
       else:v['publishedAt']=old['publishedAt'];v['expiresAt']=old['expiresAt']
      else:v['publishedAt']=None;v['expiresAt']=None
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
