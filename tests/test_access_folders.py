import unittest
import access_folders as folders
import test_social
app=test_social.app

class FolderRules(unittest.TestCase):
 def setUp(self):
  self.user={'id':'u'};self.access=[{'id':'one','name':'One','folderId':'a-1','placementRevision':'r1'},{'id':'two','name':'Two','placementRevision':'r2'}];self.shared=[{'id':'a-1','name':'Equipe','active':True}]
 def change(self,payload,old=None):return folders.mutate(self.user,{'version':(old or {}).get('version',0),**payload},self.access,self.shared,old)
 def test_personal_folders_do_not_change_shared_or_other_users(self):
  first=self.change({'action':'create-folder','name':'Minha rotina'});fid=first['folders'][0]['id'];second=self.change({'action':'move','id':'one','folderId':fid,'revision':'r1'},first)
  self.assertEqual(folders.project(self.access,self.shared,second)['items']['one']['folderId'],fid)
  self.assertEqual(folders.project(self.access,self.shared,None)['items']['one']['folderId'],'a-1');self.assertNotIn('folderId',self.user)
 def test_admin_move_overrides_only_conflicting_item_and_hide(self):
  state=self.change({'action':'hide','id':'one','revision':'r1'});state=self.change({'action':'hide','id':'two','revision':'r2'},state)
  changed=dict(self.access[0],folderId=None,placementRevision='new')
  view=folders.project([changed,self.access[1]],self.shared,state)
  self.assertFalse(view['items']['one']['hidden']);self.assertTrue(view['items']['two']['hidden'])
 def test_revoked_access_and_folder_names_are_not_returned(self):
  state=self.change({'action':'hide','id':'one','revision':'r1'})
  view=folders.project([self.access[1]],self.shared,state);self.assertNotIn('one',view['items']);self.assertEqual(view['folders'],[])
  with self.assertRaises(ValueError):folders.mutate(self.user,{'action':'move','id':'one','folderId':None,'revision':'r1','version':0},[self.access[1]],self.shared)
 def test_stale_version_and_admin_revision_are_rejected(self):
  with self.assertRaises(folders.Conflict):self.change({'action':'hide','id':'one','revision':'stale'})
  state=self.change({'action':'create-folder','name':'Pessoal'})
  with self.assertRaises(folders.Conflict):self.change({'action':'create-folder','name':'Outro','version':0},state)
 def test_foreign_folder_and_invalid_reorder_rejected(self):
  with self.assertRaises(ValueError):self.change({'action':'move','id':'one','folderId':'p-other-user','revision':'r1'})
  with self.assertRaises(ValueError):self.change({'action':'reorder','id':'one','ids':['one','two'],'revision':'r1'})
  with self.assertRaises(ValueError):self.change({'action':'reorder','id':'one','ids':['one','one'],'revision':'r1'})
 def test_deleting_admin_folder_moves_only_its_items(self):
  deleted,affected=folders.admin_folder_action({'action':'delete','id':'a-1'},self.shared,self.access)
  self.assertFalse(deleted['active']);self.assertEqual(len(affected),1);self.assertIsNone(affected[0]['folderId']);self.assertNotEqual(affected[0]['placementRevision'],'r1');self.assertTrue(self.shared[0]['active'])
 def test_admin_other_edit_keeps_personal_position(self):
  old=self.access[0];new=dict(old,name='Renamed');folders.admin_move(new,old,self.shared);self.assertEqual(new['placementRevision'],'r1')
 def test_personal_folder_removal_keeps_access_in_root(self):
  state=self.change({'action':'create-folder','name':'Pasta'});fid=state['folders'][0]['id'];state=self.change({'action':'move','id':'one','revision':'r1','folderId':fid},state);state=self.change({'action':'delete-folder','folderId':fid},state)
  self.assertEqual(state['folders'],[]);self.assertIsNone(folders.project(self.access,self.shared,state)['items']['one']['folderId'])

class FolderHTTP(unittest.TestCase):
 req=test_social.SocialTests.req
 def setUp(self):
  test_social.SocialTests.setUp(self);self.db.records['access']=[{'id':'one','name':'Acesso','type':'Web','active':True,'audience':['Loja'],'users':[],'placementRevision':'0'}]
 def test_admin_only_and_owner_derived_from_session(self):
  self.assertEqual(self.req('POST','/api/access-folders',self.loja,{'action':'create','name':'Global'})[0],403)
  self.assertEqual(self.req('POST','/api/access-folders',self.admin,{'action':'create','name':'Global'})[0],200)
  status,data=self.req('POST','/api/access-organization',self.loja,{'action':'create-folder','name':'Pessoal','version':0,'userId':self.admin['id']});self.assertEqual(status,200)
  self.assertEqual(self.db.records['access_organizations'][0]['id'],self.loja['id'])
  self.assertEqual(self.req('GET','/api/data',self.admin)[1]['accessOrganization']['folders'],[])
 def test_hidden_does_not_remove_authorization_or_favorite(self):
  status,data=self.req('POST','/api/access-organization',self.loja,{'action':'hide','id':'one','revision':'0','version':0});self.assertEqual(status,200)
  returned=self.req('GET','/api/data',self.loja)[1];self.assertTrue(returned['accessOrganization']['items']['one']['hidden']);self.assertEqual(returned['access'][0]['id'],'one')
  self.db.records['access'][0]['audience']=['TI'];self.assertEqual(self.req('GET','/api/data',self.loja)[1]['accessOrganization']['items'],{})
