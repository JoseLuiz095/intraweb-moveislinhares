"""Testes de propriedade e validação de compromissos pessoais com banco simulado."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from personal_events import save_personal, list_personal, delete_personal

class Cursor:
 def __init__(self, rows): self.rows=rows
 def fetchall(self): return self.rows
 def fetchone(self): return self.rows[0] if self.rows else None

class DB:
 def __init__(self): self.items={}
 def execute(self, sql, args):
  if sql.startswith('insert'):
   owner,ident,record=args;self.items[(owner,ident)]=record;return Cursor([])
  if sql.startswith('select'):
   return Cursor([(record,) for (owner,ident),record in self.items.items() if owner==args[0] and (len(args)<2 or ident==args[1])])
  if sql.startswith('update'):
   record,owner,ident=args
   if (owner,ident) not in self.items:return Cursor([])
   self.items[(owner,ident)]=record;return Cursor([(ident,)])
  if sql.startswith('delete'):
   owner,ident=args
   if (owner,ident) not in self.items:return Cursor([])
   del self.items[(owner,ident)];return Cursor([(ident,)])
  raise AssertionError(sql)

class TestPersonalEvents(unittest.TestCase):
 def setUp(self): self.db=DB();self.event={'title':'Consulta','eventDate':'2026-12-01','time':'13:30','body':'Particular'}
 def test_owners_are_isolated_even_admin(self):
  item=save_personal(self.db,'usuario',self.event,lambda x:x)
  self.assertEqual(list_personal(self.db,'administrador'),[])
  self.assertIsNone(save_personal(self.db,'administrador',dict(item,title='Alterado'),lambda x:x))
  self.assertFalse(delete_personal(self.db,'administrador',item['id']))
  self.assertEqual(list_personal(self.db,'usuario')[0]['title'],'Consulta')
  self.assertEqual(save_personal(self.db,'usuario',dict(item,title='Atualizado'),lambda x:x)['title'],'Atualizado')
  self.assertTrue(delete_personal(self.db,'usuario',item['id']))
  self.assertEqual(list_personal(self.db,'usuario'),[])
 def test_recurrence_and_legacy_edit_preserves_series(self):
  saved=save_personal(self.db,'usuario',{**self.event,'recurrence':{'unit':'months','interval':2}},lambda x:x)
  self.assertEqual(saved['recurrence'],{'unit':'months','interval':2})
  edited=save_personal(self.db,'usuario',{k:v for k,v in saved.items() if k!='recurrence'},lambda x:x)
  self.assertEqual(edited['recurrence'],saved['recurrence'])
  for rec in ({'unit':'months','interval':0},{'unit':'months','interval':True},{'unit':'bad','interval':1}):
   with self.assertRaises(ValueError):save_personal(self.db,'usuario',{**self.event,'recurrence':rec},lambda x:x)
 def test_validation_and_no_user_injection(self):
  for update in ({'eventDate':'2026-02-30'},{'time':'25:00'},{'title':'  '},{'body':'x'*3001}):
   with self.assertRaises(ValueError): save_personal(self.db,'usuario',{**self.event,**update},lambda x:x)
  item=save_personal(self.db,'usuario',{**self.event,'owner':'outra','audience':['Geral']},lambda x:x)
  self.assertNotIn('owner',item);self.assertNotIn('audience',item)
  with self.assertRaises(ValueError): delete_personal(self.db,'usuario','../bad')

if __name__=='__main__': unittest.main()
