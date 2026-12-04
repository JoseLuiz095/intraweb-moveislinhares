"""Prévia local isolada: nenhuma conexão ou gravação no banco da instalação."""
import json
import argparse
import socket
import mimetypes
import secrets
import sys
import threading
import webbrowser
from datetime import date, datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import personal_events
import tasks
import polls
import access_folders
import layout_preferences
import publication_schedule

ROOT=Path(__file__).resolve().parent
DIST=(ROOT/'dist').resolve()

class Cursor:
 def __init__(self,rows=()):self.rows=list(rows)
 def fetchall(self):return self.rows
 def fetchone(self):return self.rows[0] if self.rows else None

class MemoryDB:
 """Subconjunto de SQL para reutilizar validações de tarefas na prévia."""
 def __init__(self,state):self.state=state
 def execute(self,sql,args=()):
  s=self.state
  if sql.startswith('select pg_advisory'):return Cursor()
  if sql.startswith("select data from records where kind='task_lists'"):
   return Cursor([(x,) for x in s.records['task_lists'] if x['id']==args[0]])
  if sql.startswith('insert into records'):s.put(args[0],args[2]);return Cursor()
  if sql.startswith('select 1 from task_progress'):return Cursor([(1,)] if any(x[0]==args[0] for x in s.progress) else [])
  if sql.startswith('select list_id,item_id,occurrence_date,scope_id from task_progress'):
   return Cursor([(a,b,date.fromisoformat(d),scope) for a,b,d,scope in s.progress if a in args[0] and scope in args[1:]])
  if sql.startswith('select item_id from task_progress'):
   return Cursor([(b,) for a,b,d,scope in s.progress if (a,d,scope)==tuple(args)])
  if sql.startswith('insert into task_progress'):s.progress.add(tuple(args));return Cursor()
  if sql.startswith('delete from task_progress'):s.progress.discard(tuple(args));return Cursor()
  if sql.startswith('select data from personal_events'):
   return Cursor([(v,) for (owner,ident),v in s.personal.items() if owner==args[0] and (len(args)<2 or ident==args[1])])
  if sql.startswith('insert into personal_events'):
   owner,ident,record=args;s.personal[(owner,ident)]=record;return Cursor()
  if sql.startswith('update personal_events'):
   record,owner,ident=args
   if (owner,ident) not in s.personal:return Cursor()
   s.personal[(owner,ident)]=record;return Cursor([(ident,)])
  if sql.startswith('delete from personal_events'):
   owner,ident=args
   if (owner,ident) not in s.personal:return Cursor()
   del s.personal[(owner,ident)];return Cursor([(ident,)])
  raise RuntimeError('Operação indisponível na prévia')

