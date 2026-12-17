// The Grand Slam Pitch: one small three.js scene used by the hero, the scroll story and the pizza builder.
// This file never touches the page: it only draws. It runs in a background worker (worker.js) or, where that is not possible, on the page (scene.js).
// Everything is made here in code: no models, no downloaded textures.
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Mesh, InstancedMesh, BufferGeometry, Float32BufferAttribute,
  MeshStandardMaterial, MeshBasicMaterial, ShaderMaterial, CylinderGeometry, TorusGeometry, IcosahedronGeometry,
  PlaneGeometry, ExtrudeGeometry, LatheGeometry, Vector2, CircleGeometry, Shape, DirectionalLight, HemisphereLight, Color, Vector3,
  Matrix4, Quaternion, Euler, SRGBColorSpace, ACESFilmicToneMapping,
  PCFSoftShadowMap, Points, PointsMaterial, AdditiveBlending, DynamicDrawUsage, DataTexture, RGBAFormat, RepeatWrapping, LinearFilter, LinearMipmapLinearFilter,
} from 'three';

const TAU = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const outCubic = (t) => 1 - Math.pow(1 - t, 3);
function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function wob(a, k, s) { return Math.sin(a * k + s) * 0.6 + Math.sin(a * (k * 2.3) + s * 1.7) * 0.4; }

// noise comes from one small repeating texture made once in code: far cheaper to prepare than noise worked out in the shader
const NOISE = /* glsl */`
uniform sampler2D uN;
float gsHash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float gsNoise(vec2 p){ return texture2D(uN, p / 32.).r; }
float gsFbm(vec2 p){ return texture2D(uN, p / 32.).g * .52 + texture2D(uN, p * 2.03 / 32. + .37).b * .27 + texture2D(uN, p * 4.1 / 32. + .71).a * .15 + .03; }
vec3 gsBump(vec3 pos, vec3 nor, vec2 dH){ vec3 sx = dFdx(pos), sy = dFdy(pos); vec3 r1 = cross(sy, nor), r2 = cross(nor, sx);
  float det = dot(sx, r1); vec3 g = sign(det) * (dH.x * r1 + dH.y * r2); return normalize(abs(det) * nor - g); }
vec3 gsLin(vec3 c){ return pow(c, vec3(2.2)); }
`;
let NTEX = null;
function noiseTexture() {
  if (NTEX) return NTEX;
  const G = 32, N = 256, R = rng(77), grid = new Float32Array(G * G * 4), px = new Uint8Array(N * N * 4);
  for (let i = 0; i < grid.length; i++) grid[i] = R();
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const fx = x / N * G, fy = y / N * G, x0 = Math.floor(fx), y0 = Math.floor(fy), x1 = (x0 + 1) % G, y1 = (y0 + 1) % G;
    let tx = fx - x0, ty = fy - y0; tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty);
    for (let c = 0; c < 4; c++) { const a = grid[(y0 * G + x0) * 4 + c], b = grid[(y0 * G + x1) * 4 + c], d = grid[(y1 * G + x0) * 4 + c], e = grid[(y1 * G + x1) * 4 + c];
      px[(y * N + x) * 4 + c] = Math.round((a + (b - a) * tx + (d - a + (a - b - d + e) * tx) * ty) * 255); }
  }
  NTEX = new DataTexture(px, N, N, RGBAFormat); NTEX.wrapS = NTEX.wrapT = RepeatWrapping; NTEX.magFilter = LinearFilter; NTEX.minFilter = LinearMipmapLinearFilter; NTEX.generateMipmaps = true; NTEX.needsUpdate = true;
  return NTEX;
}


