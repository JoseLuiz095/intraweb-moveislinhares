import test from 'node:test';
import assert from 'node:assert/strict';
import {storyGesture} from '../src/story-gesture.js';
const gesture=(overrides={})=>storyGesture({startX:75,startY:100,endX:75,endY:100,duration:100,left:25,width:300,...overrides});
test('toque nas metades esquerda e direita volta ou avança',()=>{assert.equal(gesture(),'previous');assert.equal(gesture({startX:250,endX:250}),'next')});
test('deslize horizontal troca na direção correspondente',()=>{assert.equal(gesture({endX:10,duration:500}),'next');assert.equal(gesture({endX:145,duration:500}),'previous')});
test('toque longo não troca o story',()=>assert.equal(gesture({duration:300}),null));
test('rolagem vertical e pequenos arrastos não trocam o story',()=>{assert.equal(gesture({endY:170}),null);assert.equal(gesture({endX:90}),null);assert.equal(gesture({endX:135,endY:175}),null)});
test('não interpreta toque quando a largura está indisponível',()=>assert.equal(gesture({width:0}),null));