class DemoState:
 def __init__(self):
  self.lock=threading.RLock();self.csrf=secrets.token_urlsafe(24);self.progress=set();self.personal={};self.activity={};self.interactions={}
  self.user={'id':'demo-admin','name':'Usuário de demonstração','login':'demonstracao','role':'Administrador','groups':['Loja Exemplo'],'active':True,'adminPermissions':[]}
  today=date.today().isoformat();now=datetime.now(timezone.utc);ts=now.isoformat();end=(now+timedelta(days=7)).isoformat()
  groups=[{'id':'grupo-demo','name':'Loja Exemplo','active':True,'description':'Grupo fictício','taskManagers':['demo-admin']}]
  users=[self.user,{'id':'demo-caixa','name':'Pessoa do caixa','login':'caixa-demo','role':'Colaborador','groups':['Loja Exemplo'],'active':True},{'id':'demo-gerente','name':'Pessoa gerente','login':'gerente-demo','role':'Colaborador','groups':['Loja Exemplo'],'active':True}]
  access=[{'id':'acesso-demo','name':'Sistema de exemplo','type':'Web','category':'Demonstração','address':'','description':'Este acesso é ilustrativo.','audience':['Geral'],'users':[],'active':True}]
  posts=[{'id':'post-demo','title':'Bem-vindo à prévia','body':'Dados de exemplo, disponíveis apenas enquanto esta janela estiver aberta.','author':'Comunicação interna','category':'Comunicado','image':'','audience':['Geral'],'users':[],'published':True,'active':True,'publishedAt':ts,'createdAt':ts,'allowReactions':True,'allowComments':True}]
  stories=[{'id':'story-demo','title':'Novidades da equipe','body':'Um exemplo de story na prévia.','author':'Comunicação interna','category':'Novidades','image':'','audience':['Geral'],'users':[],'published':True,'active':True,'publishedAt':ts,'createdAt':ts,'expiresAt':end}]
  for i,name in enumerate(('Atendimento','Financeiro','Estoque','Vendas','Logística','Recursos humanos','Suporte','Compras','Relatórios','Treinamentos','Qualidade','Comunicação','Gestão','Projetos','Cadastro','Faturamento','Entregas','Serviços','Planejamento'),start=1):
   access.append({'id':'acesso-demo-%02d'%i,'name':name+' · exemplo','type':'Web','category':'Demonstração','address':'','description':'Acesso fictício da prévia.','audience':['Geral'],'users':[],'active':True})
  for i,title in enumerate(('Aviso da equipe','Rotina de hoje','Agenda da semana','Comunicado interno','Novidade no atendimento','Dica para a equipe','Informação importante','Calendário da loja','Atualização de processos','Boas práticas'),start=1):
   posts.append({'id':'post-demo-%02d'%i,'title':title,'body':'Conteúdo fictício para demonstração da paginação.','author':'Comunicação interna','category':'Comunicado','image':'','audience':['Geral'],'users':[],'published':True,'active':True,'publishedAt':ts,'createdAt':ts,'allowReactions':True,'allowComments':True})
  for i,title in enumerate(('Momento da equipe','Aviso rápido'),start=2):
   stories.append({'id':'story-demo-%02d'%i,'title':title,'body':'Story ilustrativo da prévia.','author':'Comunicação interna','category':'Novidades','image':'','audience':['Geral'],'users':[],'published':True,'active':True,'publishedAt':ts,'createdAt':ts,'expiresAt':end})
  events=[{'id':'evento-demo','title':'Reunião de exemplo','eventDate':today,'time':'09:00','body':'Um evento fictício.','category':'Evento','location':'','audience':['Geral'],'users':[],'active':True,'recurrence':{'unit':'none','interval':1}}]
  self.records={'users':users,'groups':groups,'access':access,'posts':posts,'stories':stories,'events':events,'task_lists':[],'polls':[],'poll_votes':[],'user_layouts':[],'user_alert_settings':[]};self.db=MemoryDB(self)
  sample={'id':'lista-demo','title':'Abertura da loja','body':'Lista ilustrativa','eventDate':today,'time':'','group':'Loja Exemplo','audienceMode':'group','users':[],'statusMode':'individual','recurrence':{'unit':'none','interval':1},'items':[{'id':'demo-item-1','title':'Conferir abertura','role':'Gerente','users':[]},{'id':'demo-item-2','title':'Organizar o caixa','role':'Caixa','users':[]}],'active':True,'personal':False}
  self.put('task_lists',tasks.normalize(self.user,sample,groups,users))
 def put(self,kind,item):
  entries=self.records.setdefault(kind,[]);self.records[kind]=[x for x in entries if x.get('id')!=item.get('id')]+[item.copy()]
 def data(self):
  r=self.records;u=self.user;feed=[x for x in r['posts'] if publication_schedule.post_live(x)]
  return {'accessOrganization':access_folders.project([a for a in r['access'] if a.get('active',True)],r.get('access_folders',[]),next((x for x in r.get('access_organizations',[]) if x.get('id')==u['id']),None)),'preview':True,'user':u,'access':[x for x in r['access'] if x.get('active',True)],'feed':list(reversed(feed)),
   'stories':[x for x in reversed(r['stories']) if publication_schedule.story_live(x)],
   'events':[x for x in r['events'] if x.get('active',True)],'personalEvents':personal_events.list_personal(self.db,u['id']),
   'polls':polls.project(r['polls'],r['poll_votes'],u,r['groups']),'pollManagement':polls.management(r['polls'],r['poll_votes'],u,r['groups']),'layout':next((x for x in r['user_layouts'] if x.get('id')==u['id']),None),'alertSettings':next((x for x in r['user_alert_settings'] if x.get('id')==u['id']),None),'taskLists':tasks.select_lists(self.db,u,r['groups'],r['task_lists']),'taskManagement':tasks.management(u,r['groups'],r['users'],r['task_lists']),
   'activity':self.activity,'interactions':self.interactions,'admin':{'accessFolders':r.get('access_folders',[]),**{k:r[k] for k in ('access','posts','stories','events','groups','users')}}}