const SLICES = 8, SEG = 10, CUT = 0.006;
const RINGS = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.78, 0.83, 0.86, 0.89, 0.915, 0.94, 0.965, 0.985, 1];
const BASE = 0.058;
function crustH(r, a) {
  if (r < 0.8) return BASE;
  const t = (r - 0.915) / 0.088, bump = 0.04 + (0.085 + 0.014 * wob(a, 5, 1.3)) * Math.sqrt(Math.max(0, 1 - t * t));
  return Math.max(BASE, bump);
}
const edgeR = (a) => 1 + 0.02 * wob(a, 3, 0.4);
function wedge(k) {
  const a0 = (k / SLICES) * TAU + CUT, a1 = ((k + 1) / SLICES) * TAU - CUT;
  const pos = [], kind = [], idx = [];
  const put = (r, a, y, kd) => { const rr = r * (1 + (edgeR(a) - 1) * smooth(0.6, 1, r)); pos.push(Math.cos(a) * rr, y, Math.sin(a) * rr); kind.push(kd); return pos.length / 3 - 1; };
  // top
  const top = [];
  for (let i = 0; i < RINGS.length; i++) { top.push([]); for (let j = 0; j <= SEG; j++) { const a = lerp(a0, a1, j / SEG); top[i].push(put(RINGS[i], a, crustH(RINGS[i], a), 0)); } }
  for (let i = 0; i < RINGS.length - 1; i++) for (let j = 0; j < SEG; j++) { const a = top[i][j], b = top[i + 1][j], c = top[i + 1][j + 1], d = top[i][j + 1]; idx.push(a, d, b, b, d, c); }
  // outer wall
  const o1 = [], o2 = [];
  for (let j = 0; j <= SEG; j++) { const a = lerp(a0, a1, j / SEG); o1.push(put(1, a, crustH(1, a), 2)); o2.push(put(0.975, a, 0, 2)); }
  for (let j = 0; j < SEG; j++) idx.push(o1[j], o1[j + 1], o2[j], o2[j], o1[j + 1], o2[j + 1]);
  // the two cut faces
  for (const [a, flip] of [[a0, false], [a1, true]]) {
    const up = [], dn = [];
    for (let i = 0; i < RINGS.length; i++) { up.push(put(RINGS[i], a, crustH(RINGS[i], a), 1)); dn.push(put(Math.min(RINGS[i], 0.975), a, 0, 1)); }
    for (let i = 0; i < RINGS.length - 1; i++) { if (flip) idx.push(up[i], dn[i], up[i + 1], up[i + 1], dn[i], dn[i + 1]); else idx.push(up[i], up[i + 1], dn[i], dn[i], up[i + 1], dn[i + 1]); }
  }
  const g = new BufferGeometry();
  g.setAttribute('position', new Float32BufferAttribute(pos, 3)); g.setAttribute('aKind', new Float32BufferAttribute(kind, 1));
  g.setIndex(idx); g.computeVertexNormals();
  return g;
}

