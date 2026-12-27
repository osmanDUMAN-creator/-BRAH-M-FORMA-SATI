// Iskeletli insanlar. Kemiklerin durus ekseni dunya eksenidir; her uzuv icin yalnizca "hangi yone baksin" yazilir.
import * as THREE from 'three';
import {coz64, lerp} from './geo.js';
import {doku, insanM} from './malzeme.js';
import oj from './varlik/i_oyuncu.json'; import aj from './varlik/i_adam.json'; import dj from './varlik/i_dede.json'; import uj from './varlik/i_usta.json'; import bj from './varlik/i_bey.json'; import kj from './varlik/i_kiz.json'; import hj from './varlik/i_hanim.json';
import or from './varlik/i_oyuncu_r.avif'; import ar from './varlik/i_adam_r.avif'; import dr from './varlik/i_dede_r.avif'; import ur from './varlik/i_usta_r.avif'; import br from './varlik/i_bey_r.avif'; import kr from './varlik/i_kiz_r.avif'; import hr from './varlik/i_hanim_r.avif';
import on from './varlik/i_oyuncu_n.avif'; import an from './varlik/i_adam_n.avif'; import dn from './varlik/i_dede_n.avif'; import un from './varlik/i_usta_n.avif'; import bn from './varlik/i_bey_n.avif'; import kn from './varlik/i_kiz_n.avif'; import hn from './varlik/i_hanim_n.avif';
const V = THREE.Vector3, Q = THREE.Quaternion, SRC = {o: [oj, or, on], a: [aj, ar, an], d: [dj, dr, dn], u: [uj, ur, un], b: [bj, br, bn], k: [kj, kr, kn], h: [hj, hr, hn]}, G = {};
function yukle(k) {
  if (G[k]) return G[k]; const [j, r, n] = SRC[k], b = coz64(j.b), N = j.n, g = new THREE.BufferGeometry(), P = new Float32Array(N * 3), M = new Float32Array(N * 3), B = new Float32Array(N), U = new Float32Array(N * 2), i8 = new Int8Array(b, 0, N * 4), si = new Uint8Array(b, N * 4, N * 4), sw = new Uint8Array(b, N * 8, N * 4), p = new Uint16Array(b.slice(N * 12, N * 18)), u = new Uint16Array(b.slice(N * 18, N * 22)), I = new Uint16Array(b.slice(N * 22, N * 22 + j.i * 2));
  for (let i = 0; i < N; i++) { for (let q = 0; q < 3; q++) { P[i * 3 + q] = j.lo[q] + p[i * 3 + q] / 65535 * j.bo[q]; M[i * 3 + q] = i8[i * 4 + q] / 127; } B[i] = i8[i * 4 + 3]; U[i * 2] = u[i * 2] / 65535; U[i * 2 + 1] = u[i * 2 + 1] / 65535; }
  const W = new Float32Array(N * 4); for (let i = 0; i < N; i++) { const t = sw[i * 4] + sw[i * 4 + 1] + sw[i * 4 + 2] + sw[i * 4 + 3] || 1; for (let q = 0; q < 4; q++) W[i * 4 + q] = sw[i * 4 + q] / t; }
  const F = (a, n) => new THREE.BufferAttribute(a, n); g.setAttribute('position', F(P, 3)); g.setAttribute('normal', F(M, 3)); g.setAttribute('uv', F(U, 2)); g.setAttribute('bolge', F(B, 1)); g.setAttribute('skinIndex', F(new Uint16Array(si), 4)); g.setAttribute('skinWeight', F(W, 4)); g.setIndex(F(I, 1)); g.boundingSphere = new THREE.Sphere(new V(0, 1, 0), 1.6);
  return G[k] = {g, kem: j.kem, r: doku(r, {srgb: true}), n: doku(n), boy: j.lo[1] + j.bo[1]};
}
export const insanlarYukle = () => Object.keys(SRC).forEach(yukle);
const t1 = new V(), t2 = new V(), q1 = new Q(), q2 = new Q(), X = new V(1, 0, 0), Yk = new V(0, 1, 0), Zk = new V(0, 0, 1);
export class Insan {
  constructor(tur, {ust = [1, 1, 1], alt = [1, 1, 1], sac = [1, 1, 1]} = {}) {
    const S = this.S = yukle(tur), pl = S.kem.find(k => k[0] === 'pelvis'), un = {uUst: {value: new THREE.Vector3(...ust)}, uAlt: {value: new THREE.Vector3(...alt)}, uSac: {value: new THREE.Vector3(...sac)}, uBel: {value: pl[3] + (tur === 'k' || tur === 'h' ? .1 : .05)}};
    this.un = un; this.k = {}; const L = S.kem.map(([ad, u, x, y, z]) => { const b = new THREE.Bone(); b.name = ad; const p = u < 0 ? [0, 0, 0] : S.kem[u].slice(2); b.position.set(x - p[0], y - p[1], z - p[2]); this.k[ad] = b; return b; }); S.kem.forEach(([, u], i) => { if (u >= 0) L[u].add(L[i]); });
    S.ters ??= S.kem.map(([, , x, y, z]) => new THREE.Matrix4().makeTranslation(-x, -y, -z));
    this.m = new THREE.SkinnedMesh(S.g, insanM(S.r, S.n, un)); this.m.add(L[0]); this.m.bind(new THREE.Skeleton(L, S.ters), new THREE.Matrix4()); this.m.castShadow = this.m.receiveShadow = true; this.g = new THREE.Group(); this.g.add(this.m); this.p0 = L[0].position.clone(); this.boy = S.boy;
    const y = n => new V(...S.kem.find(k => k[0] === n).slice(2)); this.d = {}; for (const s of 'lr') for (const [a, b] of [['upperarm', 'lowerarm'], ['lowerarm', 'hand'], ['thigh', 'calf'], ['calf', 'foot']]) this.d[a + s] = y(`${b}_${s}`).sub(y(`${a}_${s}`)).normalize();
    this.faz = Math.random() * 6; this.t = Math.random() * 20; this.hiz = 0; this.tut = 0; this.konus = 0; this.otur = 0; this.bakis = 0;
  }
  uzuv(a, b, s, dx, dy, dz, ex, ey, ez) { q1.setFromUnitVectors(this.d[a + s], t1.set(dx, dy, dz).normalize()); q2.setFromUnitVectors(this.d[b + s], t2.set(ex, ey, ez).normalize()); this.k[`${a}_${s}`].quaternion.copy(q1); this.k[`${b}_${s}`].quaternion.copy(q1).invert().multiply(q2); return q2; }
  guncelle(dt, hiz = 0) {
    this.t += dt; this.hiz += (hiz - this.hiz) * Math.min(1, dt * 9); const w = Math.min(1, this.hiz / 1.4), kos = Math.max(0, Math.min(1, (this.hiz - 2) / 2.6)); this.faz += this.hiz * dt * lerp(4.3, 2.75, kos) * 1.75 / this.boy; const k = this.k, t = this.t, o = this.otur, ks = this.konus;
    for (const [s, e] of [['l', 0], ['r', Math.PI]]) {
      const f = this.faz + e, a = Math.sin(f) * lerp(.42, .78, kos) * w + kos * .12, d = (.06 + Math.max(0, Math.cos(f)) ** 1.3 * lerp(.85, 1.5, kos) * w), sx = s === 'l' ? 1 : -1; let A = lerp(a, 1.5, o), B = lerp(a - d, .05, o);
      const bq = this.uzuv('thigh', 'calf', s, sx * lerp(.03, .13, o), -Math.cos(A), Math.sin(A), sx * .02, -Math.cos(B), Math.sin(B)); q1.copy(bq).invert(); this.k['foot_' + s].quaternion.copy(q1).multiply(q2.setFromAxisAngle(X, Math.max(-.2, -B * .9) * w * (1 - o))); 
      const ka = -Math.sin(f) * lerp(.38, .85, kos) * w + .04 + Math.sin(t * 1.1 + e) * .02, kd = lerp(.18, 1.45, kos) * w + .12; let ux = sx * (.2 - kos * .02), uy = -Math.cos(ka), uz = Math.sin(ka), lx = sx * lerp(.08, -.12, kos), ly = -Math.cos(ka + kd), lz = Math.sin(ka + kd);
      if (this.tut) { const T = this.tut; ux = lerp(ux, sx * .3, T); uy = lerp(uy, -.95, T); uz = lerp(uz, .18, T); lx = lerp(lx, -sx * .16, T); ly = lerp(ly, -.08, T); lz = lerp(lz, 1, T); }
      if (o) { ux = lerp(ux, sx * .22, o); uy = lerp(uy, -.9, o); uz = lerp(uz, .35, o); lx = lerp(lx, -sx * .25, o); ly = lerp(ly, -.35, o); lz = lerp(lz, .9, o); }
      if (ks) { const j = ks * (s === 'l' ? .55 + .45 * Math.sin(t * 2.1) : .5 + .5 * Math.sin(t * 1.7 + 2)); uz = lerp(uz, .35, j); lx = lerp(lx, sx * (.25 + .2 * Math.sin(t * 4.1 + e)), j); ly = lerp(ly, .25 + .25 * Math.sin(t * 3.3 + e), j); lz = lerp(lz, .85, j); }
      this.uzuv('upperarm', 'lowerarm', s, ux, uy, uz, lx, ly, lz);
    }
    k.pelvis.position.set(this.p0.x, this.p0.y + (Math.abs(Math.cos(this.faz)) - .6) * lerp(.035, .075, kos) * w - o * (this.p0.y - .54), this.p0.z); k.pelvis.quaternion.setFromAxisAngle(Yk, Math.sin(this.faz) * -.1 * w);
    const n = Math.sin(t * 1.6) * .012; k.spine_01.quaternion.setFromAxisAngle(X, lerp(.03 * w, .2, kos) + o * -.08 + this.tut * -.05); k.spine_02.quaternion.setFromAxisAngle(Yk, Math.sin(this.faz) * .16 * w); k.spine_03.quaternion.setFromAxisAngle(X, n); k.neck_01.quaternion.setFromAxisAngle(X, -kos * .12 - n);
    k.head.quaternion.setFromAxisAngle(Yk, this.bakis + Math.sin(t * .43) * .16 * (1 - w) * (1 - ks)).multiply(q1.setFromAxisAngle(X, ks * Math.sin(t * 3.1) * .05)); this.m.visible = true;
  }
}
