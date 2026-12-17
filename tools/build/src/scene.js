// The page side of the 3D: owns the canvas, watches scroll, size and visibility, and passes them on.
// The drawing itself runs in a background worker when the browser allows it, so the page stays free.
const clamp = (x) => Math.min(1, Math.max(0, x));
export function supported() { return !!(window.WebGL2RenderingContext || window.WebGLRenderingContext); }

export async function init(opt) {
  let host = null, mode = opt.mode || 'stage', seen = true, info = null, core = null, canvas = null, dead = false;
  const manual = typeof window.__gsNow === 'function';
  const newCanvas = () => { const c = document.createElement('canvas'); c.setAttribute('aria-hidden', 'true'); c.className = 'gl'; return c; };
  const dims = () => ({ W: Math.max(1, host.clientWidth), H: Math.max(1, host.clientHeight), dpr: window.devicePixelRatio || 1, vw: window.innerWidth });
  const prog = () => { if (!opt.stage) return 0; const r = opt.stage.getBoundingClientRect(), span = r.height - window.innerHeight; return span > 0 ? clamp(-r.top / span) : 0; };
  const onMsg = (m) => {
    if (m.ready) opt.onReady && opt.onReady(); else if (m.step !== undefined) opt.onStep && opt.onStep(m.step);
    else if (m.fail) { dead = true; opt.onFail && opt.onFail(m.fail); } else if (m.info) info = m.info;
  };
  host = opt.host; canvas = newCanvas(); host.appendChild(canvas);
  const env = () => Object.assign(dims(), { mode, shot: opt.shot || null,
    shadows: window.innerWidth >= 1024 && !matchMedia('(pointer: coarse)').matches });

  // on the page itself: used for the capture tools, and where a worker cannot draw
  async function onPage() {
    const m = await import('./scene-core.js?v=5');
    return m.create(Object.assign(env(), { canvas, post: onMsg, clock: () => (typeof window.__gsNow === 'function' ? window.__gsNow() : null) }));
  }
  function inWorker() {
    return new Promise((done, bad) => {
      const off = canvas.transferControlToOffscreen(), w = new Worker(new URL('./scene-worker.js?v=5', import.meta.url));
      const send = (m) => w.postMessage(m); let up = false;
      w.onerror = () => { if (!up) bad(new Error('worker')); };
      w.onmessage = (e) => {
        const m = e.data;
        if (m.inited) { up = true; done({ mount: (mo, W, H) => send({ t: 'mount', mode: mo, W, H }), size: (W, H, dpr, vw) => send({ t: 'size', W, H, dpr, vw }), p: (v) => send({ t: 'p', v }),
          run: (on) => send({ t: 'run', on }), build: (list) => send({ t: 'build', list }), restart: () => send({ t: 'restart' }), view: (n) => send({ t: 'view', n }), turn: (d) => send({ t: 'turn', d }), frame() {}, info: () => { send({ t: 'info' }); return info; } }); }
        else if (m.fail === 'nogl' && !up) { w.terminate(); bad(new Error('nogl')); }
        else onMsg(m);
      };
      w.postMessage({ t: 'init', env: Object.assign(env(), { canvas: off, p: prog() }) }, [off]);
    });
  }
  if (!manual && !opt.shot && canvas.transferControlToOffscreen && window.Worker && !/onpage/.test(location.search)) {
    try { core = await inWorker(); } catch (e) { canvas.remove(); canvas = newCanvas(); host.appendChild(canvas); }   // a handed-over canvas cannot come back: start a new one
  }
  if (!core) core = await onPage();

  let lastP = -1;
  const pushP = () => { const v = prog(); if (v !== lastP) { lastP = v; core.p(v); } };
  const pushRun = () => core.run(seen && !document.hidden && !dead);
  const io = new IntersectionObserver((es) => { seen = es[es.length - 1].isIntersecting; pushRun(); });
  const ro = new ResizeObserver(() => { const d = dims(); core.size(d.W, d.H, d.dpr, d.vw); pushP(); });
  window.addEventListener('scroll', pushP, { passive: true });
  document.addEventListener('visibilitychange', pushRun);
  io.observe(host); ro.observe(host); pushP();

  return {
    canvas,
    mount(el, m) {
      if (host === el) return; io.unobserve(host); ro.unobserve(host);
      host = el; mode = m; el.appendChild(canvas); io.observe(el); ro.observe(el);
      const d = dims(); core.mount(m, d.W, d.H); pushP();
    },
    build: (list) => core.build(list), restart: () => core.restart(), view: (n) => core.view(n), turn: (d) => core.turn(d),
    frame() { pushP(); core.frame(); },
    play() { seen = true; pushRun(); }, stop() { core.run(false); },
    info: () => core.info(),
  };
}
