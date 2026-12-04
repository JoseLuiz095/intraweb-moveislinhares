"""Ordem pessoal dos blocos: validação compartilhada pela aplicação e prévia."""
DEFAULTS={'home':['access','news','tasks'],'social':['feed','calendar','tasks']}
def update(current,page,order,user_id):
 if page not in DEFAULTS or not isinstance(order,list) or len(order)!=len(DEFAULTS[page]) or any(not isinstance(x,str) for x in order) or set(order)!=set(DEFAULTS[page]):
  raise ValueError('Ordem dos cards inválida.')
 existing=current if isinstance(current,dict) else {}
 result={'id':user_id}
 for name,default in DEFAULTS.items():
  value=existing.get(name)
  result[name]=list(value) if isinstance(value,list) and len(value)==len(default) and all(isinstance(x,str) for x in value) and set(value)==set(default) else list(default)
 result[page]=list(order)
 return result

ALERT_INTERVALS=(1,5,10,15,30,60)
def alert_settings(minutes,user_id,seconds=5):
 if type(minutes) is not int or minutes not in ALERT_INTERVALS:raise ValueError('Intervalo de alerta inválido.')
 if type(seconds) is not int or seconds not in (1,3,5,10,15,30):raise ValueError('Duração de alerta inválida.')
 return {'id':user_id,'intervalMinutes':minutes,'durationSeconds':seconds}
