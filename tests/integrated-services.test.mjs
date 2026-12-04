import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire,Module} from 'node:module';
import {resolve} from 'node:path';
const require=createRequire(import.meta.url),React=require('react'),{renderToStaticMarkup}=require('react-dom/server'),{buildSync}=require('esbuild');
const built=buildSync({entryPoints:[resolve('src/integrated-services.jsx')],bundle:true,platform:'node',format:'cjs',write:false,external:['react'],loader:{'.css':'empty'}});
const mod=new Module(resolve('services-tests.cjs'));mod.filename=resolve('services-tests.cjs');mod.paths=Module._nodeModulePaths(process.cwd());mod._compile(built.outputFiles[0].text,mod.filename);
test('serviços nativos ficam disponíveis sem catálogo e ignoram URLs de domínios falsos',()=>{
 const list=[{id:'1',type:'Web',address:'https://correio.moveislinhares.com.br/'},{id:'2',type:'Web',address:'https://mlchat.moveislinhares.com.br.evil.example'},{id:'3',type:'Web',address:'http://mlchat.moveislinhares.com.br'}];
 const result=mod.exports.availableServices(list);assert.equal(result[0].access.id,'1');assert.equal(result[1].access.builtIn,true);assert.equal(result[1].access.address,'https://mlchat.moveislinhares.com.br');
 const html=renderToStaticMarkup(React.createElement(mod.exports.default,{access:[],onOpen:()=>{}}));assert.doesNotMatch(html,/Não disponibilizado para seu usuário/);assert.doesNotMatch(html,/evil.example/);assert.match(html,/Abrir no Conecta/);
});
