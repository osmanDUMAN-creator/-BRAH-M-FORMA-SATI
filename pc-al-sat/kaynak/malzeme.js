// PBR malzemeler. Hepsi ayni isik modelini kullanir: gunes + golge haritasi, atmosferden gelen ortam isigi,
// binalarin actigi gokyuzu payi ve lamba isiklari (sehir isik haritasi, bkz. isik.js).
import * as THREE from 'three';
import {ortak, GLSL_GOK} from './atmosfer.js';
let kalan = [];
export const resim = url => { const p = new Promise((ok, ko) => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => ko(new Error('doku')); im.src = url; }); kalan.push(p); return p; };
export function doku(url, {srgb = false, ters = false, tekrar = false} = {}) {
  const t = new THREE.Texture(); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.flipY = ters; t.anisotropy = 8; if (tekrar) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  resim(url).then(im => { t.image = im; t.needsUpdate = true; }); return t;
}
export const hepsiHazir = () => Promise.all(kalan);
const pikseller = async (url, b) => { const im = await resim(url), c = document.createElement('canvas'); c.width = c.height = b; const g = c.getContext('2d', {willReadFrequently: true}); g.drawImage(im, 0, 0, b, b); return g.getImageData(0, 0, b, b).data; };
// katmanli yuzey dokusu: r = renk + yukseklik, n = normal.xy + puruzluluk
export async function katmanlar(liste, D) {
  const n = liste.length, ra = new Uint8Array(D * D * 4 * n), na = new Uint8Array(D * D * 4 * n);
  await Promise.all(liste.map(async (k, i) => { const [r, q, h] = await Promise.all(k.map(u => pikseller(u, D))), o = i * D * D * 4; ra.set(r, o); na.set(q, o); for (let s = 3; s < h.length; s += 4) ra[o + s] = na[o + s] = h[s - 3]; }));
  const dizi = (d, s) => { const t = new THREE.DataArrayTexture(d, D, D, n); t.format = THREE.RGBAFormat; t.colorSpace = s ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t; };
  return {uRa: {value: dizi(ra, true)}, uNa: {value: dizi(na, false)}};
}
// sehir geneli uniformlar
export const sehirU = {uIsik: {value: null}, uIc: {value: null}, uGece: {value: 0}, uAlan: {value: new THREE.Vector4(-48, -38, 96, 76)}};
export const DUNYA = 'vec3 rW=(vec4(-vViewPosition,0.)*viewMatrix).xyz, wP=cameraPosition+rW;';
const ISIK = `uniform sampler2D uIsik,uIc; uniform float uGece; uniform vec4 uAlan;
  vec3 cerc(vec3 N,vec3 P,vec2 q,vec2 n){ vec3 a=dFdx(P),b=dFdy(P); vec2 c=dFdx(q),d=dFdy(q); vec3 e=cross(b,N),f=cross(N,a); vec3 T=e*c.x+f*d.x,B=e*c.y+f*d.y; float m=max(dot(T,T),dot(B,B)); if(m<1e-20) return N; float k=inversesqrt(m); return normalize(T*k*n.x+B*k*n.y+N*sqrt(max(.05,1.-dot(n,n)))); }
  float gurul(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); vec4 h=fract(sin(vec4(dot(i,vec2(127.1,311.7)),dot(i+vec2(1,0),vec2(127.1,311.7)),dot(i+vec2(0,1),vec2(127.1,311.7)),dot(i+1.,vec2(127.1,311.7))))*43758.5453); return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y); }`;
