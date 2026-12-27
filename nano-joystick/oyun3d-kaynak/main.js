import * as THREE from 'three';
import {ortak, Atmosfer, gunesGecir, E0} from './atmosfer.js';
import {Isleme} from './isleme.js';
import {pbr, hepsiHazir} from './malzeme.js';
import {sm, lerp, yuk, KULE, BASLA, FENER, Kur, model, hale, isikDoku, engel, dunyaKur, R, NM, Rb, NMb} from './dunya.js';
import {giris, girisOku} from './kontrol.js';
import {ses, sesBaslat, sesDegis, muzik} from './ses.js';
import fener_r from './varlik/fener_r.avif'; import fener_n from './varlik/fener_n.avif'; import fener_g from './varlik/fener.json';
import kabuk_r from './varlik/kabuk_r.avif'; import kabuk_n from './varlik/kabuk_n.avif'; import siva_r from './varlik/siva_r.avif'; import siva_n from './varlik/siva_n.avif'; import duvar_r from './varlik/duvar_r.avif'; import duvar_n from './varlik/duvar_n.avif';
import kumas_r from './varlik/kumas_r.avif'; import kumas_n from './varlik/kumas_n.avif'; import deri_r from './varlik/deri_r.avif'; import deri_n from './varlik/deri_n.avif';

const $ = id => document.getElementById(id), V = THREE.Vector3;
let cizer;
try { cizer = new THREE.WebGLRenderer({canvas: $('c'), antialias: false, powerPreference: 'high-performance'}); }
catch (e) { $('yazi').textContent = 'Bu bilgisayarda 3D (WebGL) kapalı. Chrome ayarlarından donanım hızlandırmayı açıp sayfayı yenile.'; throw e; }
$('basla').disabled = true; $('basla').textContent = 'Ada hazırlanıyor'; $('yazi').textContent = 'Dokular yükleniyor.'; await new Promise(r => setTimeout(r, 40));
cizer.toneMapping = THREE.ACESFilmicToneMapping; cizer.shadowMap.enabled = true; cizer.shadowMap.type = THREE.PCFShadowMap; cizer.info.autoReset = false;
const sahne = new THREE.Scene(), kam = new THREE.PerspectiveCamera(55, 1, .15, 900), atm = new Atmosfer(cizer), isle = new Isleme(cizer);

// --- kalite: 0 yuksek, 1 orta, 2 dusuk, 3 en dusuk
const KAL = [{ad: 'Yüksek', pr: 1.5, msaa: 4, ao: 2, golge: 3072, huzme: 1, yakin: 1, ot: 1}, {ad: 'Orta', pr: 1, msaa: 2, ao: 2, golge: 2048, huzme: 1, yakin: 1, ot: .7}, {ad: 'Düşük', pr: .85, msaa: 0, ao: 3, golge: 1024, huzme: 0, yakin: 0, ot: .4}, {ad: 'En düşük', pr: .6, msaa: 0, ao: 0, golge: 1024, huzme: 0, yakin: 0, ot: .2}];
let kal = 0; try { kal = Math.min(3, +localStorage.getItem('fener-kalite') || 0); } catch (e) {}
const boyut = () => { const q = KAL[kal], p = Math.min(devicePixelRatio, q.pr); cizer.setPixelRatio(p); cizer.setSize(innerWidth, innerHeight, false); isle.boyut(cizer.domElement.width, cizer.domElement.height, q); kam.aspect = innerWidth / innerHeight; kam.fov = kam.aspect < 1 ? 72 : 55; kam.updateProjectionMatrix(); };
addEventListener('resize', boyut);
const ay = new THREE.DirectionalLight('#fff', 1); ay.castShadow = true; ay.shadow.bias = -.0005; ay.shadow.normalBias = .07; ay.shadow.radius = 2.2; Object.assign(ay.shadow.camera, {left: -34, right: 34, top: 34, bottom: -34, near: 1, far: 190}); sahne.add(ay, ay.target);
const D = await dunyaKur(sahne);
const kalite = y => { kal = y; const q = KAL[y]; boyut(); ay.shadow.mapSize.set(q.golge, q.golge); ay.shadow.map?.dispose(); ay.shadow.map = null; D.yk.visible = !!q.yakin; D.yer.castShadow = y < 2; ay.castShadow = y < 3; D.otlar.forEach(o => { o.tam ??= o.count; o.count = Math.ceil(o.tam * q.ot); }); $('kalite').textContent = 'Grafik: ' + q.ad; };
$('kalite').onclick = () => { kalite((kal + 1) % 4); elle = true; try { localStorage.setItem('fener-kalite', kal); } catch (e) {} $('kalite').blur(); };
let elle = false;

