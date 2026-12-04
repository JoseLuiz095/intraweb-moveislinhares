import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire,Module} from 'node:module';
import {resolve} from 'node:path';
const require=createRequire(import.meta.url),React=require('react'),{act,create}=require('react-test-renderer'),{buildSync}=require('esbuild');
const built=buildSync({entryPoints:[resolve('src/email-settings.jsx')],bundle:true,platform:'node',format:'cjs',write:false,external:['react','motion/react','lucide-react'],loader:{'.css':'empty','.png':'dataurl'}});
const mod=new Module(resolve('smtp-settings-tests.cjs'));mod.filename=resolve('smtp-settings-tests.cjs');mod.paths=Module._nodeModulePaths(process.cwd());mod._compile(built.outputFiles[0].text,mod.filename);
const saved={id:'smtp',host:'smtp.example.com',port:587,security:'starttls',sender:'sender@example.com',senderName:'Conecta',username:'sender',active:true,passwordConfigured:true};
const event={preventDefault(){}};
const testButton=r=>r.root.findAllByType('button').find(x=>x.props['aria-describedby']==='smtp-test-help');
async function setup(handler){let r;await act(async()=>r=create(React.createElement(mod.exports.default,{api:handler})));return r}
test('editar bloqueia teste; salvar preserva senha com campo vazio e libera cadastro salvo',async()=>{
 const calls=[];const r=await setup(async(path,body)=>{calls.push([path,body]);return {settings:body?{...saved,...body.settings,passwordConfigured:true}:saved,keyReady:true}});
 try{
  assert.equal(testButton(r).props.disabled,false);
  const host=r.root.findAllByType('label').find(x=>x.findAllByType('span').some(s=>s.children.join('')==='Servidor SMTP *')).findByType('input');
  act(()=>host.props.onChange({target:{value:'new.example.com'}}));assert.equal(testButton(r).props.disabled,true);
  await act(async()=>r.root.findAllByType('form')[0].props.onSubmit(event));assert.equal(calls.at(-1)[1].settings.password,'');assert.equal(calls.at(-1)[1].settings.host,'new.example.com');assert.equal(testButton(r).props.disabled,false);
 }finally{act(()=>r.unmount())}
});
test('erro de salvamento permanece junto ao formulário e não habilita teste',async()=>{
 const r=await setup(async(_path,body)=>{if(body)throw Error('Proteção indisponível');return {settings:{},keyReady:false}});
 try{assert.equal(testButton(r).props.disabled,true);await act(async()=>r.root.findAllByType('form')[0].props.onSubmit(event));assert.equal(testButton(r).props.disabled,true);assert.ok(r.root.findAllByProps({role:'alert'}).some(x=>x.children.join('').includes('Não foi possível salvar: Proteção indisponível')))}finally{act(()=>r.unmount())}
});
