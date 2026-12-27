import * as THREE from 'three';
import {sm, lerp, rnd, yuk, yolUzak, KULE, BASLA, FENER, ortak, parca, birlestir, malz, hale, isikDoku, engel, AY, dunyaKur} from './dunya.js';
import {giris, girisOku} from './kontrol.js';
import {ses, sesBaslat, sesDegis, muzik} from './ses.js';

const $ = id => document.getElementById(id), V = THREE.Vector3;
let cizer;
try { cizer = new THREE.WebGLRenderer({canvas: $('c'), antialias: true, powerPreference: 'high-performance'}); }
catch (e) { $('yazi').textContent = 'Bu bilgisayarda 3D (WebGL) kapalı. Chrome ayarlarından donanım hızlandırmayı açıp sayfayı yenile.'; $('basla').hidden = true; throw e; }
cizer.toneMapping = THREE.ACESFilmicToneMapping; cizer.toneMappingExposure = 1.15;
cizer.shadowMap.enabled = true; cizer.shadowMap.type = THREE.PCFShadowMap;
const sahne = new THREE.Scene(), kam = new THREE.PerspectiveCamera(55, 1, .1, 900);
sahne.fog = new THREE.Fog('#2c3f78', 34, 150);
let pr = Math.min(devicePixelRatio, 1.5);
const boyut = () => { cizer.setPixelRatio(pr); cizer.setSize(innerWidth, innerHeight, false); kam.aspect = innerWidth / innerHeight; kam.fov = kam.aspect < 1 ? 72 : 55; kam.updateProjectionMatrix(); };
addEventListener('resize', boyut); boyut();

const gokIsik = new THREE.HemisphereLight('#7f9be8', '#3a3a5e', 1.5); sahne.add(gokIsik);
const ay = new THREE.DirectionalLight('#a9c0ff', 2.1); ay.castShadow = true; ay.shadow.mapSize.set(2048, 2048); ay.shadow.bias = -.0006; ay.shadow.normalBias = .06;
Object.assign(ay.shadow.camera, {left: -34, right: 34, top: 34, bottom: -34, near: 1, far: 140}); sahne.add(ay, ay.target);
const D = dunyaKur(sahne);

// --- fenerler
const camM = () => new THREE.MeshBasicMaterial({color: '#33406e', toneMapped: false});
const direk = birlestir([parca(new THREE.CylinderGeometry(.55, .75, .4, 7), '#5c5e74', {p: [0, .15, 0], ust: '#8f91a6'}), parca(new THREE.CylinderGeometry(.09, .13, 3, 6), '#4a3227', {p: [0, 1.7, 0], ust: '#6f4c37'}),
  parca(new THREE.BoxGeometry(1.05, .12, .12), '#5a3d2e', {p: [.35, 3.1, 0]}), parca(new THREE.BoxGeometry(.7, .08, .08), '#5a3d2e', {p: [.3, 2.85, 0], r: [0, 0, .6]}),
  parca(new THREE.ConeGeometry(.36, .3, 6), '#2b2f4a', {p: [.75, 2.82, 0]}), parca(new THREE.CylinderGeometry(.24, .27, .08, 6), '#2b2f4a', {p: [.75, 2.12, 0]})]);
const sutun = (r, h, renk) => new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 20, 1, true).translate(0, h / 2, 0), new THREE.ShaderMaterial({uniforms: {c: {value: new THREE.Color(renk)}, o: {value: 1}, ...ortak}, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
  vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: 'varying vec2 u; uniform vec3 c; uniform float o,uT; void main(){ float a=pow(1.-u.y,2.2)*(.65+.35*sin(u.x*25.+uT*1.4)*sin(u.x*44.-uT)); gl_FragColor=vec4(c*a*o,1.); }'}));