function pizzaMaterial(u) {
  const m = new MeshStandardMaterial({ roughness: 0.6, metalness: 0 });
  m.onBeforeCompile = (s) => {
    s.uniforms.uTime = u.time; s.uniforms.uHot = u.hot; s.uniforms.uN = { value: noiseTexture() };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aKind; varying vec3 vP; varying float vKind;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position; vKind = aKind;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uTime; uniform float uHot; varying vec3 vP; varying float vKind;\n' + NOISE + /* glsl */`
      float gsH; float gsRough;
      vec3 gsPizza(){
        vec2 q = vP.xz; float r = length(q);
        float n1 = gsFbm(q * 5.), n2 = gsFbm(q * 13. + 3.), n3 = gsNoise(q * 46.);
        float edge = .80 + (n1 - .5) * .06;
        float crust = smoothstep(edge + .03, edge + .055, r);
        float sauce = smoothstep(edge - .005, edge + .02, r) * (1. - crust) * .8;
        // cheese: pale and gold patches, browned blisters, a little oil
        vec3 cheese = mix(vec3(.95, .68, .20), vec3(1., .87, .52), smoothstep(.30, .70, n2));
        float brown = smoothstep(.50, .70, n1 * .62 + n2 * .46);
        cheese = mix(cheese, vec3(.80, .40, .09), brown * .8);
        float blister = smoothstep(.56, .72, gsFbm(q * 7. + 40.) * .7 + n2 * .3);
        cheese = mix(cheese, vec3(.40, .17, .05), blister * .8);
        float cell = gsNoise(q * 11.5);
        float pulse = sin(uTime * 1.6 + cell * 23.) * .5 + .5;
        float bubble = smoothstep(.62, .86, cell) * pulse * uHot;
        float oil = smoothstep(.5, .72, gsFbm(q * 17. + 9.));
        cheese = mix(cheese, cheese * vec3(1.08, .78, .40), oil * .45);
        cheese *= 1. - .22 * smoothstep(edge - .09, edge, r);
        cheese += bubble * vec3(.10, .07, .0);
        vec3 sauceC = mix(vec3(.62, .17, .04), vec3(.45, .09, .02), n2);
        // crust: golden, darker on the high spots, char freckles, flour
        float cb = gsFbm(q * 7. + 11.);
        vec3 crustC = mix(vec3(.90, .66, .32), vec3(.63, .36, .12), smoothstep(.30, .72, cb + (vP.y - .08) * 3.));
        crustC = mix(crustC, vec3(.27, .13, .05), smoothstep(.62, .76, gsFbm(q * 15. + 5.)) * .85);
        crustC = mix(crustC, vec3(.97, .92, .82), smoothstep(.80, .92, gsNoise(q * 70.)) * .30);
        crustC += (n3 - .5) * .05;
        vec3 c = mix(cheese, sauceC, sauce); c = mix(c, crustC, crust);
        gsRough = mix(mix(.34 - oil * .14 - bubble * .1, .5, sauce), .9, crust);
        float lump = gsNoise(q * 5.) * .7 + gsNoise(q * 9. + 5.) * .3;
        gsH = mix(lump * 1.5 + bubble * .5, gsNoise(q * 8. + 2.) * 1.3, crust);
        // seam where the cutter went through
        if (vKind > .5 && vKind < 1.5) {
          vec3 crumb = vec3(.93, .80, .56) + (gsNoise(vec2(r * 30., vP.y * 90.)) - .5) * .10;
          float lay = smoothstep(.036, .044, vP.y) * (1. - smoothstep(.8, .84, r));
          c = mix(crumb, mix(vec3(.62, .09, .04), vec3(.98, .84, .45), smoothstep(.044, .05, vP.y)), lay);
          c = mix(c, crustC, smoothstep(.8, .86, r) * smoothstep(.02, .1, vP.y) * .55);
          c *= .82 + .18 * smoothstep(0., .03, vP.y);
          gsRough = .8; gsH = gsNoise(vec2(r * 24., vP.y * 60.)) * .5;
        } else if (vKind > 1.5) {
          c = mix(vec3(.56, .31, .10), crustC, smoothstep(0., .07, vP.y)); gsRough = .92; gsH = cb;
        }
        return gsLin(clamp(c, 0., 1.));
      }`)
      .replace('#include <color_fragment>', 'diffuseColor.rgb = gsPizza();')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = gsRough;')
      .replace('#include <normal_fragment_maps>', 'normal = gsBump(-vViewPosition, normal, clamp(vec2(dFdx(gsH), dFdy(gsH)), -.2, .2) * .022 * step(vKind, .5));');
  };
  return m;
}

function boardMaterial() {
  const m = new MeshStandardMaterial({ roughness: 0.62, metalness: 0 });
  m.onBeforeCompile = (s) => {
    s.uniforms.uN = { value: noiseTexture() };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;\n' + NOISE + /* glsl */`
      float gsH; float gsRough;
      vec3 gsWood(){
        vec2 q = vP.xz; float plank = floor(q.y * 1.7 + 9.); float off = gsHash(vec2(plank, 3.)) * 9.;
        float grain = gsFbm(vec2(q.x * 1.6 + off, q.y * 22.));
        float rings = sin((q.y * 30. + gsFbm(vec2(q.x * 1.1 + off, q.y * 2.)) * 9.)) * .5 + .5;
        vec3 c = mix(vec3(.25, .13, .055), vec3(.50, .29, .13), grain);
        c = mix(c, vec3(.17, .08, .03), rings * .35);
        c *= .9 + .2 * gsHash(vec2(plank, 7.));
        float gap = smoothstep(.0, .012, abs(fract(q.y * 1.7) - .5) * 2. - .975);
        c *= 1. - gap * .45;
        c = mix(c, vec3(.96, .93, .86), smoothstep(.86, .96, gsNoise(q * 55.)) * .16);   // flour
        gsH = grain * .8 + rings * .25; gsRough = .7 - grain * .22;
        return gsLin(c);
      }`)
      .replace('#include <color_fragment>', 'diffuseColor.rgb = gsWood();')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = gsRough;')
      .replace('#include <normal_fragment_maps>', 'normal = gsBump(-vViewPosition, normal, clamp(vec2(dFdx(gsH), dFdy(gsH)), -.3, .3) * .012);');
  };
  return m;
}

function pepperoniGeometry() {
  const pts = [[0.104, 0], [0.111, 0.022], [0.108, 0.027], [0.1, 0.017], [0.082, 0.008], [0.05, 0.004], [0, 0.004]].map(([x, y]) => new Vector2(x, y));
  return new LatheGeometry(pts, 28);
}
function pepperoniMaterial() {
  const m = new MeshStandardMaterial({ roughness: 0.4 });
  m.onBeforeCompile = (s) => {
    s.uniforms.uN = { value: noiseTexture() };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP; varying float vId;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position;\n#ifdef USE_INSTANCING\nvId = instanceMatrix[3][0] * 7.3 + instanceMatrix[3][2] * 3.1;\n#endif');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vP; varying float vId;\n' + NOISE + `
      float gsH; float gsRough;
      vec3 gsPep(){ vec2 q = vP.xz * 9.4 + vId; float r = length(vP.xz) / .11;
        float n = gsFbm(q * 1.2), f = gsFbm(q * 3.1 + 4.);
        vec3 c = mix(vec3(.47, .10, .06), vec3(.60, .17, .09), n);
        c = mix(c, vec3(.70, .30, .20), smoothstep(.58, .78, f) * .28);          // fat
        c = mix(c, vec3(.36, .07, .04), smoothstep(.72, .98, r) * .85);          // darker curled rim
        c = mix(c, vec3(.16, .04, .03), smoothstep(.94, 1.02, r) * smoothstep(.4, .7, gsNoise(q * .6 + 3.)));   // char
        gsRough = mix(.42, .58, n); gsH = n; return gsLin(c); }`)
      .replace('#include <color_fragment>', 'diffuseColor.rgb = gsPep();').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = gsRough;')
      .replace('#include <normal_fragment_maps>', 'normal = gsBump(-vViewPosition, normal, clamp(vec2(dFdx(gsH), dFdy(gsH)), -.2, .2) * .008);');
  };
  return m;
}

function mushroomGeometry() {
  const s = new Shape();
  s.moveTo(-0.022, -0.06); s.lineTo(0.022, -0.06); s.lineTo(0.02, -0.005); s.bezierCurveTo(0.075, -0.012, 0.082, 0.012, 0.075, 0.03);
  s.bezierCurveTo(0.055, 0.072, -0.055, 0.072, -0.075, 0.03); s.bezierCurveTo(-0.082, 0.012, -0.075, -0.012, -0.02, -0.005); s.closePath();
  const g = new ExtrudeGeometry(s, { depth: 0.014, bevelEnabled: true, bevelSize: 0.004, bevelThickness: 0.004, bevelSegments: 1, curveSegments: 8 });
  g.rotateX(-Math.PI / 2); return g;
}

// what can go on the pie; "wedge" tells which slice a piece sits on
const TOPPINGS = {
  pepperoni: { n: 19, gap: 0.222, y: 0.0, geo: pepperoniGeometry, mat: pepperoniMaterial },
  sausage: { n: 20, gap: 0.12, y: 0.022, geo: () => new IcosahedronGeometry(0.042, 1), mat: () => new MeshStandardMaterial({ color: 0x6a3a20, roughness: 0.92, flatShading: true }) },
  mushroom: { n: 12, gap: 0.16, y: 0.004, geo: mushroomGeometry, mat: () => new MeshStandardMaterial({ color: 0xdccaa8, roughness: 0.75 }) },
  pepper: { n: 12, gap: 0.15, y: 0.012, geo: () => new TorusGeometry(0.058, 0.012, 6, 20, 4.3).rotateX(Math.PI / 2), mat: () => new MeshStandardMaterial({ color: 0x3f9a2c, roughness: 0.38 }) },
  olive: { n: 14, gap: 0.13, y: 0.014, geo: () => new TorusGeometry(0.03, 0.015, 8, 16).rotateX(Math.PI / 2), mat: () => new MeshStandardMaterial({ color: 0x17120f, roughness: 0.22 }) },
  onion: { n: 12, gap: 0.14, y: 0.008, geo: () => new TorusGeometry(0.074, 0.0075, 6, 26, 3.5).rotateX(Math.PI / 2), mat: () => new MeshStandardMaterial({ color: 0x9a3f82, roughness: 0.4 }) },
  jalapeno: { n: 12, gap: 0.13, y: 0.012, geo: () => new TorusGeometry(0.033, 0.013, 8, 16).rotateX(Math.PI / 2), mat: () => new MeshStandardMaterial({ color: 0x7dbb2e, roughness: 0.36 }) },
  chicken: { n: 13, gap: 0.14, y: 0.02, geo: () => new IcosahedronGeometry(0.05, 0).scale(1.15, 0.5, 0.85), mat: () => new MeshStandardMaterial({ color: 0xe6c592, roughness: 0.8, flatShading: true }) },
  bacon: { n: 11, gap: 0.15, y: 0.008, geo: () => new CylinderGeometry(0.078, 0.078, 0.012, 20), mat: () => new MeshStandardMaterial({ color: 0xd88474, roughness: 0.55 }) },
};
// camera views for the builder and the menu showcase
const VIEWS = { angle: { el: 0.98, fit: 1, oy: 0 }, top: { el: 1.5, fit: 0.9, oy: 0 }, close: { el: 0.46, fit: 0.62, oy: -0.05 } };
// the scroll story adds these as you go down; each step points at one menu card
const STORY = [['mushroom', 'pepper'], ['sausage'], ['olive', 'onion'], ['jalapeno']];

// built in small steps with a pause between each, so the page never freezes while the 3D gets ready
const tick = () => new Promise((res) => setTimeout(res, 0));
const RAF = typeof requestAnimationFrame === 'function' ? (f) => requestAnimationFrame(f) : (f) => setTimeout(f, 16);
const CAF = typeof cancelAnimationFrame === 'function' ? (id) => cancelAnimationFrame(id) : (id) => clearTimeout(id);
export async function create(env) {
  const opt = env, manual = () => !!(env.clock && env.clock() != null);
  const now = () => (manual() ? env.clock() : performance.now()) / 1000;
  let vw = env.vw, dpr = env.dpr || 1;
  const phone = () => vw < 760;
  const renderer = new WebGLRenderer({ canvas: env.canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.debug.checkShaderErrors = false;
  let dprCap = phone() ? 1.5 : 1.75;
  renderer.setPixelRatio(Math.min(dpr, dprCap));
  renderer.outputColorSpace = SRGBColorSpace; renderer.toneMapping = ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
  const SHADOWS = !!env.shadows;   // live shadow maps on computers only
  renderer.shadowMap.enabled = SHADOWS; renderer.shadowMap.type = PCFSoftShadowMap;

  const scene = new Scene();
  const camera = new PerspectiveCamera(30, 1, 0.1, 60);
  const U = { time: { value: 0 }, hot: { value: 0 } };

  await tick();
  // light: one warm stadium key, a cool rim from behind, a low warm fill from the front
  const key = new DirectionalLight(0xffd9a6, 3.5); key.position.set(-2.6, 4.6, 2.4); key.castShadow = SHADOWS;
  key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -0.0006; key.shadow.normalBias = 0.012; key.shadow.radius = 5;
  Object.assign(key.shadow.camera, { left: -1.9, right: 1.9, top: 1.9, bottom: -1.9, near: 1, far: 12 }); key.shadow.camera.updateProjectionMatrix();
  const rim = new DirectionalLight(0x86a9ff, 1.7); rim.position.set(3.4, 1.9, -4.2);
  const fill = new DirectionalLight(0xffb27a, 0.55); fill.position.set(1.5, 1.2, 4);
  scene.add(key, rim, fill, new HemisphereLight(0x5a70a8, 0x2a170b, 0.85));

  // the dark table the board sits on: fades out so the stadium behind shows through
  const table = new Mesh(new CircleGeometry(3.4, 48), new ShaderMaterial({ transparent: true, depthWrite: false,
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'varying vec2 vU; void main(){ float d = length(vU - .5) * 2.; float a = smoothstep(.95, .3, d); gl_FragColor = vec4(vec3(.012, .02, .04), a * .72); }' }));
  table.rotation.x = -Math.PI / 2; table.position.y = -0.075; table.renderOrder = -2; scene.add(table);

  const rig = new Group(); scene.add(rig);              // board + pie
  const board = new Mesh(new CylinderGeometry(1.27, 1.25, 0.07, 72), boardMaterial()); board.position.y = -0.035; board.receiveShadow = true; board.castShadow = true; rig.add(board);

  const pie = new Group(); rig.add(pie);
  const pmat = pizzaMaterial(U);
  const wedges = [];
  for (let k = 0; k < SLICES; k++) { const w = new Mesh(wedge(k), pmat); w.castShadow = true; w.receiveShadow = true; pie.add(w); wedges.push(w); }
  await tick();
  const PULL = 1, pullA = (PULL + 0.5) / SLICES * TAU, pullDir = new Vector3(Math.cos(pullA), 0, Math.sin(pullA));

  // toppings: one instanced mesh per kind
  const tops = {}; const taken = []; const R = rng(2024);
  for (const name in TOPPINGS) {
    const d = TOPPINGS[name], mesh = new InstancedMesh(d.geo(), d.mat(), d.n); mesh.castShadow = true; mesh.receiveShadow = true; mesh.instanceMatrix.setUsage(DynamicDrawUsage); mesh.frustumCulled = false;
    const items = [];
    for (let i = 0, guard = 0; i < d.n && guard < 4000; guard++) {
      const a = R() * TAU, r = Math.sqrt(R()) * 0.72 + 0.03, x = Math.cos(a) * r, z = Math.sin(a) * r;
      const seam = Math.abs(((a / TAU * SLICES) % 1) - 0.5) > 0.5 - 0.085 / Math.max(r, 0.12);       // keep clear of the cuts
      if (seam || r < 0.1) continue;
      if (taken.some((t) => (t.x - x) ** 2 + (t.z - z) ** 2 < ((d.gap + t.gap) / 2) ** 2 * (t.name === name ? 1 : 0.42))) continue;
      const it = { x, z, name, gap: d.gap, rot: R() * TAU, tilt: (R() - 0.5) * 0.24, tilt2: (R() - 0.5) * 0.24, s: 0.86 + R() * 0.3, wedge: Math.floor(a / TAU * SLICES), a: 0, lag: i * 0.045 + R() * 0.05 };
      taken.push(it); items.push(it); i++;
    }
    mesh.count = items.length; pie.add(mesh); tops[name] = { mesh, items, on: false, t0: -99, d };
    await tick();
  }
  // cheese strands between the pulled slice and the pie
  const sg = new CylinderGeometry(1, 1, 1, 5, 10, true); sg.translate(0, 0.5, 0);
  const smat = new MeshStandardMaterial({ color: 0xf7d97c, roughness: 0.32 }); const uSag = { value: 0 };
  smat.onBeforeCompile = (s) => { s.uniforms.uSag = uSag;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uSag;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nfloat gsMid = sin(3.14159 * position.y); transformed.xz *= 1. - .72 * gsMid;')
      .replace('#include <project_vertex>', 'vec4 mvPosition = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nmvPosition = instanceMatrix * mvPosition;\n#endif\nmvPosition.y -= uSag * gsMid;\nmvPosition = modelViewMatrix * mvPosition; gl_Position = projectionMatrix * mvPosition;'); };
  const strandAt = [];
  for (const side of [0, 1]) for (const r of [0.2, 0.32, 0.44, 0.55, 0.66, 0.74]) { const a = (PULL + side) / SLICES * TAU; strandAt.push({ p: new Vector3(Math.cos(a) * r, BASE - 0.004, Math.sin(a) * r), snap: 0.5 + R() * 0.38, w: 0.012 + R() * 0.014 }); }
  const strands = new InstancedMesh(sg, smat, strandAt.length); strands.frustumCulled = false; strands.instanceMatrix.setUsage(DynamicDrawUsage); pie.add(strands);

  // steam
  const steamMat = (seed) => new ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uTime: U.time, uAmt: U.hot, uSeed: { value: seed }, uN: { value: noiseTexture() } },
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform float uTime, uAmt, uSeed; varying vec2 vU;\n' + NOISE + /* glsl */`
      void main(){ float y = vU.y; float x = (vU.x * 2. - 1.) * (1.5 - y * .5);
        float n = gsFbm(vec2(x * 1.1 + sin(y * 2.6 + uTime * .5 + uSeed) * .45 + uSeed, y * 1.3 - uTime * .24 + uSeed * 3.));
        float shape = smoothstep(1.2, .1, abs(x)) * smoothstep(0., .3, y) * smoothstep(1., .35, y);
        gl_FragColor = vec4(vec3(1., .96, .9), shape * shape * smoothstep(.34, .9, n) * uAmt * .2); }` });
  const steam = [];
  for (let i = 0; i < 5; i++) { const p = new Mesh(new PlaneGeometry(1.3, 2.0), steamMat(i * 1.7 + 0.3)); p.position.set((R() - 0.5) * 1.2, 1.0, (R() - 0.5) * 0.9); p.renderOrder = 5; scene.add(p); steam.push(p); }

  await tick();
  // slow dust in the stadium light
  const dustN = 70, dp = new Float32Array(dustN * 3); for (let i = 0; i < dustN; i++) { dp[i * 3] = (R() - 0.5) * 9; dp[i * 3 + 1] = R() * 3.6; dp[i * 3 + 2] = (R() - 0.5) * 7 - 1; }
  const dg = new BufferGeometry(); dg.setAttribute('position', new Float32BufferAttribute(dp, 3));
  const dd = new Uint8Array(32 * 32 * 4); for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) { const k = (y * 32 + x) * 4, a = Math.max(0, 1 - Math.hypot(x - 15.5, y - 15.5) / 16); dd[k] = 255; dd[k + 1] = 236; dd[k + 2] = 200; dd[k + 3] = a * 255; }
  const dtex = new DataTexture(dd, 32, 32, RGBAFormat); dtex.colorSpace = SRGBColorSpace; dtex.magFilter = LinearFilter; dtex.needsUpdate = true;
  const dust = new Points(dg, new PointsMaterial({ size: 0.05, map: dtex, transparent: true, opacity: 0.5, depthWrite: false, blending: AdditiveBlending })); scene.add(dust);

  // ---------- state ----------
  let mounted = false, wantRun = true, pIn = env.p || 0, mode = 'stage', W = 1, H = 1, running = false, raf = 0, last = now(), t0 = now() + 0.05, T = 0;
  let pS = 0, pull = 0, story = -1, spin = 0.5, buildSet = new Set(), ready = false, dead = false;
  const cam = { az: 0.5, el: 0.6, dist: 6, ox: 0, oy: 0 };
  const M = new Matrix4(), Q = new Quaternion(), E = new Euler(), V = new Vector3(), S = new Vector3(), SL = new Matrix4(), TMP = new Matrix4(), UP = new Vector3(0, 1, 0);

  function setTop(name, on, instant) { const t = tops[name]; if (t.on === on && !instant) return; t.on = on; t.t0 = instant ? -99 : T; if (instant) t.items.forEach((it) => { it.a = on ? 1 : 0; }); dirty = true; }
  let dirty = true, warming = true, view = 'angle', hold = 0;
  function writeTops(dt) {
    SL.makeTranslation(pullDir.x * 0.62 * pull, 0.1 * Math.sin(Math.PI * Math.min(1, pull)) + 0.02 * pull, pullDir.z * 0.62 * pull);
    wedges[PULL].matrix.copy(SL); wedges[PULL].matrixAutoUpdate = false;
    let moving = false;
    for (const name in tops) {
      const t = tops[name];
      for (let i = 0; i < t.items.length; i++) {
        const it = t.items[i], want = t.on ? 1 : 0;
        if (it.a !== want) { const since = T - t.t0 - (t.on ? it.lag : 0); it.a = t.on ? clamp(since / 0.62) : clamp(it.a - dt * 5); moving = true; }
        const a = it.a; let y = BASE + t.d.y, sc = it.s, extra = 0;
        if (t.on) { if (a < 0.62) { const u = a / 0.62; y += 1.5 * (1 - u * u); extra = (1 - u) * 5; } else { const u = (a - 0.62) / 0.38; y += 0.07 * Math.sin(Math.PI * u) * (1 - u); sc *= 1 + 0.12 * Math.sin(Math.PI * u) * (1 - u); } sc *= a > 0 ? 1 : 0; } else sc *= a;
        E.set(it.tilt * (1 + extra), it.rot + extra, it.tilt2 * (1 + extra)); Q.setFromEuler(E);
        M.compose(V.set(it.x, y, it.z), Q, S.set(sc, sc, sc)); if (it.wedge === PULL) M.premultiply(SL);
        t.mesh.setMatrixAt(i, M);
      }
      t.mesh.instanceMatrix.needsUpdate = true;
    }
    // strands: stretch thin, sag, then snap one by one
    for (let i = 0; i < strandAt.length; i++) {
      const s = strandAt[i], A = s.p, B = V.copy(A).applyMatrix4(SL), len = A.distanceTo(B);
      const alive = pull > 0.02 && pull < s.snap ? 1 : 0, thin = s.w * (1 - 0.75 * (pull / s.snap)) * alive * smooth(0.02, 0.1, pull);
      Q.setFromUnitVectors(UP, S.copy(B).sub(A).normalize()); M.compose(A, Q, S.set(thin, Math.max(len, 1e-4), thin)); strands.setMatrixAt(i, M);
    }
    uSag.value = 0.075 * Math.sin(Math.PI * clamp(pull)); strands.instanceMatrix.needsUpdate = true;
    dirty = moving;
  }

  function frame() {
    const t = now(), dt = Math.min(0.05, Math.max(0.001, t - last)); last = t; T = t - t0; U.time.value = T;
    const asp = W / H, ph = W < 760 || asp < 1;   // phones and upright tablets: pizza under the words
    // where the page is in the scroll story
    const p = mode === 'stage' ? pIn : 0;
    pS += (p - pS) * (1 - Math.exp(-dt * 7)); if (Math.abs(p - pS) < 0.0004) pS = p;
    // the pitch
    const fly = clamp(T / 1.25), land = T - 1.25;
    if (mode === 'stage' && T < 4.5) {
      const u = outCubic(fly), k = 1 - u;
      pie.position.set(lerp(3.6, 0, u) + Math.sin(u * Math.PI) * -0.8, lerp(2.3, 0, u) + Math.sin(u * Math.PI) * 1.05, lerp(-15, 0, u));
      pie.rotation.set(k * 1.25 + Math.sin(T * 9) * 0.1 * k, k * k * 15, k * -0.5);
      const q = land > 0 ? Math.exp(-5.5 * land) * Math.cos(17 * land) : 0;
      pie.scale.set(1 + 0.07 * q, 1 - 0.24 * q, 1 + 0.07 * q); rig.position.y = land > 0 ? -0.035 * Math.exp(-7 * land) * Math.cos(19 * land) : 0;
      U.hot.value = smooth(0.2, 2.4, land);
    } else { pie.position.set(0, 0, 0); pie.rotation.set(0, 0, 0); pie.scale.set(1, 1, 1); rig.position.y = 0; U.hot.value += (1 - U.hot.value) * dt * 2; }
    // story beats
    let wantPull = 0, step = -1;
    if (mode === 'stage') { wantPull = smooth(0.14, 0.36, pS) * (1 - smooth(0.46, 0.56, pS)); step = pS > 0.86 ? 3 : pS > 0.77 ? 2 : pS > 0.68 ? 1 : pS > 0.59 ? 0 : -1; }
    if (Math.abs(wantPull - pull) > 0.0005) { pull = wantPull; dirty = true; }
    if (mode === 'stage' && step !== story) { story = step; STORY.forEach((g, i) => g.forEach((n) => setTop(n, i <= step))); env.post({ step }); }
    if (dirty) writeTops(dt);
    spin += dt * (mode === 'build' ? 0.16 : 0.05) * (1 - pull) * (t < hold ? 0 : 1); rig.rotation.y = spin;
    // camera: hero -> low and close for the pull -> high for the toppings
    let az, el, fit, ox, oy;
    if (mode === 'build') { const v = VIEWS[view] || VIEWS.angle; az = 0.4; el = v.el; fit = (ph ? 2.75 : 3.4) * v.fit; ox = 0; oy = v.oy; }
    else {
      const a = smooth(0.06, 0.3, pS), b = smooth(0.5, 0.7, pS);
      az = lerp(lerp(0.62, -0.75, a), 0.25, b) + Math.sin(T * 0.21) * 0.03; el = lerp(lerp(0.66, 0.4, a), 1.12, b);
      fit = lerp(lerp(ph ? 2.3 : 3.25, ph ? 2.5 : 2.7, a), ph ? 2.9 : 3.7, b);
      ox = ph ? 0 : lerp(lerp(0.225, -0.2, a), 0.2, b); oy = ph ? lerp(lerp(0.3, 0.16, a), 0.12, b) : lerp(lerp(0.0, 0.03, a), -0.03, b);
    }
    if (opt.shot) { ox = 0; oy = opt.shot.oy || 0; fit = opt.shot.fit || fit; }
    const k = 1 - Math.exp(-dt * 5), first = !ready;
    cam.az = first ? az : lerp(cam.az, az, k); cam.el = first ? el : lerp(cam.el, el, k); cam.ox = first ? ox : lerp(cam.ox, ox, k); cam.oy = first ? oy : lerp(cam.oy, oy, k);
    const vf = camera.fov * Math.PI / 180, need = (mode === 'build' ? asp < 1 : ph) ? fit / (2 * Math.tan(Math.atan(Math.tan(vf / 2) * asp))) : fit / (2 * Math.tan(vf / 2)) * 1.0;
    const dist = need + (mode === 'stage' ? (1 - smooth(0, 2.2, T)) * 0.9 : 0); cam.dist = first ? dist : lerp(cam.dist, dist, k);
    const shake = land > 0 && land < 0.5 && mode === 'stage' ? Math.exp(-9 * land) * 0.035 * Math.sin(land * 70) : 0;
    rig.rotation.y = spin - cam.az;                      // the pie turns; the light stays where the stadium lamps are
    camera.position.set(0, Math.sin(cam.el) * cam.dist + shake, Math.cos(cam.el) * cam.dist); camera.lookAt(0, 0.06, 0);
    camera.setViewOffset(W, H, -cam.ox * W, -cam.oy * H, W, H);
    for (const s of steam) s.quaternion.copy(camera.quaternion);
    dust.rotation.y = T * 0.012; dust.position.y = Math.sin(T * 0.1) * 0.1;
    renderer.render(scene, camera);
    if (!ready && !warming) { ready = true; env.post({ ready: 1 }); }
  }

  // watchdog: if frames are slow, first ease the load, then hand back to the still picture
  let slow = 0, n = 0, acc = 0, strikes = 0;
  function loop() {
    if (!running) return; raf = RAF(loop);
    const a = performance.now(); frame(); const cost = performance.now() - a;
    if (T > 2.5) { acc += cost; n++; if (n >= 45) { slow = acc / n; n = 0; acc = 0;
      if (slow > 24) { strikes++; if (strikes === 1) { dprCap = 1; renderer.setPixelRatio(1); renderer.shadowMap.enabled = false; key.castShadow = false; size(W, H); } else if (strikes >= 3) { stop(); dead = true; env.post({ fail: 'slow' }); } } else strikes = Math.max(0, strikes - 1); } }
  }
  function play() { if (running || dead || warming || !mounted || !wantRun || manual()) return; running = true; last = now(); raf = RAF(loop); }
  function stop() { running = false; CAF(raf); }
  function size(w, h, d, v) {
    W = Math.max(1, w); H = Math.max(1, h); if (d) dpr = d; if (v) vw = v;
    renderer.setPixelRatio(Math.min(dpr, dprCap)); renderer.setSize(W, H, false); camera.aspect = W / H; camera.updateProjectionMatrix();
    if (!running && ready && !warming) frame();
  }
  function mount(m, w, h) {
    const same = mounted && mode === m; mounted = true; mode = m; size(w, h); if (same) return;
    table.visible = m !== 'build';
    if (m === 'build') { story = -2; pull = 0; for (const name in tops) setTop(name, buildSet.has(name), true); }
    else { story = -2; setTop('pepperoni', true, true); for (const g of STORY) for (const nme of g) setTop(nme, false, true); }
    dirty = true; ready = false;
  }
  setTop('pepperoni', true, true);
  mount(env.mode || 'stage', env.W, env.H);
  const api = {
    mount, size,
    p(v) { pIn = v; },
    run(on) { wantRun = on; on ? play() : stop(); },
    build(list) { buildSet = new Set(list); if (mode === 'build') for (const name in tops) setTop(name, buildSet.has(name)); },
    restart() { t0 = now(); },
    view(n) { view = n; },
    turn(d) { spin += d; hold = now() + 2.2; },
    frame,
    info: () => ({ slow, strikes, dpr: renderer.getPixelRatio(), calls: renderer.info.render.calls, tris: renderer.info.render.triangles }),
  };
  // get each part ready on its own (materials first, then one hidden draw), pausing in between
  const parts = [table, board, ...wedges, ...Object.values(tops).map((t) => t.mesh), strands, ...steam, dust];
  for (const o of [table, board, wedges[0], ...Object.values(tops).map((t) => t.mesh), strands, steam[0], dust]) { if (renderer.compileAsync) { try { await renderer.compileAsync(o, camera, scene); } catch (e) {} } await tick(); }
  for (const o of parts) o.visible = false;
  for (const o of parts) { o.visible = true; if (o === table || o === board || o === wedges[7] || o === strands || o === dust || o.isInstancedMesh) { frame(); await tick(); } }
  warming = false; t0 = now() + 0.05; last = now();
  manual() ? frame() : play();
  return api;
}
