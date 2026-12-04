import test from 'node:test';
import assert from 'node:assert/strict';
import {calendarCells,monthEvents,localDateKey,monthKey} from '../src/calendar.js';

test('calendário mensal distribui dias corretamente e reconhece ano bissexto',()=>{
 const nov=calendarCells(2026,10);assert.equal(nov[0],1);assert.equal(nov.at(-1),30);
 const feb=calendarCells(2028,1);assert.equal(feb.filter(Boolean).length,29);assert.equal(feb.at(-1),29);
 const dec=calendarCells(2026,11);assert.equal(dec[0],null);assert.equal(dec[1],null);assert.equal(dec[2],1);
});
test('filtra datas do mês, inclusive ano, e mantém todos os eventos por dia',()=>{
 const posts=[{id:'a',eventDate:'2026-12-25',title:'Natal'},{id:'b',eventDate:'2026-12-25',title:'Aviso'},{id:'c',eventDate:'2027-12-25',title:'Outro ano'},{id:'d'},{id:'e',eventDate:'2026-11-30',title:'Anterior'}];
 assert.deepEqual(monthEvents(posts,2026,11).map(p=>p.id),['b','a']);
 assert.equal(monthKey(2026,0),'2026-01');assert.equal(localDateKey(new Date(2026,0,2,12)),'2026-01-02');
});

test('ordena eventos por dia e horário, deixando os sem horário no fim do dia',()=>{
 const items=[{id:'sem',eventDate:'2026-11-26',title:'Sem horário'},{id:'tarde',eventDate:'2026-11-26',time:'15:00',title:'Tarde'},{id:'antes',eventDate:'2026-11-25',time:'23:00',title:'Dia anterior'},{id:'manha',eventDate:'2026-11-26',time:'08:30',title:'Manhã'}];
 assert.deepEqual(monthEvents(items,2026,10).map(p=>p.id),['antes','manha','tarde','sem']);
});

test('feriados nacionais cobrem páscoa móvel e não inventam datas antigas',async()=>{
 const {nationalHolidays}=await import('../src/holidays.js');
 assert.ok(nationalHolidays(2026).some(x=>x.eventDate==='2026-04-03'&&x.title==='Paixão de Cristo'));
 assert.ok(nationalHolidays(2027).some(x=>x.eventDate==='2027-03-26'&&x.title==='Paixão de Cristo'));
 assert.equal(nationalHolidays(2025).length,0);
});

test('tipos de itens no mesmo dia são diferenciados e não duplicados',async()=>{
 const {eventKindsByDate}=await import('../src/calendar.js');
 const result=eventKindsByDate([{eventDate:'2026-11-25',personal:true,calendarOnly:true},{eventDate:'2026-11-25',calendarOnly:true},{eventDate:'2026-11-25'},{eventDate:'2026-11-25'}]);
 assert.deepEqual(result.get('2026-11-25'),['personal','event','post']);
});


test('calendário identifica criação própria por id, sem presumir autor de registros antigos',async()=>{
 const {eventKindsByDate}=await import('../src/calendar.js');
 const grouped=eventKindsByDate([{eventDate:'2026-11-26',calendarOnly:true,createdBy:'u1'},{eventDate:'2026-11-27',calendarOnly:true},{eventDate:'2026-11-28',ownerId:'u2',calendarOnly:true}], 'u1');
 assert.deepEqual(grouped.get('2026-11-26'),['event','own']);assert.deepEqual(grouped.get('2026-11-27'),['event']);assert.deepEqual(grouped.get('2026-11-28'),['event']);
});

test('tarefas recentes aparecem primeiro quando data e horário coincidem',()=>{
 const items=[{id:'velha',task:true,eventDate:'2026-11-27',title:'Abertura'},{id:'nova',task:true,eventDate:'2026-11-27',title:'Teste',createdAt:'2026-11-27T11:00:00Z'}];
 assert.deepEqual(monthEvents(items,2026,10).map(x=>x.id),['nova','velha']);
});
