import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire,Module} from 'node:module';
import {resolve} from 'node:path';
const require=createRequire(import.meta.url),React=require('react');
const {renderToStaticMarkup}=require('react-dom/server'),{buildSync}=require('esbuild');
const code=buildSync({entryPoints:[resolve('src/chevron.jsx')],bundle:true,platform:'node',format:'cjs',write:false,external:['react'],loader:{'.css':'empty'}}).outputFiles[0].text;
const mod=new Module(resolve('chevron-test.cjs'));mod.filename=resolve('chevron-test.cjs');mod.paths=Module._nodeModulePaths(process.cwd());mod._compile(code,mod.filename);
test('chevrons apontam nas quatro direções esperadas',()=>{for(const [direction,points] of Object.entries({left:'14 5 7 12 14 19',right:'10 5 17 12 10 19',up:'5 14 12 7 19 14',down:'5 10 12 17 19 10'})){const html=renderToStaticMarkup(React.createElement(mod.exports.default,{direction}));assert.ok(html.includes(`points="${points}"`));}});
