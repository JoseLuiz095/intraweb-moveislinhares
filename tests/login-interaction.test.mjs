import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire,Module} from 'node:module';
import {resolve} from 'node:path';
const require=createRequire(import.meta.url),React=require('react'),{act,create}=require('react-test-renderer'),{buildSync}=require('esbuild');
const built=buildSync({entryPoints:[resolve('src/login.jsx')],bundle:true,platform:'node',format:'cjs',write:false,external:['react','motion/react','lucide-react'],loader:{'.css':'empty','.png':'dataurl'}});
const mod=new Module(resolve('login-tests.cjs'));mod.filename=resolve('login-tests.cjs');mod.paths=Module._nodeModulePaths(process.cwd());mod._compile(built.outputFiles[0].text,mod.filename);
const Login=mod.exports.default;
const event={preventDefault(){}};
function setup(done=()=>{},onRecover=()=>{}){global.document={hidden:false,addEventListener(){},removeEventListener(){}};let renderer;act(()=>{renderer=create(React.createElement(Login,{done,onRecover}))});return renderer}
function dispose(renderer){act(()=>renderer.unmount());delete global.document;delete global.fetch}
test('login mantém o contrato e impede submissões duplicadas enquanto aguarda',async()=>{
 let calls=0,resolveFetch,received;global.fetch=(_url,options)=>{calls++;assert.equal(_url,'/api/login');assert.equal(options.headers['Content-Type'],'application/json');assert.deepEqual(JSON.parse(options.body),{login:'usuario-teste',password:'senha-teste'});return new Promise(r=>resolveFetch=r)};
 const renderer=setup(value=>received=value);try{
 act(()=>{renderer.root.findByProps({id:'conecta-login'}).props.onChange({target:{value:'usuario-teste'}});renderer.root.findByProps({id:'conecta-password'}).props.onChange({target:{value:'senha-teste'}})});
 let a,b;await act(async()=>{const form=renderer.root.findByType('form');a=form.props.onSubmit(event);b=form.props.onSubmit(event)});assert.equal(calls,1);assert.equal(renderer.root.findByProps({type:'submit'}).props.disabled,true);
 await act(async()=>{resolveFetch({ok:true,json:async()=>({user:{id:'1'},csrf:'csrf-teste'})});await Promise.all([a,b])});assert.equal(received.user.id,'1');assert.equal(received.csrf,'csrf-teste');
 }finally{dispose(renderer)}
});
test('senha pode ser exibida e ocultada; recuperação preserva o comando existente',()=>{
 let recover=0;const renderer=setup(()=>{},()=>recover++);try{
 act(()=>renderer.root.findByProps({'aria-label':'Mostrar senha'}).props.onClick());assert.equal(renderer.root.findByProps({id:'conecta-password'}).props.type,'text');
 act(()=>renderer.root.findByProps({'aria-label':'Ocultar senha'}).props.onClick());assert.equal(renderer.root.findByProps({id:'conecta-password'}).props.type,'password');
 act(()=>renderer.root.findAllByType('button').find(x=>x.children.includes('Esqueci minha senha')).props.onClick());assert.equal(recover,1);
 }finally{dispose(renderer)}
});
test('erro de autenticação é anunciado e libera nova tentativa',async()=>{
 global.fetch=async()=>({ok:false,json:async()=>({error:'Usuário ou senha inválidos.'})});const renderer=setup();try{
 await act(async()=>{await renderer.root.findByType('form').props.onSubmit(event)});const alert=renderer.root.findByProps({role:'alert'});assert.ok(alert.findByType('span').children.includes('Usuário ou senha inválidos.'));assert.equal(renderer.root.findByProps({type:'submit'}).props.disabled,false);
 }finally{dispose(renderer)}
});
test('a animação pode ser pausada e retomada por um controle acessível',()=>{
 const renderer=setup();try{
  act(()=>renderer.root.findByProps({'aria-label':'Pausar animação'}).props.onClick());assert.equal(renderer.root.findByProps({'aria-label':'Retomar animação'}).props['aria-pressed'],true);assert.ok(renderer.root.findAllByProps({className:'auth-hero motion-paused'}).length);
  act(()=>renderer.root.findByProps({'aria-label':'Retomar animação'}).props.onClick());assert.equal(renderer.root.findByProps({'aria-label':'Pausar animação'}).props['aria-pressed'],false);
 }finally{dispose(renderer)}
});
