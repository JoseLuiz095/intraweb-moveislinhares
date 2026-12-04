import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire,Module} from 'node:module';
import {resolve} from 'node:path';
const require=createRequire(import.meta.url),React=require('react');
const {renderToStaticMarkup}=require('react-dom/server');
const {buildSync}=require('esbuild');
const compiled=buildSync({entryPoints:[resolve('src/task-panel.jsx')],bundle:true,platform:'node',format:'cjs',write:false,external:['react'],loader:{'.css':'empty'}}).outputFiles[0].text;
const mod=new Module(resolve('task-panel-test.cjs'));mod.filename=resolve('task-panel-test.cjs');mod.paths=Module._nodeModulePaths(process.cwd());mod._compile(compiled,mod.filename);
const TaskPanel=mod.exports.default;
const render=props=>renderToStaticMarkup(React.createElement(TaskPanel,{lists:[],onCreate(){},...props}));
test('painel do início minimizado preserva comando acessível para expandir',()=>{const html=render({collapsible:true,open:false,id:'home-task-panel'});assert.match(html,/id="home-task-panel"/);assert.match(html,/aria-expanded="false"/);assert.match(html,/task-floating-toggle/);assert.match(html,/id="home-task-panel-content" hidden=""/)});
test('painel do mural permanece aberto sem controle de minimização',()=>{const html=render({});assert.match(html,/id="task-panel"/);assert.doesNotMatch(html,/aria-expanded=/);assert.match(html,/Tarefas e alertas/)});

test('painel expandido apresenta botão compacto com descrição acessível',()=>{const html=render({collapsible:true,open:true,id:'task-panel'});assert.match(html,/aria-label="Minimizar tarefas"/);assert.match(html,/title="Minimizar tarefas"/);assert.doesNotMatch(html,/>Minimizar tarefas</)});
test('configuração permite testar o alerta quando há pendência',()=>{const today=new Date(),date=[today.getFullYear(),String(today.getMonth()+1).padStart(2,'0'),String(today.getDate()).padStart(2,'0')].join('-');const html=render({collapsible:true,open:true,onAlertSettings(){},onTestAlert(){},lists:[{id:'a',title:'Verificar',date,items:[{id:'x',title:'Ação',canComplete:true,done:false}]}]});assert.match(html,/Testar alerta agora/);assert.doesNotMatch(html,/disabled=""[^>]*>Testar alerta agora/)});
