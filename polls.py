"""Enquetes com público de grupo e um voto atual por usuário."""
import hashlib
from datetime import datetime, timezone
import tasks

def can_create(user,groups):
 return user.get('role')=='Administrador' or bool(tasks.managed_groups(user,groups))
def create(item,user,groups):
 if not isinstance(item,dict) or not tasks.valid_id(item.get('id')):raise ValueError('Enquete inválida.')
 group=item.get('group');allowed=tasks.managed_groups(user,groups)
 if not isinstance(group,str) or group not in allowed:raise tasks.Forbidden('Você não pode criar enquete neste grupo.')
 question=tasks.text(item.get('question'),200,True);options=item.get('options')
 if not isinstance(options,list) or not 2<=len(options)<=8:raise ValueError('Informe de 2 a 8 opções.')
 options=[tasks.text(x,120,True) for x in options]
 if len({x.casefold() for x in options})!=len(options):raise ValueError('As opções devem ser diferentes.')
 return {'id':item['id'],'question':question,'group':group,'options':[{'id':str(i),'text':x} for i,x in enumerate(options)],'createdBy':user['id'],'author':user.get('name',''),'createdAt':datetime.now(timezone.utc).isoformat(),'active':True}
def visible(poll,user,groups):
 return bool(poll.get('active',True) and poll.get('group') in {g['name'] for g in groups if g.get('active',True)} and poll.get('group') in (user.get('groups') or []))
def vote_id(poll_id,user_id):return hashlib.sha256((poll_id+'\0'+user_id).encode()).hexdigest()
def vote(poll,user,groups,option):
 if not poll or not visible(poll,user,groups):raise tasks.NotFound('Enquete indisponível.')
 if option not in {x['id'] for x in poll['options']}:raise ValueError('Opção inválida.')
 return {'id':vote_id(poll['id'],user['id']),'pollId':poll['id'],'userId':user['id'],'optionId':option}
def project(polls,votes,user,groups):
 result=[]
 for poll in polls:
  if not visible(poll,user,groups):continue
  counts={x['id']:0 for x in poll['options']};selected=None
  for v in votes:
   if v.get('pollId')!=poll['id'] or v.get('optionId') not in counts:continue
   counts[v['optionId']]+=1
   if v.get('userId')==user['id']:selected=v['optionId']
  result.append({**poll,'counts':counts,'myVote':selected,'total':sum(counts.values())})
 return sorted(result,key=lambda x:x.get('createdAt',''),reverse=True)


def management(polls_list,votes,user,groups):
 # Resultados agregados apenas dos grupos gerenciados, sem identidades dos votantes.
 allowed=tasks.managed_groups(user,groups)
 if not allowed:return []
 scope={**user,'groups':list(allowed)}
 return project(polls_list,votes,scope,groups)
