import test from 'node:test';
import assert from 'node:assert/strict';
import {occursOn} from '../src/task-recurrence.js';
const task=(eventDate,unit,interval=1)=>({eventDate,recurrence:{unit,interval}});
test('sem recorrência ocorre somente na data inicial',()=>{
 const one=task('2026-11-26','none');
 assert.equal(occursOn(one,'2026-11-25'),false);assert.equal(occursOn(one,'2026-11-26'),true);assert.equal(occursOn(one,'2026-11-27'),false);
 assert.equal(occursOn({eventDate:'2026-11-26'},'2026-11-26'),true);
});
test('dias e semanas respeitam intervalo e virada de ano',()=>{
 const daily=task('2026-12-30','days',2),weekly=task('2026-12-30','weeks',2);
 assert.equal(occursOn(daily,'2027-01-01'),true);assert.equal(occursOn(daily,'2027-01-02'),false);
 assert.equal(occursOn(weekly,'2027-01-13'),true);assert.equal(occursOn(weekly,'2027-01-06'),false);
});
test('recorrência mensal ignora meses sem o dia em vez de transbordar',()=>{
 const monthly=task('2026-01-31','months');
 assert.equal(occursOn(monthly,'2026-02-28'),false);assert.equal(occursOn(monthly,'2026-03-03'),false);assert.equal(occursOn(monthly,'2026-03-31'),true);
 const quarterly=task('2026-01-15','months',3);
 assert.equal(occursOn(quarterly,'2026-04-15'),true);assert.equal(occursOn(quarterly,'2026-03-15'),false);assert.equal(occursOn(quarterly,'2027-01-15'),true);
});
test('recorrência anual em 29 de fevereiro só aparece nos anos bissextos',()=>{
 const yearly=task('2024-02-29','years');
 assert.equal(occursOn(yearly,'2025-02-28'),false);assert.equal(occursOn(yearly,'2028-02-29'),true);assert.equal(occursOn(yearly,'2100-02-29'),false);assert.equal(occursOn(yearly,'2400-02-29'),true);
});
test('datas inválidas, unidades ou intervalos inválidos são rejeitados',()=>{
 const invalid=['2026-02-29','2026-04-31','2026-13-01','2026-00-01','2026-1-01','0000-01-01','texto'];
 for(const date of invalid){assert.equal(occursOn(task('2026-01-01','days'),date),false);assert.equal(occursOn(task(date,'days'),'2026-11-26'),false)}
 for(const interval of [0,-1,1.5,366,'2',null])assert.equal(occursOn(task('2026-01-01','days',interval),'2026-01-01'),false);
 assert.equal(occursOn(task('2026-01-01','unknown'),'2026-01-01'),false);assert.equal(occursOn(null,'2026-01-01'),false);
});
test('dias civis não variam com horário de verão e anos menores que 100 são válidos',()=>{
 const daily=task('2026-03-07','days');
 assert.equal(occursOn(daily,'2026-03-08'),true);assert.equal(occursOn(daily,'2026-03-09'),true);
 assert.equal(occursOn(task('0004-02-28','days'),'0004-02-29'),true);assert.equal(occursOn(task('0099-12-31','days'),'0100-01-01'),true);
});
