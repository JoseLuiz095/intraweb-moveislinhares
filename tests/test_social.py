"""Regressao de regras sociais usando armazenamento simulado; nao substitui teste PostgreSQL."""
import smtp_service
import access_folders
import connected_services
import io
import json
import os
import sys
import types
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

root=Path(__file__).resolve().parents[1]
source=(root/'server.py').read_text(encoding='utf8').replace('\ninit()\nif __name__', '\nif __name__')
psycopg=types.ModuleType('psycopg');psycopg.IntegrityError=type('IntegrityError',(Exception,),{})
jsonmod=types.ModuleType('psycopg.types.json');jsonmod.Jsonb=lambda x:x
modules={'psycopg':psycopg,'psycopg.types':types.ModuleType('psycopg.types'),'psycopg.types.json':jsonmod}
with patch.dict(sys.modules,modules),patch.dict(os.environ,{'DATABASE_URL':'mock'}):
 app=types.ModuleType('intranet_test');app.__file__=str(root/'server.py');exec(compile(source,str(root/'server.py'),'exec'),app.__dict__)

class Cursor:
 def __init__(self,rows=()):self.rows=list(rows)
 def fetchall(self):return self.rows
 def fetchone(self):return self.rows[0] if self.rows else None
class DB:
 def __init__(self):self.records={'users':[], 'groups':[], 'posts':[], 'stories':[], 'events':[], 'access':[]};self.likes={};self.comments=[]
 def __enter__(self):return self
 def __exit__(self,*args):pass
 def execute(self,sql,args=()):
  if sql.startswith('select pg_advisory') or sql.startswith('delete from password_resets'):return Cursor([])
  if sql.startswith('select access_id') or sql.startswith('select data from personal_events'):return Cursor([])
  if sql.startswith('select post_id,user_id,reaction from social_likes'):return Cursor([(p,u,r) for (p,u),r in self.likes.items() if p in args[0]])
  if sql.startswith('select id,post_id,author,body,created_at from social_comments'):return Cursor([x for x in self.comments if x[1] in args[0]])
  if sql.startswith('insert into social_likes'):self.likes[(args[0],args[1])]=args[2];return Cursor()
  if sql.startswith('delete from social_likes'):self.likes.pop((args[0],args[1]),None);return Cursor()
  if sql.startswith('insert into social_comments'):
   self.comments.append((len(self.comments)+1,args[0],args[2],args[3],datetime.now(timezone.utc)));return Cursor()
  raise AssertionError('SQL nao simulado: '+sql)
 def put(self,k,v):
  self.records.setdefault(k,[]);self.records[k][:]=[x for x in self.records[k] if x['id']!=v['id']]+[v.copy()]

