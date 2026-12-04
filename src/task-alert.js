import {localDateKey} from './calendar.js';

// A API informa quais atividades podem ser concluídas por este usuário.
export function hasPendingAction(list) {
 return !!list && !list.completed && ((list.items || []).some(item=>item.canComplete && !item.done) || (list.canComplete && list.summary?.allDone));
}

// O indicador do dia aparece mesmo quando a tarefa não tem horário ou ainda
// não chegou a hora do lembrete, sem anunciar tarefas de outras pessoas.
export function pendingTasksToday(lists, now=new Date()) {
 const today=localDateKey(now);
 return (lists || []).filter(list=>list.date===today && hasPendingAction(list));
}

// O alerta animado depende do horário e da antecedência definidos na tarefa.
export function alertedTasks(lists, now=new Date()) {
 return (lists || []).filter(list => {
  if (!hasPendingAction(list) || !/^\d{2}:\d{2}$/.test(list.time || '') || !/^\d{4}-\d{2}-\d{2}$/.test(list.date || '')) return false;
  const [year,month,day]=list.date.split('-').map(Number),[hour,minute]=list.time.split(':').map(Number);
  if (hour>23 || minute>59) return false;
  const scheduled=new Date(year,month-1,day,hour,minute);
  const lead=Number.isInteger(list.reminderMinutes) && list.reminderMinutes>=0 ? list.reminderMinutes : 5;
  return now.getTime() >= scheduled.getTime()-lead*60000;
 });
}

// Sem horário: a partir do dia marcado e após o vencimento, até concluir.
// Com horário: alertedTasks determina o início pela antecedência configurada.
export function pendingTasksThroughToday(lists,now=new Date()){
 const today=localDateKey(now);
 return (lists||[]).filter(list=>typeof list.date==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(list.date)&&list.date<=today&&!list.time&&hasPendingAction(list));
}
