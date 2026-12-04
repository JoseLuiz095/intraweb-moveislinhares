import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire,Module} from 'node:module';
import {resolve} from 'node:path';
const require=createRequire(import.meta.url),React=require('react'),{act,create}=require('react-test-renderer'),{buildSync}=require('esbuild');
const built=buildSync({entryPoints:[resolve('src/service-workspace.jsx')],bundle:true,platform:'node',format:'cjs',write:false,external:['react','lucide-react'],loader:{'.css':'empty'}});
const mod=new Module(resolve('service-workspace-tests.cjs'));mod.filename=resolve('service-workspace-tests.cjs');mod.paths=Module._nodeModulePaths(process.cwd());mod._compile(built.outputFiles[0].text,mod.filename);
const origin='https://mlchat.moveislinhares.com.br';
async function setup(metadata,handler,protocol='https:',service='chat',access=[{id:'chat',type:'Web',address:origin}]){
 const listeners=new Map(),calls=[],messages=[],contentWindow={postMessage:(...args)=>messages.push(args)};
 global.window={location:{protocol,hostname:'conecta.example'},addEventListener:(name,fn)=>listeners.set(name,fn),removeEventListener:(name)=>listeners.delete(name)};
 const api=async(path,body)=>{calls.push([path,body]);return path==='/api/services'?{services:{[service]:metadata}}:handler(path,body)};
 let r;await act(async()=>{r=create(React.createElement(mod.exports.default,{service,access,api,onOpen(){}}),{createNodeMock:element=>element.type==='iframe'?{contentWindow}:null})});
 return {r,calls,messages,listeners,contentWindow,dispose(){act(()=>r.unmount());delete global.window}};
}
test('sessão lembrada envia token somente ao iframe esperado e origem exata; esquecer remove visualização',async()=>{
 const state=await setup({allowed:true,autoLoginEnabled:true,remembered:true},async path=>path.endsWith('launch')?{launch:{mode:'rocket-token',url:origin+'/?layout=embedded',token:'private-test-token'}}:{ok:true});
 try{
  assert.ok(state.calls.some(([path])=>path==='/api/services/launch'));
  const event=state.listeners.get('message');event({origin:'https://evil.example',source:state.contentWindow,data:{eventName:'startup'}});event({origin,source:{},data:{eventName:'startup'}});assert.equal(state.messages.length,0);
  event({origin,source:state.contentWindow,data:{eventName:'startup'}});assert.deepEqual(state.messages,[[{externalCommand:'login-with-token',token:'private-test-token'},origin]]);
  await act(async()=>state.r.root.findAllByType('button').find(x=>x.children.includes('Esquecer vínculo salvo')).props.onClick());assert.equal(state.r.root.findAllByType('iframe').length,0);assert.ok(state.calls.some(([path])=>path==='/api/services/forget'));
 }finally{state.dispose()}
});
test('sem habilitação externa abre área manual e não tenta enviar credenciais',async()=>{
 const state=await setup({allowed:true,autoLoginEnabled:false,remembered:false},()=>{throw Error('autenticação inesperada')});
 try{assert.equal(state.r.root.findByType('iframe').props.src,origin);assert.equal(state.calls.length,1);assert.equal(state.r.root.findAllByType('input').length,0)}finally{state.dispose()}
});

test('endereço HTTP da rede não exibe vinculação nem solicita token lembrado',async()=>{
 const state=await setup({allowed:true,autoLoginEnabled:true,remembered:true},()=>{throw Error('não deve autenticar pelo HTTP')},'http:');
 try{assert.equal(state.calls.length,1);assert.equal(state.r.root.findAllByType('input').length,0);assert.equal(state.r.root.findByType('iframe').props.src,origin);assert.equal(state.r.root.findAllByType('button').some(x=>x.children.includes('Vincular minha conta')),false)}finally{state.dispose()}
});

test('Zimbra abre sem catálogo ou conta vinculada e não tenta pré-autenticação',async()=>{
 const state=await setup({allowed:true,autoLoginEnabled:true,remembered:true,account:'legacy@example.com'},()=>{throw Error('não deve pré-autenticar Zimbra')},'https:','email',[]);
 try{assert.equal(state.r.root.findByType('iframe').props.src,'https://correio.moveislinhares.com.br');assert.equal(state.calls.length,1);assert.equal(state.r.root.findAllByType('input').length,0);assert.equal(state.r.root.findAllByType('button').some(x=>x.children.includes('Vincular minha conta')),false)}finally{state.dispose()}
});
test('tela enxuta mantém somente o iframe e opções ocasionais, sem barras de recarregar ou fechar',async()=>{
 const state=await setup({allowed:true,autoLoginEnabled:false,remembered:false},()=>{},'https:','email',[]);
 try{assert.equal(state.r.root.findAllByProps({className:'service-workspace-heading'}).length,0);assert.equal(state.r.root.findAllByProps({className:'service-workspace-toolbar'}).length,0);assert.equal(state.r.root.findAllByProps({className:'service-embedded-heading'}).length,0);assert.equal(state.r.root.findByType('iframe').props.className,'service-application-frame');assert.equal(state.r.root.findByType('details').props.open,undefined)}finally{state.dispose()}
});

test('opções do serviço e card de sugestão se fecham mutuamente', async () => {
 const metadata = {allowed: true, autoLoginEnabled: false};
 const details = {open: false};
 const listeners = new Map();
 global.window = {
  location: {protocol: 'https:'},
  addEventListener: (name, handler) => listeners.set(name, handler),
  removeEventListener: name => listeners.delete(name),
 };
 let requestedClose = 0;
 const props = {
  service: 'chat', access: [], onOpen(){},
  api: async () => ({services: {chat: metadata}}),
  onOpenOptions: () => requestedClose++,
 };
 let renderer;
 try {
  await act(async () => {
   renderer = create(React.createElement(mod.exports.default, props), {
    createNodeMock: element => element.type === 'details' ? details : null,
   });
  });
  act(() => renderer.root.findByType('summary').props.onClick());
  assert.equal(requestedClose, 1);
  details.open = true;
  act(() => renderer.root.findByType('summary').props.onClick());
  assert.equal(requestedClose, 1);
  act(() => renderer.update(React.createElement(mod.exports.default, {...props, suggestionOpen: true})));
  assert.equal(details.open, false);
 } finally {
  if (renderer) act(() => renderer.unmount());
  delete global.window;
 }
});