FENER.forEach((f, i) => {
  const g = f.g = new THREE.Group(); g.position.set(f.x, f.y, f.z); g.rotation.y = i * 1.9;
  const m = new THREE.Mesh(direk, malz(0, false)); m.castShadow = m.receiveShadow = true;
  f.cam = new THREE.Mesh(new THREE.CylinderGeometry(.2, .22, .5, 6).translate(.75, 2.42, 0), camM());
  f.hale = hale('#ffac3d', 5.5, 0); f.hale.position.set(.75, 2.42, 0);
  f.sutun = sutun(.8, 13, '#6fa0ff'); g.add(m, f.cam, f.hale, f.sutun); sahne.add(g);
  g.updateMatrixWorld(); f.isikYer = new V(.75, 2.4, 0).applyMatrix4(g.matrixWorld);
  engel.push({x: f.x, z: f.z, r: .6}); f.t = 0;
});
// --- deniz feneri
const kule = new THREE.Group(); kule.position.set(KULE.x, yuk(KULE.x, KULE.z), KULE.z); sahne.add(kule);
{
  const l = [parca(new THREE.CylinderGeometry(3.1, 3.5, 1, 12), '#5c5e74', {p: [0, .2, 0], ust: '#9395a8'})];
  for (let i = 0; i < 6; i++) l.push(parca(new THREE.CylinderGeometry(2.05 - i * .16, 2.2 - i * .16, 2, 16), i % 2 ? '#d0473f' : '#f3e9da', {p: [0, 1.7 + i * 2, 0]}));
  l.push(parca(new THREE.CylinderGeometry(1.85, 1.5, .4, 16), '#343957', {p: [0, 12.9, 0]}), parca(new THREE.CylinderGeometry(.8, .9, .3, 12), '#343957', {p: [0, 13.2, 0]}), parca(new THREE.ConeGeometry(1.35, 1.3, 12), '#d0473f', {p: [0, 15.75, 0]}), parca(new THREE.IcosahedronGeometry(.2, 1), '#ffd27a', {p: [0, 16.5, 0]}),
    parca(new THREE.BoxGeometry(1.1, 1.9, .5), '#4a3227', {p: [0, 1.6, 2.05], ust: '#77513a'}), ...[[5.2, .3], [8.6, -.4]].map(([y, a]) => parca(new THREE.BoxGeometry(.55, .8, .3), '#ffca66', {p: [Math.sin(a) * 1.7, y, Math.cos(a) * 1.7], r: [0, a, 0]})));
  for (let i = 0; i < 10; i++) l.push(parca(new THREE.CylinderGeometry(.04, .04, .7, 4), '#d9d5e6', {p: [Math.cos(i * .628) * 1.72, 13.4, Math.sin(i * .628) * 1.72]}));
  l.push(parca(new THREE.TorusGeometry(1.72, .05, 4, 24), '#d9d5e6', {p: [0, 13.75, 0], r: [Math.PI / 2, 0, 0]}));
  const m = new THREE.Mesh(birlestir(l), malz()); m.castShadow = m.receiveShadow = true; kule.add(m); engel.push({x: KULE.x, z: KULE.z, r: 3.2});
}
const kuleCam = new THREE.Mesh(new THREE.CylinderGeometry(.75, .75, 1.7, 10).translate(0, 14.2, 0), camM()); kule.add(kuleCam);
const kuleHale = hale('#ffd98a', 16, 0); kuleHale.position.y = 14.2; kule.add(kuleHale);
const kuleSutun = sutun(3.9, 24, '#ffc45e'); kuleSutun.visible = false; kule.add(kuleSutun);
const huzme = new THREE.Group(); huzme.position.y = 14.2; huzme.visible = false; kule.add(huzme);
for (const s of [1, -1]) { const h = new THREE.Mesh(new THREE.CylinderGeometry(.6, 9, 70, 20, 1, true).translate(0, -35, 0).rotateZ(Math.PI / 2 * s), new THREE.ShaderMaterial({transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 u; void main(){ gl_FragColor=vec4(vec3(1.,.82,.5)*pow(u.y,2.)*.17,1.); }'})); huzme.add(h); }

// --- oyuncu
const oy = {p: new V(), v: new V(), yon: Math.PI, yer: true, can: 3, dok: 0, faz: 0, coyote: 0, istek: 0, ez: 1, g: new THREE.Group()};
const kM = malz(0, false); kM.emissive.set('#4a2a38'); const et = (...l) => { const m = new THREE.Mesh(birlestir(l), kM); m.castShadow = true; return m; };
const govde = new THREE.Group(), kol = [], bacak = [];
govde.add(et(parca(new THREE.CylinderGeometry(.2, .46, .85, 9), '#b5363f', {p: [0, .87, 0], ust: '#e2574f'}), parca(new THREE.TorusGeometry(.2, .085, 5, 10), '#ffce5c', {p: [0, 1.3, 0], r: [Math.PI / 2, 0, 0]}),
  parca(new THREE.IcosahedronGeometry(.29, 2), '#f2c6a0', {p: [0, 1.55, .03]}), parca(new THREE.SphereGeometry(.35, 10, 7, 0, 6.3, 0, 1.75), '#b5363f', {p: [0, 1.57, -.06], r: [-.45, 0, 0], ust: '#e2574f'}), parca(new THREE.ConeGeometry(.15, .42, 7), '#c23f45', {p: [0, 1.85, -.27], r: [-.9, 0, 0]}),
  parca(new THREE.IcosahedronGeometry(.04, 1), '#2a2036', {p: [-.1, 1.56, .305]}), parca(new THREE.IcosahedronGeometry(.04, 1), '#2a2036', {p: [.1, 1.56, .305]}), parca(new THREE.BoxGeometry(.36, .4, .2), '#6f4c37', {p: [0, 1, -.36], r: [.15, 0, 0], ust: '#94694b'})));
const atki = et(parca(new THREE.BoxGeometry(.15, .06, .75), '#ffce5c', {p: [.05, 0, -.38], ust: '#ffe08f'})); atki.position.set(.1, 1.32, -.15); govde.add(atki);
for (const s of [-1, 1]) {
  const k = new THREE.Group(); k.position.set(s * .27, 1.2, 0); k.add(et(parca(new THREE.CylinderGeometry(.075, .1, .5, 6), '#d04a49', {p: [0, -.23, 0]}), parca(new THREE.IcosahedronGeometry(.085, 1), '#f2c6a0', {p: [0, -.51, 0]}))); kol.push(k); govde.add(k);
  const b = new THREE.Group(); b.position.set(s * .15, .5, 0); b.add(et(parca(new THREE.CylinderGeometry(.08, .09, .4, 6), '#3c4a7a', {p: [0, -.18, 0]}), parca(new THREE.BoxGeometry(.18, .14, .3), '#4a3227', {p: [0, -.42, .05]}))); bacak.push(b); oy.g.add(b);
}
const elF = new THREE.Group(); elF.position.set(0, -.55, .05); elF.add(new THREE.Mesh(new THREE.CylinderGeometry(.09, .1, .2, 6).translate(0, -.2, 0), new THREE.MeshBasicMaterial({color: '#ffd98a'})), et(parca(new THREE.ConeGeometry(.14, .12, 6), '#2b2f4a', {p: [0, -.05, 0]}), parca(new THREE.CylinderGeometry(.12, .12, .04, 6), '#2b2f4a', {p: [0, -.32, 0]})));
const elH = hale('#ffb54a', 1.7, .8); elH.position.y = -.2; elF.add(elH); kol[1].add(elF);
oy.g.add(govde); sahne.add(oy.g);
const elIsik = new THREE.PointLight('#ffb45c', 26, 15, 1.7); sahne.add(elIsik);
const isiklar = [0, 1, 2].map(() => { const l = new THREE.PointLight('#ffa53d', 0, 22, 1.5); sahne.add(l); return l; });
const ok = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape([[0, .75], [.5, -.18], [0, .06], [-.5, -.18]].map(a => new THREE.Vector2(...a)))).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({color: '#ffd24d', side: THREE.DoubleSide, transparent: true, opacity: .95, depthTest: false, fog: false, toneMapped: false})); ok.renderOrder = 5; sahne.add(ok);

// --- golgeler (dusman)
const gG = new THREE.IcosahedronGeometry(.8, 4), gM = new THREE.ShaderMaterial({uniforms: ortak, vertexShader: `uniform float uT; varying float f; varying float yy; void main(){ vec3 p=position; float fz=modelMatrix[3].x; yy=p.y; float a=smoothstep(.1,-.8,p.y); p.xz*=1.+a*.25; p.y-=a*(.25+.18*sin(atan(p.x,p.z)*5.+uT*5.+fz)); p+=normal*.05*sin(p.y*9.+uT*6.+fz); vec4 v=modelViewMatrix*vec4(p,1.); f=1.-abs(dot(normalize(normalMatrix*normal),normalize(-v.xyz))); gl_Position=projectionMatrix*v; }`,
  fragmentShader: `varying float f,yy; void main(){ gl_FragColor=vec4(mix(vec3(.03,.012,.07),vec3(.62,.2,1.),pow(f,2.4))+vec3(.12,.02,.25)*smoothstep(.2,-.8,yy),1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  }`});
const gozM = new THREE.MeshBasicMaterial({color: '#fff2b0', fog: false}), gozG = new THREE.SphereGeometry(.11, 8, 6).scale(1, 1.5, .6);
const golge = [[-22, 22], [12, 20], [26, 14], [-20, 0], [18, -4], [-33, -5], [36, -13], [-14, -22], [4, 0], [20, -26]].map(([x, z]) => {
  const g = new THREE.Group(), i = new THREE.Group(), m = new THREE.Mesh(gG, gM); m.castShadow = true; i.add(m);
  for (const s of [-1, 1]) { const e = new THREE.Mesh(gozG, gozM); e.position.set(s * .25, .18, .72); e.rotation.z = s * .25; i.add(e); }
  i.position.y = 1.15; g.add(i); sahne.add(g); return {ev: new V(x, 0, z), p: new V(x, 0, z), g, i, hed: new V(x, 0, z), t: 0, olu: 0, kov: false, faz: x};
});

// --- parcaciklar
const PN = 500, pp = new Float32Array(PN * 3), pc = new Float32Array(PN * 3), ps = new Float32Array(PN), pv = Array.from({length: PN}, () => ({v: new V(), o: 0, t: 1, b: 0, c: new THREE.Color()})); let pi = 0;
const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pp, 3)); pg.setAttribute('renk', new THREE.BufferAttribute(pc, 3)); pg.setAttribute('boy', new THREE.BufferAttribute(ps, 1));
const pts = new THREE.Points(pg, new THREE.ShaderMaterial({uniforms: {m: {value: isikDoku}}, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'attribute vec3 renk; attribute float boy; varying vec3 c; void main(){ c=renk; vec4 v=viewMatrix*vec4(position,1.); gl_Position=projectionMatrix*v; gl_PointSize=boy*700./-v.z; }', fragmentShader: 'uniform sampler2D m; varying vec3 c; void main(){ gl_FragColor=vec4(c*texture2D(m,gl_PointCoord).a,1.); }'})); pts.frustumCulled = false; sahne.add(pts);
const patla = (p, n, renk, hiz, omur = .9, boy = .5, yk = 0) => { while (n--) { const q = pv[pi], a = Math.random() * 6.28, e = Math.random() * 2 - .6; pp.set([p.x, p.y + yk, p.z], pi * 3); q.v.set(Math.cos(a), e, Math.sin(a)).multiplyScalar(hiz * (.4 + Math.random() * .8)); q.o = q.t = omur * (.5 + Math.random() * .7); q.b = boy * (.5 + Math.random()); q.c.set(renk); pi = (pi + 1) % PN; } };

