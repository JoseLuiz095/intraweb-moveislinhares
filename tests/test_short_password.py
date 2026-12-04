import io,json,unittest
from test_social import app,SocialTests

class ShortPasswordTests(unittest.TestCase):
 def test_create_change_and_login_with_short_passwords(self):
  fixture=SocialTests();fixture.setUp();app.SESSIONS.clear()
  new={'id':'short','name':'Pessoa','login':'short','role':'Colaborador','groups':[],'active':True,'password':'1'}
  self.assertEqual(fixture.req('POST','/api/users',fixture.admin,{'item':new})[0],200)
  user=next(x for x in fixture.db.records['users'] if x['id']=='short')
  self.assertTrue(app.checkpw('1',user['passwordHash']))
  self.assertEqual(fixture.req('POST','/api/change-password',user,{'old':'1','password':'2'})[0],200)
  h=object.__new__(app.H);h.path='/api/login';h.client_address=('127.0.0.1',1)
  raw=json.dumps({'login':'short','password':'2'}).encode();h.rfile=io.BytesIO(raw);h.headers={'Origin':'http://localhost:8080','Host':'localhost:8080','Content-Length':str(len(raw))};out=[];h.send=lambda status,obj=None,cookie=None:out.append((status,obj,cookie));h.post()
  self.assertEqual(out[0][0],200);self.assertEqual(out[0][1]['user']['id'],'short')
