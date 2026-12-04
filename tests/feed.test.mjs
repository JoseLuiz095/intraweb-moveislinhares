import test from 'node:test';
import assert from 'node:assert/strict';
import {filterPosts} from '../src/feed.js';
const posts=[{id:'antigo',title:'Aviso',body:'loja',publishedAt:'2026-11-01T12:00:00'},{id:'novo',title:'Estoque',body:'Produto',publishedAt:'2026-11-24T12:00:00'},{id:'sem-data',title:'Sem data'}];
test('por padrão mostra todos e busca palavras no título e texto',()=>{assert.equal(filterPosts(posts,{}).length,3);assert.deepEqual(filterPosts(posts,{query:'PRODUTO'}).map(x=>x.id),['novo'])});
test('período 7 dias e datas personalizadas incluem limites corretamente',()=>{const today=new Date(2026,10,24,12);assert.deepEqual(filterPosts(posts,{period:'7',today}).map(x=>x.id),['novo']);assert.deepEqual(filterPosts(posts,{period:'custom',start:'2026-11-01',end:'2026-11-01'}).map(x=>x.id),['antigo'])});

test('período comum aplica as mesmas 24 horas móveis aos posts',async()=>{
 const {filterPostsByWindow}=await import('../src/feed.js');
 const now=Date.parse('2026-11-25T12:00:00Z');
 const list=[{id:'limite',publishedAt:'2026-11-24T12:00:00Z'},{id:'antigo',createdAt:'2026-11-24T11:59:59Z'},{id:'futuro',publishedAt:'2026-11-25T12:01:00Z'},{id:'erro'}];
 assert.deepEqual(filterPostsByWindow(list,{now}).map(p=>p.id),['limite']);
 assert.deepEqual(filterPostsByWindow(list,{period:'48h',now}).map(p=>p.id),['limite','antigo']);
 assert.deepEqual(filterPostsByWindow(list,{period:'all',now}).map(p=>p.id),['limite','antigo','futuro','erro']);
});

test('períodos dos posts incluem limites de 15, 30, 60 e 90 dias',async()=>{
 const {filterPostsByWindow}=await import('../src/feed.js');
 const now=Date.parse('2026-11-27T12:00:00Z'),day=86400000;
 for(const n of [15,30,60,90]){
  const posts=[{id:'limite',publishedAt:new Date(now-n*day).toISOString()},{id:'fora',publishedAt:new Date(now-n*day-1).toISOString()}];
  assert.deepEqual(filterPostsByWindow(posts,{now,period:`${n}d`}).map(x=>x.id),['limite']);
 }
});
