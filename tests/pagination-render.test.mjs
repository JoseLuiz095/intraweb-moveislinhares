import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire,Module} from 'node:module';
import {resolve} from 'node:path';
const require=createRequire(import.meta.url),React=require('react'),{renderToStaticMarkup}=require('react-dom/server'),{buildSync}=require('esbuild');
const result=buildSync({entryPoints:[resolve('src/pagination.jsx')],bundle:true,platform:'node',format:'cjs',write:false,external:['react'],loader:{'.css':'empty'}});
const m=new Module(resolve('pagination-tests.cjs'));m.filename=resolve('pagination-tests.cjs');m.paths=Module._nodeModulePaths(process.cwd());m._compile(result.outputFiles[0].text,m.filename);
test('acessos apresentam no máximo doze itens por página',()=>{const items=Array.from({length:20},(_,i)=>({id:i,name:'access-'+i}));const html=renderToStaticMarkup(React.createElement(m.exports.PagedAccesses,{items,renderItem:x=>React.createElement('b',{key:x.id},x.name)}));assert.match(html,/access-11</);assert.doesNotMatch(html,/access-12</);assert.match(html,/1–12 de 20/)});
test('paginação não ocupa espaço quando existe apenas uma página',()=>assert.equal(renderToStaticMarkup(React.createElement(m.exports.Pagination,{page:1,pages:1,total:3,pageSize:12,onPage(){}})),''));