// --- malzemeler (PBR)
const ahsap = pbr({r: R(kabuk_r), n: NM(kabuk_n), vertexColors: true, color: '#c9a98c'}), metal = pbr({color: '#23252c', metalness: .85, roughness: .42}), pirinc = pbr({color: '#b98a3e', metalness: 1, roughness: .32}), deri = pbr({r: R(deri_r), n: NM(deri_n), color: '#c8a080'}), kumas = pbr({r: R(kumas_r), n: NM(kumas_n), color: '#c9b089', side: THREE.DoubleSide, mat: 1});
const fenerGeo = model(fener_g, 1), fenerM = pbr({r: Rb(fener_r), n: NMb(fener_n), side: THREE.DoubleSide});
const mesh = (g, m, ...p) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; if (p.length) o.position.set(...p); return o; };
const isikM = () => new THREE.MeshBasicMaterial({color: '#000'});
const fenerYap = b => { const g = new THREE.Group(), f = mesh(fenerGeo, fenerM), c = new THREE.Mesh(new THREE.BoxGeometry(.5, .95, .5).translate(0, .72, 0), isikM()); g.add(f, c); g.scale.setScalar(b); g.cam = c; f.castShadow = false; return g; };
const sutun = (r, h, renk) => new THREE.Mesh(new THREE.CylinderGeometry(r * .6, r, h, 24, 1, true).translate(0, h / 2, 0), new THREE.ShaderMaterial({uniforms: {c: {value: new THREE.Color(renk)}, o: {value: 1}, ...ortak}, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
  vertexShader: 'varying vec2 u; varying float k; void main(){ u=uv; vec4 v=modelViewMatrix*vec4(position,1.); k=abs(dot(normalize(normalMatrix*normal),normalize(v.xyz))); gl_Position=projectionMatrix*v; }',
  fragmentShader: 'varying vec2 u; varying float k; uniform vec3 c; uniform float o,uT; void main(){ float a=pow(1.-u.y,2.2)*pow(k,1.6)*(.65+.35*sin(u.x*25.+uT*1.4)*sin(u.x*44.-uT)); gl_FragColor=vec4(c*a*o,1.); }'}));

