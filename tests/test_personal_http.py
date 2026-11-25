"""Integração dos endpoints de compromissos com armazenamento simulado."""
import unittest
import test_social as social
app,DB,Cursor=social.app,social.DB,social.Cursor

class PersonalDB(DB):
 def __init__(self): super().__init__();self.personals={}
 def execute(self, sql, args=()):
  if sql.startswith('select data from personal_events'):
   return Cursor([(v,) for (owner,_),v in self.personals.items() if owner==args[0]])
  if sql.startswith('insert into personal_events'):
   owner,ident,record=args;self.personals[(owner,ident)]=record;return Cursor([])
  if sql.startswith('update personal_events'):
   record,owner,ident=args
   if (owner,ident) not in self.personals:return Cursor([])
   self.personals[(owner,ident)]=record;return Cursor([(ident,)])
  if sql.startswith('delete from personal_events'):
   owner,ident=args
   if (owner,ident) not in self.personals:return Cursor([])
   del self.personals[(owner,ident)];return Cursor([(ident,)])
  return super().execute(sql,args)

class TestPersonalHTTP(unittest.TestCase):
 req=social.SocialTests.req
 def setUp(self):
  self.db=PersonalDB();app.conn=lambda:self.db;app.load=lambda c,k:list(c.records.get(k,[]));app.put=lambda c,k,v:c.put(k,v)
  self.admin={'id':'a','name':'Admin','role':'Administrador','groups':[],'active':True}
  self.user={'id':'u','name':'Usuário','role':'Colaborador','groups':[],'active':True}
 def test_api_private_and_admin_cannot_edit(self):
  item={'title':'Consulta','eventDate':'2026-12-01','time':'08:30','body':'Privado'}
  status,result=self.req('POST','/api/personal-events',self.user,{'item':item});self.assertEqual(status,200);saved=result['item']
  self.assertEqual(self.req('GET','/api/data',self.user)[1]['personalEvents'],[saved])
  admin_data=self.req('GET','/api/data',self.admin)[1]
  self.assertEqual(admin_data['personalEvents'],[])
  self.assertNotIn('personalEvents',admin_data['admin'])
  self.assertEqual(self.req('POST','/api/personal-events',self.admin,{'item':dict(saved,title='alterado')})[0],404)
  self.assertEqual(self.req('POST','/api/personal-events-delete',self.admin,{'id':saved['id']})[0],404)
  self.assertEqual(self.req('POST','/api/personal-events',self.user,{'item':dict(saved,title='atualizado')})[0],200)
  self.assertEqual(self.req('POST','/api/personal-events-delete',self.user,{'id':saved['id']})[0],200)
  self.assertEqual(self.req('GET','/api/data',self.user)[1]['personalEvents'],[])

if __name__=='__main__': unittest.main()