const SEHIR = `#include <lights_fragment_end>
  { vec3 wN=(vec4(normal,0.)*viewMatrix).xyz, gN=(vec4(normalize(vNormal)*faceDirection,0.)*viewMatrix).xyz; vec2 lu=(wP.xz+gN.xz*.4-uAlan.xy)/uAlan.zw; vec4 a=texture2D(uIsik,lu); vec3 b=texture2D(uIc,lu).rgb;
    float gv=mix(pow(a.a,.68),1.,smoothstep(1.,17.,wP.y)); a.rgb*=.8/(1.+.55*dot(a.rgb,vec3(.33))); reflectedLight.indirectDiffuse*=gv; reflectedLight.indirectSpecular*=gv*.85+.03;
    float s=.006; vec2 g=vec2(dot(texture2D(uIsik,lu+vec2(s,0.)).rgb-texture2D(uIsik,lu-vec2(s,0.)).rgb,vec3(1.)),dot(texture2D(uIsik,lu+vec2(0.,s*1.26)).rgb-texture2D(uIsik,lu-vec2(0.,s*1.26)).rgb,vec3(1.)))/(dot(a.rgb,vec3(1.))+.05); vec3 L=normalize(vec3(g.x*2.,.55,g.y*2.));
    vec3 E=a.rgb*uGece*smoothstep(8.5,2.8,wP.y)*(.42+.75*max(0.,dot(wN,L)))+b*smoothstep(3.75,3.45,wP.y)*(.62+.42*wN.y+.12*wN.z);
    reflectedLight.indirectDiffuse+=E*diffuseColor.rgb*(1.-PM)*RECIPROCAL_PI; float fr=pow(1.-saturate(dot(normal,normalize(vViewPosition))),4.); reflectedLight.indirectSpecular+=E*mix(vec3(.04),diffuseColor.rgb,PM)*(1.-PU)*(.5+fr*3.)*.5; }`;
let no = 0;
// govde: diffuseColor, PU (puruz), PM (metal), NX (normal.xy), NQ (normalin uv'si), EM (isima) degerlerini kuran GLSL
export function kur({vp = '', vm = '', fp = '', govde, un = {}, yaprak = 0, ozellik = {}, defines = ''}) {
  const m = new THREE.MeshStandardMaterial({roughness: 1, metalness: 0, vertexColors: true, ...ozellik}), ad = 'k' + no++;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, ortak, sehirU, un);
    s.vertexShader = defines + vp + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n' + vm);
    s.fragmentShader = (defines + fp + s.fragmentShader).replace('void main() {', `${GLSL_GOK}${ISIK}\nvoid main() {`)
      .replace('#include <map_fragment>', `${DUNYA} float PU=1.,PM=0.; vec2 NX=vec2(0.),NQ=vec2(0.); vec3 EM=vec3(0.);\n{ ${govde} }`).replace('#include <color_fragment>', '')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(PU,.04,1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=PM;')
      .replace('#include <normal_fragment_maps>', 'normal=cerc(normal,-vViewPosition,NQ,NX);').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=EM;')
      .replace('#include <lights_fragment_end>', SEHIR).replace('#include <opaque_fragment>', '#include <opaque_fragment>\n gl_FragColor.rgb=hava(gl_FragColor.rgb,rW);');
    if (yaprak) s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n material.specularF90=.18; material.specularColor*=.45;').replace('#include <lights_physical_pars_fragment>', THREE.ShaderChunk.lights_physical_pars_fragment.replace('reflectedLight.directDiffuse += irradiance * diffuseBRDF', 'reflectedLight.directDiffuse += saturate(dot(-geometryNormal,directLight.direction)*.55+.3)*directLight.color*BRDF_Lambert(material.diffuseContribution*vec3(1.15,1.25,.55))*.8; reflectedLight.directDiffuse += irradiance * diffuseBRDF'));
  };
  m.customProgramCacheKey = () => ad; return m;
}
const KATV = 'attribute float kat; attribute vec2 uvm; varying vec2 vQ; varying float vKat;\n', KATF = 'uniform highp sampler2DArray uRa,uNa; varying vec2 vQ; varying float vKat;\n';
// duvar/ic mekan yuzeyleri: uv metre cinsinden, kat = doku katmani
export const yuzeyM = kt => kur({un: kt, vp: KATV, vm: 'vQ=uvm; vKat=kat;', fp: KATF, govde: `float k=floor(vKat+.5); vec4 c=texture(uRa,vec3(vQ,k)),n=texture(uNa,vec3(vQ,k)); float kir=gurul(wP.xz*.7+wP.y*.9)*.5+gurul(vec2(wP.x+wP.z,wP.y*.35)*2.3)*.5;
  diffuseColor.rgb*=c.rgb*vColor.rgb; if(k<8.){ diffuseColor.rgb*=mix(.74,1.08,smoothstep(.2,.75,kir))*mix(.62,1.,smoothstep(0.,1.1,wP.y+kir*.5)); } PU=n.b*(k>7.?.62:1.); NX=(n.xy*2.-1.)*(k>7.?.7:1.25); NQ=vQ;`});
