import io, json, time, unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
import jwt
import publication_schedule as schedule
from test_social import app, SocialTests

class PublicationTests(SocialTests):
 def test_schedule_hidden_and_interactions_blocked_then_visible(self):
  future=(datetime.now(timezone.utc)+timedelta(minutes=10)).isoformat()
  post=self.post(displayStartAt=future,audience=['Geral'])
  self.assertEqual(self.req('POST','/api/posts',self.admin,{'item':post})[0],200)
  self.assertEqual(self.req('GET','/api/data',self.loja)[1]['feed'],[])
  self.assertEqual(self.req('POST','/api/post-reaction',self.loja,{'id':'p1','reaction':'like'})[0],404)
  saved=self.db.records['posts'][0]
  self.assertFalse(schedule.post_live(saved))
  self.assertTrue(schedule.post_live(saved,datetime.now(timezone.utc)+timedelta(minutes=11)))
 def test_story_starts_at_scheduled_time_and_lasts_seven_days(self):
  now=datetime.now(timezone.utc);start=now+timedelta(hours=2)
  item=self.story(displayStartAt=start.isoformat());schedule.apply(item,None,'stories',now)
  self.assertFalse(schedule.story_live(item,now))
  self.assertTrue(schedule.story_live(item,start))
  self.assertFalse(schedule.story_live(item,start+timedelta(days=7)))
  self.assertEqual(datetime.fromisoformat(item['expiresAt']),start+timedelta(days=7))
  saved=dict(item);schedule.apply(item,saved,'stories',now+timedelta(minutes=1));self.assertEqual(item['expiresAt'],saved['expiresAt'])
 def test_invalid_timezone_rejected_and_legacy_preserved(self):
  with self.assertRaises(ValueError):schedule.apply({'published':True,'displayStartAt':'2026-12-01T10:00'},None,'posts')
  self.assertTrue(schedule.post_live({'published':True,'createdAt':'2020-01-01T00:00:00+00:00'}))
 def test_preview_filters_scheduled_content(self):
  import preview
  state=preview.DemoState();future=(datetime.now(timezone.utc)+timedelta(days=1)).isoformat()
  state.records['posts'].append(self.post(displayStartAt=future))
  state.records['stories'].append(self.story(displayStartAt=future,publishedAt=future,expiresAt=(datetime.now(timezone.utc)+timedelta(days=8)).isoformat()))
  self.assertNotIn('p1',[x['id'] for x in state.data()['feed']]);self.assertNotIn('s1',[x['id'] for x in state.data()['stories']])

class JwtTests(SocialTests):
 def test_login_token_session_tampering_expiration_and_logout(self):
  app.SESSIONS.clear();h=object.__new__(app.H);h.path='/api/login';h.client_address=('127.0.0.1',1)
  raw=json.dumps({'login':'ana','password':'teste'}).encode();h.rfile=io.BytesIO(raw);h.headers={'Origin':'http://localhost:8080','Host':'localhost:8080','Content-Length':str(len(raw))};response=[];h.send=lambda status,obj=None,cookie=None:response.append((status,obj,cookie))
  h.post();status,obj,cookie=response[-1];self.assertEqual(status,200);self.assertIn('HttpOnly',cookie)
  token=cookie.split(';')[0].split('=',1)[1];claims=jwt.decode(token,app.JWT_SECRET,algorithms=['HS256']);self.assertEqual(claims['sub'],'a');self.assertEqual(claims['exp']-claims['iat'],28800)
  h.cookie=lambda:token;self.assertEqual(h.session()[0]['id'],'a')
  head,body,sig=token.split('.');bad_sig=('A' if sig[0]!='A' else 'B')+sig[1:];h.cookie=lambda:'.'.join((head,body,bad_sig));self.assertIsNone(h.session())
  expired=jwt.encode({'sub':'a','jti':claims['jti'],'iat':int(time.time())-10,'exp':int(time.time())-1},app.JWT_SECRET,algorithm='HS256');h.cookie=lambda:expired;self.assertIsNone(h.session())
  h.cookie=lambda:token;h.path='/api/logout';h.headers.update({'X-CSRF-Token':obj['csrf'],'Content-Length':'2'});h.rfile=io.BytesIO(b'{}');h.post();self.assertIsNone(h.session())
