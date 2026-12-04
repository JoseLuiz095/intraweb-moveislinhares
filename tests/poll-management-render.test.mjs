import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire,Module} from 'node:module';
import {resolve} from 'node:path';
const require=createRequire(import.meta.url),React=require('react');
const {renderToStaticMarkup}=require('react-dom/server'),{buildSync}=require('esbuild');
const compiled=buildSync({entryPoints:[resolve('src/polls.jsx')],bundle:true,platform:'node',format:'cjs',write:false,external:['react'],loader:{'.css':'empty'}}).outputFiles[0].text;
const mod=new Module(resolve('poll-test.cjs'));mod.filename=resolve('poll-test.cjs');mod.paths=Module._nodeModulePaths(process.cwd());mod._compile(compiled,mod.filename);
test('administração mostra pergunta e detalhes dos votos agregados',()=>{const poll={id:'1',question:'Qual?',group:'Loja',total:2,options:[{id:'0',text:'Sim'},{id:'1',text:'Não'}],counts:{0:2,1:0}};const html=renderToStaticMarkup(React.createElement(mod.exports.PollManagement,{polls:[poll],onCreate(){}}));assert.match(html,/Qual\?/);assert.match(html,/Loja/);assert.match(html,/100%/);assert.match(html,/resultados agregados/i)});
