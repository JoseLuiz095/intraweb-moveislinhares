import {occursOn} from './task-recurrence.js';
import {localDateKey} from './calendar.js';
import {hasPendingAction} from './task-alert.js';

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
   events.push({id:`task-${list.id}-${key}`,eventDate:key,time:list.time||'',title:list.title,category:'Tarefa',calendarOnly:true,task:true,createdAt:list.createdAt,createdBy:list.createdBy,ownerId:list.ownerId,completed:list.completed,body:[status,list.description,names].filter(Boolean).join('\n')});
  }
 }
 return events;
}

// Encontra a ocorrência mais antiga pendente anterior à janela; não apaga histórico.
function oldestOverdue(list,cutoff){
 if(list.active===false||!list.eventDate||(!list.canComplete&&!(list.items||[]).some(x=>x.canComplete)))return null;
 const match=/^(\d{4})-(\d{2})-(\d{2})$/.exec(list.eventDate);if(!match)return null;
 const y=Number(match[1]),m=Number(match[2])-1,day=Number(match[3]);
 const start=new Date(0);start.setHours(12,0,0,0);start.setFullYear(y,m,day);
 if(localDateKey(start)!==list.eventDate)return null;
 const recurrence=list.recurrence||{unit:'none',interval:1},unit=recurrence.unit||'none',step=unit==='none'?1:recurrence.interval;
 if(!Number.isSafeInteger(step)||step<1||step>365||!['none','days','weeks','months','years'].includes(unit))return null;
 const completed=new Set((list.progress||[]).filter(x=>x.itemId==='__list__'&&x.done===true).map(x=>x.date));
 for(let n=0;;n++){
  let date=new Date(start);
  if(unit==='days'||unit==='weeks')date.setDate(start.getDate()+n*step*(unit==='weeks'?7:1));
  else if(unit==='months'||unit==='years'){
   const months=m+n*step*(unit==='years'?12:1),year=y+Math.floor(months/12),month=months%12;
   date.setDate(1);date.setFullYear(year,month,1);const last=new Date(date);last.setMonth(month+1,0);
   if(day>last.getDate()){if(localDateKey(date)>=cutoff)return null;continue}
   date.setDate(day);
  }
  const key=localDateKey(date);if(key>=cutoff||!Number.isFinite(date.getTime()))return null;
  if(!completed.has(key)&&occursOn(list,key)){const view=taskViewsForDate([list],key)[0];if(view&&hasPendingAction(view))return view}
  if(unit==='none')return null;
 }
}

// A janela mantém recentes e futuras, mais a ocorrência antiga pendente de cada série.
export function taskViewsWindow(lists,now=new Date(),days=7){
 const views=[],first=new Date(now.getFullYear(),now.getMonth(),now.getDate()-days,12),cutoff=localDateKey(first);
 for(const list of lists||[]){const old=oldestOverdue(list,cutoff);if(old)views.push(old)}
 for(let offset=-days;offset<=days;offset++){
  const date=new Date(now.getFullYear(),now.getMonth(),now.getDate()+offset,12);
  views.push(...taskViewsForDate(lists,localDateKey(date)));
 }
 return views;
}
