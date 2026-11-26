import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire,Module} from 'node:module';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const require=createRequire(import.meta.url);
const React=require('react');
const {renderToStaticMarkup}=require('react-dom/server');
const esbuild=require('esbuild');
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const entry=path.join(root,'src/task-editor.jsx');
const result=esbuild.buildSync({entryPoints:[entry],bundle:true,platform:'node',format:'cjs',external:['react'],loader:{'.css':'empty'},write:false});
const filename=path.join(root,'src/task-editor-ssr-test.cjs');
const loaded=new Module(filename);loaded.filename=filename;loaded.paths=Module._nodeModulePaths(path.dirname(filename));loaded._compile(result.outputFiles[0].text,filename);
const TaskEditor=loaded.exports.default;
const props={groups:[{id:'g1',name:'Loja A',active:true}],users:[{id:'u1',name:'Ana',active:true,groups:['Loja A']}],onSave:async()=>{},onClose:()=>{}};
const legacy={id:'legacy',title:'Legado',eventDate:'2026-11-26',group:'',users:['u1'],items:[{id:'i1',title:'Item',users:[]}]};
const cases=[
 [true,null,'Usuários específicos'],
 [false,null,'Todo o grupo'],
 [true,legacy,'Usuários específicos'],
 [false,legacy,'Usuários específicos'],
 [true,{...legacy,group:'Loja A'},'Todo o grupo'],
];
for(const [isAdmin,item,expected] of cases){
 const label=`${isAdmin?'administrador':'gestor'}: ${item?`legado ${item.group||'sem grupo'}`:'nova lista'} inicia em ${expected}`;
 test(label,()=>{
  const html=renderToStaticMarkup(React.createElement(TaskEditor,{...props,isAdmin,item}));
  assert.match(html,new RegExp('<input[^>]*type="radio"[^>]*checked=""[^>]*>\\s*'+expected));
 });
}
