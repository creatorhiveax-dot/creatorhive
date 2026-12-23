// Builds bouquets as real 3D geometry: every petal is a curved, shaded surface, no pictures.
// In a flower's own space the stem comes up +Y and the bloom faces +Y.
import * as THREE from './vendor/three.module.min.js';
import { RoomEnvironment } from './vendor/RoomEnvironment.js';
import { FLOWERS, WRAPS, RIBBONS } from './catalog.js';

const { PI, sin, cos, sqrt, abs, min, max, pow } = Math;
const GOLDEN = 2.39996;
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (a, b, x) => { const t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const rng = s => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const rgb = h => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; };
const mix = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

/* ---------- geometry ---------- */

const SHAPES = {
  round: u => pow(sin(PI * min(1, pow(u, .62) * .5)), 1.1) * sqrt(max(0, 1 - pow(u, 5))),
  oval: u => pow(sin(PI * pow(u, .8)), .7),
  point: u => pow(sin(PI * pow(u, .72)), .85) * (1 - .25 * u),
  strap: u => (.45 + .55 * smooth(0, .45, u)) * sqrt(max(0, 1 - pow(u, 7))),
};

class Geo {
  constructor() { this.p = []; this.c = []; this.uv = []; this.i = []; this.m = null; }
  vert(x, y, z, c, u, v) {
    if (this.m) { const t = new THREE.Vector3(x, y, z).applyMatrix4(this.m); x = t.x; y = t.y; z = t.z; }
    this.p.push(x, y, z); this.c.push(c[0], c[1], c[2]); this.uv.push(u, v);
  }
  grid(nu, nv, fn) {
    const o = this.p.length / 3;
    for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) this.vert(...fn(i / nu, j / nv), j / nv, i / nu);
    for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) {
      const a = o + i * (nv + 1) + j, b = a + nv + 1;
      this.i.push(a, b, a + 1, b, b + 1, a + 1);
    }
  }
  // a0/a1: lean from vertical at base and tip. curl: extra roll near the tip. cup: radius of the sideways curve.
  petal({ L, W, a0, a1, curl = 0, cup = 1, r0 = 0, y0 = 0, phi = 0, shape = 'round', ruffle = 0, rf = 5, notch = 0, cols, shade = 1, edge = .5, ao = .5, nu = 9, nv = 6, dots = 0, seed = 0 }) {
    const f = SHAPES[shape], cp = cos(phi), sp = sin(phi), line = [];
    let r = r0, y = y0;
    const at = t => 1 - pow(1 - t, 1.7);                       // more rows near the tip keep its outline round
    for (let i = 0; i <= nu; i++) {
      const u = at(i / nu), ds = L * (at((i + 1) / nu > 1 ? 1 : (i + 1) / nu) - u), a = a0 + (a1 - a0) * u + curl * smooth(.55, 1, u);
      line.push([r, y, a]); r += sin(a) * ds; y += cos(a) * ds;
    }
    this.grid(nu, nv, (row, t) => {
      const u = at(row), [r, y, a] = line[Math.round(row * nu)], v = t * 2 - 1, w = W * max(.03, f(u)) * v;
      const wave = ruffle * u * u * (sin(v * rf + seed) + .6 * sin(v * rf * 2.3 + seed * 2.1)) * (.3 + .7 * abs(v));
      const x = cup * sin(w / cup), d = cup * (1 - cos(w / cup)) + wave;
      const k = notch * u * u * abs(sin(v * rf * 1.7 + seed));
      const R = r - cos(a) * d - sin(a) * k * L, Y = y + sin(a) * d - cos(a) * k * L;
      let c = mix(cols[1], cols[0], smooth(.0, .5, u));
      c = mix(c, cols[2], max(smooth(.6, 1, u), edge * pow(abs(v), 4)) * .9);
      if (dots && u > .12 && u < .62 && abs(v) < .7 && sin(u * 71 + seed) * sin(v * 23 + seed * 3 + u * 9) > .45) c = mix(c, rgb('#5a1020'), dots);
      const s = shade * lerp(1 - ao, 1, smooth(0, .6, u)) * (1 - .07 * (1 - abs(v)));
      return [R * cp - x * sp, Y, R * sp + x * cp, c.map(q => q * s)];
    });
  }
  ball(x, y, z, r, c, squash = 1, n = 6) {
    this.grid(n, n + 2, (u, v) => { const a = u * PI, b = v * 2 * PI; return [x + r * sin(a) * cos(b), y + r * cos(a) * squash, z + r * sin(a) * sin(b), c.map(q => q * lerp(1, .6, u))]; });
  }
  tube(pts, r0, r1, c, n = 8, side = 6) {
    const curve = new THREE.CatmullRomCurve3(pts), F = curve.computeFrenetFrames(n), P = curve.getPoints(n);
    this.grid(n, side, (u, v) => {
      const i = Math.round(u * n), a = v * 2 * PI, r = lerp(r0, r1, u), N = F.normals[i], B = F.binormals[i], p = P[i];
      return [p.x + r * (cos(a) * N.x + sin(a) * B.x), p.y + r * (cos(a) * N.y + sin(a) * B.y), p.z + r * (cos(a) * N.z + sin(a) * B.z), c];
    });
  }
  build() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setIndex(this.i); g.computeVertexNormals();
    return g;
  }
}

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const UP = V(0, 1, 0);
const aim = (pos, dir, scale = 1, spin = 0) => new THREE.Matrix4().compose(pos, new THREE.Quaternion().setFromUnitVectors(UP, dir.clone().normalize()).multiply(new THREE.Quaternion().setFromAxisAngle(UP, spin)), V(scale, scale, scale));
const GREEN = [rgb('#4a7434'), rgb('#2f5222'), rgb('#6d9048')];
const calyx = (g, n, L, y = 0) => { for (let i = 0; i < n; i++) g.petal({ L, W: L * .3, a0: 1.5, a1: 1.1, curl: .5, r0: .02, y0: y, phi: i * 2 * PI / n, shape: 'point', cols: GREEN, nu: 5, nv: 2 }); g.ball(0, y - .03, 0, .075, GREEN[0], 1.1); };

