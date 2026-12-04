import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire,Module} from 'node:module';
import {resolve} from 'node:path';
const require=createRequire(import.meta.url),React=require('react'),{act,create}=require('react-test-renderer'),{buildSync}=require('esbuild');
const built=buildSync({entryPoints:[resolve('src/access-organizer.jsx')],bundle:true,platform:'node',format:'cjs',write:false,external:['react','lucide-react'],loader:{'.css':'empty'}});
const mod=new Module(resolve('organization-tests.cjs'));mod.filename=resolve('organization-tests.cjs');mod.paths=Module._nodeModulePaths(process.cwd());mod._compile(built.outputFiles[0].text,mod.filename);
const access=[{id:'one',name:'Meu sistema',type:'Web'},{id:'two',name:'Segundo sistema',type:'Web'}];
const organization={version:2,folders:[{id:'p-1',name:'Rotina',scope:'personal'}],items:{one:{folderId:null,revision:'r1',order:0},two:{folderId:null,revision:'r2',order:1}}};
function setup(onChange){global.document={addEventListener(){},removeEventListener(){},elementFromPoint(){return {closest(selector){return selector==='[data-folder-drop]'?{dataset:{folderDrop:'p-1'}}:null}}}};let renderer;act(()=>renderer=create(React.createElement(mod.exports.default,{access,activity:{},organization,onChange,renderItem:a=>React.createElement('a',{href:'/example'},a.name)})));return renderer}
function dispose(renderer){act(()=>renderer.unmount());delete global.document}
test('organização oferece seletor acessível e deriva revisão e versão do estado atual',async()=>{
 const calls=[];const r=setup(async value=>calls.push(value));try{
  act(()=>r.root.findAllByType('button').find(x=>x.children.includes('Organizar')).props.onClick());
  await act(async()=>{r.root.findByProps({id:'move-one'}).props.onChange({target:{value:'p-1'}})});
  assert.deepEqual(calls[0],{action:'move',id:'one',folderId:'p-1',revision:'r1',version:2});
  await act(async()=>r.root.findByProps({'aria-label':'Ocultar Meu sistema'}).props.onClick());assert.equal(calls[1].action,'hide');
 }finally{dispose(r)}
});
test('segurar por 3 segundos habilita ajuste e arrastar por pointer move para a pasta',async()=>{
 const calls=[];const r=setup(async value=>calls.push(value));const original=global.setTimeout;let hold;try{
  global.setTimeout=(fn,ms,...args)=>ms===3000?(hold=fn,123):original(fn,ms,...args);
  let card=r.root.findByProps({'data-access-drop':'one'});act(()=>card.props.onPointerDown({button:0,pointerId:1,clientX:10,clientY:10,target:{closest:()=>null},currentTarget:{setPointerCapture(){}}}));assert.equal(typeof hold,'function');act(()=>hold());
  card=r.root.findByProps({'data-access-drop':'one'});act(()=>card.props.onPointerMove({clientX:50,clientY:60,currentTarget:{setPointerCapture(){}}}));
  await act(async()=>card.props.onPointerUp({clientX:50,clientY:60}));assert.equal(calls[0].folderId,'p-1');assert.equal(calls[0].action,'move');
 }finally{global.setTimeout=original;dispose(r)}
});
