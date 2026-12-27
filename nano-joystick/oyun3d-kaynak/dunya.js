import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';

export const sm = (a, b, v) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
export const lerp = (a, b, t) => a + (b - a) * t;
let tohum = 7;
export const rnd = () => { tohum = (tohum + 0x6D2B79F5) | 0; let t = Math.imul(tohum ^ tohum >>> 15, 1 | tohum); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const hs = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const gur = (x, y) => { const i = Math.floor(x), j = Math.floor(y), a = sm(0, 1, x - i), b = sm(0, 1, y - j); return lerp(lerp(hs(i, j), hs(i + 1, j), a), lerp(hs(i, j + 1), hs(i + 1, j + 1), a), b); };
const fbm = (x, y) => gur(x, y) * .6 + gur(x * 2.1 + 7, y * 2.1) * .28 + gur(x * 4.3, y * 4.3 + 3) * .12;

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

export const ortak = {uT: {value: 0}, uSafak: {value: 0}, uSis: {value: new THREE.Color('#2c3f78')}};

// --- geometri yardimcilari: duz golgeli, kose renkli parcalar
const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), EU = new THREE.Euler();
export function parca(g, renk, {p = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1], ust, boz = 0} = {}) {
  if (g.index) g = g.toNonIndexed();
  g.deleteAttribute('uv');
  const P = g.attributes.position;
  if (boz) for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), k = 1 + (hs(Math.round(x * 50) + Math.round(z * 50) * .7, Math.round(y * 50)) - .5) * boz; P.setXYZ(i, x * k, y * k, z * k); }
  if (typeof s === 'number') s = [s, s, s];
  g.applyMatrix4(M.compose(new THREE.Vector3(...p), Q.setFromEuler(EU.set(...r)), new THREE.Vector3(...s)));
  g.computeVertexNormals(); g.computeBoundingBox();
  const a = new THREE.Color(renk), b = new THREE.Color(ust || renk), c = new THREE.Color(), {min, max} = g.boundingBox, d = new Float32Array(P.count * 3);
  for (let i = 0; i < P.count; i++) c.lerpColors(a, b, (P.getY(i) - min.y) / (max.y - min.y || 1)).toArray(d, i * 3);
  g.setAttribute('color', new THREE.BufferAttribute(d, 3));
  return g;
}
export const birlestir = l => mergeGeometries(l);
export const malz = (ruzgar = 0, saydam = true) => {
  const m = new THREE.MeshLambertMaterial({vertexColors: true, side: ruzgar > .1 ? THREE.DoubleSide : THREE.FrontSide});
  m.onBeforeCompile = s => {
    s.uniforms.uT = ortak.uT;
    if (ruzgar) s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vec3 ip=instanceMatrix[3].xyz; float ky=max(position.y,0.); ky*=ky;
      transformed.x+=sin(uT*1.7+ip.x*.35+ip.z*.2)*ky*${ruzgar.toFixed(4)}; transformed.z+=cos(uT*1.3+ip.z*.3)*ky*${(ruzgar * .7).toFixed(4)};`);
    // kameraya cok yakin agaclar noktalanarak kaybolur, oyuncuyu kapatmaz
    if (saydam) s.fragmentShader = s.fragmentShader.replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
      float yk=length(vViewPosition); if(yk<9.&&fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.06711,.00584))))>smoothstep(5.,9.,yk)) discard;`);
  };
  m.customProgramCacheKey = () => 'm' + ruzgar + saydam;
  return m;
};
export const isikDoku = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.12, 'rgba(255,255,255,.55)'); r.addColorStop(.4, 'rgba(255,255,255,.14)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
})();
export const hale = (renk, boy, op = 1) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({map: isikDoku, color: renk, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: op, fog: false})); s.scale.setScalar(boy); return s; };

export const engel = [];       // {x, z, r}
export const AY = new THREE.Vector3(-.5, .42, -.62).normalize();