// --- oyun durumu
let hal = 'menu', sure = 0, yanan = 0, yaw = 0, sars = 0, son = 0, halT = 0, mesajT = 0, kX = new V(0, 20, 80), kB = new V(), zaman = 0;
let rekor = 0; try { rekor = +localStorage.getItem('fener-rekor') || 0; } catch (e) {}
const dk = s => `${s / 60 | 0}:${String(s % 60 | 0).padStart(2, '0')}`;
const mesaj = (s, t = 3) => { $('mesaj').textContent = s; $('mesaj').classList.add('a'); mesajT = t; };
const hud = () => { $('can').innerHTML = [0, 1, 2].map(i => i < oy.can ? '♥' : '<i>♥</i>').join(''); $('can').setAttribute('aria-label', oy.can + ' can'); $('fenerler').innerHTML = FENER.map((_, i) => `<b class="${i < yanan ? 'y' : ''}"></b>`).join(''); };
const GIRIS = 'Adanın fenerleri söndü. 7 feneri yak (yanında 2 saniye dur), sonra tepedeki deniz fenerine çık. Gölgelerden kaç ya da üstlerine zıpla. Yanan fenerin yanına gelemezler.';
function panel(b, y, d) { $('baslik').textContent = b; $('yazi').textContent = y; $('basla').textContent = d; $('panel').hidden = false; $('ust').hidden = true; }
panel('Fener Adası', GIRIS, 'Oyna');

