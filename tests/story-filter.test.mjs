import test from 'node:test';
import assert from 'node:assert/strict';
import {filterStories} from '../src/story-filter.js';
const now=Date.parse('2026-11-25T12:00:00Z'),h=60*60*1000;
const story=(id,age,remaining=24)=>({id,publishedAt:new Date(now-age*h).toISOString(),expiresAt:new Date(now+remaining*h).toISOString()});
const stories=[story('novo',3),story('limite',24),story('antigo',30),story('dois-dias',48),story('seis-dias',144),story('expirado',3,-1),{id:'invalido',publishedAt:'x',expiresAt:'x'},story('futuro',-1)];
test('24 horas é o padrão e inclui o limite exato, não stories expirados ou futuros',()=>{assert.deepEqual(filterStories(stories,undefined,now).map(x=>x.id),['novo','limite'])});
test('janelas maiores só exibem stories ainda ativos',()=>{assert.deepEqual(filterStories(stories,'48h',now).map(x=>x.id),['novo','limite','antigo','dois-dias']);assert.deepEqual(filterStories(stories,'7d',now).map(x=>x.id),['novo','limite','antigo','dois-dias','seis-dias']);assert.deepEqual(filterStories(stories,'all',now).map(x=>x.id),['novo','limite','antigo','dois-dias','seis-dias'])});
