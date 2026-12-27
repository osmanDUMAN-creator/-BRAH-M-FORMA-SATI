import * as THREE from 'three';
import {ortak, GLSL_GOK, gokKubbe} from './atmosfer.js';
import {pbr, doku, pikseller, DUNYA, SIS} from './malzeme.js';
import y0r from './varlik/y_cim_r.avif';
import y0n from './varlik/y_cim_n.avif';
import y0h from './varlik/y_cim_h.avif';
import y1r from './varlik/y_orman_r.avif';
import y1n from './varlik/y_orman_n.avif';
import y1h from './varlik/y_orman_h.avif';
import y2r from './varlik/y_kum_r.avif';
import y2n from './varlik/y_kum_n.avif';
import y2h from './varlik/y_kum_h.avif';
import y3r from './varlik/y_yol_r.avif';
import y3n from './varlik/y_yol_n.avif';
import y3h from './varlik/y_yol_h.avif';
import y4r from './varlik/y_kaya_r.avif';
import y4n from './varlik/y_kaya_n.avif';
import y4h from './varlik/y_kaya_h.avif';
import cam_r from './varlik/cam_r.avif';
import cam_n from './varlik/cam_n.avif';
import yaprak_r from './varlik/yaprak_r.avif';
import yaprak_n from './varlik/yaprak_n.avif';
import palm_r from './varlik/palm_r.avif';
import palm_n from './varlik/palm_n.avif';
import ot_r from './varlik/ot_r.avif';
import egrelti_r from './varlik/egrelti_r.avif';
import cicek_r from './varlik/cicek_r.avif';
import camkabuk_r from './varlik/camkabuk_r.avif';
import camkabuk_n from './varlik/camkabuk_n.avif';
import kabuk_r from './varlik/kabuk_r.avif';
import kabuk_n from './varlik/kabuk_n.avif';
import palmkabuk_r from './varlik/palmkabuk_r.avif';
import palmkabuk_n from './varlik/palmkabuk_n.avif';
import kaya1_r from './varlik/kaya1_r.avif';
import kaya1_n from './varlik/kaya1_n.avif';
import kaya2_r from './varlik/kaya2_r.avif';
import kaya2_n from './varlik/kaya2_n.avif';
import kaya3_r from './varlik/kaya3_r.avif';
import kaya3_n from './varlik/kaya3_n.avif';
import kutuk_r from './varlik/kutuk_r.avif';
import kutuk_n from './varlik/kutuk_n.avif';
import kaya1_g from './varlik/kaya1.json';
import kaya2_g from './varlik/kaya2.json';
import kaya3_g from './varlik/kaya3.json';
import kutuk_g from './varlik/kutuk.json';