/* ---------- the flowers: [head radius, builder] ---------- */

const dense = (g, C, R, n, o) => {
  for (let i = 0; i < n; i++) {
    const t = i / (n - 1);
    g.petal({ cols: C, phi: i * GOLDEN + (R() - .5) * .3, seed: R() * 9, ...o(t, i) });
  }
};
const daisy = (g, C, R, { rings, L, W, disc, seed, dark }) => {
  rings.forEach(([n, len, lean, shade], k) => { for (let i = 0; i < n; i++) {
    const j = R() - .5;
    g.petal({ L: L * len * (1 + j * .1), W, a0: lean, a1: lean + .22 + j * .25, curl: -.12 + j * .3, r0: disc * .72, y0: .02 + k * .025, phi: (i + k * .5 + j * .25) * 2 * PI / n, shape: 'strap', cup: W * 1.8, cols: C, shade: shade * (1 + j * .1), edge: .2, nu: 7, nv: 4, seed: j * 9 });
  } });
  g.ball(0, .0, 0, disc, dark.map(q => q * .5), .38, 8);
  for (let i = 0; i < seed; i++) {
    const t = sqrt((i + .5) / seed), a = i * GOLDEN, r = disc * t;
    g.ball(r * cos(a), .02 + disc * .4 * sqrt(1 - t * t * .9) + R() * .012, r * sin(a), disc * 1.15 / sqrt(seed), mix(dark, C[3] || C[1], pow(t, 3) * .8 + R() * .15), 1.5, 3);
  }
};