export const esyaM = (r, n) => kur({un: {tR: {value: r}, tN: {value: n}}, vp: 'attribute float met; varying float vMet; centroid varying vec2 vQ;\n', vm: 'vMet=met; vQ=uv;', fp: 'uniform sampler2D tR,tN; varying float vMet; centroid varying vec2 vQ;\n', govde: 'vec4 c=texture2D(tR,vQ),n=texture2D(tN,vQ); diffuseColor.rgb*=c.rgb*vColor.rgb; diffuseColor.rgb=min(diffuseColor.rgb,vec3(.7)); PU=n.b; PM=vMet; NX=n.xy*2.-1.; NQ=vQ*2048.;'});
// elle cizilen geometri: renk + cizim atlasi, pm = (puruz, metal, isima; eksi isima yalnizca gece)
export const duzM = (t, ek = {}) => kur({un: {tC: {value: t}}, vp: 'attribute vec3 pm; varying vec3 vPm; centroid varying vec2 vQ;\n', vm: 'vPm=pm; vQ=uv;', fp: 'uniform sampler2D tC; varying vec3 vPm; centroid varying vec2 vQ;\n', govde: 'vec3 c=texture2D(tC,vQ).rgb; diffuseColor.rgb*=c*vColor.rgb; PU=vPm.x; PM=vPm.y; EM=diffuseColor.rgb*(vPm.z>=0.?vPm.z:-vPm.z*uGece);', ozellik: ek});
// cam: gokyuzunu yansitir, arkasinda paralaksli oda gorunur (interior mapping), gece isigi yanar
export const camM = () => kur({vp: 'attribute vec4 oda; flat varying vec4 vOda;\n', vm: 'vOda=oda;', fp: `flat varying vec4 vOda;
  vec3 raf(vec2 u,float z,float tur){ float rh=tur<.35?.36:.5, w=tur<.35?.075:(tur<.7?.3:.2); float ry=fract(u.y/rh); vec2 c=floor(vec2(u.x/w,u.y/rh)); float h=fract(sin(dot(c,vec2(12.98,78.2))+z*50.)*43758.5), k=fract(h*17.3);
    vec3 m=mix(vec3(.52,.47,.4),.42+.34*cos(6.28*(floor(h*5.)/5.*.55+vec3(0.,.09,.2))+z*9.),.75)*(.6+.55*k); float bos=step(.93,k); vec2 q=vec2(fract(u.x/w)-.5,ry); float en=tur<.35?.46:.3+.14*k, hy=.12+(tur<.35?.62:.5)*(.55+.45*h); float ic=step(abs(q.x),en)*step(q.y,hy)*(1.-bos); if(tur>.7) ic*=step(length(vec2(q.x/en,max(0.,(q.y-hy+.2)/.2))),1.);
    vec3 arka=vec3(.2,.16,.12)*(.55+.45*ry); return ry<.09?vec3(.42,.3,.19):mix(arka,m*(.72+.28*cos(q.x/en*1.4)),ic); }
`, govde: `
  vec3 N=normalize((vec4(normalize(vNormal),0.)*viewMatrix).xyz); vec3 T=normalize(cross(vec3(0.,1.,0.),N)), V=normalize(rW); bool dk=vOda.w>.5; float h1=fract(vOda.z*7.13),h2=fract(vOda.z*17.7),h3=fract(vOda.z*31.1);
  vec3 b=dk?vec3(1.5,1.75,2.6):vec3(1.5,1.4,2.2+h1*2.), o=vec3(dot(wP,T)-vOda.x,wP.y-vOda.y-b.y,b.z), d=vec3(dot(V,T),V.y,dot(V,N)); d.z=min(d.z,-.02); if(dk) o.x=mod(o.x+1.5,3.)-1.5;
  vec3 id=1./d, t3=(sign(d)*b-o)*id; float t=min(t3.x,min(t3.y,t3.z)); vec3 q=o+d*t; vec3 dv=mix(mix(vec3(.75,.68,.55),vec3(.45,.6,.62),h2),vec3(.7,.45,.38),step(.75,h3)); vec3 c; float ao=1.;
  if(t==t3.z){ c=dv; vec2 u=q.xy; if(dk){ c=raf(vec2(u.x+5.,u.y+b.y),vOda.z,h1); } else { vec2 p=abs(u-vec2(h1*1.4-.7,.35))-vec2(.38,.28); if(max(p.x,p.y)<0.) c=max(p.x,p.y)>-.05?vec3(.1):.5+.5*cos(vec3(h3*9.,h1*7.,h2*8.)); if(u.y<-b.y+.75&&abs(u.x+.5-h3)<.8) c=vec3(.28,.2,.15)*(1.+h1); } ao=.72; }
  else if(t==t3.x){ c=dk?raf(vec2(q.z+5.,q.y+b.y),vOda.z+sign(d.x)*.31,h1):dv*.82; ao=.75; } else if(d.y<0.){ c=mix(vec3(.38,.25,.15),vec3(.45,.42,.38),h1); ao=.6; } else { c=vec3(.85); ao=.9; vec2 l=abs(q.xz-vec2(0.,b.z*.0))-vec2(.35,.12); if(max(l.x,l.y)<0.) c=vec3(3.); }
  ao*=smoothstep(-b.z*1.5,b.z,q.z)*.55+.5;
  if(dk){ float tz=(b.z-.55-o.z)/d.z; vec2 e=(o+d*tz).xy; float y=e.y+b.y-.62; if(tz>0.&&tz<t){ vec2 k=vec2(floor((e.x+5.)/.42),0.); float h=fract(sin(k.x*37.7+vOda.z*91.)*4375.5),g=fract(h*13.7); vec2 q2=vec2(fract((e.x+5.)/.42)-.5,y/(.16+.3*h)); if(y<0.){ c=vec3(.36,.25,.16)*(y>-.05?1.5:.8); ao=.8; } else if(g>.18&&y>0.&&(g>.6?length(vec2(q2.x/.33,max(0.,q2.y-.55)/.45))<1.:abs(q2.x)<.34&&q2.y<1.)){ c=(.45+.32*cos(6.28*(floor(h*7.)/7.*.5+vec3(0.,.1,.22))+vOda.z*5.))*(1.1-.5*abs(q2.x)); ao=.95; } } }
  float acik=dk?1.:step(.42,h3), per=dk?0.:smoothstep(.52,.6,abs(o.x)/(1.+h2*.5)+.02*sin(o.x*40.)); vec3 lr=mix(vec3(1.,.72,.4),vec3(.85,.93,1.),step(.8,h2));
  if(per>.0&&h1>.3){ vec3 pc=mix(vec3(.8,.76,.68),.5+.4*cos(vec3(h1*5.,h2*7.,h3*6.)),.5); c=mix(c,pc*(.75+.25*sin(o.x*42.)),per); ao=mix(ao,.95,per); }
  vec2 lu=(wP.xz+N.xz-uAlan.xy)/uAlan.zw; float gv=mix(texture2D(uIsik,lu).a,1.,smoothstep(1.,17.,wP.y)); vec3 gun=(uAmb*gv*.5+uGunesR*max(uGunes.y,0.)*.03);
  EM=c*ao*(gun*(dk?1.3:.8)+lr*(dk?1.15:.62)*(dk?mix(.5,1.,uGece):uGece)*acik);
  vec3 R=reflect(V,N); float f=.04+.96*pow(1.-max(0.,-dot(V,N)),5.); vec3 y=gokAl(normalize(vec3(R.x,max(R.y,.02),R.z))); float bk=smoothstep(.62,.5,R.y+gurul(vec2(atan(R.z,R.x)*9.,1.))*.18); y=mix(y,(uAmb*.25+uGunesR*.03)*vec3(.5,.42,.36)+vec3(1.,.6,.3)*uGece*.03,bk); EM=EM*(1.-f)+y*f*1.1; EM+=uGunesR*pow(max(0.,dot(R,uGunes)),900.)*step(.15,gv)*.6; diffuseColor.rgb=vec3(0.); PU=1.;`});