export const sm = (a, b, v) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
export const lerp = (a, b, t) => a + (b - a) * t;
let tohum = 7;
export const rnd = () => { tohum = (tohum + 0x6D2B79F5) | 0; let t = Math.imul(tohum ^ tohum >>> 15, 1 | tohum); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const hs = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
export const gur = (x, y) => { const i = Math.floor(x), j = Math.floor(y), a = sm(0, 1, x - i), b = sm(0, 1, y - j); return lerp(lerp(hs(i, j), hs(i + 1, j), a), lerp(hs(i, j + 1), hs(i + 1, j + 1), a), b); };
const fbm = (x, y) => gur(x, y) * .6 + gur(x * 2.1 + 7, y * 2.1) * .28 + gur(x * 4.3, y * 4.3 + 3) * .12;

export const orman = (x, z) => fbm(x * .055 + 30, z * .055);
export const KULE = {x: 4, z: -32};
export const BASLA = {x: 0, z: 43};
export const FENER = [[-15, 33], [21, 27], [-36, 12], [5, 9], [38, 2], [-31, -20], [33, -26]].map(([x, z]) => ({x, z}));
const YOL = [[BASLA, FENER[0]], [BASLA, FENER[1]], [FENER[0], FENER[2]], [FENER[0], FENER[3]], [FENER[1], FENER[3]], [FENER[1], FENER[4]], [FENER[2], FENER[5]], [FENER[4], FENER[6]], [FENER[3], KULE], [FENER[5], KULE], [FENER[6], KULE]];
export function yolUzak(x, z) {
  x += Math.sin(z * .22) * 1.6; z += Math.sin(x * .19) * 1.6;
  let m = 99;
  for (const [a, b] of YOL) { const dx = b.x - a.x, dz = b.z - a.z, t = Math.min(1, Math.max(0, ((x - a.x) * dx + (z - a.z) * dz) / (dx * dx + dz * dz))); m = Math.min(m, Math.hypot(x - a.x - dx * t, z - a.z - dz * t)); }
  return m;
}
function ham(x, z) {
  const a = Math.atan2(z, x), i = 56 + 4 * Math.sin(a * 3 + 1) + 2.5 * Math.sin(a * 5 + .5) + 1.4 * Math.sin(a * 9) - Math.hypot(x, z);
  let h = -4 + 5 * sm(-13, 13, i) + sm(4, 24, i) * fbm(x * .05 + 9, z * .05 + 4) * 6.5;
  return lerp(h, 9, 1 - sm(5, 25, Math.hypot(x - KULE.x, z - KULE.z)));
}
FENER.forEach(f => { f.y = ham(f.x, f.z); });
export function yuk(x, z) {
  let h = ham(x, z);
  for (const f of FENER) { const d = Math.hypot(x - f.x, z - f.z); if (d < 5) h = lerp(f.y, h, sm(1.5, 5, d)); }
  return h;
}


// --- geometri kurucu: konum/normal/uv/renk biriktirir
export class Kur {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.i = []; }
  k(p, n, u, v, c = 1) { this.p.push(p.x, p.y, p.z); this.n.push(n.x, n.y, n.z); this.u.push(u, v); if (typeof c === 'number') this.c.push(c, c, c); else this.c.push(...c); return this.p.length / 3 - 1; }
  izgara(a, b, f, kapali) { const t = this.p.length / 3; for (let i = 0; i <= a; i++) for (let j = 0; j <= b; j++) f(i / a, j / b); for (let i = 0; i < a; i++) for (let j = 0; j < b; j++) { const q = t + i * (b + 1) + j; this.i.push(q, q + 1, q + b + 1, q + 1, q + b + 2, q + b + 1); } return this; }
  // yol boyunca boru; uv.v uzunlukla gider
  boru(yol, yar, n = 8, uk = 1, vk = .5, c = 1) {
    const V = yol.map(p => new THREE.Vector3(...p)), T = new THREE.Vector3(), A = new THREE.Vector3(), B = new THREE.Vector3(), N = new THREE.Vector3(), P = new THREE.Vector3(), L = [0]; for (let i = 1; i < V.length; i++) L.push(L[i - 1] + V[i].distanceTo(V[i - 1])); const m = V.length - 1;
    return this.izgara(m, n, (s, t) => { const i = Math.round(s * m), a = t * Math.PI * 2; T.subVectors(V[Math.min(m, i + 1)], V[Math.max(0, i - 1)]).normalize(); A.set(Math.abs(T.y) > .9 ? 1 : 0, Math.abs(T.y) > .9 ? 0 : 1, 0).cross(T).normalize(); B.crossVectors(T, A); N.copy(A).multiplyScalar(Math.cos(a)).addScaledVector(B, Math.sin(a)); P.copy(V[i]).addScaledVector(N, yar[i]); this.k(P, N, t * uk, L[i] * vk, c); });
  }
  // bukulen yaprak/dal karti
  kart({p, yon, egim, boy, en, sark = .3, kat = 0, uv = [0, 0, 1, 1], a = 3, b = 2, c0 = 1, c1 = 1, disa, disK = .5}) {
    const S = new THREE.Vector3(Math.cos(yon), 0, -Math.sin(yon)), F = new THREE.Vector3(Math.sin(yon), 0, Math.cos(yon)), q = new THREE.Vector3(...p), P = new THREE.Vector3(), N = new THREE.Vector3(), O = new THREE.Vector3(), nok = []; let x = 0, y = 0;
    for (let i = 0; i <= a; i++) { nok.push([x, y, egim - sark * i / a]); const e = egim - sark * (i + .5) / a; x += Math.cos(e) * boy / a; y += Math.sin(e) * boy / a; }
    return this.izgara(a, b, (s, t) => { const [d, h, e] = nok[Math.round(s * a)], w = (t - .5) * en; P.copy(q).addScaledVector(F, d).addScaledVector(S, w); P.y += h - Math.abs(w) * kat; N.copy(F).multiplyScalar(-Math.sin(e)); N.y = Math.cos(e); if (disa) { O.copy(P).sub(disa).normalize(); N.lerp(O, disK).normalize(); } this.k(P, N, uv[0] + (uv[2] - uv[0]) * t, uv[1] + (uv[3] - uv[1]) * s, c0 + (c1 - c0) * s); });
  }
  geo() { const g = new THREE.BufferGeometry(), F = (a, n) => new THREE.Float32BufferAttribute(a, n); g.setAttribute('position', F(this.p, 3)); g.setAttribute('normal', F(this.n, 3)); g.setAttribute('uv', F(this.u, 2)); g.setAttribute('color', F(this.c, 3)); g.setIndex(this.i); return g; }
}
// Blender'da sadelestirilip normal map'i pisirilen modeller
export function model(j, olcek = 1) {
  const f = (s, T) => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < a.length; i++) a[i] = b.charCodeAt(i); return new T(a.buffer); }, g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(f(j.p, Float32Array), 3)); g.setAttribute('normal', new THREE.BufferAttribute(f(j.n, Float32Array), 3)); g.setAttribute('uv', new THREE.BufferAttribute(f(j.u, Float32Array), 2)); g.setIndex(new THREE.BufferAttribute(f(j.i, Uint16Array), 1)); return g.scale(olcek, olcek, olcek);
}
export const R = u => doku(u, {srgb: true}), NM = u => doku(u), Rb = u => doku(u, {srgb: true, ters: false}), NMb = u => doku(u, {ters: false});
export const isikDoku = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.12, 'rgba(255,255,255,.55)'); r.addColorStop(.4, 'rgba(255,255,255,.14)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
})();
export const hale = (renk, boy, op = 1) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({map: isikDoku, color: renk, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: op, fog: false})); s.scale.setScalar(boy); return s; };