const BUILD = {
  rose: [.5, (g, C, R) => {
    calyx(g, 5, .34);
    dense(g, C, R, 34, t => ({ L: lerp(.5, .66, t), W: lerp(.15, .4, pow(t, .8)), a0: lerp(.3, 1.35, t), a1: lerp(-.32, .62, t), curl: lerp(0, 1.25, t * t) + (R() - .5) * .25, cup: lerp(.1, .5, t), r0: lerp(.01, .06, t), y0: lerp(.12, .02, t), ruffle: .022 * t, rf: 3, shade: lerp(.72, 1.05, smooth(0, .6, t)), ao: .62, nu: 11, nv: 10 }));
  }],
  peony: [.66, (g, C, R) => {
    calyx(g, 5, .3);
    dense(g, C, R, 62, t => ({ L: lerp(.42, .8, t), W: lerp(.13, .42, t), a0: lerp(.2, 1.45, t), a1: lerp(-.25, .75, t), curl: lerp(-.3, .2, t), cup: lerp(.14, .5, t), y0: lerp(.12, 0, t), r0: .03, ruffle: lerp(.05, .035, t), rf: 5, notch: .03, shade: lerp(.82, 1.03, t), ao: .68, nu: 9, nv: 10 }));
  }],
  carnation: [.44, (g, C, R) => {
    g.tube([V(0, -.32, 0), V(0, -.1, 0), V(0, .06, 0)], .07, .11, GREEN[0]);
    dense(g, C, R, 46, t => ({ L: lerp(.36, .5, t), W: .2, a0: lerp(0, .9, t), a1: lerp(.1, 1.75, t), curl: (R() - .5) * .5, cup: .5, y0: .04, r0: .02, ruffle: .045, rf: 8, notch: .09, shade: lerp(.75, 1.05, t), edge: .35, ao: .7, nu: 7, nv: 14 }));
  }],
  marigold: [.4, (g, C, R) => {
    g.tube([V(0, -.24, 0), V(0, -.08, 0), V(0, .05, 0)], .05, .13, GREEN[0]);
    dense(g, C, R, 130, t => ({ L: lerp(.2, .42, sqrt(t)), W: .085, a0: lerp(.0, 1.5, t), a1: lerp(.1, 1.5, t), curl: lerp(-.6, .5, t), cup: .1, y0: lerp(.2, .02, t), r0: lerp(0, .04, t), ruffle: .022, rf: 4, notch: .05, shade: lerp(.82, 1.05, t) * (.92 + R() * .16), ao: .72, nu: 6, nv: 5 }));
  }],
  tulip: [.36, (g, C, R) => {
    for (let i = 0; i < 6; i++) { const o = i < 3 ? 0 : 1; g.petal({ L: 1.0, W: .34, a0: 1.25 - o * .1, a1: -.58 + o * .1 + R() * .08, curl: .3, cup: .3, r0: .02, y0: 0, phi: i * 2 * PI / 3 + o * PI / 3, shape: 'oval', cols: C, shade: 1 - o * .12, edge: .3, ao: .25, ruffle: .008, nu: 14, nv: 8, seed: i }); }
    for (let i = 0; i < 6; i++) g.ball(.07 * cos(i), .35, .07 * sin(i), .03, rgb('#2a1c14'), 2.4, 4);
  }],
  lily: [.62, (g, C, R, key) => {
    for (let i = 0; i < 6; i++) { const o = i % 2; g.petal({ L: .98, W: o ? .15 : .22, a0: .35, a1: 1.45, curl: .85 + R() * .3, cup: .32, r0: .03, y0: o * -.01, phi: i * PI / 3, shape: 'point', cols: C, edge: 1, ao: .25, ruffle: .025, rf: 4, dots: key === 'white' ? 0 : .8, nu: 16, nv: 10, seed: i * 1.7 }); }
    for (let i = 0; i < 6; i++) {
      const a = i * PI / 3 + .4, x = cos(a), z = sin(a);
      g.tube([V(0, .1, 0), V(.09 * x, .38, .09 * z), V(.25 * x, .64, .25 * z)], .012, .009, rgb('#c5d49a'), 6, 4);
      g.m = aim(V(.25 * x, .65, .25 * z), V(-z, .15, x)); g.ball(0, 0, 0, .028, rgb('#8a3410'), 2.6, 5); g.m = null;
    }
    g.tube([V(0, .1, 0), V(.01, .4, 0), V(.03, .74, .02)], .018, .014, rgb('#b9cc86'), 6, 5); g.ball(.03, .75, .02, .035, rgb('#8c7b57'), .7, 5);
  }],
  sunflower: [.74, (g, C, R) => {
    calyx(g, 11, .42);
    daisy(g, [...C, rgb('#a5661c')], R, { rings: [[19, 1, 1.42, .8], [19, .93, 1.2, 1]], L: .5, W: .085, disc: .33, seed: 300, dark: rgb('#2b170b') });
  }],
  gerbera: [.52, (g, C, R) => {
    daisy(g, [...C, mix(C[0], rgb('#ffffff'), .25)], R, { rings: [[24, 1, 1.45, .86], [24, .95, 1.3, 1], [20, .42, .95, .95]], L: .42, W: .05, disc: .15, seed: 90, dark: rgb('#3d2a14') });
  }],
  orchid: [.5, (g, C, R) => {
    const face = (L, W, phi, shape, s, y) => g.petal({ L, W, a0: 1.25, a1: 1.5, curl: .3, cup: 1, r0: .02, y0: y, phi, shape, cols: C, shade: s, edge: .3, ao: .25, ruffle: .02, rf: 3, nu: 10, nv: 8, seed: phi });
    [PI / 2, PI / 2 + 2.15, PI / 2 - 2.15].forEach(p => face(.48, .17, p, 'oval', .88, 0));
    [.12, PI - .12].forEach(p => face(.52, .34, p, 'round', 1.03, .03));
    const lip = [mix(C[1], rgb('#a01860'), .5), rgb('#e8b93a'), C[1]];
    g.petal({ L: .3, W: .13, a0: .35, a1: 1.7, curl: .5, cup: .1, r0: .02, y0: .03, phi: -PI / 2, cols: lip, nu: 8, nv: 6, ao: .2 });
    [-1, 1].forEach(s => g.petal({ L: .17, W: .08, a0: .1, a1: .3, cup: .09, r0: .06, y0: .05, phi: -PI / 2 + s * 1.2, cols: lip, nu: 5, nv: 4, ao: .2 }));
    g.ball(0, .13, 0, .045, C[2], 1.6);
  }],
  hydrangea: [.72, (g, C, R) => {
    g.ball(0, .3, 0, .42, GREEN[1], .75, 8);
    for (let i = 0; i < 125; i++) {
      const y = 1 - (i + .5) / 125 * 1.45, r = sqrt(1 - y * y), a = i * GOLDEN, k = .57 + R() * .07, d = V(r * cos(a), y * .85, r * sin(a));
      g.m = aim(d.clone().multiplyScalar(k).add(V(0, .3, 0)), d.add(V(R() - .5, R() - .5, R() - .5).multiplyScalar(.5)), .92 + R() * .25, R() * 6);
      const tint = R(), cc = [mix(C[0], C[1], tint * .7), C[1], C[2]], s = lerp(.62, 1.04, smooth(-.5, .5, y));
      for (let p = 0; p < 4; p++) g.petal({ L: .15, W: .085, a0: 1.3, a1: 1.5, cup: .25, phi: p * PI / 2, cols: cc, shade: s * (p % 2 ? .95 : 1), ao: .3, nu: 4, nv: 4, ruffle: .008 });
      g.ball(0, .012, 0, .018, mix(C[1], rgb('#e8e6b0'), .5), 1, 3); g.m = null;
    }
  }],
  lavender: [.2, (g, C, R) => {
    g.tube([V(0, -.3, 0), V(.01, .4, 0), V(0, .95, 0)], .018, .008, GREEN[0]);
    for (let k = 0; k < 13; k++) for (let i = 0; i < 7; i++) {
      const y = -.02 + k * .078, s = lerp(1, .55, k / 12), a = i * 2 * PI / 7 + k * .5 + R() * .3;
      g.m = aim(V(.045 * s * cos(a), y, .045 * s * sin(a)), V(cos(a), .75, sin(a)), s);
      g.ball(0, .04, 0, .032, C[1], 1.9, 4);
      if (R() > .25) for (let p = 0; p < 3; p++) g.petal({ L: .065, W: .032, a0: .5, a1: 1.5, y0: .08, phi: p * 2.1 + R(), cols: C, nu: 3, nv: 2, ao: .15 });
      g.m = null;
    }
  }],
  gypsophila: [.42, (g, C, R) => {
    for (let b = 0; b < 9; b++) {
      const a = b * GOLDEN, s = .13 + .32 * sqrt(b / 9), e = V(s * cos(a), .42 + R() * .25 - s * .3, s * sin(a));
      g.tube([V(0, -.3, 0), V(e.x * .4, .1, e.z * .4), e], .009, .005, GREEN[2], 5, 4);
      for (let i = 0; i < 6; i++) {
        const d = V(R() - .5, R() * .5, R() - .5).multiplyScalar(.28), q = e.clone().add(d);
        g.tube([e.clone().lerp(V(0, .1, 0), .25), e.clone().lerp(q, .5), q], .005, .004, GREEN[2], 3, 3);
        g.m = aim(q, d.add(V(0, .12, 0)), .85 + R() * .5, R() * 6);
        for (let p = 0; p < 9; p++) g.petal({ L: .052, W: .02, a0: p % 2 ? .5 : 1, a1: 1.3, phi: p * GOLDEN, cols: C, nu: 2, nv: 2, ao: .15 });
        g.m = null;
      }
    }
  }],
  eucalyptus: [.34, (g, C, R) => {
    g.tube([V(0, -.5, 0), V(.03, .2, 0), V(-.02, .95, .02)], .02, .008, rgb('#8a7a58'));
    for (let i = 0; i < 15; i++) {
      const t = i / 14, s = lerp(1.1, .5, t);
      g.petal({ L: .27 * s, W: .14 * s, a0: .8, a1: 1.25 + R() * .3, cup: .5, y0: -.25 + t * 1.18, r0: .01, phi: i * PI / 2 + (i >> 1) * .7 + R() * .4, cols: C, shade: .85 + R() * .25, ao: .25, nu: 6, nv: 4 });
    }
  }],
};
const FILLER = new Set(['lavender', 'gypsophila', 'eucalyptus']);
const DROP = { lavender: -.05, gypsophila: .1, eucalyptus: 0, hydrangea: -.3, tulip: -.15, lily: -.2, orchid: .1 };

