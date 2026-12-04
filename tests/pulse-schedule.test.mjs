import test from 'node:test';
import assert from 'node:assert/strict';
import {startPulseSchedule} from '../src/pulse-schedule.js';
function fakeClock(){let now=0,id=0;const timers=new Map();return {set(fn,ms){const n=++id;timers.set(n,{at:now+ms,fn});return n},clear(n){timers.delete(n)},advance(ms){const end=now+ms;while(true){const next=[...timers].sort((a,b)=>a[1].at-b[1].at)[0];if(!next||next[1].at>end)break;now=next[1].at;timers.delete(next[0]);next[1].fn()}now=end},count(){return timers.size},now(){return now},jump(ms){now+=ms}}}
test('alerta aparece 5 segundos, aguarda 5 minutos e repete até ser cancelado',()=>{
 const clock=fakeClock(),events=[],stop=startPulseSchedule({onChange:v=>events.push(v),visibleMs:5000,pauseMs:300000,setTimer:clock.set,clearTimer:clock.clear});
 assert.deepEqual(events,[true]);clock.advance(4999);assert.deepEqual(events,[true]);clock.advance(1);assert.deepEqual(events,[true,false]);clock.advance(299999);assert.deepEqual(events,[true,false]);clock.advance(1);assert.deepEqual(events,[true,false,true]);clock.advance(5000);assert.deepEqual(events,[true,false,true,false]);clock.advance(300000);assert.deepEqual(events,[true,false,true,false,true]);stop();assert.equal(clock.count(),0);clock.advance(600000);assert.deepEqual(events,[true,false,true,false,true]);
});

test('adianta a exibição para o retorno à aba se o aviso venceu enquanto estava oculta',()=>{
 const clock=fakeClock(),events=[];let visible=true;const stop=startPulseSchedule({onChange:v=>events.push(v),visibleMs:5000,pauseMs:300000,setTimer:clock.set,clearTimer:clock.clear,now:clock.now,isVisible:()=>visible});
 clock.advance(5000);visible=false;stop.visibilityChanged();clock.advance(300000);assert.deepEqual(events,[true,false]);assert.equal(clock.count(),0);
 visible=true;stop.visibilityChanged();assert.deepEqual(events,[true,false,true]);clock.advance(5000);assert.deepEqual(events,[true,false,true,false]);stop();
});
test('não perde alerta quando o navegador suspende temporizadores da aba',()=>{
 const clock=fakeClock(),events=[];let visible=true;const stop=startPulseSchedule({onChange:v=>events.push(v),visibleMs:5000,pauseMs:300000,setTimer:clock.set,clearTimer:clock.clear,now:clock.now,isVisible:()=>visible});
 clock.advance(5000);visible=false;stop.visibilityChanged();clock.jump(310000);visible=true;stop.visibilityChanged();assert.deepEqual(events,[true,false,true]);assert.equal(clock.count(),1);stop();
});
test('alerta interrompido pela troca de aba volta a aparecer ao retornar',()=>{
 const clock=fakeClock(),events=[];let visible=true;const stop=startPulseSchedule({onChange:v=>events.push(v),visibleMs:5000,pauseMs:300000,setTimer:clock.set,clearTimer:clock.clear,now:clock.now,isVisible:()=>visible});
 clock.advance(1000);visible=false;stop.visibilityChanged();assert.deepEqual(events,[true,false]);visible=true;stop.visibilityChanged();assert.deepEqual(events,[true,false,true]);clock.advance(5000);assert.deepEqual(events,[true,false,true,false]);stop();
});
