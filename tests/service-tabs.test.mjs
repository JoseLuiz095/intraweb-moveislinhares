import test from 'node:test';import assert from 'node:assert/strict';import {createRequire,Module} from 'node:module';import {resolve} from 'node:path';
const require=createRequire(import.meta.url),React=require('react'),{act,create}=require('react-test-renderer'),{buildSync}=require('esbuild');
const built=buildSync({entryPoints:[resolve('src/service-tabs.jsx')],bundle:true,platform:'node',format:'cjs',write:false,external:['react'],loader:{'.css':'empty'}}),mod=new Module(resolve('service-tabs-test.cjs'));mod.filename=resolve('service-tabs-test.cjs');mod.paths=Module._nodeModulePaths(process.cwd());mod._compile(built.outputFiles[0].text,mod.filename);
const services=[{id:'email',label:'E-mail'},{id:'chat',label:'Chat'}];
test('alternar módulos e voltar mantém o mesmo iframe; revogar autorização desmonta o painel',()=>{
 let mounts=0,unmounts=0;function Panel({id}){React.useEffect(()=>{mounts++;return()=>unmounts++},[]);return React.createElement('iframe',{src:'https://example.com/'+id,title:id})}
 const props={services,onSelect(){},renderPanel:id=>React.createElement(Panel,{id})};let r;act(()=>r=create(React.createElement(mod.exports.default,{...props,active:'email'})));const email=r.root.findByProps({title:'email'});
 act(()=>r.update(React.createElement(mod.exports.default,{...props,active:'chat'})));assert.equal(mounts,2);assert.equal(unmounts,0);assert.equal(r.root.findByProps({title:'email'}),email);
 act(()=>r.update(React.createElement(mod.exports.default,{...props,active:'home'})));assert.equal(r.root.findByProps({className:'service-tabs'}).props.hidden,true);assert.equal(unmounts,0);
 act(()=>r.update(React.createElement(mod.exports.default,{...props,active:'email',services:[services[0]]})));assert.equal(unmounts,1);assert.equal(r.root.findAllByType('iframe').length,1);act(()=>r.unmount());assert.equal(unmounts,2);
});
test('painel usa apenas o menu lateral e não carrega serviço não autorizado',()=>{
 const props={services:[services[0]],renderPanel:id=>React.createElement('iframe',{title:id})};
 let renderer;
 act(()=>renderer=create(React.createElement(mod.exports.default,{...props,active:'email'})));
 assert.equal(renderer.root.findAllByType('button').length,0);
 assert.equal(renderer.root.findAllByProps({role:'tablist'}).length,0);
 assert.equal(renderer.root.findByType('iframe').props.title,'email');
 act(()=>renderer.update(React.createElement(mod.exports.default,{...props,active:'chat'})));
 assert.equal(renderer.root.findAllByProps({title:'chat'}).length,0);
 assert.equal(renderer.root.findByProps({className:'service-tabs'}).props.hidden,true);
 act(()=>renderer.unmount());
});