export const engel = [];       // {x, z, r}
const B = 170, KAT = [.42, .36, .3, .34, .3];       // doku yogunlugu (1/m)

function agaclar() {
  const V = (...a) => new THREE.Vector3(...a);
  const cam = tip => { const g = new Kur(), k = new Kur(), H = 7; k.boru([[0, -.3, 0], [.03, .5, 0], [0, 2, .04], [.03, 4.2, 0], [0, H, 0]], [.3, .2, .155, .1, .015], 8, 2, .7);
    for (let i = 0; i < 17; i++) { const t = i / 16, y = .75 + t * 5.6, n = 7 - Math.round(t * 3), L = lerp(2.35, .75, t ** .85); for (let j = 0; j < n; j++) { const a = (j + rnd() * .5) / n * 6.283 + i * 1.9 + tip, l = L * (.8 + rnd() * .35); g.kart({p: [0, y + rnd() * .25, 0], yon: a, egim: lerp(-.12, .75, t) + rnd() * .15, boy: l, en: l * .66, sark: lerp(.55, .3, t), kat: .28, c0: .38, c1: 1.08, disa: V(0, y - 1.4, 0), disK: .45}); } }
    for (let j = 0; j < 3; j++) g.kart({p: [0, 6, 0], yon: j * 1.05, egim: 1.5, boy: 1.35, en: .8, sark: 0, c0: .8, c1: 1.1, disa: V(0, 5, 0)}); return [g.geo(), k.geo()]; };
  const mese = () => { const g = new Kur(), k = new Kur(), uc = []; k.boru([[0, -.4, 0], [.02, .4, 0], [.12, 1.4, .05], [.05, 2.5, .1]], [.44, .27, .21, .17], 9, 2, .6);
    for (let i = 0; i < 6; i++) { const a = i * 1.05 + rnd() * .5, r = 1 + rnd() * .5, y = 3.1 + rnd() * .9, u = [Math.sin(a) * r, y, Math.cos(a) * r]; k.boru([[.08, 1.7 + i * .13, .07], [u[0] * .5, lerp(2.2, y, .5), u[2] * .5], u], [.12, .075, .03], 6, 1, .6); uc.push(u); } uc.push([.05, 4, .1]);
    const m = V(0, 3.1, 0); for (const u of uc) for (let i = 0; i < 17; i++) { const o = V(rnd() - .5, rnd() - .4, rnd() - .5).normalize(), r = .35 + rnd() * .75, p = V(...u).addScaledVector(o, r), d = p.clone().sub(m), dis = Math.min(1, d.length() / 2), a = Math.atan2(d.x, d.z) + (rnd() - .5) * 1.4, e = (rnd() - .2) * 1.2, s = 1.15 + rnd() * .5; p.x -= Math.sin(a) * Math.cos(e) * s / 2; p.z -= Math.cos(a) * Math.cos(e) * s / 2; p.y -= Math.sin(e) * s / 2; const c = lerp(.35, 1.1, dis * (.6 + .4 * sm(1.8, 4.6, p.y))); g.kart({p: [p.x, p.y, p.z], yon: a, egim: e, boy: s, en: s, sark: .5, kat: .12, a: 2, b: 2, c0: c * .85, c1: c, disa: m, disK: .75}); } return [g.geo(), k.geo()]; };
  const palm = () => { const g = new Kur(), k = new Kur(), y = [], r = []; for (let i = 0; i <= 9; i++) { const t = i / 9; y.push([t * t * 1.5, -.3 + t * 5.2, 0]); r.push(lerp(.24, .13, t ** .6) + (i ? 0 : .08)); } k.boru(y, r, 9, 1, .45);
    for (let i = 0; i < 17; i++) { const a = i * 2.4 + rnd() * .3, e = lerp(1.15, -.15, i / 16); g.kart({p: [1.5, 4.85, 0], yon: a, egim: e, boy: 2.7 + rnd() * .5, en: 1.15, sark: 1.5 + rnd() * .3, kat: .35, a: 7, c0: .6, c1: 1.05, disa: V(1.5, 4, 0), disK: .25}); } return [g.geo(), k.geo()]; };
  const ot = () => { const g = new Kur(); for (let i = 0; i < 4; i++) { const h = rnd() * 4 | 0, x = (h & 1) * .5, y = (h >> 1) * .5; g.kart({p: [(rnd() - .5) * .55, -.06, (rnd() - .5) * .55], yon: i * .8 + rnd() * .5, egim: 1.35 + rnd() * .3, boy: .5, en: .85, sark: .25, uv: [x + .005, y + .01, x + .495, y + .49], a: 2, b: 1, c0: .65, c1: 1.5, disa: V(0, -30, 0), disK: .92}); } return g.geo(); };
  const egrelti = () => { const g = new Kur(); for (let i = 0; i < 11; i++) g.kart({p: [0, 0, 0], yon: i * .5712 * 2 + rnd() * .3, egim: 1.15 - rnd() * .5, boy: .85 + rnd() * .35, en: .3, sark: 1.25, kat: .25, uv: i & 1 ? [.03, .01, .47, .99] : [.53, .01, .97, .99], a: 4, c0: .4, c1: 1.1, disa: V(0, -2, 0), disK: .4}); return g.geo(); };
  const cicek = x => { const g = new Kur(); for (let i = 0; i < 4; i++) { const b = .17 + rnd() * .06; g.kart({p: [(rnd() - .5) * .9, .3 + rnd() * .16, (rnd() - .5) * .9], yon: rnd() * 6, egim: .35 + rnd() * .3, boy: b, en: b, sark: .2, uv: [x + .01, .01, x + .49, .99], a: 1, b: 2, kat: -.3}); } return g.geo(); };
  return {cam, mese, palm, ot, egrelti, cicek};
}

