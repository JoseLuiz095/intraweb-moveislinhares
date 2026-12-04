"""Testes HTTP da prévia isolada; não acessam PostgreSQL nem dados reais."""
import json,sys,threading,unittest
from datetime import date
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request,urlopen
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from preview import Server

class PreviewTest(unittest.TestCase):
 def setUp(self):
  self.server=Server(('127.0.0.1',0));self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.base='http://127.0.0.1:'+str(self.server.server_port);self.csrf=self.get('/api/session')['csrf']
 def tearDown(self):self.server.shutdown();self.server.server_close();self.thread.join(timeout=2)
 def get(self,path):
  with urlopen(self.base+path,timeout=5) as r:return json.load(r)
 def post(self,path,body,csrf=True,origin=True):
  headers={'Content-Type':'application/json','Origin':self.base if origin else 'http://site-invalido.local'}
  if csrf:headers['X-CSRF-Token']=self.csrf
  req=Request(self.base+path,data=json.dumps(body).encode(),headers=headers,method='POST')
  try:
   with urlopen(req,timeout=5) as r:return r.status,json.load(r)
  except HTTPError as e:return e.code,json.load(e)
 def test_alert_settings_saved_and_invalid_values_rejected(self):
  self.assertEqual(self.post('/api/alert-settings',{'intervalMinutes':5,'durationSeconds':10})[0],200)
  self.assertEqual(self.get('/api/data')['alertSettings']['durationSeconds'],10)
  self.assertEqual(self.post('/api/alert-settings',{'intervalMinutes':0,'durationSeconds':10})[0],400)
  self.assertEqual(self.post('/api/alert-settings',{'intervalMinutes':5,'durationSeconds':900})[0],400)
 def test_layout_persisted_and_validated_in_preview(self):
  order=['tasks','news','access']
  self.assertEqual(self.post('/api/layout',{'page':'home','order':order})[0],200)
  self.assertEqual(self.get('/api/data')['layout']['home'],order)
  self.assertEqual(self.post('/api/layout',{'page':'home','order':['tasks','tasks','news']})[0],400)
  self.assertEqual(self.get('/api/data')['layout']['home'],order)
 def test_session_and_seed_are_demo_only(self):
  session=self.get('/api/session');data=self.get('/api/data')
  self.assertTrue(session['preview']);self.assertTrue(data['preview']);self.assertEqual(session['user']['id'],'demo-admin')
  self.assertTrue(data['taskManagement']['canManagePersonal']);self.assertEqual(data['taskLists'][0]['id'],'lista-demo')
  self.assertGreaterEqual(len(data['access']),20);self.assertGreaterEqual(len(data['feed']),11);self.assertGreaterEqual(len(data['stories']),3)
 def test_personal_event_recurrence_and_delete(self):
  item={'title':'Consulta de teste','eventDate':'2026-11-26','time':'08:30','body':'','recurrence':{'unit':'weeks','interval':2}}
  status,body=self.post('/api/personal-events',{'item':item});self.assertEqual(status,200);saved=body['item'];self.assertEqual(saved['recurrence'],item['recurrence']);self.assertIn(saved,self.get('/api/data')['personalEvents'])
  status,_=self.post('/api/personal-events-delete',{'id':saved['id']});self.assertEqual(status,200);self.assertEqual(self.get('/api/data')['personalEvents'],[])
 def test_event_with_recurrence(self):
  item={'id':'event-test','title':'Encontro','eventDate':'2026-11-26','time':'13:00','body':'','recurrence':{'unit':'months','interval':1},'audience':['Geral'],'users':[],'category':'Evento','active':True}
  self.assertEqual(self.post('/api/events',{'item':item})[0],200)
  event=next(e for e in self.get('/api/data')['events'] if e['id']=='event-test');self.assertEqual(event['recurrence'],item['recurrence'])
 def test_personal_task_completion_in_memory(self):
  today=date.today().isoformat();item={'id':'mine','title':'Atividade privada','eventDate':today,'time':'','body':'','personal':True,'group':'','users':['demo-admin'],'audienceMode':'users','items':[{'id':'do','title':'Verificar','role':'','users':[]}],'active':True,'statusMode':'individual','recurrence':{'unit':'none','interval':1}}
  status,result=self.post('/api/task-lists',{'item':item});self.assertEqual(status,200);self.assertEqual(result['item']['ownerId'],'demo-admin')
  mark={'listId':'mine','date':today,'itemId':'__list__','done':True};self.assertEqual(self.post('/api/task-progress',mark)[0],409)
  self.assertEqual(self.post('/api/task-progress',{**mark,'itemId':'do'})[0],200);self.assertEqual(self.post('/api/task-progress',mark)[0],200)
  got=next(x for x in self.get('/api/data')['taskLists'] if x['id']=='mine');self.assertTrue(any(p['itemId']=='__list__' for p in got['progress']))
 def test_social_and_favorite(self):
  self.assertEqual(self.post('/api/favorite',{'id':'acesso-demo','favorite':True})[0],200)
  self.assertTrue(self.get('/api/data')['activity']['acesso-demo']['favorite'])
  self.assertEqual(self.post('/api/post-reaction',{'id':'post-demo','reaction':'love'})[0],200)
  self.assertEqual(self.get('/api/data')['interactions']['post-demo']['reaction'],'love')
  now={'id':'post-two','title':'Novo','body':'Teste','category':'Comunicado','audience':['Geral'],'users':[],'published':True,'active':True}
  self.assertEqual(self.post('/api/posts',{'item':now})[0],200);self.assertTrue(any(p['id']=='post-two' for p in self.get('/api/data')['feed']))
 def test_mutation_requires_origin_and_csrf(self):
  self.assertEqual(self.post('/api/favorite',{'id':'acesso-demo','favorite':True},csrf=False)[0],403)
  self.assertEqual(self.post('/api/favorite',{'id':'acesso-demo','favorite':True},origin=False)[0],403)
 def test_repeated_accesses_keep_count_and_recency(self):
  for _ in range(6):self.assertEqual(self.post('/api/open',{'id':'acesso-demo'})[0],200)
  activity=self.get('/api/data')['activity']['acesso-demo'];self.assertEqual(activity['opens'],6);self.assertTrue(activity['lastOpened'])
  self.assertEqual(self.post('/api/favorite',{'id':'acesso-demo','favorite':True})[0],200)
  self.assertEqual(self.get('/api/data')['activity']['acesso-demo']['opens'],6)
 def test_poll_can_be_created_and_vote_changed(self):
  item={'id':'poll-test','question':'Qual opção?','group':'Loja Exemplo','options':['Um','Dois']}
  self.assertEqual(self.post('/api/polls',{'item':item})[0],200)
  self.assertEqual(self.post('/api/poll-vote',{'id':'poll-test','optionId':'0'})[0],200)
  self.assertEqual(self.post('/api/poll-vote',{'id':'poll-test','optionId':'1'})[0],200)
  poll=next(p for p in self.get('/api/data')['polls'] if p['id']=='poll-test')
  self.assertEqual(poll['total'],1);self.assertEqual(poll['myVote'],'1');self.assertEqual(poll['counts'],{'0':0,'1':1})
 def test_new_instance_resets_state(self):
  self.post('/api/favorite',{'id':'acesso-demo','favorite':True})
  other=Server(('127.0.0.1',0))
  try:self.assertEqual(other.demo.activity,{})
  finally:other.server_close()