export const yaprakM = (r, n) => { const m = kur({yaprak: 1, un: {tR: {value: r}, tN: {value: n}}, vp: 'varying vec2 vQ;\n', vm: `vQ=uv; vec3 ip=instanceMatrix[3].xyz; float ky=max(position.y-1.5,0.); ky*=.016*(.6+.4*sin(uT*.5+ip.x)); transformed.x+=(sin(uT*1.4+ip.x)*.7+.5)*ky; transformed.z+=cos(uT*1.1+ip.z)*ky*.6; transformed.y+=sin(uT*3.1+position.x*3.+position.z*2.)*.012;`, defines: '', fp: 'uniform sampler2D tR,tN; varying vec2 vQ;\n',
  govde: 'vec4 c=texture2D(tR,vQ),n=texture2D(tN,vQ); vec2 tb=vec2(textureSize(tR,0)); vec2 a=dFdx(vQ)*tb,b=dFdy(vQ)*tb; diffuseColor.rgb*=c.rgb*vColor.rgb; diffuseColor.a=c.a*(1.+max(0.,.5*log2(max(dot(a,a),dot(b,b))))*.17); PU=.75; NX=n.xy*2.-1.; NQ=vQ;', ozellik: {side: THREE.DoubleSide, alphaTest: .38, alphaToCoverage: true, shadowSide: THREE.DoubleSide}});
  const o = m.onBeforeCompile; m.onBeforeCompile = s => { o(s); s.vertexShader = 'uniform float uT;\n' + s.vertexShader; }; return m; };
