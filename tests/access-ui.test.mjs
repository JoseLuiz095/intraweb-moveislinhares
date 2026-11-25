import test from 'node:test';
import assert from 'node:assert/strict';
import {popularAccess} from '../src/access-ui.js';
test('acessos favoritos não são listados em mais acessados',()=>{
 const access=[{id:'a'},{id:'b'},{id:'c'},{id:'d'}];
 const activity={a:{opens:20,favorite:true},b:{opens:4},c:{opens:9},d:{opens:0}};
 assert.deepEqual(popularAccess(access,activity).map(x=>x.id),['c','b']);
 activity.a.favorite=false;
 assert.deepEqual(popularAccess(access,activity,2).map(x=>x.id),['a','c']);
});

test('filtro vazio remove repetidos; selecionar Todos os inclui novamente',async()=>{
 const {organizeAccess}=await import('../src/access-ui.js');
 const access=[{id:'a',name:'Auditor'},{id:'b',name:'ERP'},{id:'c',name:'RH'}],activity={a:{opens:8},b:{opens:2},c:{favorite:true,opens:10}};
 const original=organizeAccess(access,activity,{});
 assert.deepEqual(original.popular.map(x=>x.id),['a','b']);assert.deepEqual(original.remaining.map(x=>x.id),['c']);
 const explicit=organizeAccess(access,activity,{filter:'Todos'});
 assert.deepEqual(explicit.popular.map(x=>x.id),['a','b']);assert.deepEqual(explicit.remaining.map(x=>x.id),['a','b','c']);
 const search=organizeAccess(access,activity,{query:'auditor'});assert.deepEqual(search.popular,[]);assert.deepEqual(search.remaining.map(x=>x.id),['a']);
 const fav=organizeAccess(access,activity,{filter:'Favoritos'});assert.deepEqual(fav.popular,[]);assert.deepEqual(fav.remaining.map(x=>x.id),['c']);
});
