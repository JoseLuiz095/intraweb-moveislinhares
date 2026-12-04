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


test('ranking acompanha aberturas repetidas e desempata pela mais recente',()=>{
 const access=[{id:'old',name:'Antigo'},{id:'new',name:'Novo'}];
 const activity={old:{opens:6,lastOpened:'2026-11-26T09:00:00Z'},new:{opens:1,lastOpened:'2026-11-26T10:00:00Z'}};
 assert.equal(popularAccess(access,activity)[0].id,'old');
 activity.new.opens=7;assert.equal(popularAccess(access,activity)[0].id,'new');
 activity.old.opens=7;assert.equal(popularAccess(access,activity)[0].id,'new');
});
test('controle começa em cinco, cresce até dez e recomeça em três',async()=>{
 const {nextPopularLimit}=await import('../src/access-ui.js');let n=5;const values=[n];for(let i=0;i<9;i++){n=nextPopularLimit(n);values.push(n)}
 assert.deepEqual(values,[5,6,7,8,9,10,3,4,5,6]);
});
test('limite selecionado altera a separação e Todos continua incluindo repetidos',async()=>{
 const {organizeAccess}=await import('../src/access-ui.js');const access=Array.from({length:12},(_,i)=>({id:String(i),name:'Sistema '+i}));const activity=Object.fromEntries(access.map((a,i)=>[a.id,{opens:20-i}]));
 assert.equal(popularAccess(access,activity).length,5);
 const initial=organizeAccess(access,activity,{popularLimit:5});assert.equal(initial.popular.length,5);assert.equal(initial.remaining.length,7);
 const more=organizeAccess(access,activity,{popularLimit:10});assert.equal(more.popular.length,10);assert.equal(more.remaining.length,2);
 const all=organizeAccess(access,activity,{popularLimit:10,filter:'Todos'});assert.equal(all.remaining.length,12);
});

test('ao filtrar por tipo ou pesquisar, inclui acessos que eram populares',async()=>{
 const {organizeAccess}=await import('../src/access-ui.js');
 const access=[{id:'a',name:'ERP',type:'Web'},{id:'b',name:'RH',type:'Web'},{id:'c',name:'Terminal',type:'Programa instalado'}];
 const activity={a:{opens:10},b:{opens:1},c:{opens:3}};
 const filtered=organizeAccess(access,activity,{filter:'Web'});
 assert.equal(filtered.showPopular,false);
 assert.deepEqual(filtered.remaining.map(x=>x.id),['a','b']);
 const search=organizeAccess(access,activity,{query:'ERP'});
 assert.deepEqual(search.remaining.map(x=>x.id),['a']);
});

test('favoritos aparecem separados dos demais e os filtros não os duplicam',async()=>{
 const {accessSections}=await import('../src/access-ui.js');
 const access=[{id:'a',name:'ERP',type:'Web'},{id:'b',name:'Auditor',type:'Programa instalado'},{id:'c',name:'Sistema',type:'Web'}];
 const activity={a:{favorite:true,opens:0},b:{opens:20},c:{opens:1}};
 let result=accessSections(access,activity);
 assert.deepEqual(result.favorites.map(x=>x.id),['a']);
 assert.deepEqual(result.remaining.map(x=>x.id),['b','c']);
 result=accessSections(access,activity,{filter:'Web',query:'sistema'});
 assert.deepEqual(result.favorites.map(x=>x.id),['a']);
 assert.deepEqual(result.remaining.map(x=>x.id),['c']);
 activity.a.favorite=false;
 result=accessSections(access,activity);
 assert.equal(result.favorites.length,0);
 assert.deepEqual(result.remaining.map(x=>x.id),['a','b','c']);
});