export const kabukM = (r, n) => kur({un: {tR: {value: r}, tN: {value: n}}, vp: 'varying vec2 vQ;\n', vm: 'vQ=uv;', fp: 'uniform sampler2D tR,tN; varying vec2 vQ;\n', govde: 'vec4 c=texture2D(tR,vQ),n=texture2D(tN,vQ); diffuseColor.rgb*=c.rgb*vColor.rgb; PU=n.b; NX=n.xy*2.-1.; NQ=vQ;'});
// zemin: yol, kaldirim, arnavut kaldirimi ve meydan tek golgelendiricide; konuma gore katman secer
export const ZEMIN = `uniform highp sampler2DArray uRa,uNa; uniform vec3 uYer;
  float kutuM(vec2 p,vec2 b,float r){ vec2 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,q.y),0.)-r; }
  // x: yolun ic kenarina, y: dis kenarina uzaklik (arti: yolun icinde)
  vec2 yolM(vec2 p){ return vec2(kutuM(p,vec2(30.,20.),3.),-kutuM(p,vec2(38.,28.),4.5)); }
  float katS(vec2 p){ vec2 y=yolM(p); if(min(y.x,y.y)>0.) return 0.; if(abs(p.y)<3.5&&p.x<6.&&p.x>-30.) return 2.; if(p.x>=6.&&p.x<26.5&&abs(p.y)<16.5) return 3.; return 1.; }
  vec2 zUv(vec2 p,float k){ return k<.5?p*.27:k<1.5?p*.36:k<2.5?p*.42:p*.4; }
  float su(vec2 p,float k){ vec2 y=yolM(p); return k<.5?smoothstep(.6,.72,gurul(p*.31+4.)*.72+gurul(p*1.3)*.2+smoothstep(1.1,.15,min(y.x,y.y))*.16):k>1.5&&k<2.5?smoothstep(.66,.76,gurul(p*.5+9.)*.8+gurul(p*2.)*.2):0.; }
  float bordur(vec2 p){ vec2 y=yolM(p); float m=min(y.x,y.y); return step(m,0.)*step(-.24,m); }\n`;
