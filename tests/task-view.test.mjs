import test from 'node:test';
import assert from 'node:assert/strict';
import {taskViewsForDate,taskViewsWindow} from '../src/task-view.js';
const task={id:'a',title:'Rotina',eventDate:'2026-11-20',recurrence:{unit:'days',interval:1},items:[{id:'x',title:'Abrir',canComplete:true}],progress:[{date:'2026-11-21',itemId:'x',done:true},{date:'2026-11-21',itemId:'__list__',done:true}]};
test('conclusão fica isolada na data da ocorrência',()=>{let old=taskViewsForDate([task],'2026-11-21')[0],next=taskViewsForDate([task],'2026-11-22')[0];assert.equal(old.completed,true);assert.equal(old.items[0].done,true);assert.equal(next.completed,false);assert.equal(next.items[0].done,false)});
test('não mostra tarefas antes do início ou inativas',()=>{assert.deepEqual(taskViewsForDate([task],'2026-11-19'),[]);assert.deepEqual(taskViewsForDate([{...task,active:false}],'2026-11-21'),[])});
test('calendário projeta ocorrências recorrentes apenas no mês consultado',async()=>{const {taskCalendarEvents}=await import('../src/task-view.js');const entries=taskCalendarEvents([task],2026,10);assert.equal(entries.length,11);assert.equal(entries[0].eventDate,'2026-11-20');assert.equal(entries[1].completed,true);assert.equal(entries[2].completed,false);assert.equal(entries[0].calendarOnly,true)});

test('janela inclui sete dias anteriores e seguintes, preserva datas e conclusões',()=>{
 const daily={...task,eventDate:'2026-11-01'};
 const views=taskViewsWindow([daily],new Date(2026,10,26,12),7);
 assert.equal(views.length,16);
 assert.equal(views[0].date,'2026-11-01');
 assert.equal(views[1].date,'2026-11-19');
 assert.equal(views.at(-1).date,'2026-12-03');
 assert.equal(views.find(x=>x.date==='2026-11-21').completed,true);
 assert.equal(views.find(x=>x.date==='2026-11-22').completed,false);
});

test('mantém pendências antigas até concluir e avança para próxima ocorrência',()=>{
 const recurring={...task,eventDate:'2026-10-01',recurrence:{unit:'days',interval:1},progress:[{date:'2026-10-01',itemId:'__list__',done:true}]};
 const once={...task,id:'unica',eventDate:'2026-09-01',time:'',recurrence:{unit:'none',interval:1},progress:[]};
 const result=taskViewsWindow([recurring,once],new Date(2026,10,26,12),7);
 assert.equal(result.find(x=>x.id==='a').date,'2026-10-02');
 assert.equal(result.find(x=>x.id==='unica').date,'2026-09-01');
 assert.equal(taskViewsWindow([{...once,progress:[{date:'2026-09-01',itemId:'__list__',done:true}]}],new Date(2026,10,26,12),7).length,0);
});
