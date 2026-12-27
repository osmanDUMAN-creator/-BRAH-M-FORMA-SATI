// Atmosferik sacilma: Rayleigh + Mie + ozon, tek sacilma isin yurutme. Sonuc kucuk bir gokyuzu haritasina (LUT) yazilir;
// gokyuzu, sis (hava perspektifi), deniz yansimasi ve PBR ortam isigi hep ayni haritadan beslenir.
import * as THREE from 'three';
export const ortak = {uT: {value: 0}, uGok: {value: null}, uGunes: {value: new THREE.Vector3()}, uGunesR: {value: new THREE.Color()}, uAy: {value: new THREE.Vector3(.62, .55, .42).normalize()}, uAyR: {value: new THREE.Color()}, uYildiz: {value: 0}, uAmb: {value: new THREE.Color()}};
export const E0 = 20;
const BR = [.0058, .0135, .0331], BO = [.00065, .00188, .000085];
// yer yuzunde gunes isiginin rengi (ayni fizik, CPU'da)
export function gunesGecir(el, c) {
  const od = [0, 0, 0], p = [0, 6360.05], d = [Math.cos(el), Math.sin(el)], b = p[1] * d[1], uz = -b + Math.sqrt(b * b - p[1] * p[1] + 6420 * 6420), n = 40;
  for (let i = 0; i < n; i++) { const t0 = (i / n) ** 2 * uz, t1 = ((i + 1) / n) ** 2 * uz, t = (t0 + t1) / 2, h = Math.max(0, Math.hypot(d[0] * t, p[1] + d[1] * t) - 6360), dt = t1 - t0; od[0] += Math.exp(-h / 8) * dt; od[1] += Math.exp(-h / 1.2) * dt; od[2] += Math.max(0, 1 - Math.abs(h - 25) / 15) * dt; }
  const f = i => Math.exp(-(BR[i] * od[0] + .0044 * od[1] + BO[i] * od[2])); return c.setRGB(f(0), f(1), f(2));
}
export const GLSL_GOK = `
  uniform sampler2D uGok; uniform float uT; uniform vec3 uGunes,uGunesR,uAy,uAyR,uAmb;
  vec3 gokAl(vec3 d){ float e=asin(clamp(d.y,-1.,1.))/1.5707963; return texture2D(uGok,vec2(atan(d.z,d.x)/6.2831853+.5,.5+.5*sign(e)*sqrt(abs(e)))).rgb; }
  vec3 hava(vec3 c, vec3 r){ float d=length(r); vec3 n=r/max(d,.001); float ort=cameraPosition.y+r.y*.5;
    vec3 ext=exp(-max(0.,d-6.)*.0048*exp(-max(ort,0.)*.035)*vec3(.8,1.,1.3));
    return c*ext+gokAl(normalize(vec3(n.x,max(n.y,.015)+.02,n.z)))*(1.-ext); }`;
