import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire, Module} from 'node:module';
import {resolve} from 'node:path';

const require = createRequire(import.meta.url);
const React = require('react');
const {act, create} = require('react-test-renderer');
const {buildSync} = require('esbuild');
const built = buildSync({
  entryPoints: [resolve('src/improvement-portal.jsx')],
  bundle: true, platform: 'node', format: 'cjs', write: false,
  external: ['react', 'lucide-react'], loader: {'.css': 'empty'},
});
const componentModule = new Module(resolve('improvement-card.cjs'));
componentModule.filename = resolve('improvement-card.cjs');
componentModule.paths = Module._nodeModulePaths(process.cwd());
componentModule._compile(built.outputFiles[0].text, componentModule.filename);
const Card = componentModule.exports.default;

test('card abre sob demanda, mantém o rascunho ao fechar e envia pelo mesmo endpoint', async () => {
  const requests = [];
  let closed = 0;
  let focused = 0;
  const api = async (...args) => requests.push(args);
  const component = open => React.createElement(Card, {api, open, onClose: () => closed++});
  let renderer;
  act(() => {
    renderer = create(component(false), {
      createNodeMock: element => element.type === 'h2' ? {focus: () => focused++} : null,
    });
  });
  const dialog = () => renderer.root.findByProps({role: 'dialog'});
  assert.equal(dialog().props.hidden, true);
  act(() => renderer.update(component(true)));
  assert.equal(dialog().props.hidden, false);
  assert.equal(focused, 1);
  act(() => {
    renderer.root.findByType('input').props.onChange({target: {value: 'Busca'}});
    renderer.root.findByType('textarea').props.onChange({target: {value: 'Buscar pelo nome do acesso.'}});
    dialog().props.onKeyDown({key: 'Escape', stopPropagation() {}});
  });
  assert.equal(closed, 1);
  act(() => renderer.update(component(false)));
  act(() => renderer.update(component(true)));
  assert.equal(renderer.root.findByType('textarea').props.value, 'Buscar pelo nome do acesso.');
  await act(async () => renderer.root.findByType('form').props.onSubmit({preventDefault() {}}));
  assert.deepEqual(requests, [['/api/improvements', {title: 'Busca', description: 'Buscar pelo nome do acesso.'}]]);
  assert.equal(renderer.root.findByType('input').props.value, '');
  act(() => renderer.unmount());
});