/* ---------- materials ---------- */

const canvasTex = (size, draw, repeat = [1, 1], color = false) => {
  const c = Object.assign(document.createElement('canvas'), { width: size, height: size });
  draw(c.getContext('2d'), size, rng(7));
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); t.anisotropy = 4;
  if (color) t.colorSpace = THREE.SRGBColorSpace;
  return t;
};
const fill = (x, s, c) => { x.fillStyle = c; x.fillRect(0, 0, s, s); };
const veins = (x, s, R) => { fill(x, s, '#888'); for (let i = 0; i < 150; i++) { const v = R() * 255 | 0; x.strokeStyle = `rgba(${v},${v},${v},.22)`; x.lineWidth = .5 + R() * 2; x.beginPath(); const a = R() * s; x.moveTo(s / 2 + (a - s / 2) * .5, s); x.quadraticCurveTo(a, s / 2, a + (R() - .5) * 14, 0); x.stroke(); } };
const fibres = (lo, n) => (x, s, R) => { fill(x, s, '#eee'); for (let i = 0; i < n; i++) { const v = lerp(lo, 255, R()) | 0, a = (R() - .5) * 1.2, l = 4 + R() * 16, px = R() * s, py = R() * s; x.strokeStyle = `rgba(${v},${v},${v},.5)`; x.lineWidth = .4 + R(); x.beginPath(); x.moveTo(px, py); x.lineTo(px + l * cos(a), py + l * sin(a)); x.stroke(); } };
const weave = (n, gap) => (x, s, R) => { fill(x, s, gap); const k = s / n; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const h = (i + j) % 2, v = 185 + R() * 65 | 0, g = h ? x.createLinearGradient(0, j * k, 0, j * k + k) : x.createLinearGradient(i * k, 0, i * k + k, 0); g.addColorStop(0, '#555'); g.addColorStop(.5, `rgb(${v},${v},${v})`); g.addColorStop(1, '#555'); x.fillStyle = g; h ? x.fillRect(i * k - 1, j * k + k * .12, k + 2, k * .76) : x.fillRect(i * k + k * .12, j * k - 1, k * .76, k + 2); } };

