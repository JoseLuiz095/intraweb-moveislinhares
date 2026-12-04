"""Organização não concede acesso: recebe sempre a lista já autorizada pelo servidor."""
import secrets
from copy import deepcopy

class Conflict(ValueError):pass

def name(value):
 if not isinstance(value,str) or not value.strip() or len(value.strip())>80:raise ValueError('Informe um nome de pasta de até 80 caracteres.')
 return value.strip()

def revision(access):return str(access.get('placementRevision','0'))

def project(allowed,shared,layout=None):
 layout=layout or {};personal=layout.get('folders',[])
 # Uma pasta administrativa não revela nomes para quem não recebeu nenhum item dela.
 used={a.get('folderId') for a in allowed}
 folders=[dict(f,scope='admin') for f in shared if f.get('active',True) and f['id'] in used]
 folders += [dict(f,scope='personal') for f in personal]
 ids={f['id'] for f in folders};items={}
 for a in allowed:
  previous=layout.get('items',{}).get(a['id'],{})
  valid=previous.get('revision')==revision(a)
  folder=previous.get('folderId') if valid and 'folderId' in previous else a.get('folderId')
  items[a['id']]={'folderId':folder if folder in ids else None,'hidden':bool(previous.get('hidden')) if valid else False,'order':previous.get('order',100000) if valid else 100000,'revision':revision(a)}
 return {'folders':folders,'items':items,'version':int(layout.get('version',0))}

def mutate(user,payload,allowed,shared,old=None):
 if not isinstance(payload,dict):raise ValueError('Operação inválida.')
 layout=deepcopy(old or {'id':user['id'],'folders':[],'items':{},'version':0})
 if payload.get('version')!=layout.get('version',0):raise Conflict('A organização mudou em outra tela. Atualize e tente novamente.')
 action=payload.get('action');folder_id=payload.get('folderId')
 own={f['id']:f for f in layout['folders']}
 current=project(allowed,shared,layout);folder_ids={f['id'] for f in current['folders']}
 if action=='create-folder':
  if len(own)>=100:raise ValueError('Limite de 100 pastas pessoais atingido.')
  layout['folders'].append({'id':'p-'+secrets.token_hex(12),'name':name(payload.get('name'))})
 elif action in ('rename-folder','delete-folder'):
  if folder_id not in own:raise ValueError('Pasta pessoal não encontrada.')
  if action=='rename-folder':own[folder_id]['name']=name(payload.get('name'))
  else:
   layout['folders']=[f for f in layout['folders'] if f['id']!=folder_id]
   for item in layout['items'].values():
    if item.get('folderId')==folder_id:item['folderId']=None
 elif action in ('move','hide','restore','reorder'):
  by_id={a['id']:a for a in allowed};ident=payload.get('id')
  if ident not in by_id:raise ValueError('Acesso indisponível para este usuário.')
  if payload.get('revision')!=revision(by_id[ident]):raise Conflict('O administrador alterou este acesso. Atualize a organização.')
  item=dict(current['items'][ident])
  if action=='move':
   if folder_id is not None and folder_id not in folder_ids:raise ValueError('Pasta não disponível.')
   item['folderId']=folder_id
  if action in ('hide','restore'):item['hidden']=action=='hide'
  layout['items'][ident]=item
  if action=='reorder':
   ids=payload.get('ids')
   if not isinstance(ids,list) or len(ids)>1000 or len(set(ids))!=len(ids) or ident not in ids:raise ValueError('Ordem inválida.')
   for x in ids:
    if x not in by_id:raise ValueError('Acesso não autorizado na ordenação.')
    other=current['items'][x]
    if other['folderId']!=item['folderId'] or other['hidden']:raise ValueError('Ordene somente itens visíveis da mesma pasta.')
   for index,x in enumerate(ids):layout['items'][x]={**current['items'][x],'order':index}
 else:raise ValueError('Operação não reconhecida.')
 layout['id']=user['id'];layout['version']=layout.get('version',0)+1
 return layout

def admin_move(value,old,folders):
 folder=value.get('folderId') or None
 if folder and not any(f['id']==folder and f.get('active',True) for f in folders):raise ValueError('Pasta administrativa inválida.')
 value['folderId']=folder
 # Só uma mudança de pasta substitui a organização pessoal. Outros campos não interferem.
 value['placementRevision']=secrets.token_hex(12) if old and old.get('folderId')!=folder else (old or {}).get('placementRevision','0')
 return value

def admin_folder_action(payload,shared,access):
 shared=deepcopy(shared);action=payload.get('action');ident=payload.get('id');folder=next((f for f in shared if f['id']==ident and f.get('active',True)),None);affected=[]
 if action=='create':
  if len([f for f in shared if f.get('active',True)])>=100:raise ValueError('Limite de 100 pastas compartilhadas atingido.')
  folder={'id':'a-'+secrets.token_hex(12),'name':name(payload.get('name')),'active':True}
 elif action in ('rename','delete'):
  if not folder:raise ValueError('Pasta não encontrada.')
  if action=='rename':folder['name']=name(payload.get('name'))
  else:
   folder['active']=False
   for a in access:
    if a.get('folderId')==ident:affected.append({**a,'folderId':None,'placementRevision':secrets.token_hex(12)})
 else:raise ValueError('Operação de pasta inválida.')
 return folder,affected