class Handler(BaseHTTPRequestHandler):
 def log_message(self,fmt,*args):pass
 @property
 def state(self):return self.server.demo
 def send_json(self,status,data):
  body=json.dumps(data,ensure_ascii=False).encode('utf-8');self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
 def do_GET(self):
  path=urlparse(self.path).path;s=self.state
  if path=='/api/smtp':return self.send_json(200,{'settings':{},'keyReady':None})
  if path=='/api/services':return self.send_json(200,{'services':{}})
  if path=='/api/session':return self.send_json(200,{'preview':True,'user':s.user,'csrf':s.csrf})
  if path=='/api/data':
   with s.lock:return self.send_json(200,s.data())
  if path=='/api/version':return self.send_json(200,{'application':'conecta-preview','version':(ROOT/'VERSION').read_text(encoding='utf-8').strip(),'preview':True})
  target=(DIST/('index.html' if path=='/' else path.lstrip('/'))).resolve()
  if not target.is_relative_to(DIST) or not target.is_file():return self.send_json(404,{'error':'Não encontrado.'})
  body=target.read_bytes();mime={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.svg':'image/svg+xml','.webmanifest':'application/manifest+json'}.get(target.suffix) or mimetypes.guess_type(str(target))[0] or 'application/octet-stream'
  self.send_response(200);self.send_header('Content-Type',mime);self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' data: http: https:; style-src 'self'; object-src 'none'; base-uri 'self'; frame-src https://correio.moveislinhares.com.br https://mlchat.moveislinhares.com.br; frame-ancestors 'none'");self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
 def do_POST(self):
  s=self.state;origin=urlparse(self.headers.get('Origin',''));host=self.headers.get('Host','')
  if not origin.netloc or origin.netloc!=host or origin.scheme!='http' or self.headers.get('X-CSRF-Token')!=s.csrf:return self.send_json(403,{'error':'Sessão ou origem inválida.'})
  try:
   n=int(self.headers.get('Content-Length','0'))
   if n<0 or n>4500000:return self.send_json(413,{'error':'Dados excedem o limite.'})
   payload=json.loads(self.rfile.read(n) or b'{}')
   if not isinstance(payload,dict):raise ValueError('Dados inválidos.')
   with s.lock:result=self.mutate(urlparse(self.path).path,payload)
   return self.send_json(200,result)
  except tasks.Forbidden as e:return self.send_json(403,{'error':str(e)})
  except tasks.NotFound as e:return self.send_json(404,{'error':str(e)})
  except (tasks.Conflict,access_folders.Conflict) as e:return self.send_json(409,{'error':str(e)})
  except (ValueError,TypeError,KeyError,json.JSONDecodeError) as e:return self.send_json(400,{'error':str(e) or 'Dados inválidos.'})
 def mutate(self,path,payload):
  s=self.state;r=s.records;u=s.user;db=s.db
  if path=='/api/access-folders':
   folder,affected=access_folders.admin_folder_action(payload,r.get('access_folders',[]),r['access'])
   for item in affected:s.put('access',item)
   s.put('access_folders',folder);return {'ok':True}
  if path=='/api/access-organization':
   old=next((x for x in r.get('access_organizations',[]) if x.get('id')==u['id']),None)
   allowed=[a for a in r['access'] if a.get('active',True)]
   item=access_folders.mutate(u,payload,allowed,r.get('access_folders',[]),old);s.put('access_organizations',item)
   return {'ok':True,'organization':access_folders.project(allowed,r.get('access_folders',[]),item)}
  if path in ('/api/smtp','/api/smtp-test','/api/improvements'):raise ValueError('Use a instalação conectada ao banco para configurar e testar o SMTP. A prévia não envia e-mails.')
  if path=='/api/alert-settings':
   item=layout_preferences.alert_settings(payload.get('intervalMinutes'),u['id'],payload.get('durationSeconds',5));s.put('user_alert_settings',item);return {'ok':True,'settings':item}
  if path=='/api/layout':
   current=next((x for x in r['user_layouts'] if x.get('id')==u['id']),None)
   item=layout_preferences.update(current,payload.get('page'),payload.get('order'),u['id']);s.put('user_layouts',item);return {'ok':True,'layout':item}
  if path=='/api/polls':
   item=polls.create(payload.get('item'),u,r['groups'])
   if any(x['id']==item['id'] for x in r['polls']):raise tasks.Conflict('Enquete já cadastrada.')
   s.put('polls',item);return {'ok':True}
  if path=='/api/poll-vote':
   poll=next((x for x in r['polls'] if x['id']==payload.get('id')),None)
   item=polls.vote(poll,u,r['groups'],payload.get('optionId'));s.put('poll_votes',item);return {'ok':True}
  if path=='/api/task-lists':return {'ok':True,'item':tasks.save(db,u,payload.get('item'),r['groups'],r['users'],lambda x:x)}
  if path=='/api/task-progress':
   tasks.progress(db,u,r['groups'],payload.get('listId'),payload.get('itemId'),payload.get('date'),payload.get('done'));return {'ok':True}
  if path=='/api/personal-events':
   item=personal_events.save_personal(db,u['id'],payload.get('item'),lambda x:x)
   if not item:raise tasks.NotFound('Compromisso não encontrado.')
   return {'ok':True,'item':item}
  if path=='/api/personal-events-delete':
   if not personal_events.delete_personal(db,u['id'],payload.get('id')):raise tasks.NotFound('Compromisso não encontrado.')
   return {'ok':True}
  if path in ('/api/favorite','/api/open'):
   ident=payload.get('id')
   if not any(a['id']==ident for a in r['access']):raise tasks.NotFound('Acesso indisponível.')
   activity=s.activity.setdefault(ident,{'opens':0,'favorite':False})
   if path.endswith('favorite'):activity['favorite']=bool(payload.get('favorite'))
   else:activity['opens']+=1;activity['lastOpened']=datetime.now(timezone.utc).isoformat()
   return {'ok':True}
  if path in ('/api/post-reaction','/api/post-comment','/api/post-like'):
   ident=payload.get('id');post=next((x for x in r['posts'] if x['id']==ident and publication_schedule.post_live(x)),None)
   if not post:raise tasks.NotFound('Comunicação indisponível.')
   data=s.interactions.setdefault(ident,{'reaction':None,'reactions':{},'comments':[],'likes':0,'liked':False})
   if path.endswith('comment'):
    if post.get('allowComments',True) is False:raise tasks.Forbidden('Comentários desativados.')
    body=payload.get('body');
    if not isinstance(body,str) or not body.strip() or len(body)>1000:raise ValueError('Comentário inválido.')
    data['comments'].append({'id':secrets.token_hex(8),'author':u['name'],'body':body.strip(),'createdAt':datetime.now(timezone.utc).isoformat()})
   else:
    if post.get('allowReactions',True) is False:raise tasks.Forbidden('Reações desativadas.')
    reaction=('like' if payload.get('liked') else None) if path.endswith('post-like') else payload.get('reaction')
    if reaction not in (None,'like','love','haha','wow','sad','celebrate'):raise ValueError('Reação inválida.')
    data.update(reaction=reaction,reactions={reaction:1} if reaction else {},likes=int(bool(reaction)),liked=bool(reaction))
   return {'ok':True}
  if path=='/api/story-republish':
   old=next((x for x in r['stories'] if x['id']==payload.get('id')),None)
   if not old:raise tasks.NotFound('Story não encontrado.')
   now=datetime.now(timezone.utc)
   if not old.get('published') or not old.get('expiresAt') or datetime.fromisoformat(old['expiresAt'])>now:raise tasks.Conflict('Somente stories expirados podem ser republicados.')
   item={**old,'id':secrets.token_hex(16),'sourceStoryId':old['id'],'displayStartAt':None,'publishedAt':now.isoformat(),'expiresAt':(now+timedelta(days=7)).isoformat()};s.put('stories',item);return {'ok':True,'id':item['id']}
  if path in ('/api/events','/api/posts','/api/stories','/api/groups','/api/users','/api/access'):
   kind=path.rsplit('/',1)[-1];item=payload.get('item')
   if not isinstance(item,dict) or not tasks.valid_id(item.get('id')):raise ValueError('Identificador inválido.')
   item=item.copy();old=next((x for x in r[kind] if x['id']==item['id']),None)
   if kind=='access':access_folders.admin_move(item,old,r.get('access_folders',[]))
   if kind=='groups':tasks.valid_managers(item,r['users'])
   if kind=='events':
    item['createdBy']=(old or {}).get('createdBy') if old else u['id']
    tasks.text(item.get('title'),200,True);tasks.day(item.get('eventDate'));item['time']=tasks.normalize_time(item.get('time',old.get('time','') if old else ''));item['recurrence']=tasks.normalize_recurrence(item.get('recurrence',old.get('recurrence') if old else None))
    if item.get('category') not in ('Evento','Feriado','Contabilidade','Aviso','Promoções'):raise ValueError('Tipo de evento inválido.')
    if not isinstance(item.get('audience'),list) or not isinstance(item.get('users'),list) or not (item['audience'] or item['users']):raise ValueError('Selecione o público.')
   if kind in ('posts','stories'):
    tasks.text(item.get('title'),200,True);now=datetime.now(timezone.utc)
    item.update(createdBy=(old or {}).get('createdBy') if old else u['id'],author=(old or {}).get('author',u['name']),createdAt=(old or {}).get('createdAt',now.isoformat()),active=True)
    publication_schedule.apply(item,old,kind,now)
   if kind=='users':item.pop('password',None);item.pop('passwordHash',None)
   s.put(kind,item);return {'ok':True}
  if path in ('/api/logout','/api/change-password'):raise tasks.Forbidden('Esta ação não está disponível na prévia.')
  raise tasks.NotFound('Operação não encontrada na prévia.')

class Server(ThreadingHTTPServer):
 daemon_threads=True
 def __init__(self,address):super().__init__(address,Handler);self.demo=DemoState()

def preview_addresses(port):
 addresses=set()
 try:
  for info in socket.getaddrinfo(socket.gethostname(),None,socket.AF_INET):
   address=info[4][0]
   if not address.startswith('127.') and address!='0.0.0.0':addresses.add(address)
 except OSError:pass
 return ['http://%s:%d/'%(address,port) for address in sorted(addresses)]

def main():
 parser=argparse.ArgumentParser(description='Prévia visual com dados fictícios, sem banco.')
 parser.add_argument('--rede',action='store_true',help='Permite acesso de outras máquinas da rede.')
 parser.add_argument('--porta',type=int,default=8089,help='Porta da prévia (padrão: 8089).')
 args=parser.parse_args()
 if not 1<=args.porta<=65535:parser.error('Informe uma porta entre 1 e 65535.')
 if not (DIST/'index.html').is_file():raise SystemExit('Prévia indisponível: dist/index.html não encontrado no pacote.')
 host='0.0.0.0' if args.rede else '127.0.0.1'
 try:server=Server((host,args.porta))
 except OSError as error:
  if args.rede:raise SystemExit('Não foi possível iniciar a prévia na porta %d. Feche a outra prévia ou use --porta com outra porta. Detalhe: %s'%(args.porta,error))
  server=Server((host,0))
 url='http://127.0.0.1:%d/'%server.server_port
 print('CONECTA — PRÉVIA '+('EM REDE' if args.rede else 'LOCAL'),flush=True)
 print('Dados fictícios, sem acesso ao banco ou configuração da instalação.',flush=True)
 print('As alterações existem apenas na memória e serão apagadas ao encerrar.',flush=True)
 print('Neste computador: '+url,flush=True)
 if args.rede:
  addresses=preview_addresses(server.server_port)
  for address in addresses:print('Em outra máquina da mesma rede: '+address,flush=True)
  if not addresses:print('Em outra máquina: http://IP_DESTE_COMPUTADOR:%d/ (consulte o IPv4 com ipconfig).'%server.server_port,flush=True)
  print('Todos compartilham os mesmos dados fictícios desta prévia.',flush=True)
  print('Se o Firewall do Windows perguntar, permita o acesso na rede privada.',flush=True)
 print('Mantenha esta janela aberta. Para encerrar, pressione Ctrl+C.',flush=True)
 try:
  webbrowser.open(url);server.serve_forever()
 except KeyboardInterrupt:print('\nPrévia encerrada.',flush=True)
 finally:server.server_close()

if __name__=='__main__':main()