class SocialTests(unittest.TestCase):
 def setUp(self):
  self.db=DB();app.conn=lambda:self.db;app.load=lambda c,k:list(c.records.get(k,[]));app.put=lambda c,k,v:c.put(k,v)
  self.admin={'id':'a','name':'Ana','role':'Administrador','login':'ana','groups':['TI'],'active':True,'passwordHash':app.hashpw('teste')}
  self.loja={'id':'b','name':'Bia','role':'Colaborador','login':'bia','groups':['Loja'],'active':True,'passwordHash':app.hashpw('teste')}
  self.db.records['users']=[self.admin,self.loja]
  self.db.records['groups']=[{'id':'g1','name':'TI','active':True},{'id':'g2','name':'Loja','active':True}]
 def req(self,method,path,user,body=None):
  h=object.__new__(app.H);h.path=path;h.session=lambda:(user,{'csrf':'c'});h.cookie=lambda:'cookie';result=[];h.send=lambda status,obj=None,cookie=None:result.append((status,obj));h.headers={'Origin':'http://localhost:8080','Host':'localhost:8080','X-CSRF-Token':'c'}
  if method=='POST':
   raw=json.dumps(body).encode();h.headers['Content-Length']=str(len(raw));h.rfile=io.BytesIO(raw);h.post()
  else:h.do_GET()
  return result[0]
 def story(self,**values):
  data={'id':'s1','title':'Story','body':'Novidade','image':'','category':'Aviso','audience':['TI'],'users':[],'published':True,'active':True};data.update(values);return data
 def post(self,**values):
  data={'id':'p1','title':'Comunicado','body':'Mensagem','audience':['TI'],'users':[],'published':True,'active':True};data.update(values);return data
 def test_alert_settings_stay_with_authenticated_user(self):
  self.assertEqual(self.req('POST','/api/alert-settings',self.admin,{'intervalMinutes':10,'durationSeconds':5,'id':'b'})[0],200)
  self.assertEqual(self.req('GET','/api/data',self.admin)[1]['alertSettings']['intervalMinutes'],10)
  self.assertIsNone(self.req('GET','/api/data',self.loja)[1]['alertSettings'])
  self.assertEqual(self.req('POST','/api/alert-settings',self.loja,{'intervalMinutes':True})[0],400)
 def test_layout_is_private_and_server_owns_user_id(self):
  order=['tasks','news','access']
  self.assertEqual(self.req('POST','/api/layout',self.admin,{'page':'home','order':order,'id':'b'})[0],200)
  self.assertEqual(self.req('GET','/api/data',self.admin)[1]['layout']['home'],order)
  self.assertIsNone(self.req('GET','/api/data',self.loja)[1]['layout'])
  self.assertEqual(self.req('POST','/api/layout',self.loja,{'page':'home','order':['tasks','tasks','news']})[0],400)
 def test_poll_scope_vote_and_results(self):
  poll={'id':'poll1','question':'Qual opção?','group':'Loja','options':['A','B']}
  self.assertEqual(self.req('POST','/api/polls',self.loja,{'item':poll})[0],403)
  self.db.records['groups'][1]['taskManagers']=['b']
  self.assertEqual(self.req('POST','/api/polls',self.loja,{'item':dict(poll,id='wrong-group',group='TI')})[0],403)
  self.assertEqual(self.req('POST','/api/polls',self.loja,{'item':poll})[0],200)
  self.assertEqual(self.req('POST','/api/polls',self.loja,{'item':poll})[0],409)
  self.assertEqual(self.req('GET','/api/data',self.admin)[1]['polls'],[])
  managed=self.req('GET','/api/data',self.admin)[1]['pollManagement'];self.assertEqual([p['id'] for p in managed],['poll1'])
  self.assertEqual(self.req('POST','/api/poll-vote',self.admin,{'id':'poll1','optionId':'0'})[0],404)
  self.assertEqual(self.req('POST','/api/poll-vote',self.loja,{'id':'poll1','optionId':'0'})[0],200)
  self.assertEqual(self.req('POST','/api/poll-vote',self.loja,{'id':'poll1','optionId':'1'})[0],200)
  result=self.req('GET','/api/data',self.loja)[1]['polls'][0]
  self.assertEqual(result['total'],1);self.assertEqual(result['myVote'],'1');self.assertEqual(result['counts'],{'0':0,'1':1})
  self.assertNotIn('userId',str(result))
 def test_creator_id_cannot_be_forged(self):
  self.assertEqual(self.req('POST','/api/posts',self.admin,{'item':self.post(createdBy='b')})[0],200)
  saved=self.db.records['posts'][0];self.assertEqual(saved['createdBy'],'a')
  self.assertEqual(self.req('POST','/api/posts',self.admin,{'item':dict(saved,createdBy='b')})[0],200)
  self.assertEqual(self.db.records['posts'][0]['createdBy'],'a')
 def test_story_visibility_duration_and_edit(self):
  self.assertEqual(self.req('POST','/api/stories',self.admin,{'item':self.story()})[0],200)
  saved=self.db.records['stories'][0];start=datetime.fromisoformat(saved['publishedAt']);end=datetime.fromisoformat(saved['expiresAt'])
  self.assertEqual(end-start,timedelta(days=7));self.assertTrue(app.story_live(saved,now=start));self.assertFalse(app.story_live(saved,now=end))
  self.assertEqual(len(self.req('GET','/api/data',self.admin)[1]['stories']),1)
  self.assertEqual(len(self.req('GET','/api/data',self.loja)[1]['stories']),0)
  edited=dict(saved,title='Editado',expiresAt='2099-01-01T00:00:00+00:00')
  self.req('POST','/api/stories',self.admin,{'item':edited})
  self.assertEqual(self.db.records['stories'][0]['expiresAt'],saved['expiresAt'])
 def test_story_draft_republish_and_past_not_visible(self):
  self.req('POST','/api/stories',self.admin,{'item':self.story(published=False,audience=['Geral'])})
  saved=self.db.records['stories'][0];self.assertIsNone(saved['expiresAt'])
  self.assertEqual(self.req('GET','/api/data',self.loja)[1]['stories'],[])
  self.req('POST','/api/stories',self.admin,{'item':dict(saved,published=True)})
  self.assertEqual(len(self.req('GET','/api/data',self.loja)[1]['stories']),1)
  self.db.records['stories'][0]['expiresAt']=(datetime.now(timezone.utc)-timedelta(seconds=1)).isoformat()
  self.assertEqual(self.req('GET','/api/data',self.loja)[1]['stories'],[])
 def test_story_rejects_no_content_and_non_admin(self):
  self.assertEqual(self.req('POST','/api/stories',self.admin,{'item':self.story(body='',image='')})[0],400)
  self.assertEqual(self.req('POST','/api/stories',self.loja,{'item':self.story()})[0],403)
 def test_story_republish_preserves_expired_history(self):
  now=datetime.now(timezone.utc)
  original=self.story(createdAt=(now-timedelta(days=3)).isoformat(),publishedAt=(now-timedelta(days=2)).isoformat(),expiresAt=(now-timedelta(days=1)).isoformat(),author='Pessoa original')
  self.db.records['stories']=[dict(original)]
  self.assertEqual(self.req('POST','/api/story-republish',self.loja,{'id':'s1'})[0],403)
  self.assertEqual(self.req('POST','/api/stories',self.admin,{'item':dict(original,published=False)})[0],409)
  status,result=self.req('POST','/api/story-republish',self.admin,{'id':'s1'})
  self.assertEqual(status,200);self.assertNotEqual(result['id'],'s1')
  old,new=self.db.records['stories'];self.assertEqual(old,original)
  self.assertEqual(new['sourceStoryId'],'s1');self.assertEqual(new['title'],old['title']);self.assertEqual(new['audience'],old['audience'])
  self.assertEqual(datetime.fromisoformat(new['expiresAt'])-datetime.fromisoformat(new['publishedAt']),timedelta(days=7))
  self.assertEqual(self.req('GET','/api/data',self.loja)[1]['stories'],[])
  self.assertEqual(len(self.req('GET','/api/data',self.admin)[1]['stories']),1)
  self.assertEqual(self.req('POST','/api/story-republish',self.admin,{'id':new['id']})[0],409)
  self.assertEqual(self.req('POST','/api/story-republish',self.admin,{'id':'ausente'})[0],404)
 def test_legacy_24_hour_story_retains_expiration(self):
  now=datetime.now(timezone.utc)
  original=self.story(createdAt=now.isoformat(),publishedAt=now.isoformat(),expiresAt=(now+timedelta(hours=24)).isoformat(),author='Ana')
  self.db.records['stories']=[original]
  self.assertEqual(self.req('POST','/api/stories',self.admin,{'item':dict(original,title='Ajustado')})[0],200)
  self.assertEqual(self.db.records['stories'][0]['expiresAt'],original['expiresAt'])
 def test_post_publication_time_and_legacy(self):
  post=self.post(published=False)
  self.req('POST','/api/posts',self.admin,{'item':post})
  draft=self.db.records['posts'][0];self.assertIsNone(draft['publishedAt'])
  self.req('POST','/api/posts',self.admin,{'item':dict(draft,published=True,publishedAt='2000-01-01T00:00:00+00:00')})
  published=self.db.records['posts'][0];when=published['publishedAt'];self.assertNotEqual(when,'2000-01-01T00:00:00+00:00')
  self.req('POST','/api/posts',self.admin,{'item':dict(published,title='Alterado',publishedAt='2000-01-01T00:00:00+00:00')})
  self.assertEqual(self.db.records['posts'][0]['publishedAt'],when)
  legacy=self.post(createdAt='2025-12-01T12:00:00+00:00')
  self.db.records['posts']=[legacy]
  self.req('POST','/api/posts',self.admin,{'item':dict(legacy,title='Legado')})
  self.assertEqual(self.db.records['posts'][0]['publishedAt'],legacy['createdAt'])
 def test_avatar_validation_and_preservation(self):
  item={k:v for k,v in self.admin.items() if k!='passwordHash'};item['avatar']='🦁'
  self.assertEqual(self.req('POST','/api/users',self.admin,{'item':item})[0],200)
  self.assertEqual(self.db.records['users'][-1]['avatar'],'🦁')
  item['avatar']='invalid';self.assertEqual(self.req('POST','/api/users',self.admin,{'item':item})[0],400)
 def test_post_like_comment_permissions_and_count(self):
  self.db.records['posts']=[self.post()]
  self.assertEqual(self.req('POST','/api/post-like',self.loja,{'id':'p1','liked':True})[0],404)
  self.assertEqual(self.req('POST','/api/post-comment',self.loja,{'id':'p1','body':'oi'})[0],404)
  self.assertEqual(self.req('POST','/api/post-like',self.admin,{'id':'p1','liked':True})[0],200)
  self.assertEqual(self.req('POST','/api/post-like',self.admin,{'id':'p1','liked':True})[0],200)
  self.assertEqual(self.req('POST','/api/post-comment',self.admin,{'id':'p1','body':'Olá'})[0],200)
  info=self.req('GET','/api/data',self.admin)[1]['interactions']['p1'];self.assertEqual(info['likes'],1);self.assertTrue(info['liked']);self.assertEqual(info['comments'][0]['body'],'Olá')
  self.assertEqual(self.req('GET','/api/data',self.loja)[1]['interactions'],{})
  self.assertEqual(self.req('POST','/api/post-like',self.admin,{'id':'p1','liked':False})[0],200)
  self.assertEqual(self.req('GET','/api/data',self.admin)[1]['interactions']['p1']['likes'],0)
 def test_reactions_change_permissions_and_existing_like(self):
  self.db.records['posts']=[self.post()]
  self.assertEqual(self.req('POST','/api/post-like',self.admin,{'id':'p1','liked':True})[0],200)
  self.assertEqual(self.req('POST','/api/post-reaction',self.admin,{'id':'p1','reaction':'love'})[0],200)
  info=self.req('GET','/api/data',self.admin)[1]['interactions']['p1']
  self.assertEqual((info['likes'],info['reaction'],info['reactions']), (1,'love',{'love':1}))
  self.db.records['posts'][0]['allowReactions']=False
  self.db.records['posts'][0]['allowComments']=False
  self.assertEqual(self.req('POST','/api/post-reaction',self.admin,{'id':'p1','reaction':'like'})[0],403)
  self.assertEqual(self.req('POST','/api/post-comment',self.admin,{'id':'p1','body':'Oi'})[0],403)
  self.assertEqual(self.req('POST','/api/post-reaction',self.loja,{'id':'p1','reaction':'like'})[0],404)
 def test_post_date_and_interaction_configuration(self):
  post=self.post(eventDate='2026-12-25',allowReactions=False,allowComments=False)
  self.assertEqual(self.req('POST','/api/posts',self.admin,{'item':post})[0],200)
  self.assertEqual(self.db.records['posts'][0]['eventDate'],'2026-12-25')
  with self.assertRaises(ValueError):self.req('POST','/api/posts',self.admin,{'item':self.post(eventDate='2026-02-30')})
  with self.assertRaises(ValueError):self.req('POST','/api/posts',self.admin,{'item':self.post(allowComments='sim')})
 def test_calendario_publico_data_permissoes(self):
  event={'id':'ev1','title':'Fechamento','eventDate':'2026-12-03','category':'Contabilidade','location':'Linhares - ES','body':'Entregar relatórios','audience':['TI'],'users':[],'active':True}
  self.assertEqual(self.req('POST','/api/events',self.loja,{'item':event})[0],403)
  self.assertEqual(self.req('POST','/api/events',self.admin,{'item':event})[0],200)
  self.assertEqual(len(self.req('GET','/api/data',self.admin)[1]['events']),1)
  self.assertEqual(self.req('GET','/api/data',self.loja)[1]['events'],[])
  self.assertEqual(len(self.req('GET','/api/data',self.admin)[1]['admin']['events']),1)
  with self.assertRaises(ValueError):self.req('POST','/api/events',self.admin,{'item':dict(event,eventDate='2026-02-30')})
  with self.assertRaises(ValueError):self.req('POST','/api/events',self.admin,{'item':dict(event,audience=[],users=[])})
  self.req('POST','/api/events',self.admin,{'item':dict(event,active=False)})
  self.assertEqual(self.req('GET','/api/data',self.admin)[1]['events'],[])
 def test_permissoes_independentes_por_area(self):
  gestor=dict(self.loja,adminPermissions=['stories'])
  self.db.records['posts']=[self.post()]
  self.db.records['events']=[{'id':'ev','title':'Evento','eventDate':'2026-12-01','category':'Evento','location':'','body':'','audience':['TI'],'users':[],'active':True}]
  self.assertEqual(self.req('POST','/api/stories',gestor,{'item':self.story()})[0],200)
  self.assertEqual(self.req('POST','/api/posts',gestor,{'item':self.post()})[0],403)
  self.assertEqual(self.req('POST','/api/events',gestor,{'item':self.db.records['events'][0]})[0],403)
  self.assertEqual(self.req('POST','/api/users',gestor,{'item':dict(self.loja,role='Administrador')})[0],403)
  self.assertEqual(self.req('POST','/api/groups',gestor,{'item':{'id':'new','name':'Grupo'}})[0],403)
  status,data=self.req('GET','/api/data',gestor)
  self.assertEqual(status,200);self.assertEqual(len(data['admin']['stories']),1)
  self.assertEqual(data['admin']['posts'],[]);self.assertEqual(data['admin']['events'],[]);self.assertEqual(data['admin']['access'],[])
  self.assertNotIn('login',data['admin']['users'][0]);self.assertNotIn('passwordHash',data['admin']['users'][0])
  gestor['adminPermissions']=[]
  self.assertEqual(self.req('POST','/api/stories',gestor,{'item':self.story()})[0],403)
  self.assertIsNone(self.req('GET','/api/data',gestor)[1]['admin'])
 def test_admin_pode_atribuir_e_revogar_permissoes(self):
  item={k:v for k,v in self.loja.items() if k!='passwordHash'};item['adminPermissions']=['events','posts']
  self.assertEqual(self.req('POST','/api/users',self.admin,{'item':item})[0],200)
  saved=next(u for u in self.db.records['users'] if u['id']=='b')
  self.assertEqual(saved['adminPermissions'],['events','posts'])
  self.assertTrue(app.can_manage(saved,'events'));self.assertFalse(app.can_manage(saved,'stories'))
  saved['adminPermissions']=['users']
  with self.assertRaises(ValueError):self.req('POST','/api/users',self.admin,{'item':saved})
  self.assertFalse(app.can_manage(self.loja,'users'));self.assertTrue(app.can_manage(self.admin,'users'))
 def test_comments_validation(self):
  self.db.records['posts']=[self.post()]
  for body in ('', ' '*4, 'x'*1001):self.assertEqual(self.req('POST','/api/post-comment',self.admin,{'id':'p1','body':body})[0],400)

if __name__=='__main__':unittest.main()
