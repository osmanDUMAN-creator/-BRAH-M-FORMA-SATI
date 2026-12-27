// PBR malzeme fabrikasi: renk + (normal.xy, puruzluluk) dokusu, ruzgar, yaprak isik gecirgenligi, atmosfer
import * as THREE from 'three';
import {ortak, GLSL_GOK} from './atmosfer.js';
const dokular = {}; let kalan = [];
export let ANI = 8;
export function doku(url, {srgb = false, ters = true, tekrar = true} = {}) {
  const k = url.length + url.slice(-60) + srgb + ters; if (dokular[k]) return dokular[k];
  const t = dokular[k] = new THREE.Texture(), im = new Image(); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.flipY = ters; t.anisotropy = ANI; if (tekrar) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.image = im;
  kalan.push(new Promise((ok, ko) => { im.onload = () => { t.needsUpdate = true; ok(); }; im.onerror = () => ko(new Error('doku')); im.src = url; })); return t;
}
export const pikseller = url => new Promise((ok, ko) => { const im = new Image(); im.onload = () => { const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d', {willReadFrequently: true}); g.drawImage(im, 0, 0); ok(g.getImageData(0, 0, c.width, c.height)); }; im.onerror = () => ko(new Error('doku')); im.src = url; });
export const hepsiHazir = () => Promise.all(kalan);
export const DUNYA = 'vec3 rW=(vec4(-vViewPosition,0.)*viewMatrix).xyz;';
export const SIS = `#include <opaque_fragment>
  { ${DUNYA} gl_FragColor.rgb=hava(gl_FragColor.rgb,rW); }`;
export function isikGecir(k) { return THREE.ShaderChunk.lights_physical_pars_fragment.replace('reflectedLight.directDiffuse += irradiance * diffuseBRDF', `reflectedLight.directDiffuse += saturate(dot(-geometryNormal,directLight.direction)*.55+.3)*directLight.color*BRDF_Lambert(material.diffuseContribution*vec3(1.15,1.25,.55))*${k.toFixed(2)}; reflectedLight.directDiffuse += irradiance * diffuseBRDF`); }
let no = 0;
export function pbr({r, n, kart = 0, ruzgar = 0, gecir = 0, soluk = 0, pelerin = 0, mat = 0, ek, ...o} = {}) {
  const m = new THREE.MeshStandardMaterial({roughness: 1, metalness: 0, ...o}); if (r) m.map = r; if (n) m.normalMap = n;
  if (kart) { m.side = THREE.DoubleSide; m.alphaTest = .38; m.alphaToCoverage = true; m.shadowSide = THREE.DoubleSide; }
  const ad = 'pbr' + no++;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, ortak, ek);
    if (ruzgar) s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef USE_INSTANCING
        vec3 ip=instanceMatrix[3].xyz; float ky=max(position.y,0.); ky=ky*ky*${ruzgar.toFixed(4)}; float es=.6+.4*sin(uT*.5+ip.x*.07);
        transformed.x+=(sin(uT*1.4+ip.x*.3+ip.z*.2)*.7+.5)*ky*es; transformed.z+=cos(uT*1.1+ip.z*.3)*ky*.6*es;
        float ti=length(position.xz)*${(ruzgar * 3).toFixed(4)}; transformed.y+=sin(uT*3.1+position.x*3.+position.z*2.+ip.x)*ti*.35;
      #endif`);
    if (pelerin) s.vertexShader = 'uniform float uT,uHiz;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      { float al=clamp((1.25-position.y)/.85,0.,1.); al*=al; float ar=smoothstep(.1,-.35,position.z); transformed.z-=al*uHiz*.26*(.35+ar); transformed.y+=al*uHiz*.1*ar; transformed.xz+=normalize(position.xz+.001)*al*sin(uT*(3.+uHiz*7.)+position.y*7.+atan(position.x,position.z)*3.)*(.012+.03*uHiz); }`);
    let f = s.fragmentShader;
    if (n && !kart) f = f.replace('#include <roughnessmap_fragment>', 'float roughnessFactor=roughness*texture2D(normalMap,vNormalMapUv).b;');
    if (n) f = f.replace('#include <normal_fragment_maps>', `vec3 mapN=vec3(texture2D(normalMap,vNormalMapUv).xy*2.-1.,0.)*vec3(normalScale,1.); mapN.z=sqrt(max(.02,1.-dot(mapN.xy,mapN.xy))); normal=normalize(tbn*mapN);`);
    if (kart) f = f.replace('#include <alphatest_fragment>', '{ vec2 tb=vec2(textureSize(map,0)); vec2 a=dFdx(vMapUv)*tb,b=dFdy(vMapUv)*tb; diffuseColor.a*=1.+max(0.,.5*log2(max(dot(a,a),dot(b,b))))*.17; }\n#include <alphatest_fragment>');
    if (kart || mat) f = f.replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n material.specularF90=.18; material.specularColor*=.45;');
    if (gecir) f = f.replace('#include <lights_physical_pars_fragment>', isikGecir(gecir));
    if (soluk) f = f.replace('#include <clipping_planes_fragment>', `float yk=length(vViewPosition); if(yk<7.5&&fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.06711,.00584))))>smoothstep(4.2,7.5,yk)) discard;`);
    f = f.replace('#include <opaque_fragment>', SIS).replace('void main() {', GLSL_GOK + '\nvoid main() {');
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => ad; return m;
}