// --- fenerler
const direkG = new Kur().boru([[0, -.3, 0], [.02, 1, 0], [-.02, 2.1, .01], [0, 3.35, 0]], [.11, .095, .085, .075], 9, 1, .5).boru([[-.28, 3.12, 0], [.5, 3.14, .01], [1, 3.18, 0]], [.055, .055, .045], 7, 1, .5).boru([[.03, 2.55, 0], [.62, 3.12, 0]], [.045, .04], 6, 1, .5).geo(), zincir = new THREE.CylinderGeometry(.012, .012, .3, 5);
FENER.forEach((f, i) => {
  const g = f.g = new THREE.Group(); g.position.set(f.x, f.y, f.z); g.rotation.y = i * 1.9; g.add(mesh(direkG, ahsap), mesh(zincir, metal, .85, 3.03, 0));
  for (let k = 0; k < 6; k++) { const [q, m] = D.kayaM[1 + k % 2], t = mesh(q, m); t.scale.setScalar(.24 + (k * 7 % 5) * .03); t.position.set(Math.sin(k * 1.05) * .36, -.08, Math.cos(k * 1.05) * .36); t.rotation.y = k * 2.3; g.add(t); }
  f.fen = fenerYap(.42); f.fen.position.set(.85, 2.1, 0); f.cam = f.fen.cam; f.hale = hale('#ffa040', 4.5, 0); f.hale.position.set(.85, 2.42, 0); f.sutun = sutun(.9, 13, '#5f92ff'); g.add(f.fen, f.hale, f.sutun); sahne.add(g);
  g.updateMatrixWorld(); f.isikYer = new V(.85, 2.35, 0).applyMatrix4(g.matrixWorld); engel.push({x: f.x, z: f.z, r: .6}); f.t = 0;
});
// --- deniz feneri: tugla kaide, sivali govde, metal kopru, camli fener odasi
const kule = new THREE.Group(); kule.position.set(KULE.x, yuk(KULE.x, KULE.z), KULE.z); sahne.add(kule);
const don = (nok, uk, vk, renk, n = 48) => { const g = new Kur(), q = new V(), nn = new V(); let L = [0]; for (let i = 1; i < nok.length; i++) L.push(L[i - 1] + Math.hypot(nok[i][0] - nok[i - 1][0], nok[i][1] - nok[i - 1][1]));
  for (let i = 1; i < nok.length; i++) { const [r0, y0] = nok[i - 1], [r1, y1] = nok[i], l = Math.hypot(r1 - r0, y1 - y0) || 1, a = (y1 - y0) / l, b = -(r1 - r0) / l; g.izgara(1, n, (s, t) => { const w = t * 6.28318, r = lerp(r0, r1, s); q.set(Math.sin(w) * r, lerp(y0, y1, s), Math.cos(w) * r); nn.set(Math.sin(w) * a, b, Math.cos(w) * a); g.k(q, nn, t * uk, lerp(L[i - 1], L[i], s) * vk, renk ? renk(i) : 1); }); }
  for (let i = 0; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; return g.geo(); };
{
  const govde = [[2.35, .9]]; for (let i = 1; i <= 24; i++) { const y = .9 + i * .5; govde.push([lerp(2.25, 1.32, (i / 24) ** .8), y]); }
  const duvarM = pbr({r: R(duvar_r), n: NM(duvar_n), color: '#d8cfc4'}), sivaM = pbr({r: R(siva_r), n: NM(siva_n), vertexColors: true, normalScale: new THREE.Vector2(1.4, 1.4)}), pen = isikM(); pen.color.set('#ffb45a').multiplyScalar(2.4);
  kule.add(mesh(don([[3.7, -1.2], [3.55, .35], [3.45, .5], [2.75, .5], [2.7, 1.05], [2.2, 1.05]], 7, .32), duvarM), mesh(don(govde, 5, .36, i => (i - 1) / 4 & 1 ? [.62, .055, .045] : [1.08, 1.02, .92]), sivaM), mesh(don([[1.3, 12.55], [1.95, 12.85], [2.05, 13], [2.05, 13.12], [.9, 13.12], [.95, 13.4], [.95, 13.55]], 4, 1), metal), mesh(don([[1.25, 15.3], [1.3, 15.42], [.95, 15.95], [.4, 16.35], [.12, 16.45], [.1, 16.8], [.02, 17]], 4, 1), pbr({color: '#7a1712', metalness: .5, roughness: .38})), mesh(don([[1.03, 13.5], [1.03, 13.6], [.9, 13.6]], 4, 1), pirinc));
  const cub = new Kur(); for (let i = 0; i < 20; i++) { const a = i / 20 * 6.283; cub.boru([[Math.cos(a) * 1.97, 13.1, Math.sin(a) * 1.97], [Math.cos(a) * 1.97, 14, Math.sin(a) * 1.97]], [.02, .02], 5); } for (const y of [13.45, 13.75, 14]) cub.boru(Array.from({length: 41}, (_, i) => [Math.cos(i * .15708) * 1.97, y, Math.sin(i * .15708) * 1.97]), Array(41).fill(y === 14 ? .03 : .015), 5); for (let i = 0; i < 8; i++) { const a = i * .7854; cub.boru([[Math.cos(a) * 1, 13.5, Math.sin(a) * 1], [Math.cos(a) * 1, 15.4, Math.sin(a) * 1]], [.03, .03], 5); } kule.add(mesh(cub.geo(), metal));
  const cam = new THREE.Mesh(new THREE.CylinderGeometry(.98, .98, 1.85, 32, 1, true).translate(0, 14.42, 0), pbr({color: '#bcd6e8', roughness: .06, metalness: 0, transparent: true, opacity: .22, side: THREE.DoubleSide})); kule.add(cam);
  kule.add(mesh(new THREE.BoxGeometry(1.25, 2.1, .3), ahsap, 0, 1.95, 2.17), mesh(new THREE.TorusGeometry(.07, .02, 6, 12), pirinc, .4, 1.9, 2.34));
  const kpi = new Kur(); for (let i = 0; i < 6; i++) kpi.boru([[-.55 + i * .22, .95, 2.33], [-.55 + i * .22, 2.95, 2.33]], [.11, .11], 6, 1, .5); kule.add(mesh(kpi.geo(), ahsap));
  for (const [y, a] of [[5.2, .3], [8.6, -.5], [8, 2.6], [4.6, 3.6]]) { const r = lerp(2.25, 1.32, ((y - .9) / 12) ** .8), p = new THREE.Group(); p.position.set(Math.sin(a) * r, y, Math.cos(a) * r); p.rotation.y = a; p.add(mesh(new THREE.BoxGeometry(.72, 1.02, .16), duvarM), new THREE.Mesh(new THREE.BoxGeometry(.5, .8, .2), pen), mesh(new THREE.BoxGeometry(.05, .8, .24), metal), mesh(new THREE.BoxGeometry(.5, .05, .24), metal)); kule.add(p); }
  engel.push({x: KULE.x, z: KULE.z, r: 3.6});
}
const kuleCam = new THREE.Mesh(new THREE.SphereGeometry(.42, 20, 14).scale(1, 1.4, 1).translate(0, 14.4, 0), isikM()); kule.add(kuleCam);
const kuleHale = hale('#ffd08a', 13, 0); kuleHale.position.y = 14.4; kule.add(kuleHale);
const kuleSutun = sutun(4.2, 26, '#ffb84e'); kuleSutun.visible = false; kule.add(kuleSutun);
const huzme = new THREE.Group(); huzme.position.y = 14.4; huzme.visible = false; kule.add(huzme);
for (const s of [1, -1]) { const h = new THREE.Mesh(new THREE.CylinderGeometry(.5, 9, 80, 32, 1, true).translate(0, -40, 0).rotateZ(Math.PI / 2 * s), new THREE.ShaderMaterial({transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 u; varying float k; void main(){ u=uv; vec4 v=modelViewMatrix*vec4(position,1.); k=abs(dot(normalize(normalMatrix*normal),normalize(v.xyz))); gl_Position=projectionMatrix*v; }', fragmentShader: 'varying vec2 u; varying float k; void main(){ gl_FragColor=vec4(vec3(1.,.8,.5)*pow(u.y,2.4)*pow(k,1.8)*1.1,1.); }'})); huzme.add(h); }

// --- oyuncu: kukuletali pelerin, deri canta, elde fener
const oy = {p: new V(), v: new V(), yon: Math.PI, yer: true, can: 3, dok: 0, faz: 0, coyote: 0, istek: 0, ez: 1, g: new THREE.Group()}, uHiz = {value: 0};
const govde = new THREE.Group(), kol = [], bacak = [];
{
  const pel = pbr({r: R(kumas_r), n: NM(kumas_n), color: '#a81f1c', side: THREE.DoubleSide, pelerin: 1, mat: 1, ek: {uHiz}, normalScale: new THREE.Vector2(.8, .8)}), ten = pbr({color: '#c98f6b', roughness: .55}), pan = pbr({r: R(kumas_r), n: NM(kumas_n), color: '#3a3f55'}), koyu = pbr({color: '#1a1210', roughness: .9});
  const yuzey = (fn, a, b, uk = 4, vk = 2) => { const g = new Kur(); g.izgara(a, b, (s, t) => { const [x, y, z] = fn(s, t); g.k({x, y, z}, {x: 0, y: 1, z: 0}, t * uk, s * vk); }); const q = g.geo(); q.computeVertexNormals(); const N = q.attributes.normal; for (let i = 0; i <= a; i++) { const p = i * (b + 1), r = p + b, x = N.getX(p) + N.getX(r), y = N.getY(p) + N.getY(r), z = N.getZ(p) + N.getZ(r), l = Math.hypot(x, y, z) || 1; if (Math.abs(q.attributes.position.getX(p) - q.attributes.position.getX(r)) < 1e-4) { N.setXYZ(p, x / l, y / l, z / l); N.setXYZ(r, x / l, y / l, z / l); } } return q; };
  // pelerin: one dogru acik, asagi indikce kivrimlanir
  govde.add(mesh(yuzey((s, t) => { const a = lerp(.32, 5.96, t), k = s * s, kv = Math.sin(a * 11 + 1) * .028 * k + Math.sin(a * 5) * .03 * k, r = lerp(.155, .44, s ** .75) + kv; return [Math.sin(a) * r * 1.05, 1.36 - s * .98 + Math.sin(a * 11) * .012 * k, Math.cos(a) * r * lerp(.85, 1, s)]; }, 30, 110, 5, 2.4), pel));
  govde.add(mesh(yuzey((s, t) => { const a = t * 6.28318, r = lerp(.13, .335, s ** .7) + Math.sin(a * 8) * .012 * s; return [Math.sin(a) * r * 1.12, 1.4 - s * .3, Math.cos(a) * r * .85]; }, 10, 60, 4, .8), pel));
  // kukulete: yuzun onunde acikligi, arkada sarkan ucu var
  govde.add(mesh(yuzey((s, t) => { const a = lerp(-2.45, 2.45, t), e = lerp(.0, 1, s), ac = e * 2.35, r = .235 * (1 + .1 * Math.sin(ac)), z = -Math.cos(ac) * r, k = Math.sin(ac) * r, uc = Math.max(0, 1 - s * 2.2); return [Math.sin(a) * k * .95, 1.585 + Math.cos(a) * k * 1.08 + uc * .05 - (Math.abs(a) > 1.9 ? .02 : 0), z * 1.08 - uc * uc * .2 + .01]; }, 22, 40, 3, 1.2), pel));
  govde.add(mesh(new THREE.SphereGeometry(.15, 24, 18).scale(.88, 1.12, .95), ten, 0, 1.57, .035), mesh(new THREE.SphereGeometry(.2, 20, 14).scale(.9, 1.05, .8), koyu, 0, 1.59, -.035), mesh(new THREE.CylinderGeometry(.19, .23, .55, 18), pan, 0, .98, 0));
  for (const x of [-.052, .052]) govde.add(mesh(new THREE.SphereGeometry(.017, 8, 6), koyu, x, 1.585, .172)); govde.add(mesh(new THREE.SphereGeometry(.024, 10, 8), ten, 0, 1.55, .182));
  const atk = new THREE.TorusGeometry(.165, .055, 10, 28).rotateX(Math.PI / 2).scale(1.05, 1.1, .95); govde.add(mesh(atk, pbr({r: R(kumas_r), n: NM(kumas_n), color: '#d69a2c'}), 0, 1.385, .01));
  const can = new THREE.Group(); can.position.set(0, 1.02, -.36); can.rotation.x = .08; const kut = (w, h, d, r) => { const s = new THREE.Shape(), x = w / 2 - r, y = h / 2 - r; s.absarc(x, y, r, 0, Math.PI / 2); s.absarc(-x, y, r, Math.PI / 2, Math.PI); s.absarc(-x, -y, r, Math.PI, 4.712); s.absarc(x, -y, r, 4.712, 6.283); return new THREE.ExtrudeGeometry(s, {depth: d - .06, bevelSize: .03, bevelThickness: .03, bevelSegments: 4, curveSegments: 6}).translate(0, 0, -d / 2 + .03); };
  can.add(mesh(kut(.34, .4, .2, .06), deri), mesh(kut(.36, .2, .24, .05), deri, 0, .13, -.01), mesh(kut(.2, .15, .1, .03), deri, 0, -.08, -.13), mesh(new THREE.CylinderGeometry(.075, .075, .44, 18).rotateZ(Math.PI / 2), kumas, 0, .3, 0)); for (const x of [-.12, .12]) can.add(mesh(new THREE.TorusGeometry(.082, .012, 6, 18).rotateY(Math.PI / 2), deri, x, .3, 0), mesh(new THREE.BoxGeometry(.03, .05, .02), pirinc, x * .8, .04, -.145)); govde.add(can);
  for (const s of [-1, 1]) {
    const k = new THREE.Group(); k.position.set(s * .23, 1.25, .02); k.add(mesh(new Kur().boru([[0, .02, 0], [s * .02, -.2, .01], [0, -.42, .05]], [.07, .075, .085], 14, 2, 2).geo(), pan), mesh(new THREE.SphereGeometry(.052, 14, 10).scale(.9, 1.2, .9), deri, 0, -.47, .06)); kol.push(k); govde.add(k);
    const b = new THREE.Group(); b.position.set(s * .1, .52, 0); b.add(mesh(new Kur().boru([[0, .05, 0], [0, -.25, .01], [0, -.4, 0]], [.09, .075, .07], 14, 2, 2).geo(), pan), mesh(new THREE.CylinderGeometry(.078, .07, .2, 16), deri, 0, -.36, 0), mesh(new THREE.SphereGeometry(.085, 16, 12).scale(.85, .65, 1.6), deri, 0, -.465, .05)); bacak.push(b); oy.g.add(b);
  }
}
const elF = new THREE.Group(); elF.position.set(0, -.5, .07); const elFen = fenerYap(.17); elFen.position.y = -.36; elFen.cam.material.color.set('#ffb050').multiplyScalar(4.5); elF.add(elFen);
const elH = hale('#ffa540', 1.3, .55); elH.position.y = -.22; elF.add(elH); kol[1].add(elF); oy.g.add(govde); sahne.add(oy.g);
const elIsik = new THREE.PointLight('#ffb978', 9, 14, 1.8); sahne.add(elIsik);
const isiklar = [0, 1, 2].map(() => { const l = new THREE.PointLight('#ffb066', 0, 24, 1.7); sahne.add(l); return l; });
const ok = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape([[0, .62], [.42, -.15], [0, .05], [-.42, -.15]].map(a => new THREE.Vector2(...a)))).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({color: '#ffc83a', side: THREE.DoubleSide, transparent: true, opacity: .9, depthTest: false})); ok.renderOrder = 5; sahne.add(ok);

// --- golgeler (dusman)
const gG = new THREE.IcosahedronGeometry(.8, 14), GN = 'float h3(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); } float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+1.),f.x),f.y),f.z); }';
const gM = new THREE.ShaderMaterial({uniforms: ortak, vertexShader: `uniform float uT; varying float f,yy; varying vec3 o; ${GN} void main(){ vec3 p=position; float fz=modelMatrix[3].x*.3; yy=p.y; float a=smoothstep(.15,-.8,p.y); p.xz*=1.+a*.35; o=p; o.y-=uT*.9; float d=n3(o*2.6+fz)-.5; p+=normal*d*(.22+a*.3); p.y-=a*(.2+.35*n3(vec3(p.xz*3.5,uT*1.1+fz))); vec4 v=modelViewMatrix*vec4(p,1.); f=1.-abs(dot(normalize(normalMatrix*normal),normalize(-v.xyz))); gl_Position=projectionMatrix*v; }`,
  fragmentShader: `varying float f,yy; varying vec3 o; uniform float uT; ${GN} void main(){ float n=n3(o*4.5)*.6+n3(o*10.)*.4; float al=smoothstep(1.02,.55,f+(n-.5)*.5)*smoothstep(-1.05,-.35,yy+n*.5-.2); if(al<fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.06711,.00584))))) discard; gl_FragColor=vec4(vec3(.004,.002,.01)+vec3(.42,.09,1.)*(pow(f,2.2)*2.6+smoothstep(.52,.75,n)*.9),1.); }`});
const gozM = new THREE.MeshBasicMaterial({color: new THREE.Color('#ffdf80').multiplyScalar(3)}), gozG = new THREE.SphereGeometry(.11, 8, 6).scale(1, 1.5, .6);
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

function basla() {
  if (giris.ayarda || $('basla').disabled) return;
  sesBaslat();
  oy.p.set(BASLA.x, yuk(BASLA.x, BASLA.z), BASLA.z); oy.v.set(0, 0, 0); oy.can = 3; oy.dok = 0; oy.yon = Math.PI; yaw = 0; sure = 0; el = 11; yanan = 0;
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
  if (oy.istek > 0 && oy.coyote > 0) { oy.v.y = 9; oy.yer = false; oy.coyote = oy.istek = 0; oy.ez = 1.25; ses.zipla(); patla(oy.p, 6, '#4a4238', 2, .4, .3, .1); }
  const ox = oy.p.x, oz = oy.p.z, su = (x, z) => yuk(x, z) < -.45;
  oy.p.x += oy.v.x * dt; oy.p.z += oy.v.z * dt; cik(oy.p, .4);
  if (su(oy.p.x, oy.p.z)) { if (!su(oy.p.x, oz)) oy.p.z = oz; else if (!su(ox, oy.p.z)) oy.p.x = ox; else { oy.p.x = ox; oy.p.z = oz; } }
  const y = yuk(oy.p.x, oy.p.z); oy.v.y -= 24 * dt; oy.p.y += oy.v.y * dt;
  if (oy.p.y <= y || (oy.yer && oy.v.y <= 0 && oy.p.y - y < .35)) { if (!oy.yer && oy.v.y < -4) { oy.ez = .72; patla(oy.p, 8, '#4a4238', 2.5, .4, .3, .1); } oy.p.y = y; oy.v.y = 0; oy.yer = true; } else oy.yer = false;
  oy.dok -= dt;
}
function canlandir(dt) {
  const hz = Math.hypot(oy.v.x, oy.v.z); if (hz > .5) oy.yon = aci(oy.yon, Math.atan2(oy.v.x, oy.v.z), 1 - Math.exp(-dt * 12));
  const o = oy.faz; oy.faz += hz * dt * 1.75; if (oy.yer && hz > 2 && Math.floor(o / Math.PI) !== Math.floor(oy.faz / Math.PI)) { ses.adim(); patla(oy.p, 2, oy.p.y < .3 ? '#8fb0e8' : '#3a342c', 1.2, .35, .28, .08); }
  const s = Math.sin(oy.faz) * Math.min(1, hz / 5), hv = !oy.yer;
  bacak[0].rotation.x = hv ? .7 : s * .95; bacak[1].rotation.x = hv ? -.5 : -s * .95; kol[0].rotation.x = hv ? -2.2 : -s * .9; kol[1].rotation.x = -1.15 + s * .15; elF.rotation.x = 1.15 - s * .4; kol[0].rotation.z = hv ? -.5 : -.12;
  oy.ez += (1 - oy.ez) * Math.min(1, dt * 11); govde.scale.set(1 / Math.sqrt(oy.ez), oy.ez, 1 / Math.sqrt(oy.ez)); govde.position.y = Math.abs(Math.cos(oy.faz)) * .07 * Math.min(1, hz / 5); govde.rotation.x = Math.min(.2, hz * .025);
  uHiz.value += (Math.min(1, hz / 7) + (oy.yer ? 0 : .35) - uHiz.value) * Math.min(1, dt * 7);
  oy.g.position.copy(oy.p); oy.g.rotation.y = oy.yon; oy.g.visible = oy.dok <= 0 || Math.sin(zaman * 38) > -.2;
  elIsik.position.set(oy.p.x + Math.sin(yaw) * .8 + Math.sin(oy.yon) * .6, oy.p.y + 2.1, oy.p.z + Math.cos(yaw) * .8 + Math.cos(oy.yon) * .6); elIsik.intensity = (9 + Math.sin(zaman * 11) * .5 + Math.sin(zaman * 17) * .4) * lerp(.55, 1, gece);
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
    f.cam.material.color.set('#ffa648').multiplyScalar(.012 + f.t * 7 * ti); f.hale.material.opacity = f.t * .5; f.hale.scale.setScalar(4.5 * ti); f.sutun.material.uniforms.o.value = lerp(1.6, .5, gece) * (1 - f.t); f.fen.rotation.z = Math.sin(zaman * 1.3 + f.x) * .05; f.sutun.visible = f.t < .98;
    if (f.yan && Math.random() < dt * 2.5) patla(f.isikYer, 1, '#ff9d2e', .5, 1.6, .22);
  }
  const s = FENER.filter(f => f.t > .02).sort((a, b) => Math.hypot(a.x - oy.p.x, a.z - oy.p.z) - Math.hypot(b.x - oy.p.x, b.z - oy.p.z));
  isiklar.forEach((l, i) => { const f = s[i]; if (f) l.position.copy(f.isikYer); l.intensity = f ? 42 * f.t * sm(75, 40, Math.hypot(f.x - oy.p.x, f.z - oy.p.z)) : 0; });
}
// --- gun dongusu: gunes batarken sacilma rengi, isik ve pozlama birlikte degisir
let el = 7, gece = 0; const gR = new THREE.Color(), aR = new THREE.Color(), LG = new V(), gAz = [-.52, -.854], sX = new V(), sY = new V();
function gokGuncelle(dt, zorla) {
  const h = hal === 'oyun' ? Math.max(-9, 11 - sure * .14) : hal === 'kazandi' ? Math.min(11, Math.max(el, -3.5) + dt * 1.7) : hal === 'menu' ? 8 : el; el = zorla || Math.abs(h - el) > 8 ? h : el + (h - el) * Math.min(1, dt * 3);
  const e = el * Math.PI / 180; ortak.uGunes.value.set(gAz[0] * Math.cos(e), Math.sin(e), gAz[1] * Math.cos(e)); gece = 1 - sm(-5, 3.5, el);
  gunesGecir(Math.max(e, -.03), gR).multiplyScalar(E0 * sm(-1.6, 1.2, el)); aR.setRGB(.5, .66, 1).multiplyScalar(2.1 * (1 - sm(-7, -1, el))); ortak.uGunesR.value.copy(gR); ortak.uAyR.value.copy(aR); ortak.uYildiz.value = 1 - sm(-7, -1.5, el);
  ortak.uAmb.value.setRGB(.55, .62, .85).multiplyScalar(lerp(.085, 1.1, sm(-7, 8, el))); const g = el > -1.6; ay.color.copy(g ? gR : aR); ay.intensity = 1; LG.copy(g ? ortak.uGunes.value : ortak.uAy.value); if (LG.y < .07) { LG.y = .07; LG.normalize(); }
  cizer.toneMappingExposure = lerp(2.05, .76, sm(-6.5, 5, el)); sahne.environmentIntensity = lerp(1.7, 1.75, sm(-6, 4, el)); sahne.environmentIntensity *= .9;
}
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
  gokGuncelle(dt);
  kuleHale.material.opacity = huzme.visible ? .45 : 0; kuleCam.material.color.set('#ffd08a').multiplyScalar(huzme.visible ? 14 : .02); huzme.rotation.y += dt * .8;
  const h = hal === 'oyun' && hedef(); ok.visible = !!h; if (h) { const a = Math.atan2(h.x - oy.p.x, h.z - oy.p.z), r = 1.75 + Math.sin(zaman * 5) * .12; ok.position.set(oy.p.x + Math.sin(a) * r, Math.max(oy.p.y, yuk(oy.p.x + Math.sin(a) * r, oy.p.z + Math.cos(a) * r)) + .25, oy.p.z + Math.cos(a) * r); ok.rotation.y = a; }
  for (let i = 0; i < PN; i++) { const q = pv[i]; if (q.o <= 0) { ps[i] = 0; continue; } q.o -= dt; q.v.multiplyScalar(1 - dt * 2.2); q.v.y -= dt * 1.5; pp[i * 3] += q.v.x * dt; pp[i * 3 + 1] += q.v.y * dt; pp[i * 3 + 2] += q.v.z * dt; const o = Math.max(0, q.o / q.t); ps[i] = q.b; pc[i * 3] = q.c.r * o; pc[i * 3 + 1] = q.c.g * o; pc[i * 3 + 2] = q.c.b * o; }
  pg.attributes.position.needsUpdate = pg.attributes.renk.needsUpdate = pg.attributes.boy.needsUpdate = true;
  if (mesajT > 0 && (mesajT -= dt) <= 0) $('mesaj').classList.remove('a'); else if (mesajT <= 0) $('mesaj').classList.remove('a');
  if (hal === 'oyun') $('sure').textContent = dk(sure);
  kamera(dt);
  const o = hal === 'oyun' || hal === 'bitti' ? sX.set(oy.p.x - Math.sin(yaw) * 14, oy.p.y, oy.p.z - Math.cos(yaw) * 14) : hal === 'menu' ? sX.set(kX.x * .55, 0, kX.z * .55) : sX.copy(kule.position);
  golgeYer(o); D.gok.position.copy(kam.position); const a = .14; D.un.uYer.value.set(Math.round((hal === 'oyun' || hal === 'bitti' ? oy.p.x : 999) / a) * a, Math.round((oy.p.z - Math.cos(yaw) * 3) / a) * a, D.yk.visible && hal !== 'menu' && hal !== 'kazandi' ? 14 : 0);
}
// golge haritasi isik uzayinda piksele oturur, yururken kenarlar titremez
const gx = new V(), gy = new V();
function golgeYer(o) { gx.set(0, 1, 0).cross(LG).normalize(); gy.crossVectors(LG, gx); const q = 68 / KAL[kal].golge, x = Math.round(o.dot(gx) / q) * q, y = Math.round(o.dot(gy) / q) * q, z = o.dot(LG); ay.target.position.set(0, 0, 0).addScaledVector(gx, x).addScaledVector(gy, y).addScaledVector(LG, z); ay.position.copy(ay.target.position).addScaledVector(LG, 95); }
const hR = new THREE.Color();
function ciz() { cizer.info.reset(); atm.ciz(sahne); hR.copy(el > -2 ? gR : aR).multiplyScalar(el > -2 ? .045 : .05); isle.ciz(sahne, kam, el > -2 ? ortak.uGunes.value : ortak.uAy.value, hR); }
// yavas bilgisayarda kaliteyi kendisi dusurur
let kare = 0, topla = 0;
function dongu(t) {
  const g = (t - son) / 1000; son = t; const dt = Math.min(.05, g);
  if (g < .5 && !elle && ++kare > 20) { topla += g; if (kare === 80) { if (topla / 60 > 1 / 36 && kal < 3) { kalite(kal + 1); kare = 0; } else kare = 20; topla = 0; } }
  for (let k = Math.max(1, Math.ceil(dt / .026)), i = 0; i < k; i++) guncelle(dt / k);
  ciz(); requestAnimationFrame(dongu);
}
await hepsiHazir(); kalite(kal); hud(); oy.p.set(BASLA.x, yuk(BASLA.x, BASLA.z), BASLA.z);
$('basla').disabled = false; panel('Fener Adası', GIRIS, 'Oyna');
window.OYUN = {guncelle, basla, oy, golge, FENER, KULE, hedef, ciz, kalite: y => { kalite(y); elle = true; }, sure: s => { sure = s; }, isle, bilgi: () => ({hal, sure, yanan, yaw, el, gece, kal, can: oy.can, cagri: cizer.info.render.calls, ucgen: cizer.info.render.triangles, engel: engel.length}), yaw: a => { yaw = a; }};
gokGuncelle(0, true); requestAnimationFrame(t => { son = t; dongu(t); });
