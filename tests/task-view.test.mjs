import test from 'node:test';
import assert from 'node:assert/strict';
import {taskViewsForDate} from '../src/task-view.js';
const task={id:'a',title:'Rotina',eventDate:'2026-11-20',recurrence:{unit:'days',interval:1},items:[{id:'x',title:'Abrir',canComplete:true}],progress:[{date:'2026-11-21',itemId:'x',done:true},{date:'2026-11-21',itemId:'__list__',done:true}]};
test('conclusão fica isolada na data da ocorrência',()=>{let old=taskViewsForDate([task],'2026-11-21')[0],next=taskViewsForDate([task],'2026-11-22')[0];assert.equal(old.completed,true);assert.equal(old.items[0].done,true);assert.equal(next.completed,false);assert.equal(next.items[0].done,false)});
test('não mostra tarefas antes do início ou inativas',()=>{assert.deepEqual(taskViewsForDate([task],'2026-11-19'),[]);assert.deepEqual(taskViewsForDate([{...task,active:false}],'2026-11-21'),[])});
test('calendário projeta ocorrências recorrentes apenas no mês consultado',async()=>{const {taskCalendarEvents}=await import('../src/task-view.js');const entries=taskCalendarEvents([task],2026,10);assert.equal(entries.length,11);assert.equal(entries[0].eventDate,'2026-11-20');assert.equal(entries[1].completed,true);assert.equal(entries[2].completed,false);assert.equal(entries[0].calendarOnly,true)});