export async function dunyaKur(sahne, Q) {
  // --- arazi verisi: yukseklik+normal dokusu, katman agirliklari
  const T = 512, hd = new Uint16Array(T * T * 4), wd = new Uint8Array(T * T * 4), H = new Float32Array(T * T), hf = THREE.DataUtils.toHalfFloat, pos = i => (i + .5) / T * B - B / 2;
  for (let j = 0; j < T; j++) for (let i = 0; i < T; i++) H[j * T + i] = yuk(pos(i), pos(j));
  const a5 = B / T * 2;
  for (let j = 0; j < T; j++) for (let i = 0; i < T; i++) {
    const q = j * T + i, x = pos(i), z = pos(j), y = H[q], gx = (H[j * T + Math.min(T - 1, i + 1)] - H[j * T + Math.max(0, i - 1)]) / a5, gz = (H[Math.min(T - 1, j + 1) * T + i] - H[Math.max(0, j - 1) * T + i]) / a5, l = 1 / Math.hypot(gx, 1, gz);
    hd[q * 4] = hf(y); hd[q * 4 + 1] = hf(-gx * l); hd[q * 4 + 2] = hf(-gz * l);
    if (y < -3.5) { wd[q * 4] = 255; continue; }
    const kum = 1 - sm(1, 1.75, y + (gur(x * .4, z * .4) - .5) * .7), d = yolUzak(x, z) + (gur(x * .9, z * .9) - .5) * 1.1, yol = (1 - sm(.75, 1.75, d)) * sm(.5, 1.4, y), kaya = Math.max(1 - sm(.84, .92, l), (1 - sm(3, 6.5, Math.hypot(x - KULE.x, z - KULE.z) + (gur(x * .5, z * .5) - .5) * 3)) * .8), or = sm(.44, .56, orman(x, z)) * sm(1.8, 2.6, y);
    let k = 1; const al = v => { const s = k * v; k -= s; return s * 255; }; wd[q * 4 + 1] = al(yol); wd[q * 4] = al(kum); wd[q * 4 + 2] = al(kaya); wd[q * 4 + 3] = al(or);
  }
  const vt = (d, f, t) => { const x = new THREE.DataTexture(d, T, T, f, t); x.minFilter = x.magFilter = THREE.LinearFilter; x.needsUpdate = true; return x; }, yt = vt(hd, THREE.RGBAFormat, THREE.HalfFloatType), wt = vt(wd, THREE.RGBAFormat, THREE.UnsignedByteType);
  const D = 1024, ra = new Uint8Array(D * D * 20), na = new Uint8Array(D * D * 20), kat = [[y0r, y0n, y0h], [y1r, y1n, y1h], [y2r, y2n, y2h], [y3r, y3n, y3h], [y4r, y4n, y4h]];
  await Promise.all(kat.map(async (k, i) => { const [r, n, h] = await Promise.all(k.map(pikseller)), o = i * D * D * 4; for (let q = 0, m = D * D; q < m; q++) { const s = q * 4, y = h.data[((q / D | 0) >> 1) * 2048 + ((q % D) >> 1) * 4]; ra[o + s] = r.data[s]; ra[o + s + 1] = r.data[s + 1]; ra[o + s + 2] = r.data[s + 2]; ra[o + s + 3] = y; na[o + s] = n.data[s]; na[o + s + 1] = n.data[s + 1]; na[o + s + 2] = n.data[s + 2]; na[o + s + 3] = y; } }));
  const dizi = (d, s) => { const t = new THREE.DataArrayTexture(d, D, D, 5); t.format = THREE.RGBAFormat; t.colorSpace = s ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t; };
  const un = {uYuk: {value: yt}, uAg: {value: wt}, uRa: {value: dizi(ra, true)}, uNa: {value: dizi(na, false)}, uYer: {value: new THREE.Vector3(0, 0, 14)}};
  const TV = `uniform sampler2D uYuk,uAg; uniform highp sampler2DArray uNa; uniform vec3 uYer; varying vec2 vD; varying vec3 vN;\n`;
  const yerM = yakin => { const m = new THREE.MeshStandardMaterial({roughness: 1}); m.onBeforeCompile = s => {
    Object.assign(s.uniforms, ortak, un);
    s.vertexShader = TV + s.vertexShader.replace('#include <beginnormal_vertex>', `vD=position.xz${yakin ? '+uYer.xy' : ''}; vec4 yn=texture2D(uYuk,vD/${B}.+.5); vN=normalize(vec3(yn.g,sqrt(max(.05,1.-dot(yn.gb,yn.gb))),yn.b)); vec3 objectNormal=vN;`)
      .replace('#include <begin_vertex>', yakin ? `vec3 transformed=vec3(vD.x,yn.r,vD.y);
        { vec4 w=texture2D(uAg,vD/${B}.+.5); float c0=max(0.,1.-w.r-w.g-w.b-w.a); // displacement: gercek geometri yuksekligi
          float d=c0*.07*textureLod(uNa,vec3(vD*${KAT[0]},0.),3.).a+w.a*.08*textureLod(uNa,vec3(vD*${KAT[1]},1.),2.).a+w.r*.035*textureLod(uNa,vec3(vD*${KAT[2]},2.),3.).a+w.g*.11*textureLod(uNa,vec3(vD*${KAT[3]},3.),1.5).a+w.b*.34*textureLod(uNa,vec3(vD*${KAT[4]},4.),2.).a;
          vec2 k=abs(position.xz); transformed.y+=d*(1.-smoothstep(uYer.z-3.,uYer.z-.5,max(k.x,k.y)))+.006; }` : `vec3 transformed=vec3(vD.x,yn.r,vD.y);`);
    s.fragmentShader = `precision highp sampler2DArray;\n` + TV.replace('uniform highp sampler2DArray uNa;', 'uniform highp sampler2DArray uNa,uRa;') + s.fragmentShader.replace('void main() {', `${GLSL_GOK}
      float hs(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float gr(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+1.),f.x),f.y); }
      vec3 zN; float zR;
      void main() {${yakin ? '' : ' if(uYer.z>0.){ vec2 k=abs(vD-uYer.xy); if(max(k.x,k.y)<uYer.z-1.) discard; }'}`)
      .replace('#include <map_fragment>', `{ vec4 w=texture2D(uAg,vD/${B}.+.5); float ag[5]; ag[0]=max(0.,1.-w.r-w.g-w.b-w.a); ag[1]=w.a; ag[2]=w.r; ag[3]=w.g; ag[4]=w.b; float kt[5]; kt[0]=${KAT[0]}; kt[1]=${KAT[1]}; kt[2]=${KAT[2]}; kt[3]=${KAT[3]}; kt[4]=${KAT[4]};
        vec2 dx=dFdx(vD),dy=dFdy(vD); vec4 ra[5],na[5]; float bw[5]; float mx=0.; float uzk=smoothstep(12.,45.,length(vViewPosition));
        for(int i=0;i<5;i++){ bw[i]=0.; if(ag[i]>.01){ vec2 q=vD*kt[i]; ra[i]=textureGrad(uRa,vec3(q,float(i)),dx*kt[i],dy*kt[i]); na[i]=textureGrad(uNa,vec3(q,float(i)),dx*kt[i],dy*kt[i]);
          vec2 q2=mat2(.8,.6,-.6,.8)*q*.27+.37; float mk=.35+uzk*.35; ra[i].rgb=mix(ra[i].rgb,textureGrad(uRa,vec3(q2,float(i)),dx*kt[i]*.27,dy*kt[i]*.27).rgb,mk); bw[i]=ag[i]+ra[i].a*.55*min(1.,ag[i]*4.); mx=max(mx,bw[i]); } }
        vec3 c=vec3(0.); vec2 nn=vec2(0.); float rg=0.,tw=0.; for(int i=0;i<5;i++) if(bw[i]>0.){ float b=max(0.,bw[i]-mx+.22); vec3 rk=ra[i].rgb; if(i==0) rk=pow(rk,vec3(1.1))*vec3(.74,1.08,.4); if(i==1) rk*=vec3(.8,.78,.62); if(i==2) rk*=vec3(1.5,1.32,1.02); if(i==3) rk*=vec3(1.05,.92,.75); c+=rk*b; nn+=(na[i].rg*2.-1.)*b; rg+=na[i].b*b; tw+=b; }
        c/=tw; nn/=tw; rg/=tw; float mk=gr(vD*.11)*.6+gr(vD*.37)*.4; c*=.72+.56*mk; c=mix(c,c*vec3(1.18,1.02,.7),gr(vD*.06+9.)*.6*(1.-w.r));
        float isl=1.-smoothstep(.12,.62,vW3.y+(mk-.5)*.3); c*=mix(1.,.42,isl); rg=mix(rg,.16,isl*.9); nn*=mix(1.15,.35,isl);
        zR=clamp(rg,.06,1.); vec3 g=normalize(vN); zN=normalize(g+vec3(nn.x,0.,-nn.y)*1.1); diffuseColor.rgb=c; }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=zR;').replace('#include <normal_fragment_maps>', 'normal=normalize((viewMatrix*vec4(zN,0.)).xyz);').replace('#include <opaque_fragment>', SIS).replace('varying vec2 vD;', 'varying vec2 vD;');
    s.vertexShader = 'varying vec3 vW3;\n' + s.vertexShader.replace('#include <project_vertex>', 'vW3=transformed;\n#include <project_vertex>'); s.fragmentShader = s.fragmentShader.replace('varying vec2 vD;', 'varying vec2 vD; varying vec3 vW3;');
  }; m.customProgramCacheKey = () => 'yer' + yakin; return m; };
  const N = 226, g = new THREE.PlaneGeometry(B, B, N, N).rotateX(-Math.PI / 2), P = g.attributes.position; for (let i = 0; i < P.count; i++) P.setY(i, yuk(P.getX(i), P.getZ(i))); g.computeBoundingSphere();
  const yer = new THREE.Mesh(g, yerM(false)); yer.receiveShadow = yer.castShadow = true; sahne.add(yer);
  const yk = new THREE.Mesh(new THREE.PlaneGeometry(28, 28, 210, 210).rotateX(-Math.PI / 2), yerM(true)); yk.receiveShadow = true; yk.frustumCulled = false; sahne.add(yk);

  // --- deniz
  const deniz = new THREE.Mesh(new THREE.PlaneGeometry(1400, 1400).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({uniforms: {...ortak, ...un}, transparent: true, depthWrite: false,
    vertexShader: 'varying vec3 w; void main(){ w=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }',
    fragmentShader: `varying vec3 w; uniform sampler2D uYuk; ${GLSL_GOK}
      float h2(vec2 p){ p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*7.3+p.y*3.1); }
      vec3 nd(vec2 p){ vec2 i=floor(p),f=fract(p),u=f*f*(3.-2.*f),du=6.*f*(1.-f); float a=h2(i),b=h2(i+vec2(1,0)),c=h2(i+vec2(0,1)),d=h2(i+1.); return vec3(a+(b-a)*u.x+(c-a)*u.y+(a-b-c+d)*u.x*u.y, du*(vec2(b-a,c-a)+(a-b-c+d)*u.yx)); }
      void main(){ vec2 p=w.xz,uv=p/${B}.+.5; float der=5.; if(all(greaterThan(uv,vec2(.005)))&&all(lessThan(uv,vec2(.995)))) der=-texture2D(uYuk,uv).r; if(der<-.12) discard;
        vec3 r=w-cameraPosition; float uz=length(r); vec3 v=-r/uz; vec2 e=vec2(0.);
        for(int i=0;i<4;i++){ float a=float(i)*1.3+.4,k=.35+float(i)*.33; vec2 d=vec2(cos(a),sin(a)); e+=d*cos(dot(p,d)*k+uT*sqrt(9.8*k)*.55)*k*.055; }
        mat2 R=mat2(.8,.6,-.6,.8); vec2 q=p*.9; float am=.09; for(int i=0;i<4;i++){ vec3 n=nd(q+uT*vec2(.5,.35)*(1.+float(i)*.4)*(i%2==0?1.:-1.)); e+=n.yz*am*exp(-uz*.012*float(i)); q=R*q*2.1; am*=.72; }
        float sig=smoothstep(0.,1.6,der); e*=mix(.45,1.,sig)*mix(1.,.45,smoothstep(20.,160.,uz)); vec3 n=normalize(vec3(-e.x,1.,-e.y)); float nv=max(dot(n,v),.02), F=.02+.98*pow(1.-nv,5.); F=min(F,.75);
        vec3 rf=reflect(-v,n); rf.y=abs(rf.y)+.01; vec3 yan=gokAl(normalize(rf)); vec3 is=uGunesR*max(uGunes.y,0.)*.32+uAyR*uAy.y*.32+uAmb;
        float yol=max(der,0.)/max(v.y,.25); vec3 su=vec3(.004,.045,.06)*is*1.3+vec3(.02,.16,.15)*is*exp(-yol*.7)*.55; su+=vec3(.03,.16,.12)*uGunesR*pow(max(dot(-v,uGunes),0.),3.)*max(0.,e.x*.5+.12)*.6;
        vec3 c=mix(su,yan,F); vec3 h1=normalize(v+uGunes),h2_=normalize(v+uAy); c+=uGunesR*pow(max(dot(n,h1),0.),520.)*22.*step(0.,uGunes.y+.03)*F*3.+uAyR*pow(max(dot(n,h2_),0.),380.)*16.;
        float kn=nd(p*2.3+uT*.3).x*.6+nd(p*6.1-uT*.4).x*.4, dal=sin(der*5.2+uT*1.1+nd(p*.35).x*5.); float kop=smoothstep(.55,1.,dal)*(1.-smoothstep(.05,1.25,der))*smoothstep(.3,.62,kn)+(1.-smoothstep(.0,.2,der))*smoothstep(.2,.5,kn);
        c=mix(c,vec3(.75)*(is*.5+uAmb*.4),clamp(kop,0.,1.)*.85); float al=clamp(max(1.-exp(-yol*1.15),max(F,kop)),0.,1.)*smoothstep(-.12,.05,der);
        gl_FragColor=vec4(hava(c,r),al); }`})); deniz.renderOrder = 1; sahne.add(deniz);
  const gok = gokKubbe(); sahne.add(gok);

  // --- bitkiler: 47 m'lik hucrelere bolunur, kamera disindakiler cizilmez
  const A = agaclar(), otlar = [], hepsi = [];
  const doldur = (parcalar, n, kosul, olcek, r = 0, {golge = true, renk = () => [1, 1, 1], egim = 0, bat = .05} = {}) => {
    const h = {}; let k = 0; const q = new THREE.Quaternion(), e = new THREE.Euler(), m = new THREE.Matrix4();
    for (let d = 0; k < n && d < n * 50; d++) {
      const x = (rnd() - .5) * 124, z = (rnd() - .5) * 124; if (Math.hypot(x, z) > 64) continue; const y = yuk(x, z);
      if (y < .25 || !kosul(x, y, z) || Math.hypot(x - KULE.x, z - KULE.z) < 6.5 || Math.hypot(x - BASLA.x, z - BASLA.z) < (r ? 9 : 1.5) || FENER.some(f => Math.hypot(x - f.x, z - f.z) < (r ? 4.2 : 1.1))) continue;
      const s = olcek * (.72 + rnd() * .6); if (r && engel.some(o => Math.hypot(x - o.x, z - o.z) < o.r + r * s + 1.3)) continue;
      (h[((x + 70) / 47 | 0) + ((z + 70) / 47 | 0) * 9] ||= []).push([m.compose(new THREE.Vector3(x, y - bat * s, z), q.setFromEuler(e.set((rnd() - .5) * egim, rnd() * 6.3, (rnd() - .5) * egim)), new THREE.Vector3(s, s * (.9 + rnd() * .25), s)).clone(), renk(x, z)]); if (r) engel.push({x, z, r: r * s}); k++;
    }
    const l = []; for (const v of Object.values(h)) for (const [geo, mat] of parcalar) { const im = new THREE.InstancedMesh(geo, mat, v.length), c = new THREE.Color(); v.forEach(([M, R], i) => { im.setMatrixAt(i, M); im.setColorAt(i, c.setRGB(...R)); }); im.castShadow = golge; im.receiveShadow = true; im.computeBoundingSphere(); sahne.add(im); l.push(im); hepsi.push(im); } return l;
  };
  const ton = (a = .8, b = .35) => () => { const s = a + rnd() * b, w = rnd() * .25; return [s * (1 + w), s, s * (1 - w)]; };
  const cM = pbr({r: R(cam_r), n: NM(cam_n), kart: 1, ruzgar: .003, gecir: .5, soluk: 1, vertexColors: true, roughness: .78}), ckM = pbr({r: R(camkabuk_r), n: NM(camkabuk_n), ruzgar: .003, soluk: 1, vertexColors: true}), yM = pbr({r: R(yaprak_r), n: NM(yaprak_n), kart: 1, ruzgar: .0035, gecir: .8, soluk: 1, vertexColors: true, roughness: .62}), kM = pbr({r: R(kabuk_r), n: NM(kabuk_n), ruzgar: .0035, soluk: 1, vertexColors: true}), pM = pbr({r: R(palm_r), n: NM(palm_n), kart: 1, ruzgar: .0045, gecir: .7, soluk: 1, vertexColors: true, roughness: .55}), pkM = pbr({r: R(palmkabuk_r), n: NM(palmkabuk_n), ruzgar: .0045, soluk: 1, vertexColors: true, color: '#b8a48c'});
  const cift = ([a, b], x, y) => [[a, x], [b, y]], or = orman;
  for (const t of [0, 2]) doldur(cift(A.cam(t), cM, ckM), 62, (x, y, z) => y > 2 && yolUzak(x, z) > 3 && or(x, z) > .47, 1.05, .4, {renk: ton()});
  for (let t = 0; t < 2; t++) doldur(cift(A.mese(), yM, kM), 27, (x, y, z) => y > 1.7 && yolUzak(x, z) > 2.8 && or(x, z) < .56, 1.15, .42, {renk: ton(.85, .4)});
  doldur(cift(A.palm(), pM, pkM), 26, (x, y, z) => y > .6 && y < 1.5 && yolUzak(x, z) > 2.5, 1.1, .32, {renk: ton()});
  const kayaM = [[kaya1_g, kaya1_r, kaya1_n], [kaya2_g, kaya2_r, kaya2_n], [kaya3_g, kaya3_r, kaya3_n]].map(([g, r, n]) => [model(g, .95), pbr({r: Rb(r), n: NMb(n), soluk: 1})]);
  kayaM.forEach((k, i) => doldur([k], [22, 26, 26][i], (x, y, z) => yolUzak(x, z) > 2.1 && (i || y < 2.2), [1.05, .85, .9][i], .72, {bat: .2, egim: .25, renk: ton(.8, .35)}));
  doldur([[model(kutuk_g, .8), pbr({r: Rb(kutuk_r), n: NMb(kutuk_n), soluk: 1})]], 11, (x, y, z) => y > 2 && yolUzak(x, z) > 2.2, .9, .7, {bat: .12});
  const oM = pbr({r: R(ot_r), kart: 1, ruzgar: .5, gecir: .7, vertexColors: true, roughness: .75}), eM = pbr({r: R(egrelti_r), kart: 1, ruzgar: .12, gecir: .6, vertexColors: true, roughness: .7}), ciM = pbr({r: R(cicek_r), kart: 1, ruzgar: .5, gecir: .5, vertexColors: true, roughness: .6});
  const cay = (x, y, z) => y > 1.45 && yolUzak(x, z) > 1.45, otR = (x, z) => { const k = gur(x * .06 + 9, z * .06 + 9), s = .75 + rnd() * .5; return [s * lerp(.8, 1.3, k), s * 1.02, s * lerp(.65, .55, k)]; };
  for (let t = 0; t < 4; t++) otlar.push(...doldur([[A.ot(), oM]], 5200, (x, y, z) => cay(x, y, z) && gur(x * .3, z * .3) > .22 && (or(x, z) < .52 || rnd() < .3), [1.05, 1.35, .95, 1.2][t], 0, {golge: false, renk: otR}));
  doldur([[A.egrelti(), eM]], 420, (x, y, z) => cay(x, y, z) && or(x, z) > .46, .85, 0, {golge: false, renk: ton()});
  for (let i = 0; i < 2; i++) doldur([[A.cicek(i * .5), ciM]], 230, (x, y, z) => cay(x, y, z) && yolUzak(x, z) < 7 && or(x, z) < .54, .72, 0, {golge: false});

  // ates bocekleri
  const fb = [], ff = []; for (let i = 0; i < 260; i++) { const x = (rnd() - .5) * 100, z = (rnd() - .5) * 100, y = yuk(x, z); if (y > 1.3) { fb.push(x, y + .5 + rnd() * 2, z); ff.push(rnd() * 100); } }
  const fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.Float32BufferAttribute(fb, 3)); fg.setAttribute('f', new THREE.Float32BufferAttribute(ff, 1));
  sahne.add(new THREE.Points(fg, new THREE.ShaderMaterial({uniforms: {...ortak, m: {value: isikDoku}}, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'attribute float f; uniform float uT; varying float a; void main(){ vec3 p=position+vec3(sin(uT*.6+f),sin(uT*.9+f*2.)*.5,cos(uT*.5+f*3.))*1.1; a=smoothstep(-.1,1.,sin(uT*1.6+f*5.)); vec4 v=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*v; gl_PointSize=min(40.,260./-v.z); }',
    fragmentShader: 'uniform sampler2D m; uniform float uYildiz; varying float a; void main(){ gl_FragColor=vec4(vec3(1.,.85,.35)*texture2D(m,gl_PointCoord).a*a*uYildiz*2.2,1.); }'})));
  return {yer, yk, otlar, deniz, gok, un, kayaM, hepsi};
}