const GURV = 'float gurul(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); vec4 h=fract(sin(vec4(dot(i,vec2(127.1,311.7)),dot(i+vec2(1,0),vec2(127.1,311.7)),dot(i+vec2(0,1),vec2(127.1,311.7)),dot(i+1.,vec2(127.1,311.7))))*43758.5453); return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y); }\n';
export function zeminM(kt, uYer, yakin) {
  const un = {...kt, uYer}, m = kur({un, fp: '//Z\n', vp: 'varying vec2 vZ;\n' + (yakin ? 'uniform vec3 uYer;\n' : ''), defines: '',
    vm: yakin ? `vec2 z=position.xz+uYer.xy; vec2 yy=yolM(z); float kk=katS(z), ye=smoothstep(uYer.z,uYer.z*.7,length(position.xz)); float hh=textureLod(uRa,vec3(zUv(z,kk),kk),0.).a;
      float ust=smoothstep(.012,-.012,min(yy.x,yy.y))*.14; transformed=vec3(z.x,ust+(hh-(kk<.5?.5:kk>1.5&&kk<2.5?.72:.8))*(kk<.5?.012:kk>1.5&&kk<2.5?.05:.012)*ye*(1.-su(z,kk)*.8)*(1.-bordur(z)),z.y); vZ=z;` : 'vZ=position.xz;',
    govde: `vec2 p=vZ; ${yakin ? 'if(length(p-uYer.xy)>uYer.z*.985) discard;' : 'if(length(p-uYer.xy)<uYer.z*.96) discard;'} vec2 y=yolM(p); float k=katS(p), m=min(y.x,y.y), bo=bordur(p); vec2 q=zUv(p,k); vec4 c=texture(uRa,vec3(q,k)),n=texture(uNa,vec3(q,k)); PU=n.b; NX=(n.xy*2.-1.)*(k>1.5&&k<2.5?1.3:1.1); NQ=q; vec3 col=c.rgb; float g=gurul(p*.23)*.6+gurul(p*1.7)*.4;
      if(bo>.5){ float u=y.x<=0.&&y.x>-.24?atan(p.y,p.x)*26.:atan(p.y,p.x)*32.; col=vec3(.5,.49,.47)*(.75+.35*c.a)*(fract(u)<.03?.45:1.); PU=.85; NX*=.3; }
      if(k<.5){ col*=.9; float s=(y.x-y.y)*.5, al; bool yz=abs(p.x)<28.&&abs(p.y)>19.; float w=yz?p.x:p.y; al=smoothstep(.075,.055,abs(s))*step(fract(w*.25),.5)*step(1.,min(28.-abs(yz?p.x:99.),1.)+step(abs(p.y),18.));
        vec2 a=abs(p); float yaya=0.; if(a.y>20.3&&a.y<27.7&&abs(p.x-16.)<1.6) yaya=step(fract((p.y)*1.02),.52); if(a.x>30.3&&a.x<37.7&&abs(p.y)<1.6) yaya=step(fract((p.x)*1.02),.52); if(yaya>0.) al=1.; else if((a.y>20.&&abs(p.x-16.)<2.6)||(a.x>30.&&abs(p.y)<2.6)) al=0.;
        al*=smoothstep(.25,.55,c.a+g*.55); col=mix(col,vec3(.72,.71,.67),al*.85); PU=mix(PU,.6,al); }
      col*=mix(.72,1.12,g); if(k>.5&&k<1.5) col*=mix(.7,1.,smoothstep(0.,.5,-m)); if(k<.5) col*=mix(.7,1.,smoothstep(0.,.45,m));
      float s=su(p,k)*smoothstep(.95,.35,c.a*(k<.5?.6:1.)); if(k<2.5&&k!=1.){ col*=mix(1.,.5,s); PU=mix(PU,.05,s); NX=mix(NX,vec2(sin(p.x*9.+uT*1.2),cos(p.y*8.+uT))*.006,s); }
      diffuseColor.rgb*=col;`});
  const o = m.onBeforeCompile; m.onBeforeCompile = s => { o(s); s.fragmentShader = s.fragmentShader.replace('//Z\n', 'varying vec2 vZ;\n').replace('\nvoid main() {', '\n' + ZEMIN + 'void main() {'); if (yakin) s.vertexShader = s.vertexShader.replace('uniform vec3 uYer;\n', GURV + ZEMIN); };
  return m;
}
// insanlar: bolgeye gore renklendirme (0 ten, 1 giysi, 2 sac, 3 ayakkabi, 4 goz)
export const insanM = (r, n, un) => kur({un: {tR: {value: r}, tN: {value: n}, ...un}, vp: 'attribute float bolge; varying float vB,vY; centroid varying vec2 vQ;\n', vm: 'vB=bolge; vY=position.y; vQ=uv;', fp: 'uniform sampler2D tR,tN; uniform vec3 uUst,uAlt,uSac; uniform float uBel; varying float vB,vY; centroid varying vec2 vQ;\n',
  govde: 'vec4 c=texture2D(tR,vQ),n=texture2D(tN,vQ); float b=floor(vB+.5); vec3 col=c.rgb; if(b==1.) col*=vY>uBel?uUst:uAlt; if(b==2.) col*=uSac; if(b==0.) col*=vec3(.8,.76,.74); col=min(col,vec3(.62)); diffuseColor.rgb*=col; if(b==2.) diffuseColor.a=c.a; PU=n.b; if(b==1.||b==3.) NX=(n.xy*2.-1.)*1.2; NQ=vQ; if(b==0.) EM=uGunesR*col*vec3(.012,.004,.002);', ozellik: {vertexColors: false, alphaTest: .4, side: THREE.DoubleSide}});