function basla() {
  if (giris.ayarda) return;
  sesBaslat();
  oy.p.set(BASLA.x, yuk(BASLA.x, BASLA.z), BASLA.z); oy.v.set(0, 0, 0); oy.can = 3; oy.dok = 0; oy.yon = Math.PI; yaw = 0; sure = 0; yanan = 0;
  FENER.forEach(f => { f.yan = false; f.t = f.d = 0; }); golge.forEach(g => { g.p.copy(g.ev); g.olu = 0; g.hed.copy(g.ev); });
  kuleSutun.visible = huzme.visible = false; hal = 'oyun'; halT = 0; $('panel').hidden = true; $('ust').hidden = false; document.activeElement?.blur(); hud();
  mesaj('Oku takip et, fenerin yanında bekleyip yak', 4);
}
$('basla').onclick = basla;
$('ses').onclick = () => { sesBaslat(); $('ses').textContent = sesDegis() ? 'Ses açık' : 'Ses kapalı'; $('ses').blur(); };
addEventListener('pointerdown', () => sesBaslat()); addEventListener('keydown', () => sesBaslat());

const cik = (p, r) => { for (const e of engel) { const dx = p.x - e.x, dz = p.z - e.z, m = e.r + r, d2 = dx * dx + dz * dz; if (d2 < m * m && d2 > 1e-6) { const d = Math.sqrt(d2); p.x = e.x + dx / d * m; p.z = e.z + dz / d * m; } } };
const guvenli = (x, z, r = 7.5) => FENER.some(f => f.yan && Math.hypot(x - f.x, z - f.z) < r);
const hedef = () => { if (yanan === FENER.length) return KULE; let b = null, m = 1e9; for (const f of FENER) if (!f.yan) { const d = Math.hypot(f.x - oy.p.x, f.z - oy.p.z); if (d < m) { m = d; b = f; } } return b; };
const aci = (a, b, t) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * t;

