"""Listas de tarefas, escopo por grupo e progresso por ocorrência."""
import re
from datetime import date, datetime, timezone

class Forbidden(Exception): pass
class NotFound(Exception): pass
class Conflict(Exception): pass

_ID=re.compile(r'[A-Za-z0-9_-]{1,100}\Z')
_UNITS={'none','days','weeks','months','years'}

def create_schema(c):
 c.execute('create table if not exists task_progress (list_id text not null, item_id text not null, occurrence_date date not null, scope_id text not null, completed_at timestamptz not null default now(), primary key(list_id,item_id,occurrence_date,scope_id))')
 c.execute('create index if not exists task_progress_scope_idx on task_progress(scope_id,list_id,occurrence_date)')

def valid_id(value): return isinstance(value,str) and bool(_ID.fullmatch(value))
def day(value):
 if not isinstance(value,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',value): raise ValueError('Data inválida')
 return date.fromisoformat(value)

def normalize_recurrence(value):
 if value is None:return {'unit':'none','interval':1}
 if not isinstance(value,dict) or value.get('unit') not in _UNITS:raise ValueError('Recorrência inválida')
 interval=value.get('interval',1)
 if type(interval) is not int or not 1<=interval<=365:raise ValueError('Intervalo inválido')
 return {'unit':value['unit'],'interval':interval}

def normalize_time(value):
 if not isinstance(value,str) or (value and not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d',value)):raise ValueError('Horário inválido')
 return value

def normalize_reminder(value):
 if type(value) is not int or not 0<=value<=10080:raise ValueError('Antecedência do alerta deve ser um número inteiro entre 0 e 10080 minutos')
 return value

def occurs_on(item,when):
 start=day(item.get('eventDate')); target=day(when)
 if target<start:return False
 recur=item.get('recurrence') or {}; unit=recur.get('unit','none'); n=recur.get('interval',1)
 if unit=='none':return target==start
 if unit not in _UNITS or type(n) is not int or not 1<=n<=365: return False
 if unit=='days':return (target-start).days % n==0
 if unit=='weeks':return (target-start).days % (7*n)==0
 if unit=='months':return target.day==start.day and ((target.year-start.year)*12+target.month-start.month)%n==0
 return target.month==start.month and target.day==start.day and (target.year-start.year)%n==0

def managed_groups(user,groups):
 if user.get('role')=='Administrador': return {g['name'] for g in groups if g.get('active',True)}
 memberships=set(user.get('groups') or [])
 return {g['name'] for g in groups if g.get('active',True) and g.get('name') in memberships and user.get('id') in (g.get('taskManagers') or [])}

def can_manage(user,item,groups):
 if item.get('personal') is True:return item.get('ownerId')==user.get('id')
 return user.get('role')=='Administrador' or bool(item.get('group') and item['group'] in managed_groups(user,groups))

def audience_mode(item):
 return item.get('audienceMode') or ('group' if item.get('group') else 'users')

def can_view(user,item,groups):
 if not item.get('active',True):return False
 if item.get('personal') is True:return item.get('ownerId')==user.get('id')
 group=item.get('group');mode=audience_mode(item)
 if mode=='users':return user.get('id') in item.get('users',[])
 active_groups={g['name'] for g in groups if g.get('active',True)}
 return bool(group and group in active_groups and group in (user.get('groups') or []) or user.get('id') in item.get('users',[]))

def visible_items(user,item):
 return [x for x in item.get('items',[]) if not x.get('users') or user['id'] in x['users']]

def text(value,limit,required=False):
 if not isinstance(value,str) or len(value)>limit or required and not value.strip():raise ValueError('Texto inválido')
 return value.strip() if required else value

def normalize(user,item,groups,users):
 if not isinstance(item,dict) or not valid_id(item.get('id')):raise ValueError('Identificador inválido')
 title=text(item.get('title'),200,True); body=text(item.get('body',''),3000); start=item.get('eventDate');day(start);tm=normalize_time(item.get('time',''))
 personal=item.get('personal',False)
 if type(personal) is not bool:raise ValueError('Privacidade inválida')
 group=text(item.get('group',''),150)
 if group and group not in {g['name'] for g in groups if g.get('active',True)}:raise ValueError('Grupo inválido')
 if not personal and user.get('role')!='Administrador' and group not in managed_groups(user,groups):raise Forbidden('Sem permissão para gerenciar tarefas neste grupo.')
 target=item.get('users',[])
 if not isinstance(target,list) or any(not valid_id(x) for x in target) or len(target)!=len(set(target)):raise ValueError('Destinatários inválidos')
 mode_audience=audience_mode(item)
 if mode_audience not in ('group','users'):raise ValueError('Público inválido')
 if mode_audience=='group' and not group:raise ValueError('Selecione um grupo.')
 if mode_audience=='users' and not target:raise ValueError('Selecione usuários.')
 if personal and (group or mode_audience!='users' or target!=[user['id']]):raise Forbidden('Tarefa pessoal deve ser restrita ao próprio usuário.')
 active_users={x['id']:x for x in users if x.get('active',True)}
 if any(x not in active_users for x in target):raise ValueError('Usuário inválido ou inativo')
 members={x['id'] for x in active_users.values() if group and group in (x.get('groups') or [])}
 if not personal and user.get('role')!='Administrador' and any(x not in members for x in target):raise Forbidden('Usuário fora do grupo gerenciado.')
 allowed=(members|set(target)) if mode_audience=='group' else set(target)
 recurrence=normalize_recurrence(item.get('recurrence'))
 mode=item.get('statusMode')
 if mode not in ('individual','shared') or personal and mode!='individual':raise ValueError('Modo inválido')
 if type(item.get('active')) is not bool:raise ValueError('Situação inválida')
 items=item.get('items')
 if not isinstance(items,list) or not 1<=len(items)<=100:raise ValueError('Informe de 1 a 100 tarefas')
 normalized=[];seen=set()
 for x in items:
  if not isinstance(x,dict) or not valid_id(x.get('id')) or x['id']=='__list__' or x['id'] in seen:raise ValueError('Item inválido')
  seen.add(x['id']); item_users=x.get('users',[])
  if not isinstance(item_users,list) or any(not valid_id(i) for i in item_users) or len(item_users)!=len(set(item_users)) or any(i not in allowed for i in item_users):raise ValueError('Responsáveis inválidos')
  normalized.append({'id':x['id'],'title':text(x.get('title'),200,True),'role':text(x.get('role',''),150),'users':item_users})
 record={'id':item['id'],'title':title,'body':body,'eventDate':start,'time':tm,'reminderMinutes':normalize_reminder(item.get('reminderMinutes',5)),'group':group,'audienceMode':mode_audience,'users':target,'recurrence':recurrence,'statusMode':mode,'items':normalized,'active':item['active'],'personal':personal}
 if personal:record['ownerId']=user['id']
 return record

def valid_managers(group,users):
 managers=group.get('taskManagers',[])
 if not isinstance(managers,list) or any(not valid_id(x) for x in managers) or len(managers)!=len(set(managers)):raise ValueError('Gestores inválidos')
 eligible={u['id'] for u in users if u.get('active',True) and group.get('name') in (u.get('groups') or [])}
 if any(x not in eligible for x in managers):raise ValueError('Gestor deve ser membro ativo do grupo')

def management(user,groups,users,lists):
 admin=user.get('role')=='Administrador'; allowed=managed_groups(user,groups)
 eligible_groups=[g for g in groups if g.get('active',True) and (admin or g['name'] in allowed)]
 eligible_users=[{'id':x['id'],'name':x.get('name'),'active':x.get('active',True),'groups':[g for g in (x.get('groups') or []) if admin or g in allowed]} for x in users if x.get('active',True) and (admin or x.get('id')==user.get('id') or allowed.intersection(x.get('groups') or []))]
 return {'lists':[x for x in lists if can_manage(user,x,groups)],'groups':eligible_groups,'users':eligible_users,'canManageGroups':bool(admin or allowed),'canManagePersonal':True}

def select_lists(c,user,groups,lists):
 selected=[x for x in lists if can_view(user,x,groups)]
 if not selected:return []
 ids=[x['id'] for x in selected]
 rows=c.execute('select list_id,item_id,occurrence_date,scope_id from task_progress where list_id = any(%s) and (scope_id=%s or scope_id=%s)',(ids,user['id'],'*')).fetchall()
 out=[]
 for x in selected:
  items=visible_items(user,x);scope='*' if x['statusMode']=='shared' else user['id'];allowed={i['id'] for i in (x['items'] if scope=='*' else items)}|{'__list__'}
  progress=[{'itemId':item_id,'date':d.isoformat(),'done':True} for list_id,item_id,d,scope_id in rows if list_id==x['id'] and item_id in allowed and scope_id==scope]
  # O grupo vê toda a lista, sem revelar os IDs dos responsáveis.
  visible={k:v for k,v in x.items() if k not in ('items','users')};visible['audienceMode']=audience_mode(x);eligible={i['id'] for i in items}
  visible['items']=[{**{k:v for k,v in i.items() if k!='users'},'canComplete':i['id'] in eligible,'assignedElsewhere':i['id'] not in eligible} for i in x['items']];visible['canComplete']=bool(items);visible['progress']=progress
  relevant=x['items'] if scope=='*' else items;required={i['id'] for i in relevant};visible['totalItems']=len(required);per_date={}
  for list_id,item_id,d,scope_id in rows:
   if list_id==x['id'] and scope_id==scope and item_id in required:per_date.setdefault(d.isoformat(),set()).add(item_id)
  visible['summary']=[{'date':d,'completedItems':len(ids),'totalItems':len(required),'allDone':len(ids)==len(required)} for d,ids in per_date.items()]
  out.append(visible)
 return out

def locked_list(c,ident):
 if not valid_id(ident):raise ValueError('Identificador inválido')
 row=c.execute("select data from records where kind='task_lists' and id=%s for update",(ident,)).fetchone()
 if not row:raise NotFound('Lista não encontrada')
 return row[0]

def save(c,user,item,groups,users,jsonb):
 if not isinstance(item,dict) or not valid_id(item.get('id')):raise ValueError('Identificador inválido')
 # Advisory lock serializa também a criação de IDs ainda inexistentes.
 c.execute('select pg_advisory_xact_lock(hashtextextended(%s,0))',(item['id'],))
 row=c.execute("select data from records where kind='task_lists' and id=%s for update",(item['id'],)).fetchone();old=row[0] if row else None
 if old and not can_manage(user,old,groups):raise Forbidden('Sem permissão para editar esta lista.')
 old_personal=old.get('personal',False) if old else False
 if old and 'personal' in item and item['personal'] is not old_personal:raise Forbidden('Não é possível converter uma lista pessoal em grupo ou vice-versa.')
 if old:
  item={**item,'personal':old_personal}
  if 'recurrence' not in item:item['recurrence']=old.get('recurrence')
  if 'time' not in item:item['time']=old.get('time','')
  if 'reminderMinutes' not in item:item['reminderMinutes']=old.get('reminderMinutes',5)
 new=normalize(user,item,groups,users)
 new['createdBy']=old.get('createdBy') if old else user['id']
 new['createdAt']=old.get('createdAt') if old else datetime.now(timezone.utc).isoformat()
 if old:
  structural=('eventDate','statusMode','group','users')
  before=[(i['id'],i.get('users',[])) for i in old['items']];after=[(i['id'],i.get('users',[])) for i in new['items']]
  if any(old.get(k)!=new.get(k) for k in structural) or normalize_recurrence(old.get('recurrence'))!=new['recurrence'] or audience_mode(old)!=audience_mode(new) or before!=after:
   if c.execute('select 1 from task_progress where list_id=%s limit 1',(new['id'],)).fetchone():raise Conflict('Esta lista já possui progresso. Crie outra lista para alterar data, recorrência, público ou itens e preservar o histórico.')
 c.execute('insert into records(kind,id,data) values(%s,%s,%s) on conflict(kind,id) do update set data=excluded.data',('task_lists',new['id'],jsonb(new)))
 return new

def progress(c,user,groups,list_id,item_id,date_str,done):
 if not valid_id(list_id) or not valid_id(item_id) or type(done) is not bool:raise ValueError('Dados inválidos')
 day(date_str);c.execute('select pg_advisory_xact_lock(hashtextextended(%s,0))',(list_id,));item=locked_list(c,list_id)
 if not can_view(user,item,groups):raise NotFound('Tarefa indisponível')
 visible=visible_items(user,item)
 if not visible or not occurs_on(item,date_str):raise NotFound('Tarefa indisponível nesta data')
 scope='*' if item['statusMode']=='shared' else user['id']
 if item_id=='__list__':
  if done:
   required=item['items'] if scope=='*' else visible
   completed={r[0] for r in c.execute('select item_id from task_progress where list_id=%s and occurrence_date=%s and scope_id=%s',(list_id,date_str,scope)).fetchall()}
   if not all(x['id'] in completed for x in required):raise Conflict('Conclua todas as tarefas antes de finalizar a lista.')
 elif not any(x['id']==item_id for x in visible):raise NotFound('Tarefa indisponível')
 if done:c.execute('insert into task_progress(list_id,item_id,occurrence_date,scope_id) values(%s,%s,%s,%s) on conflict do nothing',(list_id,item_id,date_str,scope))
 else:
  c.execute('delete from task_progress where list_id=%s and item_id=%s and occurrence_date=%s and scope_id=%s',(list_id,item_id,date_str,scope))
  if item_id!='__list__':c.execute('delete from task_progress where list_id=%s and item_id=%s and occurrence_date=%s and scope_id=%s',(list_id,'__list__',date_str,scope))
