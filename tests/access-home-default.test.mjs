import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire,Module} from 'node:module';
import {resolve} from 'node:path';
const require=createRequire(import.meta.url),React=require('react'),{renderToStaticMarkup}=require('react-dom/server'),{buildSync}=require('esbuild');
const built=buildSync({entryPoints:[resolve('src/access-home.jsx')],bundle:true,platform:'node',format:'cjs',write:false,external:['react'],loader:{'.css':'empty'}});
const mod=new Module(resolve('access-home-tests.cjs'));mod.filename=resolve('access-home-tests.cjs');mod.paths=Module._nodeModulePaths(process.cwd());mod._compile(built.outputFiles[0].text,mod.filename);
test('demais acessos iniciam abertos e oferecem controle para minimizar',()=>{
 const access=[{id:'1',name:'Sistema teste',type:'Web'}];
 const html=renderToStaticMarkup(React.createElement(mod.exports.AccessHome,{access,activity:{},renderItem:a=>React.createElement('b',{key:a.id},a.name)}));
 assert.match(html,/aria-expanded="true" aria-controls="remaining-accesses"/);
 assert.match(html,/aria-label="Minimizar demais acessos"/);
 assert.match(html,/<div id="remaining-accesses"><div/);
 assert.match(html,/Sistema teste/);
});
