import {test} from 'node:test';
import assert from 'node:assert/strict';
import {alertedTasks} from '../src/task-alert.js';
const item={date:'2026-11-26',time:'10:00',items:[{canComplete:true,done:false}]};
test('avisa com antecedência padrão, mantém após o horário e respeita conclusão',()=>{
 assert.equal(alertedTasks([item],new Date(2026,10,26,9,54)).length,0);
 assert.equal(alertedTasks([item],new Date(2026,10,26,9,55)).length,1);
 assert.equal(alertedTasks([item],new Date(2026,10,26,11)).length,1);
 assert.equal(alertedTasks([{...item,completed:true}],new Date(2026,10,26,11)).length,0);
});
test('respeita antecedência configurada, ausência de horário e atribuição',()=>{
 assert.equal(alertedTasks([{...item,reminderMinutes:10}],new Date(2026,10,26,9,50)).length,1);
 assert.equal(alertedTasks([{...item,time:''},{...item,items:[{canComplete:false}]}],new Date(2026,10,26,11)).length,0);
});

test('indicador exibe pendências de hoje sem horário ou antes do alerta, mas não de outras pessoas',async()=>{
 const {pendingTasksToday}=await import('../src/task-alert.js');
 const future={...item,time:'22:00'}, noTime={...item,time:''},other={...item,items:[{canComplete:false,done:false}]};
 const tomorrow={...item,date:'2026-11-27'};
 assert.deepEqual(pendingTasksToday([future,noTime,other,tomorrow],new Date(2026,10,26,8)),[future,noTime]);
 assert.equal(alertedTasks([future,noTime],new Date(2026,10,26,8)).length,0);
});
test('indicador permanece se falta concluir a lista e desaparece depois de concluída',async()=>{
 const {pendingTasksToday}=await import('../src/task-alert.js');
 const ready={...item,items:[{canComplete:true,done:true}],canComplete:true,summary:{allDone:true}};
 assert.equal(pendingTasksToday([ready],new Date(2026,10,26,8)).length,1);
 assert.equal(pendingTasksToday([{...ready,completed:true}],new Date(2026,10,26,8)).length,0);
 assert.equal(pendingTasksToday([{...ready,canComplete:false}],new Date(2026,10,26,8)).length,0);
});

test('alerta inclui tarefa vencida sem horário até concluir',async()=>{const {pendingTasksThroughToday}=await import('../src/task-alert.js');const old={...item,date:'2026-10-01',time:''};const tomorrow={...item,date:'2026-11-27'};assert.deepEqual(pendingTasksThroughToday([old,tomorrow],new Date(2026,10,26,8)),[old]);assert.equal(pendingTasksThroughToday([{...old,completed:true}],new Date(2026,10,26,8)).length,0)});

test('tarefa de hoje sem horário inicia alerta no dia e continua após vencimento',async()=>{
 const {pendingTasksThroughToday}=await import('../src/task-alert.js');
 const allDay={...item,time:'',date:'2026-11-26'}, future={...allDay,date:'2026-11-27'};
 assert.deepEqual(pendingTasksThroughToday([allDay,future],new Date(2026,10,26,0,0)),[allDay]);
 assert.deepEqual(pendingTasksThroughToday([allDay],new Date(2026,10,27,12)),[allDay]);
 assert.deepEqual(pendingTasksThroughToday([{...allDay,completed:true}],new Date(2026,10,27,12)),[]);
});
test('tarefa com horário só alerta a partir da antecedência e continua depois',async()=>{
 const {pendingTasksThroughToday}=await import('../src/task-alert.js');
 const timed={...item,time:'10:00',reminderMinutes:5};
 const active=now=>pendingTasksThroughToday([timed],now).length>0||alertedTasks([timed],now).length>0;
 assert.equal(active(new Date(2026,10,26,9,54,59)),false);
 assert.equal(active(new Date(2026,10,26,9,55)),true);
 assert.equal(active(new Date(2026,10,27,12)),true);
});
test('horário próximo da meia-noite pode alertar no dia anterior',()=>{
 const task={...item,date:'2026-11-27',time:'00:03',reminderMinutes:5};
 assert.equal(alertedTasks([task],new Date(2026,10,26,23,57)).length,0);
 assert.equal(alertedTasks([task],new Date(2026,10,26,23,58)).length,1);
});
