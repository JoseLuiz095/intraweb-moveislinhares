"""Valida permissão, recorrência e histórico com banco simulado (não substitui PostgreSQL)."""
import smtp_service
import access_folders
import connected_services
import io,json,os,sys,types,unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import tasks

root=Path(__file__).resolve().parents[1]
source=(root/'server.py').read_text(encoding='utf8').replace('\ninit()\nif __name__','\nif __name__')
psycopg=types.ModuleType('psycopg');psycopg.IntegrityError=type('IntegrityError',(Exception,),{})
jsonmod=types.ModuleType('psycopg.types.json');jsonmod.Jsonb=lambda x:x
with patch.dict(sys.modules,{'psycopg':psycopg,'psycopg.types':types.ModuleType('psycopg.types'),'psycopg.types.json':jsonmod}),patch.dict(os.environ,{'DATABASE_URL':'mock'}):
 app=types.ModuleType('intranet_tasks_test');app.__file__=str(root/'server.py');exec(compile(source,str(root/'server.py'),'exec'),app.__dict__)
class Cursor:
 def __init__(self,rows=()):self.rows=list(rows)
 def fetchall(self):return self.rows
 def fetchone(self):return self.rows[0] if self.rows else None
class DB:
 def __init__(self):self.records={'task_lists':[],'users':[],'groups':[],'posts':[],'stories':[],'events':[],'access':[]};self.marked=set()
 def __enter__(self):return self
 def __exit__(self,*args):pass
 def put(self,kind,item):self.records[kind]=[v for v in self.records.get(kind,[]) if v['id']!=item['id']]+[item.copy()]
 def execute(self,sql,args=()):
  if sql.startswith('select pg_advisory'):return Cursor([])
  if sql.startswith("select data from records where kind='task_lists'"):return Cursor([(i,) for i in self.records['task_lists'] if i['id']==args[0]])
  if sql.startswith('insert into records'):self.put(args[0],args[2]);return Cursor()
  if sql.startswith('select 1 from task_progress'):return Cursor([(1,)] if any(x[0]==args[0] for x in self.marked) else [])
  if sql.startswith('select list_id,item_id,occurrence_date,scope_id from task_progress'):
   return Cursor([(a,b,date.fromisoformat(d),scope) for a,b,d,scope in self.marked if a in args[0] and scope in args[1:]])
  if sql.startswith('select item_id from task_progress'):return Cursor([(b,) for a,b,d,scope in self.marked if (a,d,scope)==tuple(args)])
  if sql.startswith('insert into task_progress'):self.marked.add(tuple(args));return Cursor()
  if sql.startswith('delete from task_progress'):self.marked.discard(tuple(args));return Cursor()
  if sql.startswith('select access_id') or sql.startswith('select data from personal_events'):return Cursor()
  raise AssertionError('SQL não simulado: '+sql)
