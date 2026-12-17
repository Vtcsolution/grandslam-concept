// Runs the 3D scene away from the page, so the page never freezes while the 3D gets ready or draws.
import { create } from './core.js';
let core = null, wait = [];
const post = (m) => self.postMessage(m);
function run(m) {
  if (m.t === 'mount') core.mount(m.mode, m.W, m.H); else if (m.t === 'size') core.size(m.W, m.H, m.dpr, m.vw); else if (m.t === 'p') core.p(m.v);
  else if (m.t === 'run') core.run(m.on); else if (m.t === 'build') core.build(m.list); else if (m.t === 'restart') core.restart(); else if (m.t === 'view') core.view(m.n); else if (m.t === 'turn') core.turn(m.d); else if (m.t === 'info') post({ info: core.info() });
}
self.onmessage = (e) => {
  const m = e.data;
  if (m.t !== 'init') { core ? run(m) : wait.push(m); return; }
  create(Object.assign(m.env, { post })).then((c) => { core = c; wait.forEach(run); wait = []; post({ inited: 1 }); }, () => post({ fail: 'nogl' }));
};