const tam = 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }';
export class Atmosfer {
  constructor(cizer) {
    this.cizer = cizer;
    this.rt = new THREE.WebGLRenderTarget(256, 128, {type: THREE.HalfFloatType, depthBuffer: false, wrapS: THREE.RepeatWrapping, generateMipmaps: false}); ortak.uGok.value = this.rt.texture;
    this.m = new THREE.ShaderMaterial({uniforms: {uGunes: ortak.uGunes, uAy: ortak.uAy}, vertexShader: tam, depthTest: false, depthWrite: false, fragmentShader: `varying vec2 u; uniform vec3 uGunes,uAy;
      const vec3 BR=vec3(.0058,.0135,.0331), BO=vec3(.00065,.00188,.000085);
      vec3 yog(float h){ h=max(h,0.); return vec3(exp(-h/8.),exp(-h/1.2),max(0.,1.-abs(h-25.)/15.)); }
      vec3 gec(vec3 o){ return exp(-(BR*o.x+.0044*o.y+BO*o.z)); }
      float cik(vec3 p,vec3 d,float r){ float b=dot(p,d); return -b+sqrt(max(0.,b*b-dot(p,p)+r*r)); }
      vec3 gune(vec3 p,vec3 s){ float b=dot(p,s), dik=sqrt(max(0.,dot(p,p)-b*b)), g=b>0.?1.:smoothstep(6348.,6372.,dik); float L=cik(p,s,6420.)/7.; vec3 o=vec3(0.); for(int i=0;i<7;i++) o+=yog(length(p+s*L*(float(i)+.5))-6360.)*L; return gec(o)*g; }
      vec3 sac(vec3 d,vec3 s){ vec3 p0=vec3(0.,6360.15,0.); float b=dot(p0,d), yer=b*b-dot(p0,p0)+6360.*6360., L=cik(p0,d,6420.); if(b<0.&&yer>0.) L=min(L,-b-sqrt(yer));
        float m=dot(d,s), pr=.0597*(1.+m*m), g=.78, pm=.1194*((1.-g*g)*(1.+m*m))/((2.+g*g)*pow(1.+g*g-2.*g*m,1.5)); vec3 o=vec3(0.),c=vec3(0.); float t0=0.;
        for(int i=0;i<22;i++){ float t1=L*pow(float(i+1)/22.,2.),dt=t1-t0; vec3 p=p0+d*(t0+dt*.5); t0=t1; vec3 y=yog(length(p)-6360.); vec3 yo=o+y*dt*.5; o+=y*dt; c+=gec(yo)*gune(p,s)*(BR*y.x*(pr+.035)+.004*y.y*(pm+.03))*dt; } return c; }
      void main(){ float a=(u.x-.5)*6.2831853, e=u.y*2.-1.; e=sign(e)*e*e*1.5707963; float yk=max(e,.004); vec3 d=vec3(cos(yk)*cos(a),sin(yk),cos(yk)*sin(a));
        vec3 c=sac(d,uGunes)*${E0}.+sac(d,uAy)*vec3(.55,.72,1.)*.95+vec3(.004,.007,.016); gl_FragColor=vec4(c*(e<0.?mix(1.,.35,min(1.,-e*2.)):1.),1.); }`});
    this.s = new THREE.Scene(); const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.m); q.frustumCulled = false; this.s.add(q); this.k = new THREE.Camera();
    this.pm = new THREE.PMREMGenerator(cizer); this.es = new THREE.Scene();
    this.es.add(new THREE.Mesh(new THREE.SphereGeometry(10, 32, 16), new THREE.ShaderMaterial({uniforms: ortak, side: THREE.BackSide, vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `varying vec3 d; ${GLSL_GOK} void main(){ vec3 n=normalize(d); vec3 c=gokAl(n); if(n.y<0.) c=mix(c,(uAmb+uGunesR*max(uGunes.y,0.)*.25+uAyR*.12)*vec3(.09,.10,.055),smoothstep(0.,.25,-n.y)); gl_FragColor=vec4(min(c,vec3(12.)),1.); }`})));
    this.n = 0; this.son = null;
  }
  ciz(sahne, zorla) {
    const c = this.cizer, e = c.getRenderTarget();
    c.setRenderTarget(this.rt); c.render(this.s, this.k); c.setRenderTarget(e);
    if (zorla || this.n++ % 90 === 0) { const y = this.pm.fromScene(this.es, 0, .1, 100, {size: 128}); sahne.environment = y.texture; this.son?.dispose(); this.son = y; }
  }
}
export function gokKubbe() {
  const m = new THREE.Mesh(new THREE.SphereGeometry(700, 48, 24), new THREE.ShaderMaterial({uniforms: ortak, side: THREE.BackSide, depthWrite: false, vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); gl_Position.z=gl_Position.w*.999999; }',
    fragmentShader: `varying vec3 d; uniform float uYildiz; ${GLSL_GOK}
      float h3(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); } float h2(vec2 p){ return h3(vec3(p,7.)); }
      float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y); }
      float fb(vec2 p){ float s=0.,a=.5; for(int i=0;i<5;i++){ s+=a*n(p); p=mat2(1.6,1.2,-1.2,1.6)*p+3.1; a*=.5; } return s; }
      void main(){ vec3 v=normalize(d), c=gokAl(v); float y=max(v.y,0.), g=dot(v,uGunes), a=dot(v,uAy);
        vec3 q=v*150., id=floor(q); float s=h3(id); vec3 o=fract(q)-.5; c+=uYildiz*step(.988,s)*smoothstep(.3,.0,length(o))*(.6+.4*sin(uT*2.5+s*900.))*smoothstep(.02,.3,y)*vec3(.5,.55,.65)*(.4+2.*fract(s*771.));
        c+=uGunesR*smoothstep(.99985,.99993,g)*14.*step(-.01,v.y);
        vec3 t1=normalize(cross(uAy,vec3(0,1,0))),t2=cross(t1,uAy); vec2 k=vec2(dot(v,t1),dot(v,t2))/.034; float r=length(k); if(a>0.) c=mix(c,vec3(1.15,1.2,1.3)*(.55+.6*smoothstep(.25,.75,fb(k*2.2+4.)))*sqrt(max(0.,1.-r*r*.6)),smoothstep(1.,.94,r)*uYildiz); c+=vec3(.12,.16,.25)*uYildiz*pow(max(a,0.),220.);
        vec2 b=v.xz/(v.y+.12)*1.1+uT*.0035; float bl=smoothstep(.46,.78,fb(b)), bl2=smoothstep(.46,.78,fb(b+uGunes.xz*.12)); bl*=smoothstep(.015,.16,v.y);
        vec3 ak=uGunesR*(.045+.22*pow(max(g,0.),6.))*(1.-bl2*.75)+uAyR*(.05+.2*pow(max(a,0.),8.))*(1.-bl2*.6)+uAmb*.33; c=mix(c,ak,bl*.82);
        gl_FragColor=vec4(c,1.); }`})); m.frustumCulled = false; m.renderOrder = -1; return m;
}