class TasksTest(unittest.TestCase):
 def setUp(self):
  self.db=DB();self.admin={'id':'admin','name':'Admin','role':'Administrador','groups':['TI'],'active':True};self.manager={'id':'manager','name':'Gerente','role':'Colaborador','groups':['Loja A'],'active':True};self.a={'id':'a','name':'A','role':'Colaborador','groups':['Loja A'],'active':True};self.b={'id':'b','name':'B','role':'Colaborador','groups':['Loja A'],'active':True};self.other={'id':'other','name':'Outra loja','role':'Colaborador','groups':['Loja B'],'active':True};self.db.records['users']=[self.admin,self.manager,self.a,self.b,self.other];self.db.records['groups']=[{'id':'g1','name':'Loja A','active':True,'taskManagers':['manager']},{'id':'g2','name':'Loja B','active':True}]
  self.x={'id':'list1','title':'Abertura','body':'','eventDate':'2026-11-26','recurrence':{'unit':'days','interval':1},'statusMode':'individual','group':'Loja A','users':[],'items':[{'id':'first','title':'Abrir','role':'','users':[]},{'id':'second','title':'Caixa','role':'Caixa','users':['b']}],'active':True}
  app.conn=lambda:self.db;app.load=lambda c,k:list(c.records.get(k,[]));app.put=lambda c,k,v:c.put(k,v)
 def request(self,method,path,user,body=None):
  h=object.__new__(app.H);h.path=path;h.session=lambda:(user,{'csrf':'c'});h.cookie=lambda:'cookie';out=[];h.send=lambda status,obj=None,cookie=None:out.append((status,obj));h.headers={'Origin':'http://localhost:8080','Host':'localhost:8080','X-CSRF-Token':'c'}
  if method=='POST':
   raw=json.dumps(body).encode();h.headers['Content-Length']=str(len(raw));h.rfile=io.BytesIO(raw);h.post()
  else:h.do_GET()
  return out[0]
 def save(self,user=None,item=None):return self.request('POST','/api/task-lists',user or self.manager,{'item':item or self.x})
 def mark(self,user,item_id,done=True,date_str='2026-11-26'):return self.request('POST','/api/task-progress',user,{'listId':'list1','itemId':item_id,'date':date_str,'done':done})
 def test_created_time_is_server_set_and_preserved(self):
  status,result=self.save(item={**self.x,'createdAt':'2099-01-01T00:00:00Z'})
  self.assertEqual(status,200);created=result['item']['createdAt'];self.assertNotEqual(created,'2099-01-01T00:00:00Z')
  status,result=self.save(item={**self.x,'title':'Editada','createdAt':'2099-01-01T00:00:00Z'})
  self.assertEqual(status,200);self.assertEqual(result['item']['createdAt'],created)
 def test_reminder_default_validation_and_legacy_edit(self):
  self.assertEqual(self.save()[1]['item']['reminderMinutes'],5)
  self.assertEqual(self.save(item={**self.x,'reminderMinutes':15})[1]['item']['reminderMinutes'],15)
  self.assertEqual(self.save(item={**self.x,'title':'Editada sem campo novo'})[1]['item']['reminderMinutes'],15)
  self.assertEqual(self.request('GET','/api/data',self.a)[1]['taskLists'][0]['reminderMinutes'],15)
  for value in (-1,10081,1.5,True,'5',None):
   self.assertEqual(self.save(item={**self.x,'reminderMinutes':value})[0],400)
 def test_access_activity_includes_last_opened_for_ranking(self):
  from datetime import datetime,timezone
  original=self.db.execute;instant=datetime(2026,11,26,12,0,tzinfo=timezone.utc)
  self.db.execute=lambda sql,args=():Cursor([('access1',6,False,instant)]) if sql.startswith('select access_id') else original(sql,args)
  data=self.request('GET','/api/data',self.admin)[1]
  self.assertEqual(data['activity']['access1'],{'opens':6,'favorite':False,'lastOpened':instant.isoformat()})
 def test_scope_and_group_managers(self):
  self.assertEqual(self.save()[0],200);self.assertEqual(self.save(self.other,dict(self.x,id='outra'))[0],403)
  invalid=dict(self.x,id='cross',users=['other']);self.assertEqual(self.save(self.manager,invalid)[0],403)
  self.assertEqual(self.request('GET','/api/data',self.other)[1]['taskLists'],[])
  self.assertEqual(self.mark(self.other,'first')[0],404)
  groups=self.db.records['groups'];self.manager['groups']=[]
  self.assertEqual(tasks.managed_groups(self.manager,groups),set());self.assertEqual(self.save(self.manager,dict(self.x,title='editada'))[0],403)
 def test_users_audience_is_private_with_group_retained_only_as_scope(self):
  item={**self.x,'audienceMode':'users','users':['a'],'items':[{'id':'first','title':'Pessoal da função','role':'','users':[]}]}
  self.assertEqual(self.save(item=item)[0],200)
  self.assertEqual(len(self.request('GET','/api/data',self.a)[1]['taskLists']),1)
  self.assertEqual(self.request('GET','/api/data',self.b)[1]['taskLists'],[])
  self.assertEqual(self.mark(self.b,'first')[0],404)
  self.assertEqual(self.mark(self.a,'first')[0],200)
  bad={**item,'id':'bad','items':[{'id':'baditem','title':'Fora do público','role':'','users':['b']}]}
  self.assertEqual(self.save(item=bad)[0],400)
  self.assertEqual(self.save(item={**item,'id':'empty','users':[]})[0],400)
 def test_group_audience_mode_supports_legacy(self):
  legacy=dict(self.x);legacy.pop('audienceMode',None)
  self.assertEqual(self.save(item=legacy)[0],200);self.assertEqual(len(self.request('GET','/api/data',self.b)[1]['taskLists']),1)
 def test_group_manager_validation(self):
  group=self.db.records['groups'][0]
  self.assertEqual(self.request('POST','/api/groups',self.admin,{'item':dict(group,taskManagers=['other'])})[0],400)
  self.assertEqual(self.request('POST','/api/groups',self.a,{'item':dict(group,taskManagers=['a'])})[0],403)
  self.assertEqual(self.request('POST','/api/groups',self.admin,{'item':dict(group,taskManagers=['a'])})[0],200)
  saved=next(x for x in self.db.records['groups'] if x['id']=='g1');self.assertEqual(saved['taskManagers'],['a']);self.assertEqual(tasks.managed_groups(self.a,self.db.records['groups']),{'Loja A'});self.assertEqual(tasks.managed_groups(self.manager,self.db.records['groups']),set())
 def test_task_management_data_is_scoped_to_managed_group(self):
  self.assertEqual(self.save()[0],200);self.a['groups'].append('Grupo reservado')
  admin_list={**self.x,'id':'listB','group':'Loja B','items':[{'id':'own','title':'Tarefa outra loja','role':'','users':[]}]}
  self.assertEqual(self.save(self.admin,admin_list)[0],200)
  data=self.request('GET','/api/data',self.manager)[1]['taskManagement']
  self.assertEqual([x['id'] for x in data['lists']],['list1']);self.assertEqual([x['name'] for x in data['groups']],['Loja A'])
  self.assertNotIn('other',[x['id'] for x in data['users']]);self.assertEqual(next(x for x in data['users'] if x['id']=='a')['groups'],['Loja A']);self.assertFalse(self.request('GET','/api/data',self.a)[1]['taskManagement']['canManageGroups'])
  self.assertEqual(len(self.request('GET','/api/data',self.admin)[1]['taskManagement']['lists']),2)
 def test_personal_list_owner_cannot_be_forged_and_is_isolated(self):
  private={**self.x,'id':'mine','personal':True,'group':'','audienceMode':'users','users':['a'],'statusMode':'individual','ownerId':'b','items':[{'id':'first','title':'Minha tarefa','role':'','users':[]}]}
  status,result=self.save(self.a,private);self.assertEqual(status,200);self.assertEqual(result['item']['ownerId'],'a')
  data=self.request('GET','/api/data',self.a)[1];self.assertEqual([x['id'] for x in data['taskManagement']['lists']],['mine']);self.assertFalse(data['taskManagement']['canManageGroups']);self.assertTrue(data['taskManagement']['canManagePersonal'])
  self.assertEqual(self.request('GET','/api/data',self.b)[1]['taskLists'],[])
  self.assertNotIn('mine',[x['id'] for x in self.request('GET','/api/data',self.admin)[1]['taskManagement']['lists']])
  self.assertEqual(self.save(self.b,{**private,'ownerId':'b','users':['b']})[0],403)
  body={'listId':'mine','itemId':'first','date':'2026-11-26','done':True};self.assertEqual(self.request('POST','/api/task-progress',self.b,body)[0],404);self.assertEqual(self.request('POST','/api/task-progress',self.admin,body)[0],404);self.assertEqual(self.request('POST','/api/task-progress',self.a,body)[0],200)
  self.assertEqual(self.save(self.a,{**private,'personal':False,'group':'Loja A'})[0],403)
  self.assertEqual(self.save(self.a,{**private,'id':'bad-private','users':['b']})[0],403)
  self.assertEqual(self.save(self.a,{**private,'id':'shared-private','statusMode':'shared'})[0],400)
  self.assertEqual(self.save(self.a,{**private,'title':'Alterada','ownerId':'b'})[0],200)
  stored=next(x for x in self.db.records['task_lists'] if x['id']=='mine');self.assertEqual(stored['ownerId'],'a')
 def test_group_list_cannot_be_converted_to_personal(self):
  self.assertEqual(self.save()[0],200)
  converted={**self.x,'personal':True,'group':'','audienceMode':'users','users':['manager']}
  self.assertEqual(self.save(self.manager,converted)[0],403)
 def test_personal_recurrence_time_and_legacy_updates(self):
  private={**self.x,'id':'p2','personal':True,'group':'','audienceMode':'users','users':['a'],'statusMode':'individual','time':'08:30','recurrence':{'unit':'weeks','interval':2},'items':[{'id':'first','title':'Rotina','role':'','users':[]}]}
  self.assertEqual(self.save(self.a,private)[0],200)
  legacy={k:v for k,v in private.items() if k not in ('time','recurrence','personal')}
  self.assertEqual(self.save(self.a,legacy)[0],200)
  stored=next(x for x in self.db.records['task_lists'] if x['id']=='p2');self.assertEqual(stored['time'],'08:30');self.assertEqual(stored['recurrence'],{'unit':'weeks','interval':2})
  self.assertEqual(self.save(self.a,{**private,'id':'invalid-hour','time':'24:00'})[0],400)
 def test_public_calendar_event_recurrence_and_legacy_update(self):
  event={'id':'ev1','title':'Reunião','eventDate':'2026-11-26','time':'10:15','body':'','audience':['Loja A'],'users':[],'active':True,'category':'Evento','location':'','recurrence':{'unit':'weeks','interval':3}}
  self.assertEqual(self.request('POST','/api/events',self.admin,{'item':event})[0],200)
  stored=next(x for x in self.db.records['events'] if x['id']=='ev1');self.assertEqual(stored['recurrence'],{'unit':'weeks','interval':3});self.assertEqual(stored['time'],'10:15')
  self.assertEqual(self.request('GET','/api/data',self.a)[1]['events'][0]['recurrence'],event['recurrence'])
  legacy={k:v for k,v in event.items() if k not in ('time','recurrence')};self.assertEqual(self.request('POST','/api/events',self.admin,{'item':legacy})[0],200)
  saved=next(x for x in self.db.records['events'] if x['id']=='ev1');self.assertEqual(saved['recurrence'],event['recurrence']);self.assertEqual(saved['time'],'10:15')
  with self.assertRaises(ValueError):self.request('POST','/api/events',self.admin,{'item':{**event,'recurrence':{'unit':'days','interval':0}}})
  with self.assertRaises(ValueError):self.request('POST','/api/events',self.admin,{'item':{**event,'time':'30:00'}})
 def test_individual_progress_and_completion(self):
  self.assertEqual(self.save()[0],200);self.assertEqual(self.mark(self.a,'second')[0],404);self.assertEqual(self.mark(self.a,'__list__')[0],409)
  self.assertEqual(self.mark(self.a,'first')[0],200);self.assertEqual(self.mark(self.a,'__list__')[0],200)
  self.assertEqual(self.mark(self.b,'__list__')[0],409)
  visible=self.request('GET','/api/data',self.a)[1]['taskLists'][0]
  self.assertEqual([x['id'] for x in visible['items']],['first','second']);self.assertNotIn('users',visible['items'][1]);self.assertFalse(visible['items'][1]['canComplete']);self.assertTrue(visible['items'][1]['assignedElsewhere']);self.assertTrue(visible['summary'][0]['allDone'])
  self.assertEqual(self.mark(self.a,'first',False)[0],200)
  self.assertNotIn(('list1','__list__','2026-11-26','a'),self.db.marked)
 def test_shared_completion_requires_all_tasks_without_leaking_hidden_items(self):
  item=dict(self.x,statusMode='shared');self.assertEqual(self.save(item=item)[0],200)
  self.mark(self.a,'first');self.assertEqual(self.mark(self.a,'__list__')[0],409)
  self.assertEqual(self.mark(self.b,'second')[0],200)
  visible=self.request('GET','/api/data',self.a)[1]['taskLists'][0]
  self.assertEqual([x['id'] for x in visible['items']],['first','second']);self.assertFalse(visible['items'][1]['canComplete']);self.assertEqual(visible['totalItems'],2);self.assertTrue(visible['summary'][0]['allDone']);self.assertIn('second',str(visible['progress']));self.assertNotIn('users',visible['items'][1])
  self.assertEqual(self.mark(self.a,'__list__')[0],200);self.mark(self.b,'second',False)
  self.assertNotIn(('list1','__list__','2026-11-26','*'),self.db.marked)
 def test_group_member_sees_list_without_being_allowed_to_mark_others(self):
  item={**self.x,'items':[{'id':'second','title':'Caixa','role':'Caixa','users':['b']}]}
  self.assertEqual(self.save(item=item)[0],200)
  visible=self.request('GET','/api/data',self.a)[1]['taskLists'][0]
  self.assertFalse(visible['canComplete']);self.assertEqual(visible['totalItems'],0)
  self.assertEqual(visible['items'][0]['title'],'Caixa');self.assertFalse(visible['items'][0]['canComplete'])
  self.assertTrue(visible['items'][0]['assignedElsewhere']);self.assertNotIn('users',visible['items'][0]);self.assertEqual(self.mark(self.a,'second')[0],404)
  self.assertEqual(self.mark(self.a,'__list__')[0],404)
 def test_occurrences_and_structural_edits_preserve_history(self):
  self.save();self.mark(self.a,'first');self.assertEqual(self.mark(self.a,'first',date_str='2026-11-25')[0],404)
  self.assertEqual(self.save(item=dict(self.x,recurrence={'unit':'weeks','interval':1}))[0],409)
  self.assertEqual(self.save(item=dict(self.x,title='Renomeada'))[0],200)
  self.assertEqual(self.mark(self.a,'first',date_str='2026-11-27')[0],200)
  self.assertIn(('list1','first','2026-11-26','a'),self.db.marked);self.assertIn(('list1','first','2026-11-27','a'),self.db.marked)
 def test_recurrence_boundaries(self):
  t=dict(self.x,eventDate='2024-01-31',recurrence={'unit':'months','interval':1})
  self.assertFalse(tasks.occurs_on(t,'2024-02-29'));self.assertTrue(tasks.occurs_on(t,'2024-03-31'))
  t=dict(t,eventDate='2024-02-29',recurrence={'unit':'years','interval':1})
  self.assertFalse(tasks.occurs_on(t,'2025-02-28'));self.assertTrue(tasks.occurs_on(t,'2028-02-29'))
  t=dict(t,eventDate='2026-11-26',recurrence={'unit':'weeks','interval':2})
  self.assertFalse(tasks.occurs_on(t,'2026-12-03'));self.assertTrue(tasks.occurs_on(t,'2026-12-10'))
 def test_validation_and_user_injection(self):
  for bad in ({'eventDate':'2026-02-30'},{'recurrence':{'unit':'days','interval':True}},{'items':[]},{'items':[{'id':'__list__','title':'X','users':[]}]},{'statusMode':'inventado'}):
   self.assertEqual(self.save(item={**self.x,**bad})[0],400)
  self.assertEqual(self.save()[0],200);self.assertEqual(self.mark(self.a,'first',done='true')[0],400)
if __name__=='__main__':unittest.main()
