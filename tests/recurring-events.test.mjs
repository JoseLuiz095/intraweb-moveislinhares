import test from 'node:test';
import assert from 'node:assert/strict';
import {projectRecurringEvents} from '../src/recurring-events.js';

const event=(id,eventDate,unit='none',interval=1,extra={})=>({id,title:`Evento ${id}`,eventDate,recurrence:{unit,interval},...extra});
const dates=items=>items.map(x=>x.eventDate);

test('eventos legados sem recorrência aparecem uma única vez no mês correto',()=>{
 const old={id:'old',title:'Registro antigo',eventDate:'2026-11-15'};
 const result=projectRecurringEvents([old,old],2026,10);
 assert.equal(result.length,1);assert.equal(result[0].eventDate,'2026-11-15');
 assert.equal(result[0].sourceId,'old');assert.equal(result[0].sourceEventDate,'2026-11-15');
 assert.notEqual(result[0].id,'old');assert.deepEqual(old,{id:'old',title:'Registro antigo',eventDate:'2026-11-15'});
 assert.deepEqual(projectRecurringEvents([old],2026,11),[]);
});

test('expande repetição diária e semanal sem projetar datas anteriores ao início',()=>{
 const daily=event('a','2026-11-28','days',2);
 assert.deepEqual(dates(projectRecurringEvents([daily],2026,10)),['2026-11-28','2026-11-30']);
 assert.deepEqual(dates(projectRecurringEvents([daily],2026,11)).slice(0,3),['2026-12-02','2026-12-04','2026-12-06']);
 const weekly=event('b','2026-11-26','weeks',2);
 assert.deepEqual(dates(projectRecurringEvents([weekly],2026,10)),['2026-11-26']);
 assert.deepEqual(dates(projectRecurringEvents([weekly],2026,11)),['2026-12-10','2026-12-24']);
 assert.deepEqual(projectRecurringEvents([weekly],2026,9),[]);
});

test('mês sem dia 31 não transborda e ano bissexto respeita 29 de fevereiro',()=>{
 const monthly=event('m','2026-01-31','months');
 assert.deepEqual(projectRecurringEvents([monthly],2026,1),[]);
 assert.deepEqual(dates(projectRecurringEvents([monthly],2026,2)),['2026-03-31']);
 const yearly=event('y','2024-02-29','years');
 assert.deepEqual(projectRecurringEvents([yearly],2025,1),[]);
 assert.deepEqual(dates(projectRecurringEvents([yearly],2028,1)),['2028-02-29']);
 assert.deepEqual(projectRecurringEvents([yearly],2100,1),[]);
});

test('ids de ocorrências são únicos e preservam referência para editar a série',()=>{
 const personal=event('same','2026-11-01','weeks',1,{personal:true,body:'Privado'});
 const ordinary=event('same','2026-11-01','none');
 const result=projectRecurringEvents([personal,ordinary],2026,10);
 assert.equal(result.length,6);assert.equal(new Set(result.map(x=>x.id)).size,6);
 for(const occurrence of result){assert.equal(occurrence.sourceId,'same');assert.equal(occurrence.sourceEventDate,'2026-11-01')}
 const last=result.find(x=>x.personal&&x.eventDate==='2026-11-29');
 assert.equal(last.body,'Privado');assert.equal(last.recurrence.unit,'weeks');
});

test('ignora parâmetros ou registros inválidos sem causar erro',()=>{
 const valid=event('x','2026-01-01');
 assert.deepEqual(projectRecurringEvents(null,2026,0),[]);
 assert.deepEqual(projectRecurringEvents([valid],2026,12),[]);
 assert.deepEqual(projectRecurringEvents([valid],0,0),[]);
 assert.deepEqual(projectRecurringEvents([{id:'x',eventDate:'2026-02-30'},null,{eventDate:'2026-01-01'}],2026,0),[]);
});