const glow = (m, k) => { m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb * ${k};`); }; m.customProgramCacheKey = () => 'glow' + k; return m; };
const once = fn => { const m = new Map(); return (...a) => { const k = a.join('/'); if (!m.has(k)) m.set(k, fn(...a)); return m.get(k); }; };
const tex = once(name => ({
  veins: () => canvasTex(256, veins), fibres: () => canvasTex(512, fibres(120, 9000), [5, 2]), paper: () => canvasTex(512, fibres(205, 5000), [4, 2]),
  weave: () => canvasTex(512, weave(32, '#222'), [7, 3]), net: () => canvasTex(256, weave(32, '#000'), [14, 6]), nap: () => canvasTex(256, fibres(90, 7000), [10, 5]),
}[name]()));
const petalMat = once(() => glow(new THREE.MeshPhysicalMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: .62, bumpMap: tex('veins'), bumpScale: .45, sheen: .12, sheenRoughness: .6, sheenColor: new THREE.Color('#ffffff'), specularIntensity: .22 }), '0.09'));
const leafMat = once(() => glow(new THREE.MeshPhysicalMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: .5, bumpMap: tex('veins'), bumpScale: 1.2, specularIntensity: .5 }), '0.04'));
const cloth = once((kind, hex) => {
  const o = { color: hex, side: THREE.DoubleSide, vertexColors: true };
  const P = p => new THREE.MeshPhysicalMaterial({ ...o, ...p }), white = new THREE.Color('#fff'), tint = new THREE.Color(hex);
  return {
    kraft: () => P({ roughness: .88, map: tex('fibres'), bumpMap: tex('fibres'), bumpScale: 1.2, specularIntensity: .3 }),
    matte: () => P({ roughness: .8, bumpMap: tex('paper'), bumpScale: .7, specularIntensity: .35 }),
    satin: () => P({ roughness: .3, sheen: .6, sheenRoughness: .3, sheenColor: tint.clone().lerp(white, .5), specularIntensity: .9, clearcoat: .15, clearcoatRoughness: .4 }),
    organza: () => P({ roughness: .4, transparent: true, opacity: .5, depthWrite: false, bumpMap: tex('net'), bumpScale: 1, sheen: 1, sheenRoughness: .3, sheenColor: white }),
    burlap: () => P({ roughness: 1, map: tex('weave'), bumpMap: tex('weave'), bumpScale: 4, specularIntensity: .1 }),
    velvet: () => P({ roughness: 1, bumpMap: tex('nap'), bumpScale: .8, sheen: 1, sheenRoughness: .35, sheenColor: tint.clone().lerp(white, .3), specularIntensity: .1 }),
    jute: () => P({ roughness: 1, bumpMap: tex('nap'), bumpScale: 4, specularIntensity: .1 }),
  }[kind]();
});
const head = once((type, colour) => {
  const g = new Geo(); BUILD[type][1](g, FLOWERS[type].colors[colour].slice(1).map(rgb), rng(11), colour); return g.build();
});

/* ---------- arranging a bouquet ---------- */

function arrange(design) {
  const R = rng(design.seed * 977 + 5), items = [];
  for (const [t, c, n] of design.stems) for (let i = 0; i < n; i++) items.push({ t, c, r: BUILD[t][0] * (FILLER.has(t) ? .5 : .72), k: R() });
  items.sort((a, b) => a.k - b.k);
  const area = sqrt(items.reduce((s, i) => s + i.r * i.r, 0));
  items.forEach((it, i) => { const q = area * 1.1 * sqrt((i + .5) / items.length) * (FILLER.has(it.t) ? 1.1 : 1), a = i * GOLDEN; it.x = q * cos(a); it.z = q * sin(a); });
  for (let step = 0; step < 90; step++) {                      // settle: flowers push apart and drift inward
    for (const a of items) { a.x *= .985; a.z *= .985; }
    for (let i = 0; i < items.length; i++) for (let j = 0; j < i; j++) {
      const a = items[i], b = items[j], dx = a.x - b.x, dz = a.z - b.z, d = max(.01, sqrt(dx * dx + dz * dz)), gap = a.r + b.r - d;
      if (gap > 0) { const f = gap * .5 / d; a.x += dx * f; a.z += dz * f; b.x -= dx * f; b.z -= dz * f; }
    }
  }
  const wide = max(.75, ...items.map(i => sqrt(i.x * i.x + i.z * i.z) + i.r * .55)), S = wide * 1.25, H = 1.55 + wide * .8;
  for (const it of items) {
    const q = sqrt(it.x * it.x + it.z * it.z), psi = min(1.25, q / S), a = Math.atan2(it.z, it.x);
    it.dir = V(sin(psi) * cos(a), cos(psi), sin(psi) * sin(a));
    it.pos = it.dir.clone().multiplyScalar(S + (DROP[it.t] || 0) + (it.k - .5) * .12).add(V(0, H - S, 0));
    it.dir.add(V(R() - .5, 0, R() - .5).multiplyScalar(.25)).normalize();
    if (it.t === 'orchid') it.dir.add(V(0, 0, .6)).normalize();
    it.spin = it.t === 'orchid' ? (R() - .5) * .5 : R() * 6.28; it.s = .94 + R() * .13;
  }
  return { items, wide, S, H, R };
}

const ruff = (a, h, s) => sin(a * 7 + s) * .5 + sin(a * 13 + s * 2.3 + h) * .3 + sin(a * 23 + s * 5) * .14;

function wrapping(design, { wide, S, H }) {
  const [kind, c] = design.wrap, out = new THREE.Group(), mat = cloth(kind, WRAPS[kind].colors[c][1]);
  const psi = min(1.25, wide / S), rim = S * sin(psi) + .3, yRim = H - S + S * cos(psi) + .1;
  const soft = { satin: .7, organza: .8, velvet: .55, burlap: .6 }[kind] || 1;
  for (let layer = 0; layer < 2; layer++) {
    const g = new Geo(), s = layer * 1.9 + .6;
    g.grid(40, 150, (u, v) => {
      const a = v * 2 * PI, front = .5 + .5 * sin(a), corner = pow(abs(sin(a * 2.5 + s)), soft > .9 ? .8 : 1.6);
      const reach = lerp(1.38, .91, front) + (corner - .5) * .2 - layer * .1, h = u * reach;
      const flare = .2 + (rim - .2) * pow(h, .9) + .14 * smooth(.85, 1.35, h) + layer * .035;
      const amp = .02 + .13 * h * (.7 + soft * .3), r = flare + amp * ruff(a, h * 2, s), t = a;
      const shade = lerp(.55, 1.04, smooth(0, .75, h)) * (1 + .12 * ruff(a, h * 2, s));
      return [r * cos(t), h * yRim + .05, r * sin(t), [shade, shade, shade]];
    });
    out.add(new THREE.Mesh(g.build(), mat));
  }
  const skirt = new Geo();                                       // paper below the tie
  skirt.grid(12, 110, (u, v) => {
    const a = v * 2 * PI, len = .72 + .1 * sin(a * 2.5 + 1), r = .2 + u * .3 + (.015 + u * .09) * ruff(a, u, 3), k = lerp(.6, 1, u);
    return [r * cos(a), .05 - u * len, r * sin(a), [k, k, k]];
  });
  out.add(new THREE.Mesh(skirt.build(), mat));
  return out;
}

function ribbon(design) {
  const [kind, c] = design.ribbon, mat = cloth(kind, RIBBONS[kind].colors[c][1]), g = new Geo(), Z = .27, one = [1, 1, 1];
  const strip = (pts, w, dir, pinch) => {
    const P = new THREE.CatmullRomCurve3(pts.map(p => V(...p))).getPoints(30);
    g.grid(30, 5, (u, v) => { const p = P[Math.round(u * 30)], k = pinch(u) * w * (v - .5), fold = .035 * sin(v * 9) * (1.3 - pinch(u)), s = lerp(.6, 1, pinch(u)); return [p.x + dir[0] * k, p.y + dir[1] * k, p.z + dir[2] * k + fold, [s, s, s]]; });
  };
  if (kind === 'jute') {
    for (let k = 0; k < 4; k++) g.grid(48, 8, (u, v) => { const a = u * 2 * PI, b = v * 2 * PI, r = .245 + .02 * cos(b); return [r * cos(a), -.02 + k * .038 + .02 * sin(b), r * sin(a), one]; });
    for (const s of [-1, 1]) {
      g.tube([V(0, .04, Z), V(s * .28, .2, Z + .13), V(s * .52, .13, Z + .1), V(s * .3, 0, Z + .05), V(0, .04, Z)], .018, .018, one, 28, 7);
      g.tube([V(0, .04, Z), V(s * .13, -.25, Z + .1), V(s * .22, -.72, Z + .12)], .018, .016, one, 16, 7);
    }
    g.ball(0, .04, Z + .01, .045, one);
  } else {
    g.grid(60, 4, (u, v) => { const a = u * 2 * PI, r = .245 + .012 * sin(v * 8 + a * 3); return [r * cos(a), -.06 + v * .2, r * sin(a), one]; });
    const loop = u => lerp(.3, 1, pow(sin(PI * u), .6));
    for (const s of [-1, 1]) {
      strip([[0, .04, Z + .02], [s * .3, .2, Z + .2], [s * .62, .2, Z + .14], [s * .56, .1, Z - .02], [s * .25, .03, Z], [0, .04, Z + .02]], .27, [s * -.18, .98, 0], loop);
      strip([[0, .02, Z + .03], [s * .1, -.3, Z + .16], [s * .24, -.62, Z + .1], [s * .27, -1.02, Z + .19]], .2, [.97, s * .24, 0], u => lerp(.35, 1, smooth(0, .3, u)));
    }
    g.ball(0, .04, Z + .05, .075, one, 1.1, 8);
  }
  return new THREE.Mesh(g.build(), mat);
}

export function makeBouquet(design) {
  const root = new THREE.Group(), lay = arrange(design), own = [], green = new Geo();
  for (const it of lay.items) {
    const m = new THREE.Mesh(head(it.t, it.c), petalMat());
    m.applyMatrix4(aim(it.pos, it.dir, it.s, it.spin)); root.add(m);
    const p = it.pos, back = it.dir.clone().multiplyScalar(-.45).add(p), a = lay.R() * 6.28;
    green.tube([p.clone().addScaledVector(it.dir, -.1), back, V(p.x * .1, .6, p.z * .1), V(-p.x * .05, 0, -p.z * .05), V(-p.x * .2 + cos(a) * .06, -1.05 - it.k * .18, -p.z * .2 + sin(a) * .06)], .034, .045, mix(GREEN[0], GREEN[2], it.k), 14, 6);
    if (!FILLER.has(it.t)) for (let k = 0; k < 3; k++) {          // leaves tucked under each bloom
      green.m = aim(p.clone().addScaledVector(it.dir, -.16), it.dir, 1);
      green.petal({ L: it.r * 1.5 + .1, W: .17, a0: 1.15, a1: 1.35, curl: .35, cup: .4, phi: a + k * 2.1, shape: 'point', cols: GREEN, shade: .7 + lay.R() * .35, ruffle: .015, nu: 8, nv: 4, seed: k }); green.m = null;
    }
  }
  root.add(new THREE.Mesh(green.build(), leafMat()), wrapping(design, lay), ribbon(design));
  root.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; if (!lay.items.length || o.parent !== root || o.material !== petalMat()) own.push(o.geometry); if (o.material.transparent) o.castShadow = false; } });
  root.userData = { width: lay.wide, top: lay.H + .75, free: () => own.forEach(g => g.dispose()) };
  return root;
}

/* ---------- studio: one renderer for the stage, thumbnails and snapshots ---------- */

export class Studio {
  constructor(canvas) {
    const r = this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
    r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.02;
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.setClearColor(0, 0);
    const s = this.scene = new THREE.Scene(), env = new THREE.PMREMGenerator(r);
    s.environment = env.fromScene(new RoomEnvironment(), .04).texture; s.environmentIntensity = .42; env.dispose();
    const key = this.key = new THREE.DirectionalLight('#fff3e2', 3.1); key.position.set(-2.6, 8, 5); key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5; key.shadow.normalBias = .025; key.shadow.bias = -.0004;
    Object.assign(key.shadow.camera, { left: -4, right: 4, top: 4.5, bottom: -4, near: 1, far: 18 });
    const back = new THREE.DirectionalLight('#cfe3ff', 1.1); back.position.set(4, 4, -5);
    this.floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.ShadowMaterial({ opacity: .28 }));
    this.floor.rotation.x = -PI / 2; this.floor.position.y = -1.16; this.floor.receiveShadow = true;
    s.add(key, back, this.floor);
    this.camera = new THREE.PerspectiveCamera(27, 1, .1, 60);
    this.yaw = 0; this.pitch = .5; this.zoom = 1; this.object = null; this.size = [1, 1];
  }
  show(design) { this.drop(); this.object = design ? makeBouquet(design) : null; if (this.object) this.scene.add(this.object); this.draw(); }
  drop() { if (this.object) { this.scene.remove(this.object); this.object.userData.free?.(); this.object = null; } }
  resize(w, h) { this.size = [max(1, w), max(1, h)]; this.renderer.setPixelRatio(min(2, devicePixelRatio || 1)); this.renderer.setSize(...this.size, false); this.draw(); }
  frame(obj, w, h, yaw, pitch, zoom = 1) {
    const u = obj.userData, bottom = u.bottom ?? -1.2, mid = u.mid ?? (u.top + bottom) / 2, half = tanHalf(this.camera.fov);
    const need = max((u.top - bottom) / 2 + .1, (u.width * 1.2 + .14) / (w / h)), d = (need / half + (u.pad ?? u.width * .7)) / zoom;
    this.camera.aspect = w / h; this.camera.position.set(0, mid + d * sin(pitch), d * cos(pitch)); this.camera.lookAt(0, mid, 0); this.camera.updateProjectionMatrix();
    obj.rotation.y = yaw;
  }
  draw() {
    if (this.object) this.frame(this.object, ...this.size, this.yaw, this.pitch, this.zoom);
    this.renderer.render(this.scene, this.camera);
  }
  // Renders something else at a fixed size, returns it as an image, and puts the stage back.
  picture(obj, w, h, yaw = 0, pitch = .5, floor = true) {
    const old = this.object, r = this.renderer;
    if (old) old.visible = false; this.floor.visible = floor;
    this.scene.add(obj); r.setPixelRatio(1); r.setSize(w, h, false); this.frame(obj, w, h, yaw, pitch); r.render(this.scene, this.camera);
    const url = r.domElement.toDataURL('image/webp', .9);
    this.scene.remove(obj); this.floor.visible = true; if (old) old.visible = true;
    if (!this.batching) this.resize(...this.size);
    return url;
  }
  // Several pictures in one go, redrawing the stage once at the end.
  batch(fn) { this.batching = true; try { return fn(); } finally { this.batching = false; this.resize(...this.size); } }
  snapshot(design, w = 520, h = 600) { const b = makeBouquet(design), url = this.picture(b, w, h); b.userData.free(); return url; }
  thumb(type, colour, px = 220) {
    const m = new THREE.Mesh(head(type, colour), petalMat()), g = new THREE.Group(), tall = FILLER.has(type), r = BUILD[type][0];
    g.add(m); m.castShadow = m.receiveShadow = true;
    const up = type === 'tulip';
    if (!tall && !up) m.rotation.x = .25;
    g.userData = tall ? { width: .5, top: 1, bottom: -.3, pad: 0 } : up ? { width: .4, top: 1, bottom: -.05, pad: 0 } : { width: r * .95, top: r * .95 + .2, bottom: -r * .95 + .2, pad: 0 };
    return this.picture(g, px, px, 0, tall || up ? .15 : 1.0, false);
  }
}
const tanHalf = fov => Math.tan(fov * PI / 360);