class PreviewNetworkModeTest(unittest.TestCase):
 def test_network_mode_and_local_mode_use_separate_bindings(self):
  import io,preview
  from contextlib import redirect_stdout
  from unittest.mock import patch,MagicMock
  for args,host in ((['preview.py'],'127.0.0.1'),(['preview.py','--rede'],'0.0.0.0')):
   fake=MagicMock();fake.server_port=8089;fake.serve_forever.side_effect=KeyboardInterrupt
   with patch.object(sys,'argv',args),patch.object(preview,'Server',return_value=fake) as constructor,patch.object(preview.webbrowser,'open'),patch.object(preview,'preview_addresses',return_value=['http://192.168.1.10:8089/']),redirect_stdout(io.StringIO()):preview.main()
   constructor.assert_called_once_with((host,8089));fake.server_close.assert_called_once()
 def test_network_addresses_skip_loopback(self):
  import preview
  from unittest.mock import patch
  addresses=[(2,1,6,'',('127.0.0.1',0)),(2,1,6,'',('192.168.1.10',0)),(2,1,6,'',('192.168.1.10',0))]
  with patch.object(preview.socket,'getaddrinfo',return_value=addresses):self.assertEqual(preview.preview_addresses(8089),['http://192.168.1.10:8089/'])

if __name__=='__main__':unittest.main()
