import unittest
import polls

class PollManagementTests(unittest.TestCase):
 def test_results_respect_manager_groups_and_hide_voters(self):
  groups=[{'name':'Loja','active':True,'taskManagers':['manager']},{'name':'TI','active':True,'taskManagers':['other']}]
  manager={'id':'manager','role':'Colaborador','groups':['Loja']}
  admin={'id':'admin','role':'Administrador','groups':[]}
  user={'id':'member','role':'Colaborador','groups':['Loja']}
  data=[{'id':'loja','question':'A?','group':'Loja','options':[{'id':'0','text':'Sim'},{'id':'1','text':'Não'}]},{'id':'ti','question':'B?','group':'TI','options':[{'id':'0','text':'Sim'},{'id':'1','text':'Não'}]}]
  votes=[{'pollId':'loja','userId':'private-id','optionId':'0'}]
  result=polls.management(data,votes,manager,groups)
  self.assertEqual([p['id'] for p in result],['loja'])
  self.assertEqual(result[0]['counts'],{'0':1,'1':0})
  self.assertNotIn('private-id',str(result))
  self.assertEqual({p['id'] for p in polls.management(data,votes,admin,groups)},{'loja','ti'})
  self.assertEqual(polls.management(data,votes,user,groups),[])
  self.assertEqual(polls.project(data,votes,admin,groups),[])
