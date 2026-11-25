import test from 'node:test';
import assert from 'node:assert/strict';
import {readViewed,storeViewed} from '../src/story-viewed.js';
function memory(){const values=new Map();return {getItem:k=>values.get(k),setItem:(k,v)=>values.set(k,v)}}
test('histórico de stories é independente para cada usuário',()=>{const s=memory();storeViewed(s,'a',['s1']);storeViewed(s,'b',['s2']);assert.deepEqual(readViewed(s,'a'),['s1']);assert.deepEqual(readViewed(s,'b'),['s2'])});
test('armazenamento indisponível ou dados inválidos não bloqueiam a interface',()=>{const bad={getItem(){throw Error()},setItem(){throw Error()}};assert.deepEqual(readViewed(bad,'a'),[]);assert.equal(storeViewed(bad,'a',['1']),false);assert.deepEqual(readViewed({getItem:()=>'{inválido'},'a'),[])});
test('histórico fica limitado aos 500 registros mais recentes',()=>{const s=memory();storeViewed(s,'a',Array.from({length:600},(_,i)=>String(i)));const got=readViewed(s,'a');assert.equal(got.length,500);assert.equal(got[0],'100')});
