import {occursOn} from './task-recurrence.js';

// Conclusões pertencem à ocorrência (data), nunca à série inteira.
export function taskViewsForDate(lists,date){
 return (lists||[]).filter(list=>list.active!==false&&occursOn(list,date)).map(list=>{
  const completed=new Set((list.progress||[]).filter(p=>p.date===date&&p.done===true).map(p=>p.itemId));
  const summary=(list.summary||[]).find(x=>x.date===date);
  return {...list,date,summary:summary||null,description:list.body||'',completed:completed.has('__list__'),items:(list.items||[]).map(item=>({...item,done:completed.has(item.id)}))};
 });
}

// A projeção mensal é apenas para consulta; alterar o status continua no cartão.
export function taskCalendarEvents(lists,year,month){
 const days=new Date(year,month+1,0).getDate(),events=[];
 for(let day=1;day<=days;day++){
  const key=`${String(year).padStart(4,'0')}-${String(month+1).padStart(2,'0')}-${String(day).padStart(2,'0')}`;
  for(const list of taskViewsForDate(lists,key)){
   const status=list.completed?'Lista concluída':'Lista pendente';
   const names=list.items.map(item=>`${item.done?'✓':item.assignedElsewhere&&list.statusMode==='individual'?'—':'○'} ${item.title}${item.role?' · '+item.role:''}${item.assignedElsewhere?' · atribuída a outra pessoa':''}`).join('\n');
   events.push({id:`task-${list.id}-${key}`,eventDate:key,title:list.title,category:'Tarefa',calendarOnly:true,task:true,createdBy:list.createdBy,ownerId:list.ownerId,completed:list.completed,body:[status,list.description,names].filter(Boolean).join('\n')});
  }
 }
 return events;
}
