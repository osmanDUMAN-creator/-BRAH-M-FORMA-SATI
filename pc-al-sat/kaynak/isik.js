// Sehir isik haritasi: binalarin kapattigi gokyuzu payi ve butun lambalarin isigi bir kere hesaplanir.
// Boylece yuzlerce lamba oyunda hicbir ek yuk getirmez.
import * as THREE from 'three';
import {sehirU} from './malzeme.js';
export function isikHaritasi(kutular, lambalar, icler) {
  const A = sehirU.uAlan.value, W = 384, H = 304, w = W / 2, h = H / 2, gok = new Float32Array(w * h), hf = THREE.DataUtils.toHalfFloat, N = 16;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const x = A.x + (i + .5) / w * A.z, z = A.y + (j + .5) / h * A.w; let t = 0;
    for (let k = 0; k < N; k++) { const a = (k + .5) / N * Math.PI * 2, dx = Math.cos(a), dz = Math.sin(a); let e = 0;
      for (const b of kutular) { const x0 = (b.x0 - x) / dx, x1 = (b.x1 - x) / dx, z0 = (b.z0 - z) / dz, z1 = (b.z1 - z) / dz, a0 = Math.max(Math.min(x0, x1), Math.min(z0, z1)), a1 = Math.min(Math.max(x0, x1), Math.max(z0, z1)); if (a1 > Math.max(0, a0)) e = Math.max(e, b.h / Math.max(.4, a0)); }
      t += 1 / (1 + e * e); } gok[j * w + i] = t / N; }
  const engelli = (x, z, X, Z, y) => { const dx = X - x, dz = Z - z; for (const b of kutular) { if (b.h < y) continue; const x0 = (b.x0 - x) / (dx || 1e-6), x1 = (b.x1 - x) / (dx || 1e-6), z0 = (b.z0 - z) / (dz || 1e-6), z1 = (b.z1 - z) / (dz || 1e-6), a0 = Math.max(Math.min(x0, x1), Math.min(z0, z1)), a1 = Math.min(Math.max(x0, x1), Math.max(z0, z1)); if (a1 > Math.max(0, a0) && a0 < 1 && a1 - Math.max(a0, 0) > .04) return true; } return false; };
  const d1 = new Uint16Array(W * H * 4), d2 = new Uint16Array(W * H * 4), F = new Float32Array(W * H * 3), G = new Float32Array(W * H * 3);
  const yay = (l, F, kutu) => { const R = l.r, i0 = Math.max(0, Math.floor((l.x - R - A.x) / A.z * W)), i1 = Math.min(W - 1, Math.ceil((l.x + R - A.x) / A.z * W)), j0 = Math.max(0, Math.floor((l.z - R - A.y) / A.w * H)), j1 = Math.min(H - 1, Math.ceil((l.z + R - A.y) / A.w * H)), y = l.y ?? 4;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const x = A.x + (i + .5) / W * A.z, z = A.y + (j + .5) / H * A.w, q = Math.hypot(x - l.x, z - l.z); if (q > R) continue; if (kutu && (x < kutu.x0 || x > kutu.x1 || z < kutu.z0 || z > kutu.z1)) continue; if (!kutu && engelli(x, z, l.x, l.z, y)) continue; const e = l.g * y * y / (y * y + q * q) * (1 - (q / R) ** 2) ** 2, k = (j * W + i) * 3; F[k] += l.c[0] * e; F[k + 1] += l.c[1] * e; F[k + 2] += l.c[2] * e; } };
  for (const l of lambalar) yay(l, F); for (const o of icler) for (const l of o.l) yay(l, G, o);
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const q = j * W + i, x = A.x + (i + .5) / W * A.z, z = A.y + (j + .5) / H * A.w;
    const u = Math.min(w - 1.001, Math.max(0, i / 2 - .25)), v = Math.min(h - 1.001, Math.max(0, j / 2 - .25)), a = u | 0, b = v | 0, s = u - a, t = v - b; let g = (gok[b * w + a] * (1 - s) + gok[b * w + a + 1] * s) * (1 - t) + (gok[b * w + w + a] * (1 - s) + gok[b * w + w + a + 1] * s) * t;
    for (const o of icler) if (x > o.x0 && x < o.x1 && z > o.z0 && z < o.z1) g = .05 + .3 * Math.exp(-(o.z1 - z) / 1.6);
    for (let c = 0; c < 3; c++) { d1[q * 4 + c] = hf(F[q * 3 + c]); d2[q * 4 + c] = hf(G[q * 3 + c]); } d1[q * 4 + 3] = hf(g); d2[q * 4 + 3] = hf(1); }
  const T = d => { const t = new THREE.DataTexture(d, W, H, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
  sehirU.uIsik.value = T(d1); sehirU.uIc.value = T(d2);
}