function oyuncu(dt, g) {
  const fx = -Math.sin(yaw), fz = -Math.cos(yaw), hx = (-fz * g.x - fx * g.y) * 6.7, hz = (fx * g.x - fz * g.y) * 6.7, k = 1 - Math.exp(-dt * (oy.yer ? 12 : 5));
  if (oy.dok > 1.25) { oy.v.x *= 1 - dt * 2; oy.v.z *= 1 - dt * 2; } else { oy.v.x += (hx - oy.v.x) * k; oy.v.z += (hz - oy.v.z) * k; }
  yaw -= g.x * 1.9 * dt * (g.y > .5 ? .5 : 1);
  oy.istek = g.bas ? .14 : oy.istek - dt; oy.coyote = oy.yer ? .1 : oy.coyote - dt;
  if (oy.istek > 0 && oy.coyote > 0) { oy.v.y = 9; oy.yer = false; oy.coyote = oy.istek = 0; oy.ez = 1.25; ses.zipla(); patla(oy.p, 6, '#7a86a8', 2, .4, .3, .1); }
  const ox = oy.p.x, oz = oy.p.z, su = (x, z) => yuk(x, z) < -.45;
  oy.p.x += oy.v.x * dt; oy.p.z += oy.v.z * dt; cik(oy.p, .4);
  if (su(oy.p.x, oy.p.z)) { if (!su(oy.p.x, oz)) oy.p.z = oz; else if (!su(ox, oy.p.z)) oy.p.x = ox; else { oy.p.x = ox; oy.p.z = oz; } }
  const y = yuk(oy.p.x, oy.p.z); oy.v.y -= 24 * dt; oy.p.y += oy.v.y * dt;
  if (oy.p.y <= y || (oy.yer && oy.v.y <= 0 && oy.p.y - y < .35)) { if (!oy.yer && oy.v.y < -4) { oy.ez = .72; patla(oy.p, 8, '#7a86a8', 2.5, .4, .3, .1); } oy.p.y = y; oy.v.y = 0; oy.yer = true; } else oy.yer = false;
  oy.dok -= dt;
}
function canlandir(dt) {
  const hz = Math.hypot(oy.v.x, oy.v.z); if (hz > .5) oy.yon = aci(oy.yon, Math.atan2(oy.v.x, oy.v.z), 1 - Math.exp(-dt * 12));
  const o = oy.faz; oy.faz += hz * dt * 1.75; if (oy.yer && hz > 2 && Math.floor(o / Math.PI) !== Math.floor(oy.faz / Math.PI)) { ses.adim(); patla(oy.p, 2, oy.p.y < .3 ? '#8fb0e8' : '#5c5468', 1.2, .35, .28, .08); }
  const s = Math.sin(oy.faz) * Math.min(1, hz / 5), hv = !oy.yer;
  bacak[0].rotation.x = hv ? .7 : s * .95; bacak[1].rotation.x = hv ? -.5 : -s * .95; kol[0].rotation.x = hv ? -2.2 : -s * .9; kol[1].rotation.x = -1.15 + s * .15; elF.rotation.x = 1.15 - s * .4; kol[0].rotation.z = hv ? -.5 : -.12;
  oy.ez += (1 - oy.ez) * Math.min(1, dt * 11); govde.scale.set(1 / Math.sqrt(oy.ez), oy.ez, 1 / Math.sqrt(oy.ez)); govde.position.y = Math.abs(Math.cos(oy.faz)) * .07 * Math.min(1, hz / 5); govde.rotation.x = Math.min(.2, hz * .025);
  atki.rotation.x = .9 - Math.min(1, hz / 7) * .85 + Math.sin(zaman * 9) * .12; atki.rotation.y = Math.sin(zaman * 6) * .2;
  oy.g.position.copy(oy.p); oy.g.rotation.y = oy.yon; oy.g.visible = oy.dok <= 0 || Math.sin(zaman * 38) > -.2;
  elIsik.position.set(oy.p.x + Math.sin(yaw) * .9 + Math.sin(oy.yon) * .5, oy.p.y + 2.5, oy.p.z + Math.cos(yaw) * .9 + Math.cos(oy.yon) * .5); elIsik.intensity = 15 + Math.sin(zaman * 11) * 1.5 + Math.sin(zaman * 17) * 1.2;
}
function vur(g) {
  oy.can--; oy.dok = 1.6; sars = .5; ses.hasar(); hud(); $('hasar').style.opacity = 1; setTimeout(() => $('hasar').style.opacity = 0, 120);
  const dx = oy.p.x - g.p.x, dz = oy.p.z - g.p.z, d = Math.hypot(dx, dz) || 1; oy.v.set(dx / d * 10, 5, dz / d * 10); oy.yer = false; patla(oy.p, 24, '#9a4dff', 5, .8, .6, 1);
  if (oy.can > 0) mesaj(oy.can === 1 ? 'Son canın! Fener yakınca bir can kazanırsın' : 'Gölge çarptı! Üstüne zıplarsan dağılır');
  else { hal = 'bitti'; halT = 0; ses.kaybet(); mesajT = 0; panel('Karanlık kazandı', `${yanan} fener yaktın. Fenerlerin yanı güvenli, canın azalınca orada bekle.`, 'Tekrar oyna'); }
}
function dusman(dt) {
  for (const g of golge) {
    if (g.olu > 0) { g.olu -= dt; g.g.visible = false; if (g.olu <= 0) { if (Math.hypot(g.ev.x - oy.p.x, g.ev.z - oy.p.z) < 16 || guvenli(g.ev.x, g.ev.z)) g.olu = 3; else { g.p.copy(g.ev); g.b = 0; } } continue; }
    g.b = Math.min(1, (g.b ?? 1) + dt * 1.5);
    const dx = oy.p.x - g.p.x, dz = oy.p.z - g.p.z, d = Math.hypot(dx, dz), gor = hal === 'oyun' && oy.dok < .6 && !guvenli(oy.p.x, oy.p.z);
    g.kov = gor && d < (g.kov ? 15 : 10.5);
    if (!g.kov && (g.t -= dt) < 0) { g.t = 2 + Math.random() * 3; g.hed.set(g.ev.x + (Math.random() - .5) * 12, 0, g.ev.z + (Math.random() - .5) * 12); }
    let hx = (g.kov ? oy.p.x : g.hed.x) - g.p.x, hz = (g.kov ? oy.p.z : g.hed.z) - g.p.z; const m = Math.hypot(hx, hz) || 1, h = Math.min(m * 2, g.kov ? 4.3 + yanan * .22 : 1.6); hx = hx / m * h; hz = hz / m * h;
    for (const o of golge) if (o !== g && o.olu <= 0) { const a = g.p.x - o.p.x, b = g.p.z - o.p.z, q = Math.hypot(a, b); if (q < 2.6 && q > .01) { hx += a / q * 2; hz += b / q * 2; } }
    for (const f of FENER) if (f.yan) { const a = g.p.x - f.x, b = g.p.z - f.z, q = Math.hypot(a, b) || 1; if (q < 8) { hx += a / q * (8.5 - q) * 5; hz += b / q * (8.5 - q) * 5; } }
    const ex = g.p.x, ez = g.p.z; g.p.x += hx * dt; g.p.z += hz * dt; cik(g.p, .6); if (yuk(g.p.x, g.p.z) < .1) { g.p.x = ex; g.p.z = ez; g.t = 0; }
    g.p.y = yuk(g.p.x, g.p.z); g.g.visible = true; g.g.position.copy(g.p); g.g.scale.setScalar(g.b); g.g.rotation.y = aci(g.g.rotation.y, Math.atan2(hx, hz), Math.min(1, dt * 7)); g.i.position.y = 1.15 + Math.sin(zaman * 2.4 + g.faz) * .14; g.i.rotation.x = g.kov ? .22 : 0;
    if (hal !== 'oyun' || g.b < 1) continue;
    const dy = oy.p.y - g.p.y;
    if (d < 1.35 && oy.v.y < -1 && dy > .7 && dy < 2.4) { g.olu = 22; oy.v.y = 9.5; oy.ez = 1.25; ses.ez(); patla(g.p, 40, '#a45cff', 6, 1, .7, 1.2); sars = .15; }
    else if (d < 1.1 && dy < 1.5 && oy.dok <= 0 && !guvenli(oy.p.x, oy.p.z)) { vur(g); if (hal !== 'oyun') return; }
  }
}
function fenerler(dt) {
  for (const f of FENER) {
    const yakin = hal === 'oyun' && !f.yan && Math.hypot(f.x - oy.p.x, f.z - oy.p.z) < 3.4;
    if (!f.yan) { f.d = Math.max(0, Math.min(1, (f.d || 0) + (yakin ? dt / 2 : -dt))); if (yakin && mesajT <= .1) mesaj('Fener tutuşuyor, yanından ayrılma', .25); if (yakin && Math.random() < dt * 25) patla(f.isikYer, 1, '#ffb02e', 1.5, .7, .3); }
    if (yakin && f.d >= 1) {
      f.yan = true; yanan++; if (oy.can < 3) oy.can++; ses.fener(yanan); patla(f.isikYer, 50, '#ffb02e', 6, 1.3, .7); hud();
      if (yanan === FENER.length) { mesaj('Bütün fenerler yandı! Tepedeki deniz fenerine koş', 5); kuleSutun.visible = true; } else mesaj(`${yanan}. fener yandı, ${FENER.length - yanan} kaldı`, 2.2);
    }
    f.t += ((f.yan ? 1 : (f.d || 0) * .45) - f.t) * Math.min(1, dt * 4); const ti = 1 + Math.sin(zaman * 8 + f.x) * .04;
    f.cam.material.color.set('#33406e').lerp(RENK, f.t); f.hale.material.opacity = f.t * .95; f.hale.scale.setScalar(5.5 * ti); f.sutun.material.uniforms.o.value = .5 * (1 - f.t); f.sutun.visible = f.t < .98;
    if (f.yan && Math.random() < dt * 2.5) patla(f.isikYer, 1, '#ff9d2e', .5, 1.6, .22);
  }
  const s = FENER.filter(f => f.t > .02).sort((a, b) => Math.hypot(a.x - oy.p.x, a.z - oy.p.z) - Math.hypot(b.x - oy.p.x, b.z - oy.p.z));
  isiklar.forEach((l, i) => { const f = s[i]; if (f) l.position.copy(f.isikYer); l.intensity = f ? 75 * f.t * sm(75, 40, Math.hypot(f.x - oy.p.x, f.z - oy.p.z)) : 0; });
}
const RENK = new THREE.Color('#ffd98a'), SIS = [new THREE.Color('#2c3f78'), new THREE.Color('#e8a184')];
function kazan() {
  hal = 'kazandi'; halT = 0; const y = !rekor || sure < rekor; if (y) { rekor = sure; try { localStorage.setItem('fener-rekor', sure); } catch (e) {} }
  ses.kazan(); kuleSutun.visible = false; huzme.visible = true; mesajT = 0; golge.forEach(g => { if (g.olu <= 0) patla(g.p, 25, '#a45cff', 5, 1, .6, 1); g.olu = 1e9; });
  panel('Ada aydınlandı', `Süren ${dk(sure)}. ${y ? 'Yeni rekor!' : 'Rekorun ' + dk(rekor) + '.'}`, 'Tekrar oyna');
}
function kamera(dt) {
  const hed = new V(), bak = new V(); let k = 5;
  if (hal === 'menu') { const a = zaman * .05 + .35; hed.set(Math.sin(a) * 60, 17, Math.cos(a) * 60); bak.set(-Math.cos(a) * 10, 5, Math.sin(a) * 10); k = 99; }
  else if (hal === 'kazandi') { const a = halT * .12 + .5; hed.set(KULE.x + Math.sin(a) * 27, 19, KULE.z + Math.cos(a) * 27); bak.set(KULE.x - Math.cos(a) * 7, 15, KULE.z + Math.sin(a) * 7); k = 1.6; }
  else { const u = kam.aspect < 1 ? 10.5 : 8.6; hed.set(oy.p.x + Math.sin(yaw) * u, oy.p.y + 4.3, oy.p.z + Math.cos(yaw) * u); hed.y = Math.max(hed.y, yuk(hed.x, hed.z) + 1.6, 1.4); bak.set(oy.p.x - Math.sin(yaw) * 2.2, oy.p.y + 1.5, oy.p.z - Math.cos(yaw) * 2.2); k = 9; }
  const t = 1 - Math.exp(-dt * k); kX.lerp(hed, t); kB.lerp(bak, t); kam.position.copy(kX); sars = Math.max(0, sars - dt * 1.4);
  if (sars) kam.position.add(new V(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(sars * .7)); kam.lookAt(kB);
}
function guncelle(dt) {
  zaman += dt; halT += dt; ortak.uT.value = zaman; const g = girisOku();
  if (giris.koptu) { giris.koptu = false; if (hal === 'oyun') mesaj('Joystick bağlantısı koptu. USB\'yi kontrol et', 5); }
  if (hal === 'oyun') { sure += dt; oyuncu(dt, g); if (Math.hypot(oy.p.x - KULE.x, oy.p.z - KULE.z) < 4.6 && yanan === FENER.length) kazan(); }
  else if (g.bas && halT > 1) basla();
  if (hal === 'bitti') { oy.v.x = oy.v.z = 0; oy.p.y = yuk(oy.p.x, oy.p.z); oy.dok = 0; oy.yer = true; }
  dusman(dt); fenerler(dt); canlandir(dt); muzik(dt);
  const s = ortak.uSafak.value += ((hal === 'kazandi' ? 1 : 0) - ortak.uSafak.value) * Math.min(1, dt * (hal === 'kazandi' ? .7 : 4));
  ortak.uSis.value.lerpColors(SIS[0], SIS[1], s); sahne.fog.color.copy(ortak.uSis.value); ay.color.set('#a9c0ff').lerp(RENK, s); ay.intensity = 2.1 + s * 1.2; gokIsik.intensity = 1.5 + s * .6;
  kuleHale.material.opacity = huzme.visible ? 1 : 0; kuleCam.material.color.set(huzme.visible ? '#fff0c0' : '#33406e'); huzme.rotation.y += dt * .8;
  const h = hal === 'oyun' && hedef(); ok.visible = !!h; if (h) { const a = Math.atan2(h.x - oy.p.x, h.z - oy.p.z), r = 1.75 + Math.sin(zaman * 5) * .12; ok.position.set(oy.p.x + Math.sin(a) * r, Math.max(oy.p.y, yuk(oy.p.x + Math.sin(a) * r, oy.p.z + Math.cos(a) * r)) + .25, oy.p.z + Math.cos(a) * r); ok.rotation.y = a; }
  for (let i = 0; i < PN; i++) { const q = pv[i]; if (q.o <= 0) { ps[i] = 0; continue; } q.o -= dt; q.v.multiplyScalar(1 - dt * 2.2); q.v.y -= dt * 1.5; pp[i * 3] += q.v.x * dt; pp[i * 3 + 1] += q.v.y * dt; pp[i * 3 + 2] += q.v.z * dt; const o = Math.max(0, q.o / q.t); ps[i] = q.b; pc[i * 3] = q.c.r * o; pc[i * 3 + 1] = q.c.g * o; pc[i * 3 + 2] = q.c.b * o; }
  pg.attributes.position.needsUpdate = pg.attributes.renk.needsUpdate = pg.attributes.boy.needsUpdate = true;
  if (mesajT > 0 && (mesajT -= dt) <= 0) $('mesaj').classList.remove('a'); else if (mesajT <= 0) $('mesaj').classList.remove('a');
  if (hal === 'oyun') $('sure').textContent = dk(sure);
  kamera(dt);
  const o = hal === 'oyun' || hal === 'bitti' ? oy.p : hal === 'menu' ? new V() : kule.position, q = 68 / 2048 * 8; ay.target.position.set(Math.round(o.x / q) * q, o.y, Math.round(o.z / q) * q); ay.position.copy(ay.target.position).addScaledVector(AY, 70); D.gok.position.copy(kam.position);
}
// yavas bilgisayarda kaliteyi kendisi dusurur
let kare = 0, topla = 0, kademe = 0;
function dongu(t) {
  const g = (t - son) / 1000; son = t; const dt = Math.min(.05, g);
  if (g < .3) { topla += g; if (++kare === 80) { if (topla / 80 > 1 / 38 && kademe < 4) { kademe++; if (kademe === 1) { pr = Math.min(pr, 1); boyut(); } if (kademe === 2) { D.otlar.count = D.otlar.count >> 1; ay.shadow.mapSize.set(1024, 1024); ay.shadow.map?.dispose(); ay.shadow.map = null; } if (kademe === 3) { pr *= .75; boyut(); } if (kademe === 4) { ay.castShadow = false; } } kare = topla = 0; } }
  for (let k = Math.max(1, Math.ceil(dt / .026)), i = 0; i < k; i++) guncelle(dt / k);
  cizer.render(sahne, kam); requestAnimationFrame(dongu);
}
hud(); oy.p.set(BASLA.x, yuk(BASLA.x, BASLA.z), BASLA.z);
window.OYUN = {guncelle, basla, oy, golge, FENER, KULE, hedef, ciz: () => cizer.render(sahne, kam), bilgi: () => ({hal, sure, yanan, yaw, can: oy.can, cagri: cizer.info.render.calls, ucgen: cizer.info.render.triangles, engel: engel.length}), yaw: a => { yaw = a; }};
requestAnimationFrame(function b(t) { son = t; dongu(t); });