export function dunyaKur(sahne) {
  // --- arazi
  const N = 190, B = 170;
  const g = new THREE.PlaneGeometry(B, B, N, N).rotateX(-Math.PI / 2).toNonIndexed(); g.deleteAttribute('uv');
  const P = g.attributes.position;
  for (let i = 0; i < P.count; i++) P.setY(i, yuk(P.getX(i), P.getZ(i)));
  g.computeVertexNormals();
  const col = new Float32Array(P.count * 3), c = new THREE.Color(), R = s => new THREE.Color(s);
  const kum = R('#e3c48d'), islak = R('#8f7f68'), cim1 = R('#4c9a55'), cim2 = R('#86b84c'), kaya = R('#77788c'), toprak = R('#c29a68');
  for (let i = 0; i < P.count; i += 3) {
    const x = (P.getX(i) + P.getX(i + 1) + P.getX(i + 2)) / 3, z = (P.getZ(i) + P.getZ(i + 1) + P.getZ(i + 2)) / 3, y = (P.getY(i) + P.getY(i + 1) + P.getY(i + 2)) / 3;
    c.copy(cim1).lerp(cim2, sm(.35, .68, fbm(x * .09, z * .09)));
    c.lerp(kum, 1 - sm(1.1, 1.7, y + (gur(x * .4, z * .4) - .5) * .6));
    c.lerp(kaya, 1 - sm(.76, .86, g.attributes.normal.getY(i)));
    c.lerp(toprak, (1 - sm(1, 1.7, yolUzak(x, z) + (gur(x, z) - .5) * .7)) * sm(.6, 1.6, y) * .9);
    c.lerp(islak, 1 - sm(.0, .35, y));
    c.multiplyScalar(.93 + hs(x, z) * .14);
    for (let k = 0; k < 3; k++) c.toArray(col, (i + k) * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const yer = new THREE.Mesh(g, malz(0, false)); yer.receiveShadow = true; sahne.add(yer);

  // --- deniz
  const T = 256, hd = new Uint16Array(T * T);
  for (let j = 0; j < T; j++) for (let i = 0; i < T; i++) hd[j * T + i] = THREE.DataUtils.toHalfFloat(yuk((i + .5) / T * B - B / 2, (j + .5) / T * B - B / 2));
  const ht = new THREE.DataTexture(hd, T, T, THREE.RedFormat, THREE.HalfFloatType); ht.minFilter = ht.magFilter = THREE.LinearFilter; ht.needsUpdate = true;
  const deniz = new THREE.Mesh(new THREE.PlaneGeometry(900, 900).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
    uniforms: {...ortak, uH: {value: ht}, uAy: {value: AY}}, transparent: true,
    vertexShader: 'varying vec3 w; void main(){ w=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }',
    fragmentShader: `varying vec3 w; uniform sampler2D uH; uniform float uT,uSafak; uniform vec3 uAy,uSis;
      float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
      float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y); }
      float d(vec2 p){ return n(p*.55+uT*vec2(.35,.2))*.6+n(p*1.3-uT*vec2(.3,.45))*.4; }
      void main(){
        vec2 uv=w.xz/${B}.+.5; float der=4.; if(all(greaterThan(uv,vec2(0.)))&&all(lessThan(uv,vec2(1.)))) der=-texture2D(uH,uv).r;
        float uz=distance(cameraPosition,w); vec2 e=vec2(.25,0.); float a=d(w.xz);
        vec3 nr=normalize(vec3(a-d(w.xz+e.xy),.42+uz*.012,a-d(w.xz+e.yx))); vec3 v=normalize(cameraPosition-w);
        vec3 sig=mix(vec3(.05,.34,.42),vec3(.16,.62,.62),uSafak), dn=mix(vec3(.015,.06,.17),vec3(.05,.25,.42),uSafak);
        vec3 c=mix(sig,dn,smoothstep(0.,3.4,der));
        float fr=pow(1.-max(dot(nr,v),0.),4.); c=mix(c,mix(vec3(.14,.2,.46),vec3(.95,.6,.45),uSafak),fr*.65);
        float sp=pow(max(dot(nr,normalize(v+uAy)),0.),140.); c+=smoothstep(.25,.6,sp)*mix(vec3(.75,.85,1.),vec3(1.,.85,.6),uSafak)*.9;
        float dal=sin(der*7.5+uT*1.5+n(w.xz*.45)*4.); float kop=smoothstep(.82,.95,dal)*(1.-smoothstep(.1,1.5,der))+(1.-smoothstep(.04,.2,der+n(w.xz*2.)*.12));
        c=mix(c,mix(vec3(.62,.74,.95),vec3(1.),uSafak),clamp(kop,0.,1.)*.8);
        c=mix(c,uSis,smoothstep(70.,300.,uz));
        gl_FragColor=vec4(c,mix(.72,1.,smoothstep(0.,2.,der)));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`})); deniz.renderOrder = 1; sahne.add(deniz);

  // --- gok
  const gok = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 20), new THREE.ShaderMaterial({
    uniforms: {...ortak, uAy: {value: AY}}, side: THREE.BackSide, depthWrite: false,
    vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 d; uniform vec3 uAy,uSis; uniform float uT,uSafak;
      float h3(vec3 p){ return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453); }
      float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
      float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y); }
      void main(){ vec3 v=normalize(d); float y=max(v.y,0.), m=max(dot(v,uAy),0.);
        vec3 gc=mix(uSis,vec3(.025,.045,.16),smoothstep(0.,.55,y));
        gc+=vec3(.42,.16,.2)*exp(-y*9.)*smoothstep(-.3,1.,dot(normalize(v.xz),normalize(vec2(.8,-.5))));
        gc+=vec3(.2,.28,.5)*pow(m,10.)*.7;
        vec3 q=v*110.; vec3 id=floor(q); float s=h3(id); vec3 o=fract(q)-.5; gc+=step(.985,s)*smoothstep(.32,.0,length(o))*(.55+.45*sin(uT*2.+s*900.))*smoothstep(.04,.3,y)*1.3;
        float ay=smoothstep(.9975,.9979,m); vec2 k=v.xy*60.; gc=mix(gc,vec3(1.1,1.12,1.15)-n(k)*.28,ay);
        vec3 sb=mix(vec3(1.,.55,.32),vec3(.3,.5,.78),smoothstep(0.,.5,y)); sb+=vec3(1.,.6,.25)*pow(m,14.)+ay*vec3(1.6,1.3,.8);
        vec3 c=mix(gc,sb,uSafak);
        vec2 b=v.xz/(v.y+.18)*1.5+uT*.006; float bl=smoothstep(.52,.8,n(b)*.55+n(b*2.3)*.3+n(b*5.)*.15)*smoothstep(.03,.2,v.y);
        c=mix(c,mix(vec3(.1,.13,.3)+pow(m,6.)*.25,vec3(1.,.76,.66),uSafak),bl*.6);
        gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`})); gok.renderOrder = -1; sahne.add(gok);

  // --- bitkiler
  const cyl = (a, b, h, n) => new THREE.CylinderGeometry(a, b, h, n), ico = (r, d) => new THREE.IcosahedronGeometry(r, d);
  const cam = birlestir([parca(cyl(.16, .26, 1.4, 6), '#5b3d2e', {p: [0, .6, 0]}),
    ...[[1.75, 2, 1.9, .1], [1.4, 1.8, 3.05, .9], [.98, 1.7, 4.15, 1.9]].map(([r, h, y, a], i) => parca(new THREE.ConeGeometry(r, h, 8), ['#1f5c4d', '#27705a', '#318266'][i], {p: [0, y, 0], r: [0, a, .03], ust: ['#2f7a62', '#3b8f6c', '#58ad7c'][i], boz: .12}))]);
  const mese = birlestir([parca(cyl(.17, .3, 2, 6), '#6b4632', {p: [0, .9, 0], r: [0, 0, .06]}),
    parca(ico(1.35, 1), '#3f7f3f', {p: [0, 2.9, 0], ust: '#94b84b', s: [1, .85, 1], boz: .2}), parca(ico(.95, 1), '#3f7f3f', {p: [1, 2.4, .3], ust: '#85ad47', boz: .2}), parca(ico(.85, 1), '#39753d', {p: [-.8, 2.35, -.5], ust: '#7da645', boz: .2})]);
  const pal = []; for (let i = 0; i < 6; i++) pal.push(parca(cyl(.13 - i * .008, .17 - i * .008, .78, 6), i % 2 ? '#8d6a4a' : '#9b7756', {p: [i * i * .045, .35 + i * .72, 0], r: [0, 0, -i * .12]}));
  for (let i = 0; i < 8; i++) {
    const y = new THREE.PlaneGeometry(.62, 2.5, 2, 5).translate(0, 1.25, 0), p = y.attributes.position;
    for (let k = 0; k < p.count; k++) { const u = p.getY(k) / 2.5, x = p.getX(k) * Math.sin(Math.min(1, u * 1.15 + .12) * Math.PI); p.setXYZ(k, x, .55 * u - 1.9 * u * u - Math.abs(x) * .5, u * 2.3); }
    pal.push(parca(y, '#3f9a5c', {p: [1.35, 4.35, 0], r: [0, i * Math.PI / 4 + .2, 0], ust: '#7cc466'}));
  }
  const palm = birlestir(pal);
  const tas = parca(ico(1, 1), '#5c5e74', {s: [1, .72, .9], ust: '#a1a3b3', boz: .38});
  const ot = []; for (let i = 0; i < 4; i++) { const t = new THREE.BufferGeometry(); t.setAttribute('position', new THREE.Float32BufferAttribute([-.05, 0, 0, .05, 0, 0, .1, .5 + (i % 2) * .16, .06], 3)); t.setAttribute('uv', new THREE.Float32BufferAttribute(6, 2)); ot.push(parca(t, '#3f8a4b', {p: [Math.sin(i * 2) * .13, 0, Math.cos(i * 2) * .13], r: [0, i * 1.7, 0], ust: '#a8cf5c'})); }
  const cicek = r => birlestir([parca(cyl(.015, .02, .4, 4), '#4e9a52', {p: [0, .2, 0]}), parca(ico(.09, 0), r, {p: [0, .43, 0], s: [1.2, .7, 1.2]})]);

  const doldur = (geo, mat, n, kosul, olcek, r = 0, golge = true) => {
    const im = new THREE.InstancedMesh(geo, mat, n), m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), rk = new THREE.Color(); let k = 0;
    for (let d = 0; k < n && d < n * 60; d++) {
      const x = (rnd() - .5) * 124, z = (rnd() - .5) * 124, y = yuk(x, z);
      if (y < .25 || !kosul(x, y, z) || Math.hypot(x - KULE.x, z - KULE.z) < 6.5 || Math.hypot(x - BASLA.x, z - BASLA.z) < (r ? 9 : 2) || FENER.some(f => Math.hypot(x - f.x, z - f.z) < (r ? 4.2 : 1.2))) continue;
      const s = olcek * (.75 + rnd() * .55);
      if (r && engel.some(o => Math.hypot(x - o.x, z - o.z) < o.r + r * s + 1.3)) continue;
      im.setMatrixAt(k, m.compose(new THREE.Vector3(x, y - .06, z), q.setFromEuler(e.set(0, rnd() * 6.3, 0)), new THREE.Vector3(s, s * (.9 + rnd() * .25), s)));
      im.setColorAt(k, rk.setScalar(.82 + rnd() * .3)); if (r) engel.push({x, z, r: r * s}); k++;
    }
    im.count = k; im.castShadow = golge; im.receiveShadow = true; im.frustumCulled = false; sahne.add(im); return im;
  };
  const orman = (x, z) => fbm(x * .055 + 30, z * .055);
  const aM = malz(.0045);
  doldur(cam, aM, 120, (x, y, z) => y > 2 && yolUzak(x, z) > 3 && orman(x, z) > .47, 1.1, .4);
  doldur(mese, aM, 55, (x, y, z) => y > 1.7 && yolUzak(x, z) > 2.8 && orman(x, z) < .56, 1.1, .42);
  doldur(palm, aM, 24, (x, y, z) => y > .6 && y < 1.5 && yolUzak(x, z) > 2.5, 1, .32);
  doldur(tas, malz(), 60, (x, y, z) => yolUzak(x, z) > 2, .85, .85);
  const oM = malz(.32, false);
  const otlar = doldur(birlestir(ot), oM, 6500, (x, y, z) => y > 1.5 && yolUzak(x, z) > 1.5 && gur(x * .3, z * .3) > .3, 1.05, 0, false);
  ['#f6e7ff', '#ff9a8b', '#ffd257'].forEach(r => doldur(cicek(r), oM, 130, (x, y, z) => y > 1.6 && yolUzak(x, z) > 1.6 && yolUzak(x, z) < 6, 1.1, 0, false));

  // ates bocekleri
  const fb = [], ff = []; for (let i = 0; i < 260; i++) { const x = (rnd() - .5) * 100, z = (rnd() - .5) * 100, y = yuk(x, z); if (y > 1.3) { fb.push(x, y + .5 + rnd() * 2, z); ff.push(rnd() * 100); } }
  const fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.Float32BufferAttribute(fb, 3)); fg.setAttribute('f', new THREE.Float32BufferAttribute(ff, 1));
  sahne.add(new THREE.Points(fg, new THREE.ShaderMaterial({uniforms: {...ortak, m: {value: isikDoku}}, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'attribute float f; uniform float uT; varying float a; void main(){ vec3 p=position+vec3(sin(uT*.6+f),sin(uT*.9+f*2.)*.5,cos(uT*.5+f*3.))*1.1; a=smoothstep(-.1,1.,sin(uT*1.6+f*5.)); vec4 v=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*v; gl_PointSize=min(40.,260./-v.z); }',
    fragmentShader: 'uniform sampler2D m; uniform float uSafak; varying float a; void main(){ gl_FragColor=vec4(vec3(1.,.85,.35)*texture2D(m,gl_PointCoord).a*a*(1.-uSafak)*1.5,1.); }'})));
  return {yer, otlar, deniz, gok};
}
